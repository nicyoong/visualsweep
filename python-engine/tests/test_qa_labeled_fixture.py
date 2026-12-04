"""Tests for labeled fixtures built from real cache records."""
from grouping_fixture import build_grouping_fixture
from image_fixtures import make_scene, save_image
from label_fixtures import record_for, records_for


def test_labeled_fixture_exposes_expected_sources_and_pairs(tmp_path):
    fixture = build_grouping_fixture(tmp_path / "labeled")
    assert len(fixture.images) == 8
    assert len(fixture.members_of("a")) == 4
    assert len(fixture.truth_pairs()) == 7


def test_records_use_real_hashes_from_production_helpers(tmp_path):
    path = save_image(make_scene(7), tmp_path / "photo.png")
    record = record_for(path)
    assert len(record.sha256) == 64
    assert len(record.perceptual_hash) == 16
    assert record.width == 256
    assert records_for([path]) == [record]
