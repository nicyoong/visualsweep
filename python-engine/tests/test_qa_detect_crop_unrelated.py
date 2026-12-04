"""QA scenarios 5 and 6: crop variants and unrelated scenes."""
from __future__ import annotations

import pytest

from detection import DetectionConfig, detect_duplicates, hamming_distance, hash_to_int
from image_fixtures import centered_crop, make_scene, save_image
from label_fixtures import records_for

REVIEW_MAX = DetectionConfig().review_max


@pytest.mark.scenario("05-slightly-cropped-images")
def test_five_percent_crop_is_detected_by_default_config(tmp_path):
    scene = make_scene(7)
    original = save_image(scene, tmp_path / "original.png")
    cropped = save_image(centered_crop(scene, 0.95), tmp_path / "cropped.png")

    groups = detect_duplicates(records_for([original, cropped]))

    assert len(groups) == 1
    assert {member.path for member in groups[0].members} == {str(original), str(cropped)}


@pytest.mark.scenario("05-slightly-cropped-images")
def test_twenty_percent_center_crop_needs_crop_mode(tmp_path):
    scene = make_scene(7)
    original = save_image(scene, tmp_path / "original.png")
    cropped = save_image(centered_crop(scene, 0.8), tmp_path / "cropped.png")
    records = records_for([original, cropped])

    assert detect_duplicates(records) == []
    groups = detect_duplicates(records, DetectionConfig(crop_enabled=True))

    assert len(groups) == 1
    assert {member.path for member in groups[0].members} == {str(original), str(cropped)}
    assert all(member.category == "crop" for member in groups[0].members)


@pytest.mark.scenario("05-slightly-cropped-images")
@pytest.mark.known_gap("A 10 percent centered crop is missed by default and crop modes")
def test_mid_range_crop_is_a_known_detection_gap(tmp_path):
    scene = make_scene(7)
    original = save_image(scene, tmp_path / "original.png")
    cropped = save_image(centered_crop(scene, 0.9), tmp_path / "cropped.png")
    records = records_for([original, cropped])

    default_groups = detect_duplicates(records)
    crop_groups = detect_duplicates(records, DetectionConfig(crop_enabled=True))

    assert default_groups == []
    assert crop_groups == []


@pytest.mark.scenario("06-completely-unrelated-photographs")
def test_unrelated_scenes_are_never_grouped(tmp_path):
    first = save_image(make_scene(7), tmp_path / "first.png")
    second = save_image(make_scene(99), tmp_path / "second.png")
    records = records_for([first, second])

    groups = detect_duplicates(records, DetectionConfig(crop_enabled=True))

    assert groups == []
    distance = hamming_distance(
        hash_to_int(records[0].perceptual_hash),
        hash_to_int(records[1].perceptual_hash),
    )
    assert distance > REVIEW_MAX
