"""Verify AGENTS.md contains architecture and safety guidance."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENTS = ROOT / "AGENTS.md"


def test_agents_documents_architecture_and_rules():
    assert AGENTS.is_file(), "missing AGENTS.md"
    text = AGENTS.read_text(encoding="utf-8").lower()
    required = ("## architecture", "## development conventions", "## commit rules", "## safety requirements", "tauri 2", "quarantine")
    for section in required:
        assert section in text, f"missing guidance: {section}"
