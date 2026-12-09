"""SQLite cache layer for VisualSweep."""
from .connection import Database, DatabaseCorruptionError
from .manifest import held_files, list_operations  # noqa: F401
from .quarantine import QuarantineRecord, list_quarantine, mark_restored, record_quarantine
from .records import (
    ImageRecord,
    add_image,
    add_images,
    get_image,
    lookup_cache,
    remove_image,
    update_image,
)
from .scans import ScanRecord, finish_scan, list_scans, start_scan
from .schema import SCHEMA_VERSION, migrate

__all__ = [
    "Database",
    "DatabaseCorruptionError",
    "ImageRecord",
    "QuarantineRecord",
    "ScanRecord",
    "SCHEMA_VERSION",
    "add_image",
    "add_images",
    "finish_scan",
    "get_image",
    "held_files",
    "list_quarantine",
    "list_scans",
    "lookup_cache",
    "mark_restored",
    "migrate",
    "record_quarantine",
    "remove_image",
    "start_scan",
    "update_image",
]
