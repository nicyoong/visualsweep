"""Regression tests for the security audit symlink and malformed input guards.

These tests pin the behaviour fixed in the security audit:

- ``discover_images`` must not yield symlinks and must not follow directory
  symlinks or junctions.
- ``process_image`` must refuse to hash a symlink.
- Thumbnail generation must refuse a symlink source.
- The sidecar ``run_lines`` must survive a malformed JSON line without raising.

On Windows, non-elevated test runs cannot create symlinks (WinError 1314), so
the symlink fixtures fall back to a Windows junction via ``mklink /J`` when
possible; the guard under test (``is_symlink()`` on a file) is exercised with
a real symlink when the environment permits it.
"""
from __future__ import annotations

import json
import os
import subprocess
from io import StringIO
from pathlib import Path

import pytest

from database import Database
from image_fixtures import make_scene, save_image
from scanner.discovery import discover_images
from scanner.processing import process_image
from sidecar.main import make_emitter, run_lines, wait_idle
from sidecar.service import EngineService
from thumbnails.generator import ThumbnailItem, generate_thumbnails

pytestmark = pytest.mark.scenario("security-symlink-guards")


def _make_file_symlink(target: Path, link: Path) -> bool:
    """Try to create a real file symlink. Returns False when unsupported."""
    try:
        link.symlink_to(target, target_is_directory=False)
        return True
    except (OSError, NotImplementedError):
        return False


def _make_junction(target: Path, link: Path) -> bool:
    """Create a Windows directory junction with mklink /J. Returns False on failure."""
    try:
        result = subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(link), str(target)],
            capture_output=True, text=True, timeout=10,
        )
        return result.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def test_discovery_does_not_follow_directory_junctions(tmp_path):
    """A directory junction inside the root must not be walked into.

    On Windows 8 and later, a junction is detected through the reparse tag
    exports and the walk drops it. On an older build the detection helper is
    unavailable and the test skips, because ``followlinks=False`` still
    prevents a real symlink from being followed.
    """
    from scanner import discovery as discovery_module
    if discovery_module._GetReparseAttributeTag is None:
        pytest.skip("junction reparse tag exports unavailable on this Windows build")
    outside = tmp_path / "outside"
    outside.mkdir()
    save_image(make_scene(5), outside / "secret.png")
    junction = tmp_path / "shortcut"
    if not _make_junction(outside, junction):
        pytest.skip("mklink /J unavailable (non-Windows or no privilege)")
    found = {p.name for p in discover_images(tmp_path)}
    assert "secret.png" not in found, "files behind a junction must not be discovered"


def test_process_image_refuses_a_symlink(tmp_path):
    real = save_image(make_scene(2), tmp_path / "real.jpg")
    link = tmp_path / "linked.jpg"
    if not _make_file_symlink(real, link):
        pytest.skip("symlink creation requires elevated privileges on Windows")
    with Database(tmp_path / "cache.db") as db:
        result = process_image(link, db)
    assert result.outcome == "failed"
    assert result.record is None
    assert "not a regular file" in (result.error or "")


def test_thumbnail_generation_refuses_a_symlink(tmp_path):
    real = save_image(make_scene(3), tmp_path / "real.png")
    link = tmp_path / "linked.png"
    if not _make_file_symlink(real, link):
        pytest.skip("symlink creation requires elevated privileges on Windows")
    storage = tmp_path / "thumbs"
    item = ThumbnailItem(path=str(link))
    results = generate_thumbnails([item], storage)
    assert results[0].status == "corrupt"
    assert results[0].file is None


def test_run_lines_survives_a_malformed_line(tmp_path):
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        buffer = StringIO()
        emit = make_emitter(buffer)
        run_lines(
            service,
            [
                json.dumps({"id": "s1", "command": "status", "params": {}}),
                '{"id": "broken", "command": "',  # truncated, invalid JSON
                json.dumps({"id": "e1", "command": "errors", "params": {}}),
            ],
            emit,
        )
        wait_idle(service)
    lines = [json.loads(line) for line in buffer.getvalue().splitlines() if line]
    # The two valid requests both produced a result event, and the malformed
    # line produced a structured error response instead of crashing the loop.
    assert sum(1 for line in lines if line.get("event") == "result") >= 2
    assert any("malformed" in json.dumps(line) for line in lines)
