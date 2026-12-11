"""Single image processing with cache validation."""
from __future__ import annotations

import logging
import time
from pathlib import Path

from PIL import UnidentifiedImageError

from database import Database, ImageRecord, add_image, lookup_cache
from .hashing import image_signature, sha256_file
from .models import FileResult

LOGGER = logging.getLogger("visualsweep.scanner.processing")
HASH_ALGORITHM_VERSION = 1


def needs_rescan(
    path: str | Path,
    db: Database,
    *,
    hash_version: int = HASH_ALGORITHM_VERSION,
) -> bool:
    """Report whether a file has no valid cache record for its current state."""
    target = Path(path)
    try:
        stat = target.stat()
    except OSError:
        return True
    return (
        lookup_cache(
            db,
            path=str(target),
            file_size=stat.st_size,
            modified_ns=stat.st_mtime_ns,
            hash_version=hash_version,
        )
        is None
    )


def process_image(
    path: str | Path,
    db: Database,
    *,
    hash_version: int = HASH_ALGORITHM_VERSION,
    persist: bool = True,
) -> FileResult:
    """Hash one image and reuse a valid cache record when possible."""
    target = Path(path)
    # Reject symlinks and non regular files; only real images inside the
    # folder the user selected should be hashed. Wrap in try/except so a
    # PermissionError on stat does not escape the function.
    try:
        if target.is_symlink() or not target.is_file():
            return FileResult(str(target), None, "failed", "not a regular file")
    except OSError:
        pass
    try:
        stat = target.stat()
    except OSError as error:
        return _failed(target, error)

    cached = lookup_cache(
        db,
        path=str(target),
        file_size=stat.st_size,
        modified_ns=stat.st_mtime_ns,
        hash_version=hash_version,
    )
    if cached is not None:
        LOGGER.info("image_cache_hit", extra={"path": str(target), "outcome": "cached"})
        return FileResult(str(target), cached, "cached")

    try:
        digest = sha256_file(target)
        perceptual, width, height, image_format = image_signature(target)
    except (OSError, ValueError, UnidentifiedImageError) as error:
        return _failed(target, error)

    record = ImageRecord(
        path=str(target),
        file_size=stat.st_size,
        modified_ns=stat.st_mtime_ns,
        sha256=digest,
        perceptual_hash=perceptual,
        width=width,
        height=height,
        image_format=image_format,
        last_scanned_ns=time.time_ns(),
        hash_version=hash_version,
        status="hashed",
    )
    LOGGER.info("image_processed", extra={"path": str(target), "outcome": "processed"})
    if persist:
        add_image(db, record)
    return FileResult(str(target), record, "processed")


def _failed(path: Path, error: Exception) -> FileResult:
    """Log a processing failure and return a result without a record."""
    message = str(error)
    LOGGER.warning(
        "image_processing_failed",
        extra={"path": str(path), "error": message, "outcome": "failed"},
    )
    return FileResult(str(path), None, "failed", message)
