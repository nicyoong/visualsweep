"""Tests for generated scene and crop helpers."""
from image_fixtures import centered_crop, make_scene


def test_scene_generation_is_deterministic():
    assert make_scene(7).tobytes() == make_scene(7).tobytes()
    assert make_scene(7).tobytes() != make_scene(8).tobytes()


def test_centered_crop_keeps_an_approximately_requested_share():
    cropped = centered_crop(make_scene(7, (100, 100)), 0.8)
    assert cropped.size < (100, 100)
    assert abs(cropped.width - 80) <= 2
    assert abs(cropped.height - 80) <= 2
