"""Resolve the user's Pictures folder for the quarantine destination.

The quarantine folder lives inside the current account's Pictures directory so
a user can see it in Explorer and move files back at will. The resolver honours
an explicit override (VISUALSWEEP_QUARANTINE_DIR) and otherwise defaults to the
conventional Pictures folder under the user's home. Overriding lets a test pin
a temporary location and a user redirect the folder without code changes.
"""
from __future__ import annotations

import os
from pathlib import Path

SUBFOLDER = "VisualSweep Quarantine"


def pictures_folder() -> Path:
    """Return the directory the quarantine folder will live under.

    An explicit VISUALSWEEP_QUARANTINE_DIR override wins; otherwise the user's
    Pictures folder is used. The directory is created when missing.
    """
    override = os.environ.get("VISUALSWEEP_QUARANTINE_DIR", "").strip()
    folder = Path(override) if override else Path.home() / "Pictures"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def quarantine_root() -> Path:
    """The full quarantine folder path, created on demand."""
    root = pictures_folder() / SUBFOLDER
    root.mkdir(parents=True, exist_ok=True)
    return root
