"""Verify quarantined files restore safely to their original paths."""
from database.connection import Database
import quarantine.move as move_module
from quarantine.move import quarantine_batch
from quarantine.restore import restore_file, restore_operation


def test_restore_returns_files_to_their_original_paths(tmp_path):
    source = tmp_path / "photo.jpg"
    source.write_bytes(b"restore-me")
    with Database(tmp_path / "cache.db") as db:
        report = quarantine_batch(db, [source], tmp_path / "q")
        restored = restore_operation(db, report.op_id, tmp_path / "q")
    assert restored.restored == 1 and restored.failed == []
    assert restored.freed_bytes == 10 and source.read_bytes() == b"restore-me"


def test_restore_refuses_to_overwrite_and_rejects_a_corrupt_copy(tmp_path):
    source = tmp_path / "photo.jpg"
    source.write_bytes(b"original")
    with Database(tmp_path / "cache.db") as db:
        report = quarantine_batch(db, [source], tmp_path / "q")
        source.write_bytes(b"new-data")  # a file reappeared at the original path
        blocked = restore_operation(db, report.op_id, tmp_path / "q")
        assert "refusing to overwrite" in blocked.failed[0]
        assert source.read_bytes() == b"new-data"  # the newer file is untouched
        (tmp_path / "q" / "photo.jpg").write_bytes(b"tampered")  # corrupt the copy
        corrupt = restore_operation(db, report.op_id, tmp_path / "q")
    assert "failed verification" in corrupt.failed[0]


def test_restore_file_restores_one_row_and_reports_the_result(tmp_path):
    a, b = tmp_path / "a.jpg", tmp_path / "b.jpg"
    a.write_bytes(b"aa")
    b.write_bytes(b"bb")
    with Database(tmp_path / "cache.db") as db:
        report = quarantine_batch(db, [a, b], tmp_path / "q")
        assert restore_file(db, report.op_id, 0, tmp_path / "q") is True
        assert a.exists() and not b.exists()  # only the requested file came back
        assert restore_file(db, report.op_id, 0, tmp_path / "q") is False  # already restored
