"""QA scenarios 1 to 4: exact bytes, resolution, compression and brightness."""
from __future__ import annotations

import shutil

import pytest

from detection import DetectionConfig, detect_duplicates
from image_fixtures import brighten, make_scene, resize, save_image
from label_fixtures import records_for

STRONG_OR_BETTER = DetectionConfig().strong_max
REVIEW_MAX = DetectionConfig().review_max


@pytest.mark.scenario("01-identical-different-filenames")
def test_identical_bytes_with_different_filenames_form_exact_group(tmp_path):
    original = save_image(make_scene(7), tmp_path / "alpha.png")
    renamed = tmp_path / "zeta-copy.png"
    shutil.copyfile(original, renamed)
    before = (original.read_bytes(), renamed.read_bytes())

    groups = detect_duplicates(records_for([original, renamed]))

    assert len(groups) == 1
    members = groups[0].members
    assert {member.path for member in members} == {str(original), str(renamed)}
    assert all(
        member.category == "exact" and member.band == "identical"
        and member.distance == 0 for member in members
    )
    assert groups[0].suggested_keeper == str(original)
    assert groups[0].potential_recoverable_bytes == renamed.stat().st_size
    assert (original.read_bytes(), renamed.read_bytes()) == before


@pytest.mark.scenario("02-identical-different-resolution")
def test_same_photo_at_two_resolutions_forms_visual_group(tmp_path):
    scene = make_scene(7)
    large = save_image(scene, tmp_path / "large.png")
    small = save_image(resize(scene, (128, 128)), tmp_path / "small.png")
    records = records_for([large, small])

    groups = detect_duplicates(records)

    assert records[0].sha256 != records[1].sha256
    assert len(groups) == 1
    members = groups[0].members
    assert {member.path for member in members} == {str(large), str(small)}
    assert all(member.category == "visual" for member in members)
    assert {member.width for member in members} == {256, 128}
    assert max(member.distance for member in members) <= REVIEW_MAX


@pytest.mark.scenario("03-different-jpeg-compression")
def test_different_jpeg_quality_forms_visual_group(tmp_path):
    scene = make_scene(7)
    high = save_image(scene, tmp_path / "quality92.jpg", quality=92)
    low = save_image(scene, tmp_path / "quality35.jpg", quality=35)
    records = records_for([high, low])

    groups = detect_duplicates(records)

    assert records[0].sha256 != records[1].sha256
    assert {record.image_format for record in records} == {"JPEG"}
    assert len(groups) == 1
    assert {member.path for member in groups[0].members} == {str(high), str(low)}
    assert all(member.category == "visual" for member in groups[0].members)


@pytest.mark.scenario("04-slight-brightness-change")
def test_slight_brightness_change_forms_strong_visual_group(tmp_path):
    scene = make_scene(7)
    normal = save_image(scene, tmp_path / "normal.png")
    brighter = save_image(brighten(scene, 1.35), tmp_path / "brighter.png")

    groups = detect_duplicates(records_for([normal, brighter]))

    assert len(groups) == 1
    assert {member.path for member in groups[0].members} == {str(normal), str(brighter)}
    assert max(member.distance for member in groups[0].members) <= STRONG_OR_BETTER
