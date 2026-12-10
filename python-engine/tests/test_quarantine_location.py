"""Verify the quarantine folder resolves to the user's Pictures directory."""
import os

from pathlib import Path

from quarantine.location import SUBFOLDER, pictures_folder, quarantine_root


def test_default_root_is_the_pictures_subfolder(monkeypatch, tmp_path):
    monkeypatch.setenv("VISUALSWEEP_QUARANTINE_DIR", "")
    monkeypatch.setattr(Path, "home", staticmethod(lambda: tmp_path))
    root = quarantine_root()
    assert root == tmp_path / "Pictures" / SUBFOLDER
    assert root.is_dir()


def test_env_override_pins_the_location(tmp_path):
    target = tmp_path / "custom"
    monkeypatch = None
    os.environ["VISUALSWEEP_QUARANTINE_DIR"] = str(target)
    try:
        assert quarantine_root() == target / SUBFOLDER
    finally:
        del os.environ["VISUALSWEEP_QUARANTINE_DIR"]


def test_pictures_folder_created_when_missing(tmp_path):
    monkeypatch_env = os.environ
    monkeypatch_env["VISUALSWEEP_QUARANTINE_DIR"] = str(tmp_path / "newroot")
    folder = pictures_folder()
    assert folder == tmp_path / "newroot"
    assert folder.is_dir()
    del monkeypatch_env["VISUALSWEEP_QUARANTINE_DIR"]
