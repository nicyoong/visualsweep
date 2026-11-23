"""Verify detection metrics and threshold configuration."""
import pytest

from detection.metrics import (
    DetectionConfig,
    band_for,
    hash_to_int,
    hamming_distance,
    int_to_hash,
)


def test_hamming_distance_counts_bits():
    assert hamming_distance(0, 0) == 0
    assert hamming_distance(0b1010, 0b1000) == 1
    assert hamming_distance(0xFFFFFFFFFFFFFFFF, 0) == 64


def test_hash_conversion_roundtrip():
    value = "ab0ef40cd14ed1d3"
    assert int_to_hash(hash_to_int(value)) == value


def test_band_boundaries():
    config = DetectionConfig(strong_max=5, review_max=10)
    assert [band_for(d, config) for d in (0, 1, 5, 6, 10, 11)] == [
        "identical", "strong", "strong", "review", "review", None,
    ]


def test_review_can_be_excluded():
    config = DetectionConfig(include_review=False)
    assert band_for(1, config) == "strong"
    assert band_for(6, config) is None


def test_invalid_configuration_is_rejected():
    with pytest.raises(ValueError):
        DetectionConfig(strong_max=6, review_max=5)
    with pytest.raises(ValueError):
        DetectionConfig(consistency="chained")
