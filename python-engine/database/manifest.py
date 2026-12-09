"""Quarantine operation manifest persistence.

Every quarantine batch gets a resumable identity: one row per operation and
one row per file, so an interrupted move can be inspected and finished later.
"""
from __future__ import annotations

import time
import uuid

from .connection import Database


def new_op_id() -> str:
    """Return a fresh operation identifier."""
    return uuid.uuid4().hex


def now_ns() -> int:
    """Return the current wall clock time in nanoseconds."""
    return time.time_ns()


def begin_operation(db: Database, files: list[tuple[str, int, str]]) -> str:
    """Record a new batch and return its identifier.

    ``files`` are ``(original_path, file_size, sha256)`` tuples that are held
    as pending until destinations are assigned and the copies succeed.
    """
    op_id = new_op_id()
    with db.transaction() as connection:
        connection.execute(
            "INSERT INTO quarantine_ops (op_id, created_ns, status) "
            "VALUES (?, ?, 'running')",
            (op_id, now_ns()),
        )
        for seq, (path, size, digest) in enumerate(files):
            connection.execute(
                "INSERT INTO quarantine_op_files "
                "(op_id, seq, original_path, file_size, sha256, state) "
                "VALUES (?, ?, ?, ?, ?, 'pending')",
                (op_id, seq, path, size, digest),
            )
    return op_id


def assign_destination(db: Database, op_id: str, seq: int, quarantine_path: str) -> None:
    """Attach the chosen collision free quarantine path to a pending file."""
    with db.transaction() as connection:
        connection.execute(
            "UPDATE quarantine_op_files SET quarantine_path = ? "
            "WHERE op_id = ? AND seq = ?",
            (quarantine_path, op_id, seq),
        )


def set_file_state(db: Database, op_id: str, seq: int, state: str) -> None:
    """Move one file to a new manifest state such as copying or moved."""
    with db.transaction() as connection:
        connection.execute(
            "UPDATE quarantine_op_files SET state = ? WHERE op_id = ? AND seq = ?",
            (state, op_id, seq),
        )


def add_quarantined_bytes(db: Database, op_id: str, size: int) -> None:
    """Accumulate the size of files confirmed into quarantine."""
    with db.transaction() as connection:
        connection.execute(
            "UPDATE quarantine_ops SET quarantined_bytes = quarantined_bytes + ? "
            "WHERE op_id = ?",
            (size, op_id),
        )


def set_operation_state(db: Database, op_id: str, status: str, message: str = "") -> None:
    """Mark the whole operation complete, interrupted or abandoned."""
    with db.transaction() as connection:
        connection.execute(
            "UPDATE quarantine_ops SET status = ?, message = ? WHERE op_id = ?",
            (status, message, op_id),
        )


def operation_rows(db: Database, op_id: str) -> list[tuple[int, str, str, int, str, str]]:
    """Return the manifest file rows for one operation ordered by sequence."""
    with db.read() as connection:
        rows = connection.execute(
            "SELECT seq, original_path, quarantine_path, file_size, sha256, state "
            "FROM quarantine_op_files WHERE op_id = ? ORDER BY seq",
            (op_id,),
        ).fetchall()
    return [tuple(row) for row in rows]


def held_files(db: Database) -> list[tuple[str, str, str, int, str, int]]:
    """Return every file currently held in quarantine across all operations.

    A held file is a manifest row still in the ``moved`` state, so the list is
    the durable source of truth for the Quarantine page and survives the app
    closing. Each row carries its op id and sequence so it can be restored by
    one later. Columns: op_id, seq, original_path, quarantine_path, size, digest.
    """
    with db.read() as connection:
        rows = connection.execute(
            "SELECT op_id, seq, original_path, quarantine_path, file_size, sha256 "
            "FROM quarantine_op_files WHERE state = 'moved' ORDER BY seq"
        ).fetchall()
    return [tuple(row) for row in rows]


def list_operations(db: Database, *, limit: int = 20) -> list[tuple]:
    """Return operation summaries newest first for the activity history."""
    with db.read() as connection:
        rows = connection.execute(
            "SELECT o.op_id, o.status, o.created_ns, o.message, o.quarantined_bytes, "
            "COUNT(f.op_id) AS files, "
            "SUM(CASE WHEN f.state = 'moved' THEN 1 ELSE 0 END) AS moved "
            "FROM quarantine_ops o "
            "LEFT JOIN quarantine_op_files f ON f.op_id = o.op_id "
            "GROUP BY o.op_id ORDER BY o.created_ns DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [tuple(row) for row in rows]
