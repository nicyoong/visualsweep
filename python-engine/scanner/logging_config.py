"""Structured JSON logging for the scanning engine."""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone

EXTRA_FIELDS = (
    "path", "error", "outcome", "scan_id", "found", "processed", "cached", "failed",
)


class JsonFormatter(logging.Formatter):
    """Render log records as single line JSON objects."""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "time": datetime.fromtimestamp(record.created, timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for field in EXTRA_FIELDS:
            if hasattr(record, field):
                payload[field] = getattr(record, field)
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload)


def configure_logging(level: int = logging.INFO) -> logging.Logger:
    """Attach one JSON handler and return the engine root logger."""
    logger = logging.getLogger("visualsweep")
    logger.setLevel(level)
    if not any(isinstance(handler.formatter, JsonFormatter) for handler in logger.handlers):
        handler = logging.StreamHandler()
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
    return logger
