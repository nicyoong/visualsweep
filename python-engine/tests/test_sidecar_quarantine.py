"""Verify the quarantine, restore and history sidecar handlers."""
import os
from pathlib import Path

from database import Database
from sidecar import Request
from sidecar.service import EngineService


def quarantine_files(tmp_path, count=2):
    paths = []
    for index in range(count):
        path = tmp_path / f"source{index}.jpg"
        path.write_bytes(b"data" * (index + 1))
        paths.append(str(path))
    return paths

def test_quarantine_handler_moves_files_and_reports(tmp_path, monkeypatch):
    monkeypatch.setenv("VISUALSWEEP_QUARANTINE_DIR", str(tmp_path / "qroot"))
    paths = quarantine_files(tmp_path, 2)
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        got = []
        service.dispatch(Request("q1", "quarantine", {"paths": paths}), lambda r: got.append(r))
    assert got[0].status == "ok"
    assert got[0].data["moved"] == 2
    assert got[0].data["bytes"] == 4 + 8
    assert not any(Path(p).exists() for p in paths)
    assert (tmp_path / "qroot" / "VisualSweep Quarantine" / "source0.jpg").is_file()


def test_quarantine_handler_reports_a_rejected_batch(tmp_path, monkeypatch):
    monkeypatch.setenv("VISUALSWEEP_QUARANTINE_DIR", str(tmp_path / "qroot"))
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        got = []
        service.dispatch(
            Request("q2", "quarantine", {"paths": [str(tmp_path / "missing.jpg")]}),
            lambda r: got.append(r),
        )
    assert got[0].status == "error"
    assert got[0].error["code"] == "quarantine_rejected"


def test_quarantine_list_reports_held_files_and_root(tmp_path, monkeypatch):
    monkeypatch.setenv("VISUALSWEEP_QUARANTINE_DIR", str(tmp_path / "qroot"))
    paths = quarantine_files(tmp_path, 2)
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        moved: list = []
        service.dispatch(Request("q3", "quarantine", {"paths": paths}), lambda r: moved.append(r))
        listing = []
        service.dispatch(Request("q4", "quarantine_list", {}), lambda r: listing.append(r))
    items = listing[0].data["items"]
    assert len(items) == 2
    assert {item["size"] for item in items} == {4, 8}
    assert listing[0].data["quarantineRoot"] == str(tmp_path / "qroot" / "VisualSweep Quarantine")


def test_restore_single_file_by_seq(tmp_path, monkeypatch):
    monkeypatch.setenv("VISUALSWEEP_QUARANTINE_DIR", str(tmp_path / "qroot"))
    paths = quarantine_files(tmp_path, 2)
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        moved: list = []
        service.dispatch(Request("q5", "quarantine", {"paths": paths}), lambda r: moved.append(r))
        op_id = moved[0].data["opId"]
        restored = []
        service.dispatch(Request("q6", "restore", {"opId": op_id, "seq": 0}), lambda r: restored.append(r))
    assert restored[0].data["restored"] == 1
    assert Path(paths[0]).exists() and not Path(paths[1]).exists()


def test_restore_handler_returns_files_and_history_reports(tmp_path, monkeypatch):
    monkeypatch.setenv("VISUALSWEEP_QUARANTINE_DIR", str(tmp_path / "qroot"))
    paths = quarantine_files(tmp_path, 1)
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        quarantined = []
        service.dispatch(Request("q3", "quarantine", {"paths": paths}), lambda r: quarantined.append(r))
        op_id = quarantined[0].data["opId"]
        restored = []
        service.dispatch(Request("q4", "restore", {"opId": op_id}), lambda r: restored.append(r))
        assert restored[0].data["restored"] == 1
        assert Path(paths[0]).exists()
        history = []
        service.dispatch(Request("q5", "history", {}), lambda r: history.append(r))
        entry = history[0].data["operations"][0]
        assert entry["id"] == op_id and entry["files"] == 1
