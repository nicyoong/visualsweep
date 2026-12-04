"""Command handlers that drive the scanning engine for the sidecar."""
from __future__ import annotations

import threading
from dataclasses import dataclass
from typing import Any, Callable

from database import Database
from scanner.engine import scan_directory
from sidecar import EVENT_CANCELLED, EVENT_COMPLETED, EVENT_STARTED, fail, ok

Emit = Callable[[Any], None]


@dataclass
class ActiveScan:
    root: str
    status: str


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
            scan = self._active
        return {"root": scan.root, "status": scan.status} if scan else None

    def _run(self, root: str, request_id: str, emit: Emit) -> None:
        try:
            outcome = scan_directory(self._db, root, cancel=self._cancel)
        except Exception as error:  # noqa: BLE001
            with self._lock:
                self._active = None
            emit(fail(request_id, "error", "scan_failed", str(error)))
            return
        with self._lock:
            self._active = None
        cancelled = outcome.cancelled
        emit(ok(request_id, EVENT_CANCELLED if cancelled else EVENT_COMPLETED, {"scan_id": outcome.scan_id, "cancelled": cancelled}))
