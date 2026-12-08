"""Safe, resumable file quarantine for VisualSweep.

This module moves explicitly selected files into an application managed
quarantine folder. It never deletes a user photo until a byte identical copy
is confirmed in quarantine, and it never overwrites an existing file.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

from database.connection import Database
from database.manifest import assign_destination, begin_operation

_CHUNK = 1024 * 1024


class QuarantineError(RuntimeError):
    """A quarantine operation cannot proceed for a structural reason."""


def sha256_file(path: Path) -> str:
    """Return the SHA-256 digest of a file, read in bounded chunks."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(_CHUNK), b""):
            digest.update(chunk)
    return digest.hexdigest()


def unique_destination(directory: Path, name: str, reserved: set[Path] | None = None) -> Path:
    """Pick a collision free path inside ``directory`` for ``name``.

    Existing files are never overwritten: a busy ``name.ext`` becomes
    ``name (2).ext`` and so on until a free slot is found. Names already
    reserved for this batch are treated as busy too, so two sources that share
    a file name each get their own destination.
    """
    busy = reserved or set()

    def free(path: Path) -> bool:
        return not path.exists() and path not in busy

    if free(directory / name):
        return directory / name
    if "." in name:
        stem, suffix = name.rsplit(".", 1)
        suffix = f".{suffix}"
    else:
        stem, suffix = name, ""
    index = 2
    while True:
        candidate = directory / f"{stem} ({index}){suffix}"
        if free(candidate):
            return candidate
        index += 1


def is_regular_non_symlink(path: Path) -> bool:
    """True only for a real file that is not a symbolic link.

    Symlinks are rejected because they may point outside the folder the user
    selected, which would move data the user did not choose to move.
    """
    return not path.is_symlink() and path.is_file()
