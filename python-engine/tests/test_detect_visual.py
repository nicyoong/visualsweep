"""Verify visual duplicate grouping."""
import imagehash
from PIL import Image, ImageDraw, ImageEnhance

from database import ImageRecord
from detection.metrics import DetectionConfig
from detection.visual import find_visual_duplicates


def synthetic(path, value, size=100, width=10, height=10):
    return ImageRecord(
        path, size, 1, path, f"{value:016x}", width, height, "JPEG", 1, 1, "hashed"
    )


def test_consistency_check_rejects_transitive_chaining():
    records = [synthetic("/a", 0), synthetic("/b", 1), synthetic("/c", 2)]
    config = DetectionConfig(strong_max=1, review_max=1, consistency="all")
    groups = find_visual_duplicates(records, config)
    assert len(groups) == 1
    assert {member.path for member in groups[0].members} == {"/a", "/b"}


def test_representative_mode_allows_a_wider_group():
    records = [synthetic("/a", 0), synthetic("/b", 1), synthetic("/c", 2)]
    config = DetectionConfig(strong_max=1, review_max=1, consistency="representative")
    groups = find_visual_duplicates(records, config)
    assert len(groups) == 1
    assert len(groups[0].members) == 3


def test_skip_set_excludes_paths():
    records = [synthetic("/a", 0), synthetic("/b", 1)]
    assert find_visual_duplicates(records, skip=frozenset({"/b"})) == []


def test_real_transformed_images_group_together(tmp_path):
    base = Image.new("RGB", (128, 128), "white")
    draw = ImageDraw.Draw(base)
    draw.rectangle((10, 10, 110, 110), fill="black")
    draw.ellipse((30, 30, 90, 90), fill="red")
    other = Image.new("RGB", (128, 128), "white")
    ImageDraw.Draw(other).ellipse((5, 5, 40, 40), fill="green")
    variants = {
        "base.png": base,
        "small.png": base.resize((64, 64)),
        "bright.png": ImageEnhance.Brightness(base).enhance(1.5),
        "other.png": other,
    }
    records = []
    for name, image in variants.items():
        path = tmp_path / name
        image.save(path)
        records.append(ImageRecord(
            str(path), 100, 1, str(path), str(imagehash.phash(image, 8)),
            image.width, image.height, "PNG", 1, 1, "hashed",
        ))
    groups = find_visual_duplicates(records)
    assert len(groups) == 1
    assert len(groups[0].members) == 3
    assert all("other.png" not in m.path for m in groups[0].members)
