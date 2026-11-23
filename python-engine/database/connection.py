"""Shared SQLite connection management for the VisualSweep cache."""
from __future__ import annotations

import sqlite3
import threading
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from pathlib import Path

from .schema import migrate

PRAGMAS = (
    "PRAGMA journal_mode=WAL",
    "PRAGMA synchronous=NORMAL",
    "PRAGMA foreign_keys=ON",
    "PRAGMA busy_timeout=5000",
    "PRAGMA temp_store=MEMORY",
    "PRAGMA cache_size=-20000",
)


class DatabaseCorruptionError(RuntimeError):
    """Raised when the cache file fails an integrity check."""


class Database:
    """Owns one connection shared by all workers of a single cache."""

    def __init__(self, path: str | Path, *, reset_on_corruption: bool = False) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        try:
            self._connection = self._open()
        except sqlite3.DatabaseError as error:
            if not reset_on_corruption:
                raise DatabaseCorruptionError(f"cache at {self.path} is damaged") from error
            backup = self.path.with_name(self.path.name + ".corrupt")
            if backup.exists():
                backup.unlink()
            self.path.replace(backup)
            self._connection = self._open()

    def _open(self) -> sqlite3.Connection:
        connection = self._connect()
        try:
            if connection.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise sqlite3.DatabaseError("integrity check failed")
            migrate(connection)
        except sqlite3.DatabaseError:
            connection.close()
            raise
        return connection

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(
            self.path, timeout=30.0, check_same_thread=False
        )
        try:
            connection.row_factory = sqlite3.Row
            for pragma in PRAGMAS:
                connection.execute(pragma)
        except sqlite3.DatabaseError:
            connection.close()
            raise
        return connection

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        """Yield the shared connection inside an immediate write transaction."""
        with self._lock:
            self._connection.execute("BEGIN IMMEDIATE")
            try:
                yield self._connection
            except BaseException:
                self._connection.rollback()
                raise
            else:
                self._connection.commit()

    @contextmanager
    def read(self) -> Iterator[sqlite3.Connection]:
        """Yield the shared connection for read only work."""
        with self._lock:
            yield self._connection

    def execute_many(self, sql: str, rows: Iterable[tuple[object, ...]]) -> int:
        """Apply one parameterized statement to many rows in a single transaction."""
        with self.transaction() as connection:
            before = connection.total_changes
            connection.executemany(sql, rows)
            return connection.total_changes - before

    def close(self) -> None:
        """Close the shared connection."""
        with self._lock:
            self._connection.close()

    def __enter__(self) -> Database:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()
