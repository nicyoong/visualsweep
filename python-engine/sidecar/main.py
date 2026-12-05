"""Command line entry point that reads JSON Lines requests from stdin."""
from __future__ import annotations

import argparse
import sys
import threading
from collections.abc import Iterable
from pathlib import Path

from database import Database
from scanner.warmup import warm_hashing
from sidecar import decode_request, encode_response
from sidecar.service import EngineService


def make_emitter(stream, lock: threading.Lock | None = None):
    """Return a callable that writes encoded responses to a stream atomically."""
    guard = lock or threading.Lock()

    def emit(response) -> None:
        with guard:
            stream.write(encode_response(response) + "\n")
            stream.flush()

    return emit


def run_lines(service: EngineService, lines: Iterable[str], emit) -> None:
    """Dispatch every non blank request line over an explicit iterator."""
    for raw in lines:
        if raw.strip():
            service.dispatch(decode_request(raw), emit)


def wait_idle(service: EngineService) -> None:
    """Block until any background scan thread has finished."""
    if service._thread is not None:
        service._thread.join()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="VisualSweep sidecar")
    parser.add_argument("--db", default="cache.db", help="path to the SQLite cache")
    args = parser.parse_args(argv)
    warm_hashing()  # load numpy/scipy once so scan workers never pay it
    service = EngineService(Database(Path(args.db)))
    run_lines(service, iter(sys.stdin), make_emitter(sys.stdout))
    wait_idle(service)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
