"""Quarantine history persistence."""
from __future__ import annotations

from dataclasses import dataclass

from .connection import Database


@dataclass(frozen=True)
class QuarantineRecord:
    """A reversible move of a file into quarantine."""

    path: str
    original_location: str
    quarantine_location: str
    file_size: int
    operation_ns: int
    restored: bool


def record_quarantine(db: Database, record: QuarantineRecord) -> None:
    """Record a quarantine move using its unique destination."""
    with db.transaction() as connection:
        connection.execute(
            "INSERT INTO quarantine_history "
            "(path, original_location, quarantine_location, file_size, "
            "operation_ns, restored) VALUES (?, ?, ?, ?, ?, ?)",
            (
                record.path, record.original_location, record.quarantine_location,
                record.file_size, record.operation_ns, int(record.restored),
            ),
        )


def mark_restored(db: Database, quarantine_location: str) -> bool:
    """Flag a quarantined file as restored."""
    with db.transaction() as connection:
        cursor = connection.execute(
            "UPDATE quarantine_history SET restored = 1 "
            "WHERE quarantine_location = ?",
            (quarantine_location,),
        )
    return cursor.rowcount > 0


def list_quarantine(
    db: Database, *, include_restored: bool = False
) -> list[QuarantineRecord]:
    """Return quarantine entries, optionally including restored ones."""
    sql = (
        "SELECT path, original_location, quarantine_location, file_size, "
        "operation_ns, restored FROM quarantine_history"
    )
    if not include_restored:
        sql += " WHERE restored = 0"
    with db.read() as connection:
        rows = connection.execute(sql).fetchall()
    return [
        QuarantineRecord(row[0], row[1], row[2], row[3], row[4], bool(row[5]))
        for row in rows
    ]
