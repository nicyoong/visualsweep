"""Verify BK-tree candidate retrieval."""
import pytest

from detection.index import HashIndex


def test_empty_index_returns_no_candidates():
    index = HashIndex()
    assert len(index) == 0
    assert index.within(0, 5) == []


def test_exact_lookup():
    index = HashIndex()
    for value in (0b0000, 0b0011, 0b1111):
        index.add(value)
    assert len(index) == 3
    assert index.within(0b0011, 0) == [0b0011]


def test_radius_query_is_complete():
    index = HashIndex()
    for value in (0, 1, 3, 7, 15, 63):
        index.add(value)
    assert sorted(index.within(1, 1)) == [0, 1, 3]


def test_64_bit_values_are_supported():
    index = HashIndex()
    index.add(0xAB0EF40CD14ED1D3)
    assert index.within(0xAB0EF40CD14ED1D2, 1) == [0xAB0EF40CD14ED1D3]
    assert index.within(0, 1) == []


def test_negative_radius_is_rejected():
    with pytest.raises(ValueError):
        HashIndex().within(0, -1)
