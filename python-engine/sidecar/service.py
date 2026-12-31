"""Command handlers that drive the scanning engine for the sidecar."""
from __future__ import annotations

import os
import threading
from dataclasses import dataclass
from typing import Any, Callable

from database import Database
from database.manifest import held_files, list_operations
from database.records import COLUMNS, ImageRecord
from detection import DetectionConfig, find_exact_duplicates, find_visual_duplicates
from pathlib import Path
from quarantine import QuarantineError, quarantine_batch, restore_operation
from quarantine.location import quarantine_root as _pictures_quarantine_root
from scanner.engine import scan_directory
from scanner.models import ScanProgress
from sidecar import EVENT_CANCELLED, EVENT_COMPLETED, EVENT_PROGRESS, EVENT_RESULT, EVENT_STARTED, fail, ok
from thumbnails import ThumbnailItem, generate_thumbnails

Emit = Callable[[Any], None]


@dataclass
class ActiveScan:
    root: str
    status: str
    found: int = 0
    processed: int = 0
    cached: int = 0
    failed: int = 0
    current: str = ""

    def snapshot(self) -> dict[str, Any]:
        return {"root": self.root, "status": self.status, "found": self.found,
                "processed": self.processed, "cached": self.cached,
                "failed": self.failed, "current": self.current}


