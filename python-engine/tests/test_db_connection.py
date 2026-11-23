"""Verify shared connection handling and transaction safety."""
from concurrent.futures import ThreadPoolExecutor

import pytest

import database.connection as connection_module
from database.connection import Database, DatabaseCorruptionError
from database.schema import SCHEMA_VERSION


@pytest.fixture
def cache(tmp_path):
    with Database(tmp_path / "cache.db") as db:
        yield db


def test_connection_settings(cache):
    with cache.read() as connection:
        values = {
            key: connection.execute(f"PRAGMA {key}").fetchone()[0]
            for key in ("journal_mode", "synchronous", "busy_timeout")
        }
    assert values == {"journal_mode": "wal", "synchronous": 1, "busy_timeout": 5000}


def test_corruption_is_reported(tmp_path):
    path = tmp_path / "cache.db"
    with Database(path):
        pass
    path.write_bytes(b"not a sqlite database")
    with pytest.raises(DatabaseCorruptionError):
        Database(path)


def test_corruption_can_be_reset(tmp_path):
    path = tmp_path / "cache.db"
    with Database(path):
        pass
    path.write_bytes(b"not a sqlite database")
    with Database(path, reset_on_corruption=True) as db:
        with db.read() as connection:
            version = connection.execute("PRAGMA user_version").fetchone()[0]
    assert version == SCHEMA_VERSION
    assert (tmp_path / "cache.db.corrupt").is_file()


def test_one_connection_serves_all_threads(cache, monkeypatch):
    created = []
    original = connection_module.sqlite3.connect

    def counting(*args, **kwargs):
        created.append(1)
        return original(*args, **kwargs)

    monkeypatch.setattr(connection_module.sqlite3, "connect", counting)
    db = connection_module.Database(cache.path)

    def write(index):
        with db.transaction() as connection:
            connection.execute(
                "INSERT INTO scan_history (root_directory, started_ns) VALUES (?, ?)",
                (f"/p/{index}", index),
            )

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(write, range(20)))
    with db.read() as connection:
        total = connection.execute("SELECT count(*) FROM scan_history").fetchone()[0]
    assert (total, len(created)) == (20, 1)
    db.close()


def test_transaction_rolls_back_on_error(cache):
    with pytest.raises(ValueError):
        with cache.transaction() as connection:
            connection.execute(
                "INSERT INTO scan_history (root_directory, started_ns) VALUES (?, ?)",
                ("/root", 1),
            )
            raise ValueError("abort")
    with cache.read() as connection:
        total = connection.execute("SELECT count(*) FROM scan_history").fetchone()[0]
    assert total == 0


def test_execute_many_counts_rows(cache):
    rows = [(f"/p/{index}", index) for index in range(5)]
    sql = "INSERT INTO scan_history (root_directory, started_ns) VALUES (?, ?)"
    assert cache.execute_many(sql, rows) == 5


