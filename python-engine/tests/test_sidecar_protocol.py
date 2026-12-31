"""Verify the structured JSON Lines command protocol."""
import json

import pytest

from sidecar import Request, Response, decode_request, encode_response, fail, ok


def test_response_must_carry_one_payload():
    with pytest.raises(ValueError):
        Response("r1", "started", "ok")
    with pytest.raises(ValueError):
        Response("r1", "started", "ok", data={"a": 1}, error={"b": 2})
    assert Response("r1", "started", "ok", data={}).data == {}


def test_decode_request_reads_fields_and_defaults_params():
    request = decode_request(json.dumps({"id": "r9", "command": "start", "params": {"root": "x"}}))
    assert request == Request("r9", "start", {"root": "x"})
    missing = decode_request(json.dumps({"id": "r1", "command": "stats"}))
    assert missing.params == {}


def test_decode_request_rejects_non_object_payloads():
    # M-04: a line that is valid JSON but not an object (a list, a number,
    # a string) must raise ValueError so run_lines can emit a structured
    # error instead of crashing on a KeyError or TypeError.
    for value in ([1, 2, 3], 42, "a string", True, None):
        with pytest.raises(ValueError):
            decode_request(json.dumps(value))


def test_encode_response_round_trips_success_and_failure():
    assert json.loads(encode_response(ok("r1", "started", {"scan_id": 42}))) == {
        "request_id": "r1", "event": "started", "status": "ok", "data": {"scan_id": 42},
    }
    assert json.loads(encode_response(fail("r2", "error", "invalid_root", "not a directory"))) == {
        "request_id": "r2", "event": "error", "status": "error",
        "error": {"code": "invalid_root", "message": "not a directory"},
    }


def test_encode_response_is_a_single_line():
    line = encode_response(ok("r3", "progress", {"found": 2}))
    assert "\n" not in line and "\r" not in line
