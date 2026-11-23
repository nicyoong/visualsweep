"""Experimental region hashes for crop aware candidates."""
from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from pathlib import Path

import imagehash
from PIL import Image, ImageOps, UnidentifiedImageError

from database import ImageRecord
from detection.index import HashIndex
from detection.metrics import DetectionConfig, hash_to_int, hamming_distance
from detection.results import DuplicateGroup, build_group, make_member

REGION_FRACTIONS = (0.5, 0.8)


def region_hashes(path: str | Path) -> tuple[int, ...]:
    """Return perceptual hashes of two centered image regions."""
    with Image.open(path) as image:
        corrected = ImageOps.exif_transpose(image)
        width, height = corrected.size
        values = []
        for fraction in REGION_FRACTIONS:
            box = (
                int(width * (1 - fraction) / 2),
                int(height * (1 - fraction) / 2),
                int(width * (1 + fraction) / 2),
                int(height * (1 + fraction) / 2),
            )
            values.append(hash_to_int(str(imagehash.phash(corrected.crop(box), 8))))
        return tuple(values)


def variant_hashes(record: ImageRecord) -> tuple[int, ...]:
    """Return the full hash plus region hashes for one record."""
    try:
        return (hash_to_int(record.perceptual_hash),) + region_hashes(record.path)
    except (OSError, ValueError, UnidentifiedImageError):
        return (hash_to_int(record.perceptual_hash),)


def find_crop_candidates(
    records: Iterable[ImageRecord],
    config: DetectionConfig | None = None,
    *,
    skip: frozenset[str] = frozenset(),
) -> list[DuplicateGroup]:
    """Return optional crop candidates using an index over all hash variants."""
    config = config or DetectionConfig()
    if not config.crop_enabled:
        return []
    ordered = sorted((r for r in records if r.path not in skip), key=lambda r: r.path)
    variants = {record.path: variant_hashes(record) for record in ordered}
    by_path = {record.path: record for record in ordered}
    index = HashIndex()
    owners: dict[int, set[str]] = defaultdict(set)
    for path, values in variants.items():
        for value in values:
            index.add(value)
            owners[value].add(path)

    assigned: set[str] = set()
    groups: list[DuplicateGroup] = []
    for seed in ordered:
        if seed.path in assigned:
            continue
        distances: dict[str, int] = {}
        for value in variants[seed.path]:
            for candidate in index.within(value, config.crop_max_distance):
                for path in owners[candidate]:
                    if path == seed.path or path in assigned:
                        continue
                    distance = min(
                        hamming_distance(a, b)
                        for a in variants[seed.path]
                        for b in variants[path]
                    )
                    if distance <= config.crop_max_distance:
                        distances[path] = min(distances.get(path, 99), distance)
        if not distances:
            continue
        assigned.add(seed.path)
        members = [make_member(seed, distance=0, band="identical", category="crop")]
        for path in sorted(distances):
            assigned.add(path)
            members.append(make_member(
                by_path[path], distance=distances[path], band="crop", category="crop",
            ))
        group = build_group(members)
        if group is not None:
            groups.append(group)
    return groups
