"""Verify the frontend support directories exist."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_support_directories_exist():
    for name in ("src/services", "src/types", "public", "docs"):
        assert (ROOT / name).is_dir(), f"missing directory: {name}"


def test_placeholder_modules_exist():
    for name in ("src/services/index.ts", "src/types/index.ts"):
        assert (ROOT / name).is_file(), f"missing module: {name}"
