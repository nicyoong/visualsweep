"""Write the Markdown QA report from collected pytest outcomes."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

import qa_outcomes

REPORT_PATH = Path(__file__).resolve().parents[2] / "docs" / "qa-test-report.md"


def write_report(session) -> None:
    """Write summary, coverage, measurements, gaps and failures."""
    outcomes = [qa_outcomes.OUTCOMES.get(item.nodeid, "not-run") for item in session.items]
    counts = {
        name: outcomes.count(name)
        for name in ("passed", "failed", "skipped", "xfailed", "xpassed", "error")
    }
    lines = [
        "# VisualSweep QA test report", "",
        f"Generated: {datetime.now().astimezone().isoformat(timespec='seconds')}", "",
        "All fixtures are generated locally with Pillow. No photographs are downloaded.", "",
        "## Summary", "", "| Outcome | Count |", "| --- | ---: |",
    ]
    lines.extend(f"| {name} | {count} |" for name, count in counts.items())
    lines.extend(["", f"Total collected: {len(session.items)}", "",
                  "## Scenario coverage", "",
                  "| Scenario | Test | Outcome |", "| --- | --- | --- |"])
    for item in session.items:
        marker = item.get_closest_marker("scenario")
        code = marker.args[0] if marker and marker.args else "cross-cutting"
        lines.append(f"| {code} | {item.nodeid.split('::', 1)[-1]} | {qa_outcomes.OUTCOMES.get(item.nodeid, 'not-run')} |")
    lines.extend(["", "## Measurements", "",
                  "Memory figures are Python level tracemalloc peaks; native Pillow buffers are not counted.",
                  "", "| Name | Value | Unit | Details |", "| --- | ---: | --- | --- |"])
    if qa_outcomes.LOG.items:
        for item in qa_outcomes.LOG.items:
            lines.append(f"| {item.name} | {qa_outcomes.format_value(item.value)} | {item.unit or '-'} | {item.details or '-'} |")
    else:
        lines.append("| none | - | - | - |")
    failures = [
        item.nodeid for item in session.items
        if qa_outcomes.OUTCOMES.get(item.nodeid) in ("failed", "error")
    ]
    lines.extend(["", "## Known gaps", "", "| Test | Reason |", "| --- | --- |"])
    gaps = [(item, item.get_closest_marker("known_gap")) for item in session.items]
    for item, marker in gaps:
        if marker and marker.args:
            lines.append(f"| {item.nodeid.split('::', 1)[-1]} | {marker.args[0]} |")
    if not any(marker and marker.args for _, marker in gaps):
        lines.append("| none | - |")
    lines.extend(["", "## Failed tests", ""])
    lines.extend(f"- {nodeid}" for nodeid in failures)
    if not failures:
        lines.append("- none")
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
