"""Restore quarantined files to their original locations.

Restoring is the inverse of quarantining: a verified quarantine copy is moved
back to the recorded original path and never overwrites a file that
reappeared there. The source is released only after the target is confirmed.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from database.connection import Database
from database.manifest import operation_rows, set_file_state, set_operation_state
from .move import copy_verified, release_source, same_volume, sha256_file


class QuarantineRestoreError(RuntimeError):
    """A restore cannot proceed for a structural reason."""


@dataclass(frozen=True)
class RestoreReport:
    """The outcome of restoring files out of quarantine."""

    op_id: str
    restored: int
    failed: list[str]
    freed_bytes: int


def restore_operation(db: Database, op_id: str, quarantine_root: Path) -> RestoreReport:
    """Move every successfully quarantined file back to its original path.

    Only rows in the ``moved`` state are restored, so a failed move that kept
    its original is never duplicated. The original folder is re-created as
    needed. The operation is complete when nothing fails, else interrupted.
    """
    report = _restore(db, op_id, [row for row in operation_rows(db, op_id) if row[5] == "moved"], quarantine_root)
    set_operation_state(db, op_id, "complete" if not report.failed else "interrupted",
                        f"{len(report.failed)} restores failed" if report.failed else "restored")
    return report


def restore_file(db: Database, op_id: str, seq: int, quarantine_root: Path) -> bool:
    """Restore a single quarantined file by its sequence number.

    Returns True when the file was restored. False is returned, and the row
    is left untouched, when it is not in the moved state or when the original
    path was re-occupied since the move (the never-overwrite guarantee).
    """
    rows = [row for row in operation_rows(db, op_id)
            if row[0] == seq and row[5] == "moved"]
    report = _restore(db, op_id, rows, quarantine_root)
    return report.restored == 1 and not report.failed


def _restore(db: Database, op_id: str, rows: list[tuple], quarantine_root: Path) -> RestoreReport:
    failed: list[str] = []
    restored = 0
    freed = 0
    for row in rows:
        try:
            _restore_one(Path(row[2]), Path(row[1]), row[4], same_volume, quarantine_root)
            set_file_state(db, op_id, row[0], "restored")
            restored += 1
            freed += row[3]
        except Exception as error:  # noqa: BLE001 one bad file must not stop the batch
            failed.append(f"{Path(row[1]).name}: {error}")
    return RestoreReport(op_id, restored, failed, freed)


def _restore_one(quarantined: Path, original: Path, digest: str, volume_fn, quarantine_root: Path) -> None:
    """Move one quarantined file back, releasing it only after verification.

    The quarantine destination is re-validated against the quarantine root
    before any filesystem work, so a tampered or corrupted manifest row that
    points outside the managed quarantine folder is refused rather than
    followed.
    """
    if not quarantined.is_relative_to(quarantine_root):
        raise QuarantineRestoreError(f"quarantine path escapes the quarantine root: {quarantined}")
    if not quarantined.is_file() or sha256_file(quarantined) != digest:
        raise QuarantineRestoreError(f"quarantine copy failed verification: {quarantined.name}")
    original.parent.mkdir(parents=True, exist_ok=True)
    if original.exists():
        raise QuarantineRestoreError(f"refusing to overwrite existing file {original}")
    if volume_fn(quarantined, original):
        quarantined.replace(original)
    else:
        copy_verified(quarantined, original, digest)
        release_source(quarantined, original, digest)
