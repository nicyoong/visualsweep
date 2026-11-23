"""Verify region hash extraction."""
import imagehash
from PIL import Image, ImageDraw

from database import ImageRecord
from detection.crop import region_hashes, variant_hashes


def test_center_region_hash_matches_a_saved_crop(tmp_path):
    base = Image.new("RGB", (256, 256), "white")
    draw = ImageDraw.Draw(base)
    draw.rectangle((20, 20, 230, 230), fill="black")
    draw.ellipse((60, 60, 190, 190), fill="red")
    path = tmp_path / "base.png"
    base.save(path)
    crop = base.crop((64, 64, 192, 192))
    crop_path = tmp_path / "crop.png"
    crop.save(crop_path)
    crop_value = int(str(imagehash.phash(crop, 8)), 16)
    assert crop_value in region_hashes(path)


def test_region_hashes_are_stable(tmp_path):
    image = Image.new("RGB", (120, 90), "blue")
    ImageDraw.Draw(image).rectangle((10, 10, 80, 70), fill="red")
    first = tmp_path / "first.png"
    second = tmp_path / "second.png"
    image.save(first)
    image.save(second)
    assert region_hashes(first) == region_hashes(second)


def test_variant_hashes_fall_back_for_unreadable_path():
    record = ImageRecord(
        "/missing.png", 1, 1, "x", "ab0ef40cd14ed1d3", 4, 4, "PNG", 1, 1, "hashed"
    )
    assert variant_hashes(record) == (int("ab0ef40cd14ed1d3", 16),)
