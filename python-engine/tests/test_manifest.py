"""Verify the quarantine operation manifest records a resumable batch."""
import pytest

from database.connection import Database
from database.manifest import begin_operation


@pytest.fixture
def cache(tmp_path):
    with Database(tmp_path / "cache.db") as db:
        yield db


def test_begin_operation_records_pending_files(cache):
    files = [("/photos/a.jpg", 10, "sha-a"), ("/photos/b.jpg", 20, "sha-b")]
    op_id = begin_operation(cache, files)
    assert op_id
    with cache.read() as connection:
        status = connection.execute(
            "SELECT status FROM quarantine_ops WHERE op_id = ?", (op_id,)
        ).fetchone()[0]
        rows = connection.execute(
            "SELECT original_path, file_size, sha256, state FROM quarantine_op_files "
            "WHERE op_id = ? ORDER BY seq",
            (op_id,),
        ).fetchall()
    assert status == "running"
    assert [tuple(row) for row in rows] == [
        ("/photos/a.jpg", 10, "sha-a", "pending"),
        ("/photos/b.jpg", 20, "sha-b", "pending"),
    ]
