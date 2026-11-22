"""Verify the Rust dependency lockfile."""
from pathlib import Path

LOCK = Path(__file__).resolve().parents[2] / "src-tauri" / "Cargo.lock"


def test_lockfile_pins_tauri_dependencies():
    assert LOCK.is_file(), "missing Cargo.lock"
    text = LOCK.read_text(encoding="utf-8")
    assert 'name = "tauri"' in text
    assert 'name = "tauri-build"' in text
    assert 'name = "tauri-plugin-opener"' in text
    assert 'version = "2.' in text
