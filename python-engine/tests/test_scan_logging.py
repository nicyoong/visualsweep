"""Verify structured logging output."""
import json
import logging

from scanner.logging_config import JsonFormatter, configure_logging


def test_formatter_emits_json_with_extra_fields():
    record = logging.LogRecord(
        "visualsweep.scanner", logging.WARNING, __file__, 1,
        "image_processing_failed", None, None,
    )
    record.path = "/a.jpg"
    record.error = "bad image"
    payload = json.loads(JsonFormatter().format(record))
    assert payload["level"] == "WARNING"
    assert payload["path"] == "/a.jpg"
    assert payload["error"] == "bad image"


def test_configure_logging_is_idempotent():
    first = configure_logging()
    second = configure_logging()
    assert first is second
    assert sum(isinstance(h.formatter, JsonFormatter) for h in first.handlers) == 1
