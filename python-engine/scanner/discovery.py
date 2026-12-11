"""Lazy discovery of supported image files."""
from __future__ import annotations

import ctypes
import ctypes.wintypes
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

# A directory walk must not follow a symlink or a Windows directory junction,
# or it can escape the folder the user selected. A real symlink is detected
# with ``Path.is_symlink``; a junction is a reparse point whose tag can be
# read through the documented kernel32 export ``GetReparseAttributeTag``. The
# check is run through ctypes only when that export exists; on a build where
# it does not, the symlink check alone is used. The result is cached so a
# junction is inspected at most once even when it appears in several walk
# levels.
try:
    _GetReparseAttributeTag = ctypes.windll.kernel32.GetReparseAttributeTag
except (AttributeError, OSError):
    _GetReparseAttributeTag = None

_JUNCTION_TAG = 0xA0000003


def _is_directory_junction(path: Path) -> bool:
    """Return True when ``path`` is a Windows directory junction.

    The result is cached so a junction is inspected at most once even when it
    appears in several walk levels.
    """
    if _GetReparseAttributeTag is None:
        return False
    cache = getattr(_is_directory_junction, "_cache", {})
    key = str(path)
    if key in cache:
        return cache[key]
    result = False
    try:
        tag = _GetReparseAttributeTag(key, None)
        result = tag == _JUNCTION_TAG
    except (OSError, ValueError):
        result = False
    cache[key] = result
    _is_directory_junction._cache = cache
    return result


def _is_link_or_junction(path: Path) -> bool:
    """True when ``path`` is a symlink or a Windows directory junction."""
    return path.is_symlink() or _is_directory_junction(path)


def discover_images(
    root: str | Path, include_subdirectories: bool = True
) -> Iterator[Path]:
    """Yield supported image paths without loading the tree into memory.

    Symlinks and directory junctions are never followed, so the walk cannot
    escape the root folder the user selected.
    """
    base = Path(root).resolve()
    if not base.is_dir():
        return

    def on_error(error: OSError) -> None:
        LOGGER.warning(
            "directory_read_failed",
            extra={"path": getattr(error, "filename", str(base)), "error": str(error)},
        )

    for directory, subdirs, names in os.walk(base, onerror=on_error, followlinks=False):
        # Drop subdirectories that are junctions or symlinks before the walk
        # descends into them.
        subdirs[:] = [
            sub for sub in subdirs
            if not _is_link_or_junction(Path(directory) / sub)
        ]
        if not include_subdirectories:
            subdirs[:] = []
        for name in names:
            candidate = Path(directory) / name
            if candidate.suffix.lower() not in SUPPORTED_EXTENSIONS:
                continue
            # Skip symlinks and non regular files; only real images inside the
            # selected folder should be hashed or moved later.
            if candidate.is_symlink():
                continue
            try:
                if not candidate.is_file() or candidate.stat().st_size == 0:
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
            # Yield a fresh copy so the caller is not affected by the
            # in-place reassignment that resets the batch below.
            yield list(batch)
            batch = []
    if batch:
        yield batch
