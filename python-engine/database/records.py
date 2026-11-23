"""Image record storage and cache lookups."""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import astuple, dataclass

from .connection import Database

COLUMNS = (
    "path", "file_size", "modified_ns", "sha256", "perceptual_hash",
    "width", "height", "image_format", "last_scanned_ns", "hash_version", "status",
)
COLUMN_LIST = ", ".join(COLUMNS)
PLACEHOLDERS = ", ".join("?" for _ in COLUMNS)
UPDATES = ", ".join(f"{name} = excluded.{name}" for name in COLUMNS if name != "path")


@dataclass(frozen=True)
class ImageRecord:
    """A cached image with its hashes and processing state."""

    path: str
    file_size: int
    modified_ns: int
    sha256: str
    perceptual_hash: str
    width: int
    height: int
    image_format: str
    last_scanned_ns: int
    hash_version: int
    status: str


def add_image(db: Database, record: ImageRecord) -> None:
    """Insert or replace an image record keyed by its path."""
    with db.transaction() as connection:
        connection.execute(
            f"INSERT INTO images ({COLUMN_LIST}) VALUES ({PLACEHOLDERS}) "
            f"ON CONFLICT(path) DO UPDATE SET {UPDATES}",
            astuple(record),
        )


def add_images(db: Database, records: Iterable[ImageRecord]) -> int:
    """Insert or replace many records in a single transaction."""
    rows = [astuple(record) for record in records]
    if not rows:
        return 0
    sql = (
        f"INSERT INTO images ({COLUMN_LIST}) VALUES ({PLACEHOLDERS}) "
        f"ON CONFLICT(path) DO UPDATE SET {UPDATES}"
    )
    return db.execute_many(sql, rows)


def get_image(db: Database, path: str) -> ImageRecord | None:
    """Return the record for a path, or None when it is not cached."""
    with db.read() as connection:
        row = connection.execute(
            f"SELECT {COLUMN_LIST} FROM images WHERE path = ?", (path,)
        ).fetchone()
    return ImageRecord(*row) if row is not None else None


def update_image(db: Database, path: str, **changes: object) -> bool:
    """Update selected columns and report whether the record existed."""
    allowed = set(COLUMNS) - {"path"}
    if not changes or not set(changes) <= allowed:
        raise ValueError("changes must be non empty and use known columns")
    assignments = ", ".join(f"{name} = ?" for name in changes)
    with db.transaction() as connection:
        cursor = connection.execute(
            f"UPDATE images SET {assignments} WHERE path = ?",
            (*changes.values(), path),
        )
    return cursor.rowcount > 0


def remove_image(db: Database, path: str) -> bool:
    """Delete a record and report whether one was removed."""
    with db.transaction() as connection:
        cursor = connection.execute("DELETE FROM images WHERE path = ?", (path,))
    return cursor.rowcount > 0


def lookup_cache(
    db: Database,
    *,
    path: str,
    modified_ns: int,
    hash_version: int,
    file_size: int | None = None,
) -> ImageRecord | None:
    """Return a record only when path, mtime and hash version match."""
    sql = (
        f"SELECT {COLUMN_LIST} FROM images "
        "WHERE path = ? AND modified_ns = ? AND hash_version = ?"
    )
    params: list[object] = [path, modified_ns, hash_version]
    if file_size is not None:
        sql += " AND file_size = ?"
        params.append(file_size)
    with db.read() as connection:
        row = connection.execute(sql, params).fetchone()
    return ImageRecord(*row) if row is not None else None
