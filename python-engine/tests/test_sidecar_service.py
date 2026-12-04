"""Verify the sidecar engine service scan lifecycle core."""
from PIL import Image
from database import Database
from sidecar import EVENT_COMPLETED, EVENT_PROGRESS, EVENT_STARTED
from sidecar.service import EngineService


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
