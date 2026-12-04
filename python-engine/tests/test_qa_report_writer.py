"""Tests for the Markdown QA report writer."""
from types import SimpleNamespace

import qa_outcomes
import qa_report


class FakeItem:
    def __init__(self, nodeid, scenario=None, gap=None):
        self.nodeid = nodeid
        self.scenario = scenario
        self.gap = gap

    def get_closest_marker(self, name):
        if name == "scenario" and self.scenario:
            return SimpleNamespace(args=(self.scenario,))
        if name == "known_gap" and self.gap:
            return SimpleNamespace(args=(self.gap,))
        return None


def test_write_report_includes_all_sections(tmp_path, monkeypatch):
    output = tmp_path / "report.md"
    monkeypatch.setattr(qa_report, "REPORT_PATH", output)
    monkeypatch.setattr(qa_outcomes, "OUTCOMES", {"test_a": "passed", "test_b": "failed"})
    monkeypatch.setattr(qa_outcomes, "LOG", qa_outcomes.MeasurementLog())
    qa_outcomes.LOG.add("rate", 2.0, "images/s", "batch")
    items = [
        FakeItem("test_a", "01-example"),
        FakeItem("test_b", "02-example", "known limitation"),
    ]
    qa_report.write_report(SimpleNamespace(items=items))
    text = output.read_text(encoding="utf-8")
    for section in ("## Summary", "## Scenario coverage", "## Measurements",
                    "## Known gaps", "## Failed tests"):
        assert section in text
    assert "known limitation" in text
    assert "- test_b" in text
