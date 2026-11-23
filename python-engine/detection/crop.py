"""Experimental region hashes for crop aware candidates."""
from __future__ import annotations

from pathlib import Path

import imagehash
from PIL import Image, ImageOps, UnidentifiedImageError

from database import ImageRecord
from detection.metrics import hash_to_int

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
