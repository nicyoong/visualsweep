"""Scan history persistence."""
from __future__ import annotations

from dataclasses import dataclass

from .connection import Database


@dataclass(frozen=True)
class ScanRecord:
    """One running or completed scan of a root directory."""

    scan_id: int
    root_directory: str
    started_ns: int
    ended_ns: int | None
    images_found: int
    images_processed: int
    images_failed: int


def start_scan(db: Database, root_directory: str, started_ns: int) -> int:
    """Create a scan row and return its generated identifier."""
    with db.transaction() as connection:
        cursor = connection.execute(
            "INSERT INTO scan_history (root_directory, started_ns) VALUES (?, ?)",
            (root_directory, started_ns),
        )
    return int(cursor.lastrowid or 0)


def finish_scan(
    db: Database,
    scan_id: int,
    *,
    ended_ns: int,
    images_found: int,
    images_processed: int,
    images_failed: int,
) -> bool:
    """Record the completion time and counters for a scan."""
    with db.transaction() as connection:
        cursor = connection.execute(
            "UPDATE scan_history SET ended_ns = ?, images_found = ?, "
            "images_processed = ?, images_failed = ? WHERE scan_id = ?",
            (ended_ns, images_found, images_processed, images_failed, scan_id),
        )
    return cursor.rowcount > 0


def list_scans(db: Database, *, limit: int = 50) -> list[ScanRecord]:
    """Return recent scans ordered newest first."""
    with db.read() as connection:
        rows = connection.execute(
            "SELECT scan_id, root_directory, started_ns, ended_ns, "
            "images_found, images_processed, images_failed "
            "FROM scan_history ORDER BY started_ns DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [ScanRecord(*row) for row in rows]
