"""Verify the Python engine package layout."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGES = ("scanner", "database", "detection", "quarantine", "tests")


def test_engine_packages_exist():
    for name in PACKAGES:
        package = ROOT / name
        assert package.is_dir(), f"missing package directory: {name}"
        if name != "tests":
            init_file = package / "__init__.py"
            assert init_file.is_file(), f"missing __init__.py: {name}"
