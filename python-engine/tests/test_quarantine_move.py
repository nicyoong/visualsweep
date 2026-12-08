"""Verify collision free quarantine planning never overwrites files."""
import hashlib

import pytest

from database.connection import Database
from quarantine.move import sha256_file, unique_destination


def test_sha256_file_reports_known_digest(tmp_path):
    target = tmp_path / "a.bin"
    payload = b"\x00" * 4096
    target.write_bytes(payload)
    assert sha256_file(target) == hashlib.sha256(payload).hexdigest()


def test_unique_destination_never_overwrites(tmp_path):
    first = unique_destination(tmp_path, "photo.jpg")
    second = unique_destination(tmp_path, "photo.jpg", reserved={first})
    third = unique_destination(tmp_path, "photo.jpg", reserved={first, second})
    assert (first.name, second.name, third.name) == (
        "photo.jpg", "photo (2).jpg", "photo (3).jpg"
    )
