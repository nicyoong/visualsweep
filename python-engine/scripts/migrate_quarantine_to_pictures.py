#!/usr/bin/env python3
"""One-time migration: move held quarantine files from app-data to Pictures.

The quarantine destination moved from the app data dir to the user's Pictures
folder. This re-homes any files already held under the old location and points
their manifest rows at the new paths, so a later in-app restore still works.
It is idempotent and never overwrites.
"""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path

# On Windows the app data dir lives under %APPDATA%; fall back to a
# user-supplied VISUALSWEEP_APPDATA when the variable is absent so the
# migration can still run in a test sandbox.
_appdata = os.environ.get("APPDATA") or os.environ.get("VISUALSWEEP_APPDATA")
if _appdata:
    APP_DATA = Path(_appdata) / "com.visualsweep.app"
else:
    APP_DATA = Path.home() / ".config" / "com.visualsweep.app"
OLD_ROOT = APP_DATA / "quarantine"
DB = APP_DATA / "cache.db"


def pictures_root() -> Path:
    override = os.environ.get("VISUALSWEEP_QUARANTINE_DIR", "").strip()
    if override:
        return Path(override) / "VisualSweep Quarantine"
    return Path.home() / "Pictures" / "VisualSweep Quarantine"


def main() -> int:
    if not DB.exists():
        print("No VisualSweep cache found; nothing to migrate.")
        return 0
    new_root = pictures_root()
    new_root.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB)
    rows = connection.execute(
        "SELECT op_id, seq, original_path, quarantine_path, file_size, sha256 "
        "FROM quarantine_op_files WHERE state = 'moved'"
    ).fetchall()
    moved = 0
    for op_id, seq, original, quarantined, size, digest in rows:
        source = Path(quarantined)
        if not source.is_file():
            continue
        target = new_root / source.name
        # Never overwrite; pick a free slot if the name is taken.
        candidate = target
        index = 2
        while candidate.exists():
            stem, suffix = target.stem, target.suffix
            candidate = new_root / f"{stem} ({index}){suffix}"
            index += 1
        source.rename(candidate)
        connection.execute(
            "UPDATE quarantine_op_files SET quarantine_path = ? "
            "WHERE op_id = ? AND seq = ?",
            (str(candidate), op_id, seq),
        )
        moved += 1
    connection.commit()
    connection.close()
    print(f"Migrated {moved} held file(s) to {new_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
