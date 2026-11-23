"""Low level file and perceptual hashing helpers."""
from __future__ import annotations

import hashlib
from pathlib import Path

import imagehash
from PIL import Image, ImageOps

CHUNK_SIZE = 1024 * 1024
PHASH_SIZE = 8


def sha256_file(path: str | Path) -> str:
    """Compute a SHA-256 digest in bounded chunks."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()


def image_signature(path: str | Path) -> tuple[str, int, int, str]:
    """Return a 64 bit perceptual hash, corrected dimensions and format."""
    with Image.open(path) as image:
        image_format = image.format or ""
        corrected = ImageOps.exif_transpose(image)
        perceptual = str(imagehash.phash(corrected, hash_size=PHASH_SIZE))
        width, height = corrected.size
    return perceptual, width, height, image_format
