"""Verify duplicate detection documentation exists."""
from pathlib import Path

DOC = Path(__file__).resolve().parents[2] / "docs" / "detection.md"
SECTIONS = (
    "# Duplicate detection",
    "## Categories",
    "## Threshold bands",
    "## Candidate retrieval",
    "## Grouping and consistency",
    "## Crop mode limitations",
    "## Performance",
)


def test_detection_documents_algorithm_and_limits():
    assert DOC.is_file()
    text = DOC.read_text(encoding="utf-8")
    for section in SECTIONS:
        assert section in text, f"missing section: {section}"
    assert "not a percentage" in text
    assert "no automatic delete" in text
