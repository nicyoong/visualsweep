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
