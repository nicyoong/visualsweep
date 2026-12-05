"""Verify the frontend support directories exist."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_support_directories_exist():
    for name in ("src/services", "src/types", "public", "docs"):
        assert (ROOT / name).is_dir(), f"missing directory: {name}"


def test_placeholder_modules_exist():
    for name in ("src/services/index.ts", "src/types/index.ts"):
        assert (ROOT / name).is_file(), f"missing module: {name}"


def test_scratch_fixtures_are_ignored_by_git():
    gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert "scratch/" in gitignore


def test_index_html_shows_a_boot_splash_before_react():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert '<div id="boot-splash"' in html, "missing boot splash container"
    assert "spinner" in html, "splash should show a spinner"
    assert "Preparing your photo library" in html, "splash should say what is loading"
    assert 'id="root"' in html, "react mount point must stay for the app"


def test_window_background_matches_the_splash():
    config = json.loads((ROOT / "src-tauri" / "tauri.conf.json").read_text(encoding="utf-8"))
    window = config["app"]["windows"][0]
    assert window.get("backgroundColor") == "#0d1117", "window should not open white before the splash paints"