class EngineService:
    """Owns the cache and the single active scan."""

    def __init__(self, db: Database) -> None:
        self._db = db
        self._lock = threading.RLock()
        self._cancel = threading.Event()
        self._active: ActiveScan | None = None
        self._thread: threading.Thread | None = None
        self._errors: list[dict[str, Any]] = []
        self._last_root: str | None = None
        self._last_subdirs: bool = True

    def dispatch(self, request, emit: Emit) -> None:
        handler = {
            "start": self.handle_start,
            "cancel": self.handle_cancel,
            "status": self.handle_status,
            "duplicates": self.handle_duplicates,
            "stats": self.handle_stats,
            "errors": self.handle_errors,
            "thumbnails": self.handle_thumbnails,
            "quarantine": self.handle_quarantine,
            "restore": self.handle_restore,
            "quarantine_list": self.handle_quarantine_list,
            "history": self.handle_history,
        }.get(request.command)
        if handler is None:
            emit(fail(request.id, "error", "unknown_command", f"no handler for {request.command}"))
            return
        handler(request, emit)

    def handle_start(self, request, emit: Emit) -> None:
        root = request.params.get("root", "")
        if not root or not _is_dir(root):
            emit(fail(request.id, "error", "invalid_root", "root is not an existing directory"))
            return
        self.begin_scan(
            root, emit, request_id=request.id,
            include_subdirectories=request.params.get("include_subdirectories", True),
            max_workers=_workers_from(request.params.get("max_workers")),
        )

    def handle_cancel(self, request, emit: Emit) -> None:
        emit(ok(request.id, EVENT_RESULT, {"cancelled": self.cancel_scan()}))

    def handle_status(self, request, emit: Emit) -> None:
        emit(ok(request.id, EVENT_RESULT, {"active": self.scan_state()}))

    def handle_duplicates(self, request, emit: Emit) -> None:
        records = _load_hashed_records(self._db)
        with self._lock:
            root, subdirs = self._last_root, self._last_subdirs
        records = _scope_records(records, root, subdirs)
        mode = request.params.get("mode", "similar")
        threshold = int(request.params.get("threshold", 90))
        groups = find_exact_duplicates(records)
        if mode == "similar":
            config = DetectionConfig(strong_max=4, review_max=_threshold_to_distance(threshold))
            used = {member.path for group in groups for member in group.members}
            groups.extend(find_visual_duplicates(records, config, skip=frozenset(used)))
        serialized = [_serialize_group(group, mode) for group in groups]
        emit(ok(request.id, EVENT_RESULT, {"groups": serialized}))

    def handle_stats(self, request, emit: Emit) -> None:
        with self._lock:
            active = self._active.snapshot() if self._active else None
        records = _load_hashed_records(self._db)
        scans = _scan_counts(self._db)
        emit(ok(request.id, EVENT_RESULT, {
            "activeScan": active,
            "indexedImages": len(records),
            "scans": scans,
        }))

    def handle_errors(self, request, emit: Emit) -> None:
        with self._lock:
            errors = list(self._errors)
        emit(ok(request.id, EVENT_RESULT, {"errors": errors}))

    def handle_thumbnails(self, request, emit: Emit) -> None:
        params = request.params
        size = int(params.get("size", 256))
        workers = int(params.get("workers", 4))
        items = [self._thumbnail_item(entry, size) for entry in params.get("images", [])]
        items = [item for item in items if item is not None]
        results = generate_thumbnails(items, self._thumbnail_dir(), max_workers=workers)
        serialized = [{"path": r.path, "key": r.key, "status": r.status, "file": r.file,
                       "width": size, "height": size}
                      for r in results]
        emit(ok(request.id, EVENT_RESULT, {"thumbnails": serialized, "storage": str(self._thumbnail_dir())}))

    def handle_quarantine(self, request, emit: Emit) -> None:
        paths = [str(item) for item in request.params.get("paths", [])]
        quarantine_root = self._quarantine_root()
        try:
            report = quarantine_batch(self._db, [Path(item) for item in paths], quarantine_root)
        except QuarantineError as error:
            emit(fail(request.id, "error", "quarantine_rejected", str(error)))
            return
        payload = {"opId": report.op_id, "moved": report.moved, "held": report.held,
                   "failed": report.failed, "bytes": report.quarantined_bytes}
        emit(ok(request.id, EVENT_RESULT, payload))

    def handle_restore(self, request, emit: Emit) -> None:
        op_id = str(request.params.get("opId", ""))
        if not op_id:
            emit(fail(request.id, "error", "restore_missing_id", "no operation id supplied"))
            return
        seq = request.params.get("seq")
        root = self._quarantine_root()
        if seq is not None:
            from quarantine.restore import restore_file
            restored = restore_file(self._db, op_id, int(seq), root)
            emit(ok(request.id, EVENT_RESULT, {"opId": op_id, "restored": int(restored),
                                               "failed": [] if restored else [f"seq {seq}"],
                                               "seq": int(seq)}))
            return
        report = restore_operation(self._db, op_id, root)
        payload = {"opId": report.op_id, "restored": report.restored,
                   "failed": report.failed, "bytes": report.freed_bytes}
        emit(ok(request.id, EVENT_RESULT, payload))

    def handle_quarantine_list(self, request, emit: Emit) -> None:
        from quarantine.location import quarantine_root as pictures_root
        items = [{"opId": row[0], "seq": int(row[1]), "originalPath": row[2],
                  "quarantinePath": row[3], "size": row[4]} for row in held_files(self._db)]
        emit(ok(request.id, EVENT_RESULT, {"items": items, "quarantineRoot": str(pictures_root())}))

    def handle_history(self, request, emit: Emit) -> None:
        entries = list_operations(self._db, limit=int(request.params.get("limit", 20)))
        serialized = [{"id": row[0], "status": row[1], "createdNs": row[2], "message": row[3],
                        "bytes": row[4], "files": row[5], "moved": row[6]} for row in entries]
        emit(ok(request.id, EVENT_RESULT, {"operations": serialized}))

    def _quarantine_root(self) -> Path:
        return _pictures_quarantine_root()

    @staticmethod
    def _thumbnail_item(entry, size: int) -> ThumbnailItem | None:
        """Turn one wire entry into a generation item.

        The Rust bridge forwards a plain array of source path strings, but the
        handler also tolerates an object form so a future richer payload still
        works. Anything without a usable path is dropped rather than crash.
        """
        if isinstance(entry, str):
            path = entry
        elif isinstance(entry, dict):
            path = str(entry.get("path", ""))
        else:
            return None
        if not path:
            return None
        return ThumbnailItem(path=path, width=size, height=size)

    def _thumbnail_dir(self) -> str:
        return str(self._db.path.parent / "thumbnails")

    def begin_scan(self, root: str, emit: Emit, *, request_id: str, include_subdirectories: bool = True, max_workers: int = 4) -> threading.Thread:
        with self._lock:
            self._cancel.clear()
            self._active = ActiveScan(root, "running")
            self._last_root = root
            self._last_subdirs = include_subdirectories
            self._thread = threading.Thread(
                target=self._run, args=(root, include_subdirectories, max_workers, request_id, emit), daemon=True,
            )
        emit(ok(request_id, EVENT_STARTED, {"root": root, "status": "running"}))
        self._thread.start()
        return self._thread

    def cancel_scan(self) -> bool:
        with self._lock:
            active = bool(self._active and self._active.status == "running")
        if active:
            self._cancel.set()
        return active

    def scan_state(self) -> dict[str, Any] | None:
        with self._lock:
            return self._active.snapshot() if self._active else None

    def _report_progress(self, update: ScanProgress) -> dict[str, Any]:
        with self._lock:
            if self._active is None:
                return {}
            scan = self._active
            scan.found, scan.processed, scan.cached, scan.failed, scan.current = (
                update.found, update.processed, update.cached, update.failed, update.current,
            )
            snapshot = scan.snapshot()
        return snapshot

    def _run(self, root: str, include_subdirectories: bool, max_workers: int, request_id: str, emit: Emit) -> None:
        def progress(update: ScanProgress) -> None:
            snapshot = self._report_progress(update)
            emit(ok(request_id, EVENT_PROGRESS, snapshot))

        try:
            outcome = scan_directory(
                self._db, root,
                include_subdirectories=include_subdirectories,
                max_workers=max_workers,
                batch_size=_batch_size_for(max_workers),
                cancel=self._cancel,
                progress=progress,
            )
        except Exception as error:  # noqa: BLE001
            with self._lock:
                self._errors.append({"request_id": request_id, "code": "scan_failed", "message": str(error)})
                self._active = None
            emit(fail(request_id, "error", "scan_failed", str(error)))
            return
        with self._lock:
            self._active.status = "cancelled" if outcome.cancelled else "completed"
            snapshot = self._active.snapshot()
            self._active = None
        emit(ok(request_id, EVENT_CANCELLED if outcome.cancelled else EVENT_COMPLETED,
                {"scan_id": outcome.scan_id, "cancelled": outcome.cancelled, **snapshot}))


