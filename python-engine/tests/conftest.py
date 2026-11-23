"""Pytest hooks that register QA markers and delegate report writing."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

TESTS_DIR = Path(__file__).resolve().parent
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

import qa_outcomes  # noqa: E402
import qa_report  # noqa: E402


@pytest.fixture(scope="session")
def measurement_log():
    return qa_outcomes.LOG


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line(
        "markers", "scenario(code): maps a test to a numbered QA scenario"
    )
    config.addinivalue_line(
        "markers", "regression: guards a previously fixed defect"
    )
    config.addinivalue_line(
        "markers", "known_gap(reason): records a current engine limitation"
    )


def pytest_runtest_logreport(report: pytest.TestReport) -> None:
    qa_outcomes.record(report)


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:  # noqa: ARG001
    qa_report.write_report(session)
    print(f"\nQA report written to {qa_report.REPORT_PATH}")
