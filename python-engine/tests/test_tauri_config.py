"""Verify the Tauri application configuration."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "src-tauri"


def test_tauri_config_declares_dev_and_build():
    config = json.loads((ROOT / "tauri.conf.json").read_text(encoding="utf-8"))
    assert config["build"]["devUrl"] == "http://localhost:1420"
    assert config["build"]["beforeDevCommand"] == "npm run dev"
    assert config["build"]["frontendDist"] == "../dist"
    assert config["app"]["windows"][0]["title"] == "VisualSweep"


def test_default_capability_is_scoped_to_main_window():
    path = ROOT / "capabilities/default.json"
    capability = json.loads(path.read_text(encoding="utf-8"))
    assert capability["identifier"] == "default"
    assert capability["windows"] == ["main"]
    assert "core:default" in capability["permissions"]
