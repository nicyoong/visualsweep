"""Verify collision free quarantine planning never overwrites files."""
import hashlib

import pytest

from database.connection import Database
from quarantine.move import (
    QuarantineError,
    copy_verified,
    plan_move,
    release_source,
    sha256_file,
    transfer_one,
    unique_destination,
)
import quarantine.move as move_module


def test_sha256_file_reports_known_digest(tmp_path):
    target = tmp_path / "a.bin"
    payload = b"\x00" * 4096
    target.write_bytes(payload)
    assert sha256_file(target) == hashlib.sha256(payload).hexdigest()


def test_unique_destination_never_overwrites(tmp_path):
    first = unique_destination(tmp_path, "photo.jpg")
    second = unique_destination(tmp_path, "photo.jpg", reserved={first})
    third = unique_destination(tmp_path, "photo.jpg", reserved={first, second})
    assert (first.name, second.name, third.name) == (
        "photo.jpg", "photo (2).jpg", "photo (3).jpg"
    )


def test_copy_verified_moves_bytes_and_rejects_a_corrupt_copy(tmp_path):
    source = tmp_path / "photo.jpg"
    source.write_bytes(b"original-bytes")
    destination = tmp_path / "q" / "photo.jpg"
    expected = sha256_file(source)
    copy_verified(source, destination, expected)
    assert destination.read_bytes() == b"original-bytes"

    broken = destination.with_name(destination.name + " (2)")
    with pytest.raises(QuarantineError):
        copy_verified(source, broken, "0" * 64)
    assert not broken.exists()


def test_transfer_one_releases_source_and_marks_moved(tmp_path, monkeypatch):
    monkeypatch.setattr(move_module, "same_volume", lambda a, b: False)
    source = tmp_path / "photo.jpg"
    source.write_bytes(b"the-bytes")
    with Database(tmp_path / "cache.db") as db:
        op_id, planned = plan_move(db, [source], tmp_path / "q")
        transfer_one(db, op_id, planned[0])
        assert not source.exists()
        assert planned[0].quarantine_path.read_bytes() == b"the-bytes"
        with db.read() as connection:
            state = connection.execute(
                "SELECT state FROM quarantine_op_files WHERE op_id = ?", (op_id,)
            ).fetchone()[0]
            held = connection.execute(
                "SELECT quarantined_bytes FROM quarantine_ops WHERE op_id = ?", (op_id,)
            ).fetchone()[0]
    assert state == "moved"
    assert held == 9


def test_release_source_refuses_when_digest_mismatch(tmp_path):
    source = tmp_path / "photo.jpg"
    source.write_bytes(b"original")
    dest = tmp_path / "q" / "photo.jpg"
    dest.parent.mkdir(parents=True)
    dest.write_bytes(b"tampered")
    with pytest.raises(QuarantineError):
        release_source(source, dest, sha256_file(source))
    assert source.exists()


def test_transfer_one_refuses_to_overwrite_existing_destination(tmp_path):
    source = tmp_path / "photo.jpg"
    source.write_bytes(b"data")
    with Database(tmp_path / "cache.db") as db:
        op_id, planned = plan_move(db, [source], tmp_path / "q")
        planned[0].quarantine_path.write_bytes(b"existing")
        with pytest.raises(QuarantineError):
            transfer_one(db, op_id, planned[0])
    assert source.exists()


def test_transfer_one_resumes_an_interrupted_cross_volume_copy(tmp_path, monkeypatch):
    monkeypatch.setattr(move_module, "same_volume", lambda a, b: False)
    source = tmp_path / "photo.jpg"
    source.write_bytes(b"resume-me")
    with Database(tmp_path / "cache.db") as db:
        op_id, planned = plan_move(db, [source], tmp_path / "q")
        copy_verified(source, planned[0].quarantine_path, planned[0].sha256)
        transfer_one(db, op_id, planned[0])  # a rerun only releases the source
    assert not source.exists()
    assert planned[0].quarantine_path.read_bytes() == b"resume-me"


def test_plan_move_reserves_a_same_batch_collision(tmp_path):
    sub = tmp_path / "sub"
    sub.mkdir()
    source_a = tmp_path / "dup.jpg"
    source_b = sub / "dup.jpg"
    source_a.write_bytes(b"aa")
    source_b.write_bytes(b"bb")
    with Database(tmp_path / "cache.db") as db:
        op_id, planned = plan_move(db, [source_a, source_b], tmp_path / "q")
    assert [entry.quarantine_path.name for entry in planned] == [
        "dup.jpg", "dup (2).jpg"
    ]
    assert op_id


def test_plan_move_reserves_colliding_names_and_rejects_missing(tmp_path):
    a = tmp_path / "a.jpg"
    b = tmp_path / "b.jpg"
    a.write_bytes(b"aa")
    b.write_bytes(b"bb")
    with Database(tmp_path / "cache.db") as db:
        sources = [a, b, tmp_path / "missing.jpg"]
        with pytest.raises(Exception) as raised:
            plan_move(db, sources, tmp_path / "q")
    assert "missing.jpg" in str(raised.value)
