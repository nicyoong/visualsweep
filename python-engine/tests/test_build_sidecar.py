"""Verify the PyInstaller sidecar build configuration."""
import json
from pathlib import Path

from build_sidecar import ENTRY_POINT, build_argv, configure


def test_configure_produces_sidecar_settings():
    options = configure({})
    assert options["name"] == "visualsweep-engine"
    assert options["console"] is True
    assert options["onefile"] is True
    assert options["script"] == ENTRY_POINT
    assert Path(ENTRY_POINT).is_file()
    for module in ("scanner", "database", "detection", "sidecar", "scipy", "numpy"):
        assert module in options["hiddenimports"]


def test_cli_argv_targets_entry_point_and_modules():
    options = configure({})
    argv = build_argv(options)
    assert options["script"] in argv
    assert "--console" in argv
    assert "--onefile" in argv
    for module in options["hiddenimports"]:
        assert module in argv
    # argv is flat and string valued so it can be passed to a runner unchanged.
    assert all(isinstance(item, str) for item in argv)
    assert json.dumps(argv)
