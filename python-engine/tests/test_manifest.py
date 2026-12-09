"""Verify the quarantine operation manifest records a resumable batch."""
import pytest

from database.connection import Database
from database.manifest import (
    add_quarantined_bytes,
    assign_destination,
    begin_operation,
    held_files,
    list_operations,
    operation_rows,
    set_file_state,
    set_operation_state,
)


@pytest.fixture
def cache(tmp_path):
    with Database(tmp_path / "cache.db") as db:
        yield db


def test_state_transitions_and_byte_accumulation(cache):
    op_id = begin_operation(cache, [("/photos/a.jpg", 10, "sha-a")])
    assign_destination(cache, op_id, 0, "/quarantine/a.jpg")
    set_file_state(cache, op_id, 0, "copying")
    add_quarantined_bytes(cache, op_id, 10)
    with cache.read() as connection:
        row = connection.execute(
            "SELECT quarantine_path, state FROM quarantine_op_files WHERE op_id = ?",
            (op_id,),
        ).fetchone()
        total = connection.execute(
            "SELECT quarantined_bytes FROM quarantine_ops WHERE op_id = ?",
            (op_id,),
        ).fetchone()[0]
    assert tuple(row) == ("/quarantine/a.jpg", "copying")
    assert total == 10


def test_operation_state_and_rows(cache):
    op_id = begin_operation(cache, [("/photos/a.jpg", 10, "sha-a"), ("/photos/b.jpg", 20, "sha-b")])
    set_operation_state(cache, op_id, "complete")
    rows = operation_rows(cache, op_id)
    with cache.read() as connection:
        status = connection.execute(
            "SELECT status FROM quarantine_ops WHERE op_id = ?", (op_id,)
        ).fetchone()[0]
    assert status == "complete"
    assert [row[0] for row in rows] == [0, 1]
    assert rows[0][5] == "pending"


def test_list_operations_reports_recent_history(cache):
    op_id = begin_operation(cache, [("/photos/a.jpg", 10, "sha-a")])
    set_file_state(cache, op_id, 0, "moved")
    set_operation_state(cache, op_id, "complete")
    entries = list_operations(cache)
    assert len(entries) == 1
    entry = entries[0]
    assert entry[0] == op_id
    assert entry[1] == "complete"  # status
    assert entry[4] == 0  # quarantined_bytes is not set here
    assert entry[5] == 1  # files
    assert entry[6] == 1  # moved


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


def test_held_files_lists_only_moved_rows(cache):
    op_id = begin_operation(cache, [("/photos/a.jpg", 10, "sha-a")])
    assign_destination(cache, op_id, 0, "/quarantine/a.jpg")
    set_file_state(cache, op_id, 0, "moved")
    held = held_files(cache)
    assert [row[0] for row in held] == [op_id]
    assert held[0][2] == "/photos/a.jpg"  # original path is recorded
    set_file_state(cache, op_id, 0, "restored")
    assert held_files(cache) == []
