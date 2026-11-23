"""Scoring and measurement helpers shared by the QA scenario tests."""
from __future__ import annotations

from itertools import combinations
from typing import Iterable

from detection.results import DuplicateGroup


def predicted_pairs(groups: Iterable[DuplicateGroup]) -> set[frozenset[str]]:
    """Expand detected groups into the set of co-member path pairs."""
    pairs: set[frozenset[str]] = set()
    for group in groups:
        paths = sorted(member.path for member in group.members)
        pairs.update(frozenset(pair) for pair in combinations(paths, 2))
    return pairs


def pair_scores(
    truth: set[frozenset[str]], predicted: set[frozenset[str]]
) -> dict[str, float | int]:
    """Compute pair level precision, recall and F1 against ground truth."""
    true_positive = len(truth & predicted)
    false_positive = len(predicted - truth)
    false_negative = len(truth - predicted)
    precision = (
        true_positive / (true_positive + false_positive)
        if true_positive + false_positive else 0.0
    )
    recall = (
        true_positive / (true_positive + false_negative)
        if true_positive + false_negative else 1.0
    )
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "true_positive": true_positive,
        "false_positive": false_positive,
        "false_negative": false_negative,
        "precision": precision,
        "recall": recall,
        "f1": f1,
    }
