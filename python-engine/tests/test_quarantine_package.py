"""Verify the quarantine package exposes its public API."""
import quarantine

EXPECTED = (
    "PlannedFile", "QuarantineError", "QuarantineReport", "RestoreReport",
    "plan_move", "quarantine_batch", "resume_operation", "restore_operation",
    "run_operation",
)


def test_public_api_is_exported():
    assert set(EXPECTED) <= set(quarantine.__all__)
    for name in EXPECTED:
        assert hasattr(quarantine, name), f"missing export: {name}"
