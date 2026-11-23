"""BK-tree index for Hamming distance candidate retrieval."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class _Node:
    """One hash value and its distance keyed children."""

    value: int
    children: dict[int, _Node] = field(default_factory=dict)


class HashIndex:
    """Index 64 bit hashes for bounded radius queries."""

    def __init__(self) -> None:
        self._root: _Node | None = None
        self._size = 0

    def add(self, value: int) -> None:
        """Insert one hash value into the tree."""
        if self._root is None:
            self._root = _Node(value)
            self._size += 1
            return
        node = self._root
        while True:
            distance = (value ^ node.value).bit_count()
            child = node.children.get(distance)
            if child is None:
                node.children[distance] = _Node(value)
                self._size += 1
                return
            node = child

    def within(self, value: int, radius: int) -> list[int]:
        """Return indexed hashes within radius of the query hash."""
        if radius < 0:
            raise ValueError("radius must be non negative")
        matches: list[int] = []
        if self._root is not None:
            self._search(self._root, value, radius, matches)
        return matches

    def __len__(self) -> int:
        return self._size

    def _search(
        self, node: _Node, value: int, radius: int, matches: list[int]
    ) -> None:
        distance = (value ^ node.value).bit_count()
        if distance <= radius:
            matches.append(node.value)
        for edge, child in node.children.items():
            if distance - radius <= edge <= distance + radius:
                self._search(child, value, radius, matches)
