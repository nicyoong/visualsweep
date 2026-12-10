"""Verify the quarantine recovery procedure is documented."""
from pathlib import Path

DOC = Path(__file__).resolve().parents[2] / "docs" / "quarantine-recovery.md"
SECTIONS = (
    "# Quarantine recovery procedure",
    "## Guarantees",
    "## Where the data lives",
    "## Operation states",
    "## Resume an interrupted batch",
    "## Restore",
    "## Moving existing held files between locations",
    "## If the manifest is missing or damaged",
)


def test_recovery_documents_guarantees_and_procedures():
    assert DOC.is_file()
    text = DOC.read_text(encoding="utf-8")
    for section in SECTIONS:
        assert section in text, f"missing section: {section}"
    assert "never deleted" in text
    assert "resume_operation" in text
    assert "restore_operation" in text
    assert "restore_file" in text
    assert "held_files" in text
    assert "Pictures/VisualSweep Quarantine" in text
