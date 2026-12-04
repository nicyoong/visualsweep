"""Command handlers that drive the scanning engine for the sidecar."""
from __future__ import annotations

import threading
from dataclasses import dataclass
from typing import Any, Callable

from database import Database
from scanner.engine import scan_directory
from scanner.models import ScanProgress
from sidecar import EVENT_CANCELLED, EVENT_COMPLETED, EVENT_PROGRESS, EVENT_STARTED, fail, ok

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

    def begin_scan(self, root: str, emit: Emit, *, request_id: str) -> threading.Thread:
        with self._lock:
            self._cancel.clear()
            self._active = ActiveScan(root, "running")
            self._thread = threading.Thread(target=self._run, args=(root, request_id, emit), daemon=True)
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

    def _run(self, root: str, request_id: str, emit: Emit) -> None:
        def progress(update: ScanProgress) -> None:
            snapshot = self._report_progress(update)
            emit(ok(request_id, EVENT_PROGRESS, snapshot))

        try:
            outcome = scan_directory(self._db, root, cancel=self._cancel, progress=progress)
        except Exception as error:  # noqa: BLE001
            with self._lock:
                self._active = None
            emit(fail(request_id, "error", "scan_failed", str(error)))
            return
        with self._lock:
            self._active.status = "cancelled" if outcome.cancelled else "completed"
            snapshot = self._active.snapshot()
            self._active = None
        emit(ok(request_id, EVENT_CANCELLED if outcome.cancelled else EVENT_COMPLETED,
                {"scan_id": outcome.scan_id, "cancelled": outcome.cancelled, **snapshot}))
