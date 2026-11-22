"""Verify the README documents setup and development."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "README.md"


def test_readme_covers_setup_and_development():
    assert README.is_file(), "missing README.md"
    text = README.read_text(encoding="utf-8")
    required = ("# VisualSweep", "## Install", "## Development", "## Checks", "npm run tauri dev")
    for section in required:
        assert section in text, f"missing README section: {section}"
