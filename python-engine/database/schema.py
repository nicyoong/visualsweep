"""Ordered schema migrations for the VisualSweep SQLite cache."""
from __future__ import annotations

import sqlite3
from collections.abc import Callable

Migration = Callable[[sqlite3.Connection], None]


def _create_images(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS images (
            path TEXT PRIMARY KEY,
            file_size INTEGER NOT NULL CHECK (file_size >= 0),
            modified_ns INTEGER NOT NULL,
            sha256 TEXT NOT NULL CHECK (length(sha256) = 64),
            perceptual_hash TEXT NOT NULL,
            width INTEGER NOT NULL CHECK (width > 0),
            height INTEGER NOT NULL CHECK (height > 0),
            image_format TEXT NOT NULL,
            last_scanned_ns INTEGER NOT NULL,
            hash_version INTEGER NOT NULL,
            status TEXT NOT NULL CHECK (status IN ('pending', 'hashed', 'failed'))
        )
        """
    )
    for name, column in (
        ("idx_images_sha256", "sha256"),
        ("idx_images_phash", "perceptual_hash"),
        ("idx_images_scanned", "last_scanned_ns"),
        ("idx_images_status", "status"),
    ):
        connection.execute(f"CREATE INDEX IF NOT EXISTS {name} ON images ({column})")


def _create_scan_history(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS scan_history (
            scan_id INTEGER PRIMARY KEY AUTOINCREMENT,
            root_directory TEXT NOT NULL,
            started_ns INTEGER NOT NULL,
            ended_ns INTEGER,
            images_found INTEGER NOT NULL DEFAULT 0 CHECK (images_found >= 0),
            images_processed INTEGER NOT NULL DEFAULT 0 CHECK (images_processed >= 0),
            images_failed INTEGER NOT NULL DEFAULT 0 CHECK (images_failed >= 0)
        )
        """
    )
    connection.execute(
        "CREATE INDEX IF NOT EXISTS idx_scan_root "
        "ON scan_history (root_directory, started_ns)"
    )


def _create_quarantine_history(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS quarantine_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            path TEXT NOT NULL,
            original_location TEXT NOT NULL,
            quarantine_location TEXT NOT NULL UNIQUE,
            file_size INTEGER NOT NULL CHECK (file_size >= 0),
            operation_ns INTEGER NOT NULL,
            restored INTEGER NOT NULL DEFAULT 0 CHECK (restored IN (0, 1))
        )
        """
    )
    for name, column in (
        ("idx_quarantine_path", "path"),
        ("idx_quarantine_restored", "restored"),
    ):
        connection.execute(
            f"CREATE INDEX IF NOT EXISTS {name} ON quarantine_history ({column})"
        )


def _create_quarantine_manifest(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS quarantine_ops (
            op_id TEXT PRIMARY KEY,
            created_ns INTEGER NOT NULL,
            status TEXT NOT NULL CHECK (
                status IN ('running', 'complete', 'interrupted', 'abandoned')
            ),
            quarantined_bytes INTEGER NOT NULL DEFAULT 0 CHECK (quarantined_bytes >= 0),
            message TEXT NOT NULL DEFAULT ''
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS quarantine_op_files (
            op_id TEXT NOT NULL REFERENCES quarantine_ops(op_id) ON DELETE CASCADE,
            seq INTEGER NOT NULL CHECK (seq >= 0),
            original_path TEXT NOT NULL,
            quarantine_path TEXT NOT NULL DEFAULT '',
            file_size INTEGER NOT NULL DEFAULT 0 CHECK (file_size >= 0),
            sha256 TEXT NOT NULL DEFAULT '',
            state TEXT NOT NULL CHECK (
                state IN ('pending', 'copying', 'verifying', 'moved', 'failed', 'restored', 'abandoned')
            ),
            PRIMARY KEY (op_id, seq)
        )
        """
    )
    connection.execute(
        "CREATE INDEX IF NOT EXISTS idx_quarantine_op_files_state "
        "ON quarantine_op_files (state)"
    )


MIGRATIONS: tuple[Migration, ...] = (
    _create_images,
    _create_scan_history,
    _create_quarantine_history,
    _create_quarantine_manifest,
)
SCHEMA_VERSION = len(MIGRATIONS)


def get_schema_version(connection: sqlite3.Connection) -> int:
    """Return the schema version stored in the user_version pragma."""
    return int(connection.execute("PRAGMA user_version").fetchone()[0])


def migrate(connection: sqlite3.Connection) -> int:
    """Apply pending migrations in order and return the final version."""
    version = get_schema_version(connection)
    if version > SCHEMA_VERSION:
        raise RuntimeError(f"cache schema {version} is newer than {SCHEMA_VERSION}")
    while version < SCHEMA_VERSION:
        with connection:
            MIGRATIONS[version](connection)
            connection.execute(f"PRAGMA user_version = {version + 1}")
        version += 1
    return version
