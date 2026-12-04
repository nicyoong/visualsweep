"""Collect measurements and pytest outcomes for the QA report."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Measurement:
    """One recorded observation for the generated QA report."""

    name: str
    value: float
    unit: str
    details: str


class MeasurementLog:
    """Collect measurements in memory for the session report hook."""

    def __init__(self) -> None:
        self.items: list[Measurement] = []

    def add(
        self, name: str, value: float, unit: str = "", details: str = ""
    ) -> None:
        self.items.append(Measurement(name, float(value), unit, details))


LOG = MeasurementLog()
OUTCOMES: dict[str, str] = {}


def record(report) -> None:
    """Keep the last meaningful outcome for each test node."""
    if report.when == "call":
        OUTCOMES[report.nodeid] = report.outcome
    elif report.when == "setup" and report.outcome != "passed":
        OUTCOMES.setdefault(report.nodeid, report.outcome)
    elif report.when == "teardown" and report.outcome == "failed":
        OUTCOMES[report.nodeid] = "failed"


def format_value(value: float) -> str:
    return f"{value:.4f}" if abs(value) < 1000 else f"{value:,.1f}"
