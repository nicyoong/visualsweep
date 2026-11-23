"""Deterministic duplicate group results."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass

from database import ImageRecord


@dataclass(frozen=True)
class GroupMember:
    """One image in a duplicate group with its match details."""

    path: str
    file_size: int
    width: int
    height: int
    distance: int
    band: str
    category: str


@dataclass(frozen=True)
class DuplicateGroup:
    """A stable set of related images."""

    group_id: str
    members: tuple[GroupMember, ...]
    suggested_keeper: str
    potential_recoverable_bytes: int


def make_member(
    record: ImageRecord, *, distance: int, band: str, category: str
) -> GroupMember:
    """Build a member entry from a cached image record."""
    return GroupMember(
        record.path, record.file_size, record.width, record.height, distance, band, category,
    )


def rank_members(members: list[GroupMember]) -> list[GroupMember]:
    """Rank by resolution, file size then path for a stable keeper."""
    key = lambda member: (-(member.width * member.height), -member.file_size, member.path)
    return sorted(members, key=key)


def build_group(members: list[GroupMember]) -> DuplicateGroup | None:
    """Create a deterministic group with a ranked keeper."""
    if len(members) < 2:
        return None
    ranked = rank_members(members)
    key = "|".join(sorted(member.path for member in ranked))
    return DuplicateGroup(
        hashlib.sha256(key.encode("utf-8")).hexdigest()[:12],
        tuple(ranked),
        ranked[0].path,
        sum(member.file_size for member in ranked[1:]),
    )
