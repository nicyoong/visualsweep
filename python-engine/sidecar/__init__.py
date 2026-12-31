"""Structured JSON Lines command protocol for the VisualSweep sidecar."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

STATUS_OK = "ok"
STATUS_ERROR = "error"

EVENT_STARTED = "started"
EVENT_PROGRESS = "progress"
EVENT_COMPLETED = "completed"
EVENT_CANCELLED = "cancelled"
EVENT_RESULT = "result"
EVENT_ERROR = "error"


@dataclass(frozen=True)
class Request:
    id: str
    command: str
    params: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Response:
    request_id: str
    event: str
    status: str
    data: dict[str, Any] | None = None
    error: dict[str, Any] | None = None

    def __post_init__(self) -> None:
        if (self.data is None) == (self.error is None):
            raise ValueError("response must carry exactly one of data or error")


def decode_request(line: str) -> Request:
    payload = json.loads(line)
    if not isinstance(payload, dict):
        raise ValueError(f"request payload must be a JSON object, got {type(payload).__name__}")
    return Request(payload["id"], payload["command"], payload.get("params", {}))


def encode_response(response: Response) -> str:
    payload = {
        "request_id": response.request_id,
        "event": response.event,
        "status": response.status,
        "data" if response.data is not None else "error": (
            response.data if response.data is not None else response.error
        ),
    }
    return json.dumps(payload, separators=(",", ":"))


def ok(request_id: str, event: str, data: dict[str, Any]) -> Response:
    return Response(request_id, event, STATUS_OK, data=data)


def fail(request_id: str, event: str, code: str, message: str) -> Response:
    return Response(request_id, event, STATUS_ERROR, error={"code": code, "message": message})
