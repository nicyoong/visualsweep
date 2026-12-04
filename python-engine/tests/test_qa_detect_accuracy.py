"""QA scenario 14: grouping accuracy and precision and recall scoring."""
from __future__ import annotations

import pytest

from detection import DetectionConfig, detect_duplicates
from grouping_fixture import build_grouping_fixture
from qa_metrics import pair_scores, predicted_pairs


def paths_of(groups):
    return {member.path for group in groups for member in group.members}


@pytest.mark.scenario("14-duplicate-grouping-accuracy")
def test_precision_and_recall_on_labeled_dataset(tmp_path, measurement_log):
    fixture = build_grouping_fixture(tmp_path / "labeled")
    records = fixture.records()
    truth = fixture.truth_pairs()

    groups = detect_duplicates(records)
    scores = pair_scores(truth, predicted_pairs(groups))

    assert scores["precision"] >= 0.9
    assert scores["recall"] >= 0.8
    assert scores["f1"] >= 0.85
    assert len(groups) == 2
    multi_member_sources = {"a", "b"}
    expected_grouped_paths = {str(image.path) for image in fixture.images
                              if image.source_id in multi_member_sources}
    assert paths_of(groups) == expected_grouped_paths
    assert len(paths_of(groups)) == 6
    assert scores["false_positive"] == 0
    for group in groups:
        group_paths = {member.path for member in group.members}
        source_ids = {image.source_id for image in fixture.images
                      if str(image.path) in group_paths}
        assert len(source_ids) == 1
        assert group_paths == {
            str(image.path) for image in fixture.images
            if image.source_id in source_ids
        }
    measurement_log.add("detection_precision", scores["precision"], "ratio",
                        f"tp={scores['true_positive']} fp={scores['false_positive']}")
    measurement_log.add("detection_recall", scores["recall"], "ratio",
                        f"tp={scores['true_positive']} fn={scores['false_negative']}")
    measurement_log.add("detection_f1", scores["f1"], "ratio", "labeled fixture")


@pytest.mark.scenario("14-duplicate-grouping-accuracy")
def test_group_members_never_appear_in_two_groups(tmp_path):
    fixture = build_grouping_fixture(tmp_path / "labeled")
    groups = detect_duplicates(fixture.records(), DetectionConfig(crop_enabled=True))
    seen = paths_of(groups)
    assert len(seen) == sum(len(group.members) for group in groups)
    for group in groups:
        assert group.suggested_keeper in {member.path for member in group.members}
        assert group.potential_recoverable_bytes == sum(
            member.file_size for member in group.members
            if member.path != group.suggested_keeper
        )
