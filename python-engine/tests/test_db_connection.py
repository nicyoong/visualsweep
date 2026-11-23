"""Verify shared connection handling and transaction safety."""
import pytest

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


