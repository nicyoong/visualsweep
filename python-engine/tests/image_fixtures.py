"""Deterministic image fixture generator for the VisualSweep QA suite.

Every image is synthesised locally with Pillow. The suite never downloads
photographs and never depends on files outside the pytest temporary directory.
"""
from __future__ import annotations

import random
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageEnhance

DEFAULT_SIZE = (256, 256)


def make_scene(seed: int, size: tuple[int, int] = DEFAULT_SIZE) -> Image.Image:
    """Return a repeatable textured scene; different seeds look unrelated."""
    rng = random.Random(seed)
    image = Image.new(
        "RGB", size,
        (rng.randint(170, 255), rng.randint(170, 255), rng.randint(170, 255)),
    )
    draw = ImageDraw.Draw(image)
    for _ in range(16):
        left, top = rng.randint(0, size[0] - 1), rng.randint(0, size[1] - 1)
        right, bottom = rng.randint(0, size[0] - 1), rng.randint(0, size[1] - 1)
        draw.rectangle(
            (min(left, right), min(top, bottom), max(left, right), max(top, bottom)),
            fill=(rng.randint(0, 90), rng.randint(0, 90), rng.randint(0, 90)),
        )
    for _ in range(7):
        centre_x = rng.randint(20, size[0] - 20)
        centre_y = rng.randint(20, size[1] - 20)
        radius = rng.randint(10, 42)
        draw.ellipse(
            (centre_x - radius, centre_y - radius,
             centre_x + radius, centre_y + radius),
            fill=(rng.randint(120, 255), rng.randint(0, 120), rng.randint(0, 120)),
        )
    return image


def save_image(image: Image.Image, path: Path, **options: Any) -> Path:
    """Save an image, creating parent directories on demand."""
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, **options)
    return path


def resize(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    return image.resize(size, Image.Resampling.LANCZOS)


def brighten(image: Image.Image, factor: float) -> Image.Image:
    return ImageEnhance.Brightness(image).enhance(factor)


def centered_crop(image: Image.Image, fraction: float) -> Image.Image:
    """Crop symmetrically; fraction is the share of each side kept."""
    margin_x = int(image.width * (1 - fraction) / 2)
    margin_y = int(image.height * (1 - fraction) / 2)
    return image.crop(
        (margin_x, margin_y, image.width - margin_x, image.height - margin_y)
    )


def write_corrupt_image(path: Path) -> Path:
    """Write plausible PNG magic bytes followed by unusable payload."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + b"not-a-valid-image-payload" * 8)
    return path


def write_unsupported_file(path: Path, payload: bytes = b"plain text\n") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    return path

