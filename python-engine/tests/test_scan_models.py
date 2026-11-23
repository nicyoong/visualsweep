"""Verify scan result models."""
from database import ImageRecord
from scanner.models import FileResult, ScanOutcome, ScanProgress


def sample_record():
    return ImageRecord("/a.jpg", 1, 2, "0" * 64, "phash", 4, 4, "JPEG", 3, 1, "hashed")


def test_file_result_carries_record_and_outcome():
    result = FileResult("/a.jpg", sample_record(), "processed")
    assert result.outcome == "processed"
    assert result.error is None


def test_progress_carries_counters():
    progress = ScanProgress(1, 2, 3, 4, "/a.jpg")
    assert (progress.found, progress.current) == (1, "/a.jpg")


def test_outcome_reports_cancellation():
    outcome = ScanOutcome(7, 1, 1, 0, 0, True)
    assert outcome.cancelled is True
    assert outcome.scan_id == 7
