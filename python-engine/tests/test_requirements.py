"""Verify the Python dependency manifest."""
from pathlib import Path

MANIFEST = Path(__file__).resolve().parents[1] / "requirements.txt"
REQUIRED = ("Pillow", "ImageHash", "numpy", "scipy", "pyinstaller", "pytest")


def test_manifest_declares_required_packages():
    assert MANIFEST.is_file(), "missing requirements.txt"
    lines = MANIFEST.read_text(encoding="utf-8").splitlines()
    active = [line.strip() for line in lines if line.strip() and not line.lstrip().startswith("#")]
    for package in REQUIRED:
        assert any(
            line.lower().startswith(package.lower()) and "==" in line
            for line in active
        ), f"missing pinned dependency: {package}"
