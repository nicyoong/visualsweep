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


MIGRATIONS: tuple[Migration, ...] = (_create_images,)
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
