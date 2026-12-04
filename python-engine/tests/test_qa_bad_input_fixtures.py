"""Tests for bad input fixture writers."""
import pytest
from PIL import UnidentifiedImageError

from image_fixtures import write_corrupt_image, write_unsupported_file
from scanner.hashing import image_signature


def test_corrupt_image_cannot_be_signed(tmp_path):
    image = write_corrupt_image(tmp_path / "broken.png")
    with pytest.raises((OSError, ValueError, UnidentifiedImageError)):
        image_signature(image)


def test_unsupported_file_keeps_its_payload(tmp_path):
    path = write_unsupported_file(tmp_path / "notes.txt", b"hello")
    assert path.read_bytes() == b"hello"
