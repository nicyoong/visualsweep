"""Verify the sidecar JSON Lines entry point dispatch."""
import json
from io import StringIO

from PIL import Image
from database import Database
from sidecar.main import make_emitter, run_lines, wait_idle
from sidecar.service import EngineService


def make_images(folder, count=4):
    for index in range(count):
        Image.new("RGB", (16, 16), (index * 20, 0, 0)).save(folder / f"img{index}.png")


def run_request(tmp_path, request_json):
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        buffer = StringIO()
        run_lines(service, [request_json], make_emitter(buffer))
        wait_idle(service)
        return [line for line in buffer.getvalue().splitlines() if line]


def test_entry_point_dispatches_start_and_status(tmp_path):
    make_images(tmp_path, 4)
    request = json.dumps({"id": "r1", "command": "start", "params": {"root": str(tmp_path)}})
    lines = run_request(tmp_path, request)
    assert len(lines) >= 2
    started = json.loads(lines[0])
    assert started["event"] == "started" and started["request_id"] == "r1"
    last = json.loads(lines[-1])
    assert last["event"] in ("completed", "cancelled")


def test_entry_point_status_reports_no_active_scan(tmp_path):
    lines = run_request(tmp_path, json.dumps({"id": "s1", "command": "status", "params": {}}))
    assert json.loads(lines[0])["data"]["active"] is None


def test_entry_point_ignores_blank_lines(tmp_path):
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        buffer = StringIO()
        run_lines(service, ["", "   ", json.dumps({"id": "e1", "command": "errors", "params": {}})], make_emitter(buffer))
        lines = [line for line in buffer.getvalue().splitlines() if line]
    assert len(lines) == 1
    assert json.loads(lines[0])["data"]["errors"] == []
