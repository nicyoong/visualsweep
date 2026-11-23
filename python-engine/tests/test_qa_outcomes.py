"""Tests for outcome collection and measurement logging."""
from types import SimpleNamespace

import qa_outcomes


def test_measurement_log_keeps_values_and_details():
    log = qa_outcomes.MeasurementLog()
    log.add("rate", 12.5, "images/s", "small batch")
    assert len(log.items) == 1
    assert log.items[0].name == "rate"
    assert log.items[0].value == 12.5
    assert log.items[0].details == "small batch"


def test_format_value_uses_precision_and_thousands_separators():
    assert qa_outcomes.format_value(1.23456) == "1.2346"
    assert qa_outcomes.format_value(1234.5) == "1,234.5"


def test_record_keeps_last_meaningful_outcome(monkeypatch):
    monkeypatch.setattr(qa_outcomes, "OUTCOMES", {})
    report = SimpleNamespace(nodeid="test_a", when="setup", outcome="passed")
    qa_outcomes.record(report)
    assert "test_a" not in qa_outcomes.OUTCOMES
    report = SimpleNamespace(nodeid="test_a", when="call", outcome="failed")
    qa_outcomes.record(report)
    assert qa_outcomes.OUTCOMES["test_a"] == "failed"
