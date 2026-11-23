"""Verify region hash extraction."""
import imagehash
from PIL import Image, ImageDraw

from database import ImageRecord
from detection.crop import find_crop_candidates, region_hashes, variant_hashes
from detection.metrics import DetectionConfig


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


def make_records(tmp_path):
    base = Image.new("RGB", (256, 256), "white")
    draw = ImageDraw.Draw(base)
    draw.rectangle((20, 20, 230, 230), fill="black")
    draw.ellipse((60, 60, 190, 190), fill="red")
    other = Image.new("RGB", (128, 128), "white")
    ImageDraw.Draw(other).ellipse((5, 5, 60, 60), fill="green")
    items = {"base.png": base, "crop.png": base.crop((64, 64, 192, 192)),
             "other.png": other}
    records = []
    for name, image in items.items():
        path = tmp_path / name
        image.save(path)
        records.append(ImageRecord(str(path), 100, 1, str(path),
                                   str(imagehash.phash(image, 8)), image.width,
                                   image.height, "PNG", 1, 1, "hashed"))
    return records


def test_crop_candidate_detected_when_enabled(tmp_path):
    records = make_records(tmp_path)
    groups = find_crop_candidates(records, DetectionConfig(crop_enabled=True))
    assert len(groups) == 1
    assert {m.path for m in groups[0].members} == {records[0].path, records[1].path}


def test_crop_mode_disabled_by_default(tmp_path):
    assert find_crop_candidates(make_records(tmp_path)) == []


def test_unrelated_image_is_not_a_crop_candidate(tmp_path):
    records = make_records(tmp_path)
    groups = find_crop_candidates(records, DetectionConfig(crop_enabled=True))
    assert all("other.png" not in m.path for g in groups for m in g.members)
