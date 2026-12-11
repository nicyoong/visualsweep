"""QA scenario 10: permission failures at the os and path boundary.

POSIX permission bits are unreliable for an administrator account on Windows,
so failures are injected for one target path only.
"""
from __future__ import annotations

import os
from pathlib import Path

import pytest

import scanner.discovery as discovery_module
from database import Database, get_image
from image_fixtures import make_scene, save_image
from scanner.discovery import discover_images
from scanner.processing import process_image


@pytest.mark.scenario("10-permission-errors")
def test_discovery_survives_unreadable_directory(tmp_path, monkeypatch):
    image = save_image(make_scene(7), tmp_path / "readable.png")
    blocked = tmp_path / "blocked"
    blocked.mkdir()

    def fake_walk(top, onerror=None, followlinks=True, **kwargs):
        if os.path.normpath(top) == os.path.normpath(str(blocked)):
            assert onerror is not None
            onerror(PermissionError(13, "Permission denied", str(top)))
            return
        yield str(top), ["blocked"], [image.name]

    monkeypatch.setattr(discovery_module.os, "walk", fake_walk)
    assert list(discover_images(tmp_path)) == [image]


@pytest.mark.scenario("10-permission-errors")
def test_discovery_skips_file_that_cannot_be_stated(tmp_path, monkeypatch):
    blocked = save_image(make_scene(7), tmp_path / "blocked.png")
    readable = save_image(make_scene(11), tmp_path / "readable.png")
    original_stat = os.stat

    def failing_stat(path, *args, **kwargs):
        # The is_symlink() guard calls stat with follow_symlinks=False;
        # only fail on the default (follow_symlinks=True) call so the
        # existing permission test behaviour is preserved.
        if kwargs.get("follow_symlinks", True) and os.fspath(path) == str(blocked):
            raise PermissionError(13, "Permission denied", str(blocked))
        return original_stat(path, *args, **kwargs)

    monkeypatch.setattr(discovery_module.os, "stat", failing_stat)
    assert list(discover_images(tmp_path)) == [readable]


@pytest.mark.scenario("10-permission-errors")
def test_process_image_returns_failed_result_on_permission_error(tmp_path, monkeypatch):
    blocked = save_image(make_scene(7), tmp_path / "blocked.png")
    original_stat = Path.stat

    def failing_stat(self, *args, **kwargs):
        # The is_symlink() guard calls stat with follow_symlinks=False;
        # only fail on the default (follow_symlinks=True) call so the
        # existing permission test behaviour is preserved.
        if kwargs.get("follow_symlinks", True) and self == blocked:
            raise PermissionError(13, "Permission denied", str(self))
        return original_stat(self, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", failing_stat)
    with Database(tmp_path / "cache.db") as db:
        result = process_image(blocked, db)
        assert get_image(db, str(blocked)) is None
    assert result.outcome == "failed"
    assert result.record is None
    assert "Permission denied" in (result.error or "")
