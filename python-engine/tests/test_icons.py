"""Verify the Tauri icon assets."""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2] / "src-tauri" / "icons"
EXPECTED = (("32x32.png", 32), ("128x128.png", 128), ("128x128@2x.png", 256))


def test_required_icons_exist():
    for name, _ in EXPECTED:
        assert (ROOT / name).is_file(), f"missing icon: {name}"
    assert (ROOT / "icon.ico").is_file(), "missing Windows icon"


def test_png_icons_have_expected_dimensions():
    for name, size in EXPECTED:
        with Image.open(ROOT / name) as image:
            assert image.size == (size, size)
