"""Verify the quarantine batch driver and resumable operations."""
from database.connection import Database
from database.manifest import set_file_state
from quarantine.location import quarantine_root
from quarantine.move import plan_move, quarantine_batch, resume_operation
import quarantine.move as move_module


def test_batch_moves_every_file_and_reports_bytes(tmp_path):
    sources = [tmp_path / f"p{i}.jpg" for i in range(3)]
    for index, source in enumerate(sources):
        source.write_bytes(b"x" * (index + 1))
    with Database(tmp_path / "cache.db") as db:
        report = quarantine_batch(db, sources, tmp_path / "q")
    assert (report.moved, report.held, report.failed, report.quarantined_bytes) == (3, 3, [], 6)
    assert not any(source.exists() for source in sources)


def test_batch_keeps_the_original_when_a_file_fails(tmp_path, monkeypatch):
    ok_file, bad_file = tmp_path / "ok.jpg", tmp_path / "bad.jpg"
    ok_file.write_bytes(b"ok")
    bad_file.write_bytes(b"bad")
    original = move_module.transfer_one

    def flaky(db, op_id, entry):
        if entry.seq == 1:
            raise OSError("permission denied")
        original(db, op_id, entry)

    monkeypatch.setattr(move_module, "transfer_one", flaky)
    with Database(tmp_path / "cache.db") as db:
        report = quarantine_batch(db, [ok_file, bad_file], tmp_path / "q")
    assert report.moved == 1 and "permission denied" in report.failed[0]
    assert not ok_file.exists() and bad_file.exists()  # good held, bad kept


def test_interrupted_operation_is_resumable(tmp_path):
    source = tmp_path / "photo.jpg"
    source.write_bytes(b"original")
    with Database(tmp_path / "cache.db") as db:
        op_id, planned = plan_move(db, [source], tmp_path / "q")
        move_module.copy_verified(source, planned[0].quarantine_path, planned[0].sha256)
        set_file_state(db, op_id, 0, "copying")  # the interrupt lands here
        report = resume_operation(db, op_id, tmp_path / "q")
    assert report.moved == 1 and not source.exists()
    assert (tmp_path / "q" / "photo.jpg").read_bytes() == b"original"


def test_batch_uses_the_pictures_quarantine_root(tmp_path, monkeypatch):
    monkeypatch.setenv("VISUALSWEEP_QUARANTINE_DIR", str(tmp_path / "pics"))
    source = tmp_path / "photo.jpg"
    source.write_bytes(b"data")
    root = quarantine_root()
    assert root == tmp_path / "pics" / "VisualSweep Quarantine"
    with Database(tmp_path / "cache.db") as db:
        report = quarantine_batch(db, [source], root)
    assert report.moved == 1 and (root / "photo.jpg").is_file()
