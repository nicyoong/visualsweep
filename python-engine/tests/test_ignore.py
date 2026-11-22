"""Verify generated build output is ignored by Git."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RULES = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()


def test_generated_directories_are_ignored():
    assert "src-tauri/gen/" in RULES
    assert "src-tauri/target/" in RULES
    assert "node_modules/" in RULES
