"""Candidate retrieval for perceptual hash similarity."""
from __future__ import annotations

from collections.abc import Iterable, Iterator

from database import ImageRecord
from .index import HashIndex
from .metrics import DetectionConfig, band_for, hash_to_int, hamming_distance


def candidate_pairs(
    records: Iterable[ImageRecord], config: DetectionConfig
) -> Iterator[tuple[ImageRecord, ImageRecord, int, str]]:
    """Yield record pairs inside the review radius using a BK-tree index."""
    ordered = sorted(records, key=lambda record: record.path)
    by_hash: dict[int, list[ImageRecord]] = {}
    index = HashIndex()
    for record in ordered:
        value = hash_to_int(record.perceptual_hash)
        by_hash.setdefault(value, []).append(record)
        index.add(value)

    for record in ordered:
        value = hash_to_int(record.perceptual_hash)
        for candidate in index.within(value, config.review_max):
            distance = hamming_distance(value, candidate)
            band = band_for(distance, config)
            if band is None:
                continue
            for other in by_hash[candidate]:
                if other.path > record.path:
                    yield record, other, distance, band
