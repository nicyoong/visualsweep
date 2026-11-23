"""Verify shared connection handling and transaction safety."""
import pytest

from database.connection import Database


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


