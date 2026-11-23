"""Tests for pair scoring and measurement helpers."""
from detection.results import DuplicateGroup, GroupMember
from qa_metrics import pair_scores, predicted_pairs


def group(paths):
    members = tuple(GroupMember(path, 1, 1, 1, 0, "identical", "exact") for path in paths)
    return DuplicateGroup("g", members, paths[0], len(paths) - 1)


def test_predicted_pairs_expands_group_membership():
    groups = [group(["/a", "/b", "/c"])]
    assert predicted_pairs(groups) == {
        frozenset(("/a", "/b")),
        frozenset(("/a", "/c")),
        frozenset(("/b", "/c")),
    }


def test_pair_scores_counts_true_false_and_missing_pairs():
    truth = {frozenset(("/a", "/b")), frozenset(("/c", "/d"))}
    scores = pair_scores(truth, predicted_pairs([group(["/a", "/b"])]))
    assert (scores["true_positive"], scores["false_positive"]) == (1, 0)
    assert scores["false_negative"] == 1
    assert scores["precision"] == 1.0
    assert scores["recall"] == 0.5


def test_pair_scores_reports_zero_precision_for_empty_predictions():
    scores = pair_scores({frozenset(("/a", "/b"))}, set())
    assert scores["precision"] == 0.0
    assert scores["recall"] == 0.0
