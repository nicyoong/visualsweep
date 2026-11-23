"""Visual duplicate grouping with bounded consistency checks."""
from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable

from database import ImageRecord
from .candidates import candidate_pairs
from .metrics import DetectionConfig, hash_to_int, hamming_distance
from .results import DuplicateGroup, build_group, make_member


def find_visual_duplicates(
    records: Iterable[ImageRecord],
    config: DetectionConfig | None = None,
    *,
    skip: frozenset[str] = frozenset(),
) -> list[DuplicateGroup]:
    """Group visually similar records without unbounded transitive chaining."""
    config = config or DetectionConfig()
    ordered = sorted(
        (record for record in records if record.path not in skip),
        key=lambda record: record.path,
    )
    by_path = {record.path: record for record in ordered}
    neighbours: dict[str, list[tuple[str, int, str]]] = defaultdict(list)
    for left, right, distance, band in candidate_pairs(ordered, config):
        neighbours[left.path].append((right.path, distance, band))
        neighbours[right.path].append((left.path, distance, band))
    for values in neighbours.values():
        values.sort(key=lambda item: (item[1], item[0]))

    assigned: set[str] = set()
    groups: list[DuplicateGroup] = []
    for seed in ordered:
        if seed.path in assigned:
            continue
        assigned.add(seed.path)
        in_group = [seed]
        members = [make_member(seed, distance=0, band="identical", category="visual")]
        for path, distance, band in neighbours.get(seed.path, []):
            if path in assigned:
                continue
            candidate = by_path[path]
            value = hash_to_int(candidate.perceptual_hash)
            if config.consistency == "all" and not all(
                hamming_distance(value, hash_to_int(item.perceptual_hash))
                <= config.review_max
                for item in in_group
            ):
                continue
            in_group.append(candidate)
            assigned.add(path)
            members.append(
                make_member(candidate, distance=distance, band=band, category="visual")
            )
        group = build_group(members)
        if group is not None:
            groups.append(group)
    return groups
