"""Distance metrics and configuration for duplicate detection."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DetectionConfig:
    """Thresholds and grouping policy for duplicate detection."""

    strong_max: int = 5
    review_max: int = 10
    include_review: bool = True
    crop_enabled: bool = False
    crop_max_distance: int = 5
    consistency: str = "all"

    def __post_init__(self) -> None:
        if self.strong_max < 0 or self.review_max < self.strong_max:
            raise ValueError("thresholds must satisfy 0 <= strong_max <= review_max")
        if self.crop_max_distance < 0:
            raise ValueError("crop_max_distance must be non negative")
        if self.consistency not in ("all", "representative"):
            raise ValueError("consistency must be all or representative")


def hamming_distance(left: int, right: int) -> int:
    """Return the number of differing bits between two 64 bit hashes."""
    return (left ^ right).bit_count()


def hash_to_int(value: str) -> int:
    """Convert a 16 character hex perceptual hash to an integer."""
    return int(value, 16)


def int_to_hash(value: int) -> str:
    """Convert an integer back to a fixed width 16 character hex hash."""
    return f"{value:016x}"


def band_for(distance: int, config: DetectionConfig) -> str | None:
    """Classify a distance as identical, strong, review or excluded."""
    if distance == 0:
        return "identical"
    if distance <= config.strong_max:
        return "strong"
    if distance <= config.review_max:
        return "review" if config.include_review else None
    return None