def _is_dir(root: str) -> bool:
    from pathlib import Path

    return Path(root).is_dir()


def _workers_from(value: Any) -> int:
    """Read a requested worker count, falling back to the default of four."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return 4


# Files queued per worker. The original batch of 64 was 16 files for 4 workers;
# scaling it keeps every worker busy as the thread count grows.
BATCH_FILES_PER_WORKER = 16


def _batch_size_for(max_workers: int) -> int:
    """Size the scan batch for the worker count so each worker stays busy."""
    return BATCH_FILES_PER_WORKER * max_workers


def _load_hashed_records(db: Database) -> list[ImageRecord]:
    with db.read() as connection:
        rows = connection.execute(
            f"SELECT {', '.join(COLUMNS)} FROM images WHERE status = 'hashed'"
        ).fetchall()
    return [ImageRecord(*row) for row in rows]


def _scope_records(records: list[ImageRecord], root: str | None, include_subdirs: bool) -> list[ImageRecord]:
    """Narrow cached records to the files the most recent scan covered.

    The prefix and directory comparisons are case-insensitive on case-
    insensitive platforms (Windows, macOS) so a scan root whose casing differs
    from what the cache recorded still scopes to the same files.
    """
    if root is None:
        return records
    base = os.path.normpath(root)
    prefix = base + os.sep
    casefold = getattr(os.path, "normcase", None)
    scoped: list[ImageRecord] = []
    for record in records:
        path = os.path.normpath(record.path)
        if casefold is not None:
            if not casefold(path).startswith(casefold(prefix)):
                continue
            if not include_subdirs and casefold(os.path.dirname(path)) != casefold(base):
                continue
        else:
            if not path.startswith(prefix):
                continue
            if not include_subdirs and os.path.dirname(path) != base:
                continue
        scoped.append(record)
    return scoped


def _scan_counts(db: Database) -> dict[str, int]:
    with db.read() as connection:
        total = connection.execute("SELECT COUNT(*) FROM scan_history").fetchone()[0]
        return {"total": int(total or 0)}


def _threshold_to_distance(threshold: int) -> int:
    clamped = max(50, min(100, threshold))
    return round((100 - clamped) / 100 * 64)


def _serialize_group(group, mode: str) -> dict[str, Any]:
    members = [
        {
            "path": member.path,
            "fileSize": member.file_size,
            "width": member.width,
            "height": member.height,
            "distance": member.distance,
            "band": member.band,
            "category": member.category,
        }
        for member in group.members
    ]
    return {
        "id": group.group_id,
        "kind": "exact" if group.members[0].category == "exact" else "similar",
        "keeper": group.suggested_keeper,
        "savingsBytes": group.potential_recoverable_bytes,
        "members": members,
    }
