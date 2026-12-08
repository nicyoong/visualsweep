"""Verify schema migration behaviour."""
import sqlite3

import pytest

from database.schema import MIGRATIONS, SCHEMA_VERSION, get_schema_version, migrate


@pytest.fixture
def connection():
    db = sqlite3.connect(":memory:")
    yield db
    db.close()


def test_fresh_database_reaches_current_version(connection):
    assert migrate(connection) == SCHEMA_VERSION
    assert migrate(connection) == SCHEMA_VERSION
    assert get_schema_version(connection) == SCHEMA_VERSION


def test_images_table_and_indexes_exist(connection):
    migrate(connection)
    objects = {row[0] for row in connection.execute("SELECT name FROM sqlite_master")}
    assert {
        "images", "idx_images_sha256", "idx_images_phash",
        "idx_images_scanned", "idx_images_status",
    } <= objects


def test_newer_schema_is_rejected(connection):
    connection.execute("PRAGMA user_version = 999")
    with pytest.raises(RuntimeError):
        migrate(connection)


def test_scan_and_quarantine_tables_exist(connection):
    migrate(connection)
    objects = {row[0] for row in connection.execute("SELECT name FROM sqlite_master")}
    assert {
        "scan_history", "idx_scan_root",
        "quarantine_history", "idx_quarantine_path", "idx_quarantine_restored",
        "quarantine_ops", "quarantine_op_files", "idx_quarantine_op_files_state",
    } <= objects


def test_schema_version_tracks_migration_count():
    assert SCHEMA_VERSION == len(MIGRATIONS) == 4
