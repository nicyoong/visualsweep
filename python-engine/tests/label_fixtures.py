"""Labeled datasets built from generated images and real cache records."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from database import ImageRecord
from scanner.hashing import image_signature, sha256_file


def record_for(path: Path) -> ImageRecord:
    """Build a real ImageRecord using the production hash helpers."""
    digest = sha256_file(path)
    perceptual, width, height, image_format = image_signature(path)
    stat = path.stat()
    return ImageRecord(
        path=str(path),
        file_size=stat.st_size,
        modified_ns=stat.st_mtime_ns,
        sha256=digest,
        perceptual_hash=perceptual,
        width=width,
        height=height,
        image_format=image_format,
        last_scanned_ns=stat.st_mtime_ns,
        hash_version=1,
        status="hashed",
    )


def records_for(paths: list[Path] | tuple[Path, ...]) -> list[ImageRecord]:
    return [record_for(path) for path in paths]


@dataclass(frozen=True)
class LabeledImage:
    """One generated file and the scene it was derived from."""

    path: Path
    source_id: str
    transform: str


@dataclass(frozen=True)
class LabeledFixture:
    """A generated dataset with explicit duplicate ground truth."""

    images: tuple[LabeledImage, ...]

    @property
    def paths(self) -> list[Path]:
        return [image.path for image in self.images]

    def records(self) -> list[ImageRecord]:
        return records_for(self.paths)

    def truth_pairs(self) -> set[frozenset[str]]:
        """Every pair of files derived from the same source scene."""
        pairs: set[frozenset[str]] = set()
        for index, left in enumerate(self.images):
            for right in self.images[index + 1:]:
                if left.source_id == right.source_id:
                    pairs.add(frozenset((str(left.path), str(right.path))))
        return pairs

    def members_of(self, source_id: str) -> list[Path]:
        return [image.path for image in self.images if image.source_id == source_id]
