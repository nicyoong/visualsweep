"""Exact duplicate detection by SHA-256 digest."""
from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable

from database import ImageRecord
from .results import DuplicateGroup, build_group, make_member


def find_exact_duplicates(records: Iterable[ImageRecord]) -> list[DuplicateGroup]:
    """Group records that share identical file content."""
    buckets: dict[str, list[ImageRecord]] = defaultdict(list)
    for record in records:
        buckets[record.sha256].append(record)
    groups = []
    for digest in sorted(buckets):
        members = [
            make_member(record, distance=0, band="identical", category="exact")
            for record in sorted(buckets[digest], key=lambda item: item.path)
        ]
        group = build_group(members)
        if group is not None:
            groups.append(group)
    return groups
