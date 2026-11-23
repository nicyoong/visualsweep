"""Verify the database package exports its public API."""
import database

EXPECTED = (
    "Database", "DatabaseCorruptionError", "ImageRecord", "QuarantineRecord",
    "ScanRecord", "SCHEMA_VERSION", "add_image", "add_images", "finish_scan", "get_image",
    "list_quarantine", "list_scans", "lookup_cache", "mark_restored", "migrate",
    "record_quarantine", "remove_image", "start_scan", "update_image",
)


def test_public_api_is_exported():
    assert set(EXPECTED) <= set(database.__all__)
    for name in EXPECTED:
        assert hasattr(database, name), f"missing export: {name}"
