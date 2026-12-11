"""Local, application managed thumbnail generation.

Thumbnails are content addressed: the on disk file name is a hash of the
source identity plus the requested target size, never the user's own path.
This both prevents regenerating unchanged images and keeps the managed
storage free of arbitrary path segments.
"""
from __future__ import annotations

import hashlib
import os
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable, TypeVar

from PIL import Image, ImageOps

# Input extensions the engine will attempt to turn into a thumbnail.
SUPPORTED_FORMATS = {
    ".jpg": "JPEG",
    ".jpeg": "JPEG",
    ".png": "PNG",
    ".webp": "WEBP",
    ".bmp": "BMP",
    ".tiff": "TIFF",
    ".tif": "TIFF",
}

# Largest thumbnail dimension we will ever render, as a memory guard.
MAX_THUMBNAIL_DIM = 4096

T = TypeVar("T")


@dataclass(frozen=True)
class ThumbnailItem:
    """One requested source image and the thumbnail box it should fill."""

    path: str
    width: int = 256
    height: int = 256
    quality: int = 82
    content_hash: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    def target_size(self) -> tuple[int, int]:
        """The requested box, clamped to the safety ceiling."""
        width = max(1, min(self.width, MAX_THUMBNAIL_DIM))
        height = max(1, min(self.height, MAX_THUMBNAIL_DIM))
        return width, height


@dataclass(frozen=True)
class ThumbnailResult:
    """The outcome of generating one thumbnail."""

    path: str
    key: str
    file: str | None
    status: str


def thumbnail_key(item: ThumbnailItem) -> str:
    """A stable, safe name derived from the source identity and target box."""
    if item.content_hash:
        identity = f"sha:{item.content_hash}"
    else:
        try:
            stat = os.stat(item.path)
            identity = (
                f"mt:{stat.st_mtime_ns}:sz:{stat.st_size}:"
                f"p:{os.path.normpath(item.path)}"
            )
        except OSError:
            identity = f"p:{os.path.normpath(item.path)}"
    width, height = item.target_size()
    raw = f"{identity}|{width}x{height}|q{item.quality}|jpg"
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()


def _target_path(storage: Path, key: str) -> Path:
    return storage / key[:2] / f"{key}.jpg"


def _generate_one(item: ThumbnailItem, storage: Path) -> ThumbnailResult:
    key = thumbnail_key(item)
    target = _target_path(storage, key)
    if target.is_file() and target.stat().st_size > 0:
        return ThumbnailResult(item.path, key, str(target), "cached")

    source = Path(item.path)
    if not source.is_file():
        return ThumbnailResult(item.path, key, None, "missing")

    # Reject symlinks and non regular files to prevent moving or reading data
    # outside the folder the user selected for scanning.
    if source.is_symlink() or not source.is_file():
        return ThumbnailResult(item.path, key, None, "corrupt")

    width, height = item.target_size()
    try:
        with Image.open(source) as opened:
            # Correct EXIF orientation before sizing so portrait photos are
            # upright; exif_transpose preserves the aspect ratio.
            image = ImageOps.exif_transpose(opened)
            image.thumbnail((width, height), Image.Resampling.LANCZOS)
            if image.mode in ("RGBA", "LA", "P"):
                background = Image.new("RGB", image.size, (255, 255, 255))
                if image.mode == "P":
                    image = image.convert("RGBA")
                background.paste(image, mask=image.convert("RGBA").split()[-1])
                image = background
            elif image.mode != "RGB":
                image = image.convert("RGB")
            target.parent.mkdir(parents=True, exist_ok=True)
            tmp = target.with_suffix(".tmp")
            image.save(tmp, format="JPEG", quality=item.quality, optimize=True)
            os.replace(tmp, target)
    except (OSError, ValueError) as error:
        target.with_suffix(".tmp").unlink(missing_ok=True)
        return ThumbnailResult(item.path, key, None, "corrupt")
    return ThumbnailResult(item.path, key, str(target), "generated")


def generate_thumbnails(
    items: Iterable[ThumbnailItem],
    storage_dir: str | Path,
    *,
    max_workers: int = 4,
    progress: Callable[[ThumbnailResult], None] | None = None,
) -> list[ThumbnailResult]:
    """Generate thumbnails for every item into the managed storage directory.

    A valid cached file short circuits generation. Generation is bounded and
    parallel; progress is reported per item so the caller can show work.
    """
    storage = Path(storage_dir)
    storage.mkdir(parents=True, exist_ok=True)
    unique: dict[str, ThumbnailItem] = {}
    for item in items:
        unique[thumbnail_key(item)] = item

    results: list[ThumbnailResult] = []
    with ThreadPoolExecutor(max_workers=max(1, min(max_workers, 32))) as pool:
        futures = [pool.submit(_generate_one, item, storage) for item in unique.values()]
        for future in futures:
            result = future.result()
            results.append(result)
            if progress is not None:
                progress(result)
    return results
