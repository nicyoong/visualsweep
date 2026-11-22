"""Verify the Tauri Rust crate skeleton."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "src-tauri"


def test_tauri_crate_files_exist():
    for name in ("Cargo.toml", "build.rs", "src/main.rs", "src/lib.rs"):
        assert (ROOT / name).is_file(), f"missing crate file: {name}"


def test_cargo_manifest_uses_tauri_v2():
    manifest = (ROOT / "Cargo.toml").read_text(encoding="utf-8")
    assert 'tauri-build = { version = "2"' in manifest
    assert 'tauri = { version = "2"' in manifest
    assert 'name = "visualsweep_lib"' in manifest
