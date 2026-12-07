"""Verify the sidecar engine service scan lifecycle core."""
from PIL import Image
from database import Database
from scanner.models import ScanOutcome
import sidecar.service as service_module
from sidecar import EVENT_COMPLETED, EVENT_PROGRESS, EVENT_RESULT, EVENT_STARTED, Request
from sidecar.service import EngineService, _batch_size_for, _workers_from


def make_images(folder, count=6):
    for index in range(count):
        Image.new("RGB", (16, 16), (index * 20, 0, 0)).save(folder / f"img{index}.png")


def test_begin_scan_reports_started_then_completed(tmp_path):
    make_images(tmp_path, 6)
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        events: list[str] = []
        service.begin_scan(str(tmp_path), lambda r: events.append(r.event), request_id="r1")
        service._thread.join()
    assert events[0] == EVENT_STARTED
    assert events[-1] == EVENT_COMPLETED


def test_cancel_marks_scan_cancelled(tmp_path):
    make_images(tmp_path, 6)
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        service.begin_scan(str(tmp_path), lambda r: None, request_id="r2")
        assert service.cancel_scan() is True
        service._thread.join()
        assert service.scan_state() is None
    assert service.scan_state() is None


def test_scan_state_is_none_when_idle(tmp_path):
    with Database(tmp_path / "cache.db") as db:
        assert EngineService(db).scan_state() is None


def test_progress_reports_counters_and_current_file(tmp_path):
    make_images(tmp_path, 4)
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        progress: list[dict] = []
        final: list[str] = []

        def emit(response):
            if response.event == EVENT_PROGRESS:
                progress.append(response.data)
            else:
                final.append(response.event)

        service.begin_scan(str(tmp_path), emit, request_id="r3")
        service._thread.join()
    assert progress[-1]["found"] == 4
    assert progress[-1]["current"] != ""
    assert progress[-1]["processed"] == 4
    assert final[-1] == EVENT_COMPLETED


def test_duplicates_returns_groups(tmp_path):
    make_images(tmp_path, 3)
    (tmp_path / "copy.png").write_bytes((tmp_path / "img0.png").read_bytes())
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        service.dispatch(Request("d0", "start", {"root": str(tmp_path)}), lambda r: None)
        service._thread.join()
        got: list = []
        service.dispatch(Request("d1", "duplicates", {"mode": "exact"}), lambda r: got.append(r.data))
    groups = got[0]["groups"]
    assert len(groups) == 1
    assert groups[0]["kind"] == "exact"
    assert len(groups[0]["members"]) == 2


def test_duplicates_scope_out_subfolders_when_scan_excludes_them(tmp_path):
    make_images(tmp_path, 3)
    (tmp_path / "img0_copy.png").write_bytes((tmp_path / "img0.png").read_bytes())
    nested = tmp_path / "nested"
    nested.mkdir()
    (nested / "copy0.png").write_bytes((tmp_path / "img0.png").read_bytes())
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)

        service.dispatch(Request("s1", "start", {"root": str(tmp_path), "include_subdirectories": True}), lambda r: None)
        service._thread.join()
        on: list = []
        service.dispatch(Request("d1", "duplicates", {"mode": "exact"}), lambda r: on.append(r.data))
        nested_on = [g for g in on[0]["groups"] if any("nested" in m["path"] for m in g["members"])]
        assert len(nested_on) == 1
        assert len(nested_on[0]["members"]) == 3

        service.dispatch(Request("s2", "start", {"root": str(tmp_path), "include_subdirectories": False}), lambda r: None)
        service._thread.join()
        off: list = []
        service.dispatch(Request("d2", "duplicates", {"mode": "exact"}), lambda r: off.append(r.data))
        nested_off = [g for g in off[0]["groups"] if any("nested" in m["path"] for m in g["members"])]
        assert nested_off == []
        assert len(off[0]["groups"]) == 1
        assert len(off[0]["groups"][0]["members"]) == 2


def test_stats_reports_indexed_images_and_scans(tmp_path):
    make_images(tmp_path, 4)
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        service.dispatch(Request("s0", "start", {"root": str(tmp_path)}), lambda r: None)
        service._thread.join()
        got: list = []
        service.dispatch(Request("s1", "stats", {}), lambda r: got.append(r.data))
    assert got[0]["indexedImages"] == 4
    assert got[0]["scans"]["total"] == 1
    assert got[0]["activeScan"] is None


