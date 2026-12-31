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
from database.manifest import (
    add_quarantined_bytes,
    assign_destination,
    begin_operation,
    operation_rows,
    set_file_state,
    set_operation_state,
)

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


def copy_verified(source: Path, destination: Path, expected_sha256: str) -> None:
    """Copy ``source`` to ``destination`` and verify the bytes before success.

    The copy is written to a temporary name in the destination folder so a
    partial or interrupted copy can be told apart from a complete one. Only
    when the full digest matches is the temporary file renamed into place.
    """
    import shutil

    destination.parent.mkdir(parents=True, exist_ok=True)
    staging = destination.with_name(destination.name + ".partial")
    try:
        shutil.copy2(source, staging, follow_symlinks=False)
        if sha256_file(staging) != expected_sha256 or staging.stat().st_size != source.stat().st_size:
            staging.unlink(missing_ok=True)
            raise QuarantineError(f"integrity check failed for {destination.name}")
        staging.replace(destination)
    finally:
        staging.unlink(missing_ok=True)


@dataclass(frozen=True)
class PlannedFile:
    """A validated source file paired with its safe quarantine destination."""

    seq: int
    original_path: Path
    quarantine_path: Path
    file_size: int
    sha256: str


@dataclass(frozen=True)
class QuarantineReport:
    """The outcome of a quarantine batch, ready for the interface."""

    op_id: str
    moved: int
    held: int
    failed: list[str]
    quarantined_bytes: int


def verify_digest(path: Path, expected_sha256: str) -> bool:
    """Confirm ``path`` still matches the digest recorded before the move."""
    return path.is_file() and sha256_file(path) == expected_sha256


def same_volume(a: Path, b: Path) -> bool:
    """True when both paths live on the same filesystem volume.

    ``os.lstat`` is used instead of ``os.stat`` so a symlinked path is
    compared on the link's own device, not the target's. The destination may
    not exist yet, so the existing parent directories are compared instead of
    the file paths themselves.
    """
    import os

    return os.lstat(a).st_dev == os.lstat(b.parent).st_dev


def release_source(source: Path, quarantine_path: Path, expected_sha256: str) -> None:
    """Remove a source copy only after its verified quarantine twin exists.

    This is the single place a user photo's original location is cleared. It is
    gated: it re-verifies the quarantine digest first and refuses to touch the
    source if the copy does not match, so no bytes are ever lost. It is a no-op
    when the source is already gone, which keeps resumes idempotent.
    """
    if not verify_digest(quarantine_path, expected_sha256):
        raise QuarantineError(
            f"refusing to release {source.name}; the quarantine copy failed verification"
        )
    if source.is_file():
        source.unlink()


def transfer_one(db: Database, op_id: str, entry: PlannedFile) -> None:
    """Move one planned file into quarantine, recording manifest state.

    Idempotent: if the quarantine copy already exists and matches the recorded
    digest (an interrupted cross volume copy) only the source is released. An
    existing unrelated file is never overwritten. Same volume moves are a
    single atomic rename; cross volume moves copy, verify, then release.
    """
    source, dest = entry.original_path, entry.quarantine_path
    if dest.exists():
        if not verify_digest(dest, entry.sha256):
            raise QuarantineError(f"refusing to overwrite existing file {dest}")
        release_source(source, dest, entry.sha256)
        set_file_state(db, op_id, entry.seq, "moved")
        return
    if not source.is_file():
        raise QuarantineError(f"source is no longer available: {source.name}")
    set_file_state(db, op_id, entry.seq, "copying")
    try:
        if same_volume(source, dest):
            dest.parent.mkdir(parents=True, exist_ok=True)
            source.rename(dest)
        else:
            copy_verified(source, dest, entry.sha256)
            set_file_state(db, op_id, entry.seq, "verifying")
            release_source(source, dest, entry.sha256)
        set_file_state(db, op_id, entry.seq, "moved")
        add_quarantined_bytes(db, op_id, entry.file_size)
    except BaseException:
        set_file_state(db, op_id, entry.seq, "failed")
        raise


def plan_move(
    db: Database,
    sources: list[Path],
    quarantine_root: Path,
) -> tuple[str, list[PlannedFile]]:
    """Validate ``sources`` and reserve a resumable operation.

    Each source must be a regular, non symlink file. Its size and SHA-256 are
    recorded, a collision free destination is reserved, and both are written
    to the manifest so an interrupted batch can be resumed.
    """
    if not sources:
        raise QuarantineError("no files were selected for quarantine")
    quarantine_root.mkdir(parents=True, exist_ok=True)
    planned: list[PlannedFile] = []
    taken: set[Path] = set()
    manifest_rows: list[tuple[str, int, str]] = []
    for seq, source in enumerate(sources):
        if not is_regular_non_symlink(source):
            raise QuarantineError(f"cannot quarantine (missing or link): {source}")
        size = source.stat().st_size
        digest = sha256_file(source)
        destination = unique_destination(quarantine_root, source.name, taken)
        taken.add(destination)
        planned.append(PlannedFile(seq, source, destination, size, digest))
        manifest_rows.append((str(source), size, digest))
    op_id = begin_operation(db, manifest_rows)
    for entry in planned:
        assign_destination(db, op_id, entry.seq, str(entry.quarantine_path))
    return op_id, planned


def run_operation(db: Database, op_id: str, planned: list[PlannedFile]) -> QuarantineReport:
    """Move every pending or failed file in an operation and report the outcome.

    A rerun skips files already moved, so it never re-copies or overwrites. A
    per-file error is recorded and the batch continues: failed files keep their
    originals and the operation stays resumable. Complete only when nothing
    fails, interrupted otherwise.
    """
    pending = [entry for entry in planned if entry.seq in _retryable_seqs(db, op_id)]
    failed: list[str] = []
    moved = 0
    for entry in pending:
        try:
            transfer_one(db, op_id, entry)
            moved += 1
        except Exception as error:  # noqa: BLE001 one bad file must not stop the batch
            set_file_state(db, op_id, entry.seq, "failed")
            failed.append(f"{entry.original_path.name}: {error}")
    state = "interrupted" if failed else "complete"
    set_operation_state(db, op_id, state, f"{len(failed)} files failed" if failed else "")
    return QuarantineReport(op_id, moved, _count_state(db, op_id, "moved"),
                           failed, _sum_bytes(db, op_id, "moved"))


def quarantine_batch(db: Database, sources: list[Path], quarantine_root: Path) -> QuarantineReport:
    """Quarantine a freshly selected batch in one resumable operation."""
    op_id, planned = plan_move(db, sources, quarantine_root)
    return run_operation(db, op_id, planned)


def resume_operation(db: Database, op_id: str, quarantine_root: Path) -> QuarantineReport:
    """Finish an interrupted operation, revalidating every manifest row."""
    rows = operation_rows(db, op_id)
    planned = [PlannedFile(row[0], Path(row[1]),
                           Path(row[2]) or unique_destination(quarantine_root, Path(row[1]).name),
                           row[3], row[4]) for row in rows]
    return run_operation(db, op_id, planned)


def _retryable_seqs(db: Database, op_id: str) -> set[int]:
    return {row[0] for row in operation_rows(db, op_id)
            if row[5] in ("pending", "copying", "verifying", "failed")}


def _count_state(db: Database, op_id: str, state: str) -> int:
    return sum(1 for row in operation_rows(db, op_id) if row[5] == state)


def _sum_bytes(db: Database, op_id: str, state: str) -> int:
    return sum(row[3] for row in operation_rows(db, op_id) if row[5] == state)
