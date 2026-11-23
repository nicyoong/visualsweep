"""Combined duplicate detection entry point."""
from __future__ import annotations

from collections.abc import Iterable

from database import ImageRecord
from .crop import find_crop_candidates
from .exact import find_exact_duplicates
from .metrics import DetectionConfig
from .results import DuplicateGroup
from .visual import find_visual_duplicates


def detect_duplicates(
    records: Iterable[ImageRecord], config: DetectionConfig | None = None
) -> list[DuplicateGroup]:
    """Return non overlapping groups across every enabled category."""
    config = config or DetectionConfig()
    items = list(records)
    groups = find_exact_duplicates(items)
    used = {member.path for group in groups for member in group.members}
    groups.extend(find_visual_duplicates(items, config, skip=frozenset(used)))
    used.update(member.path for group in groups for member in group.members)
    if config.crop_enabled:
        groups.extend(find_crop_candidates(items, config, skip=frozenset(used)))
    return groups