def test_dispatch_routes_start_and_status(tmp_path):
    make_images(tmp_path, 4)
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        events: list[str] = []
        service.dispatch(Request("d1", "start", {"root": str(tmp_path)}), lambda r: events.append(r.event))
        service._thread.join()
        service.dispatch(Request("d2", "status", {}), lambda r: events.append(f"{r.event}:{r.data['active']}"))
    assert events[0] == EVENT_STARTED
    assert any(event == f"{EVENT_RESULT}:None" for event in events)


def test_dispatch_reports_unknown_command(tmp_path):
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        got: list = []
        service.dispatch(Request("u1", "frob", {}), lambda r: got.append(r.status))
        assert got == ["error"]


def test_dispatch_rejects_invalid_root(tmp_path):
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        got: list = []
        service.dispatch(Request("u2", "start", {"root": str(tmp_path / "nope")}), lambda r: got.append(r.error))
    assert got == [{"code": "invalid_root", "message": "root is not an existing directory"}]


def test_worker_count_falls_back_to_the_default_for_bad_values():
    assert _workers_from(None) == 4
    assert _workers_from("not a number") == 4
    assert _workers_from(8) == 8
    assert _workers_from(16) == 16


def test_batch_size_scales_with_the_worker_count():
    # 16 files per worker: 4 workers is the historical default of 64, and
    # higher thread counts queue more so no worker waits on an empty batch.
    assert _batch_size_for(4) == 64
    assert _batch_size_for(8) == 128
    assert _batch_size_for(20) == 320


def test_start_forwards_the_requested_worker_count(tmp_path, monkeypatch):
    make_images(tmp_path, 2)
    captured: dict = {}

    def fake_scan(db, root, **kwargs):
        captured.update(kwargs)
        return ScanOutcome(1, 2, 2, 0, 0, False)

    monkeypatch.setattr(service_module, "scan_directory", fake_scan)
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        service.dispatch(Request("w1", "start", {"root": str(tmp_path), "max_workers": 8}), lambda r: None)
        service._thread.join()
        assert captured["max_workers"] == 8
        # The batch scales with the worker count: 16 files per worker keeps each
        # worker fed, which is 128 for 8 workers versus the old fixed 64.
        assert captured["batch_size"] == 128

        service.dispatch(Request("w2", "start", {"root": str(tmp_path)}), lambda r: None)
        service._thread.join()
        assert captured["max_workers"] == 4


def test_errors_handler_returns_recorded_failures(tmp_path):
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        service._errors.append({"request_id": "x", "code": "c", "message": "m"})
        got: list = []
        service.dispatch(Request("e1", "errors", {}), lambda r: got.append(r.data))
    assert got[0]["errors"] == [{"request_id": "x", "code": "c", "message": "m"}]

def test_thumbnails_command_generates_into_a_managed_dir(tmp_path):
    make_images(tmp_path, 3)
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        got: list = []
        # The Rust bridge forwards a plain array of source path strings, so this
        # is the wire shape the handler must understand end to end.
        service.dispatch(
            Request("t1", "thumbnails", {"images": [str(tmp_path / "img0.png")], "size": 64, "workers": 2}),
            lambda r: got.append(r.data),
        )
    assert got[0]["thumbnails"][0]["status"] in ("generated", "cached")
    storage = got[0]["storage"]
    assert got[0]["thumbnails"][0]["file"].startswith(storage)


def test_thumbnails_command_accepts_dict_entries_and_drops_invalid_ones(tmp_path):
    make_images(tmp_path, 2)
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        got: list = []
        service.dispatch(
            Request(
                "t2", "thumbnails",
                {"images": [{"path": str(tmp_path / "img0.png")}, {"path": ""}, 7, str(tmp_path / "img1.png")], "size": 64},
            ),
            lambda r: got.append(r.data),
        )
        entries = got[0]["thumbnails"]
        # The empty path and the non image entry are dropped; two remain.
        assert len(entries) == 2
        assert all(entry["status"] in ("generated", "cached") for entry in entries)
