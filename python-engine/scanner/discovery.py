"""Lazy discovery of supported image files."""
from __future__ import annotations

import logging
import os
from collections.abc import Iterator
from pathlib import Path
from typing import TypeVar

T = TypeVar("T")

SUPPORTED_EXTENSIONS = frozenset(
    {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff"}
)
LOGGER = logging.getLogger("visualsweep.scanner.discovery")


def discover_images(
    root: str | Path, include_subdirectories: bool = True
) -> Iterator[Path]:
    """Yield supported image paths without loading the tree into memory."""
    base = Path(root)
    if not base.is_dir():
        return

    def on_error(error: OSError) -> None:
        LOGGER.warning(
            "directory_read_failed",
            extra={"path": getattr(error, "filename", str(base)), "error": str(error)},
        )

    for directory, subdirs, names in os.walk(base, onerror=on_error):
        if not include_subdirectories:
            subdirs[:] = []
        for name in names:
            candidate = Path(directory) / name
            if candidate.suffix.lower() not in SUPPORTED_EXTENSIONS:
                continue
            try:
                if candidate.stat().st_size == 0:
                    continue
            except OSError as error:
                LOGGER.warning(
                    "file_stat_failed",
                    extra={"path": str(candidate), "error": str(error)},
                )
                continue
            yield candidate


def batched(items: Iterator[T], size: int) -> Iterator[list[T]]:
    """Group items into bounded batches."""
    batch: list[T] = []
    for item in items:
        batch.append(item)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch
