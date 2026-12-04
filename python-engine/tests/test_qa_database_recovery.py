"""QA scenario 17: corruption recovery, transactions and migrations."""
from __future__ import annotations

import sqlite3

import pytest

from database import Database, DatabaseCorruptionError
from database.schema import SCHEMA_VERSION


@pytest.mark.scenario("17-database-recovery-and-transactions")
def test_corruption_blocks_open_unless_reset_is_requested(tmp_path):
    path = tmp_path / "cache.db"
    with Database(path) as db:
        with db.read() as connection:
            assert connection.execute("PRAGMA user_version").fetchone()[0] == SCHEMA_VERSION
    path.write_bytes(b"this is not a sqlite database")
    with pytest.raises(DatabaseCorruptionError):
        Database(path)
    with Database(path, reset_on_corruption=True) as rebuilt:
        with rebuilt.read() as connection:
            version = connection.execute("PRAGMA user_version").fetchone()[0]
    assert version == SCHEMA_VERSION
    assert (tmp_path / "cache.db.corrupt").is_file()


@pytest.mark.scenario("17-database-recovery-and-transactions")
def test_failed_transaction_leaves_no_partial_write(tmp_path, measurement_log):
    with Database(tmp_path / "cache.db") as db:
        with pytest.raises(ValueError, match="abort"):
            with db.transaction() as connection:
                connection.execute(
                    "INSERT INTO scan_history (root_directory, started_ns) VALUES (?, ?)",
                    ("/root", 1),
                )
                raise ValueError("abort")
        with db.read() as connection:
            rows = connection.execute("SELECT count(*) FROM scan_history").fetchone()[0]
    assert rows == 0
    measurement_log.add("transaction_rollback_rows_persisted", rows, "rows", "aborted transaction")


@pytest.mark.scenario("17-database-recovery-and-transactions")
def test_bulk_write_rolls_back_all_rows_on_constraint_failure(tmp_path):
    sql = (
        "INSERT INTO scan_history (root_directory, started_ns, images_found) "
        "VALUES (?, ?, ?)"
    )
    with Database(tmp_path / "cache.db") as db:
        with pytest.raises(sqlite3.IntegrityError):
            db.execute_many(sql, [("/ok", 1, 0), ("/bad", 2, -1)])
        with db.read() as connection:
            rows = connection.execute("SELECT count(*) FROM scan_history").fetchone()[0]
    assert rows == 0


@pytest.mark.scenario("17-database-recovery-and-transactions")
def test_migration_is_idempotent_across_reopen(tmp_path):
    path = tmp_path / "cache.db"
    for _ in range(3):
        with Database(path) as db:
            with db.read() as connection:
                assert connection.execute("PRAGMA user_version").fetchone()[0] == SCHEMA_VERSION
    assert path.is_file()
