"""Verify file and perceptual hashing helpers."""
import hashlib

import pytest
from PIL import Image, UnidentifiedImageError

from scanner.hashing import image_signature, sha256_file


def make_image(tmp_path, name="sample.png", size=(16, 8), orientation=None):
    path = tmp_path / name
    image = Image.new("RGB", size, "red")
    if orientation is None:
        image.save(path)
    else:
        exif = Image.Exif()
        exif[274] = orientation
        image.save(path, "JPEG", exif=exif)
    return path


def test_sha256_matches_hashlib(tmp_path):
    path = tmp_path / "data.bin"
    path.write_bytes(b"hello world" * 1000)
    assert sha256_file(path) == hashlib.sha256(path.read_bytes()).hexdigest()


def test_signature_returns_64_bit_hash_and_metadata(tmp_path):
    perceptual, width, height, image_format = image_signature(make_image(tmp_path))
    assert len(perceptual) == 16
    assert (width, height, image_format) == (16, 8, "PNG")


def test_exif_orientation_is_applied(tmp_path):
    path = make_image(tmp_path, "rot.jpg", (16, 8), orientation=6)
    perceptual, width, height, image_format = image_signature(path)
    assert (width, height, image_format) == (8, 16, "JPEG")
    assert len(perceptual) == 16


def test_corrupt_image_raises(tmp_path):
    path = tmp_path / "bad.png"
    path.write_bytes(b"not an image")
    with pytest.raises(UnidentifiedImageError):
        image_signature(path)
