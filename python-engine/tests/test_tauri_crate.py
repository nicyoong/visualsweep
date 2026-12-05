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
    assert 'crate-type = ["rlib"]' in manifest


def test_cargo_manifest_declares_the_shell_plugin():
    manifest = (ROOT / "Cargo.toml").read_text(encoding="utf-8")
    assert 'tauri-plugin-shell = "2"' in manifest


def test_cargo_manifest_declares_the_dialog_plugin():
    manifest = (ROOT / "Cargo.toml").read_text(encoding="utf-8")
    assert 'tauri-plugin-dialog = "2"' in manifest


def test_windows_test_harness_declares_common_controls():
    build = (ROOT / "build.rs").read_text(encoding="utf-8")
    assert "MANIFESTDEPENDENCY" in build
    assert "Microsoft.Windows.Common-Controls" in build
