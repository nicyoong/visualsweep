"""Regression tests for the scan root and subfolder scope of duplicate results."""
from pathlib import Path

from PIL import Image
import pytest
from database import Database
from sidecar import Request
from sidecar.service import EngineService, _scope_records
from database.records import ImageRecord


def record(path: str) -> ImageRecord:
    return ImageRecord(
        path, 100, 1, "a" * 64, "b" * 16, 8, 8, "PNG", 1, 1, "hashed",
    )


def make_pair(root: Path, name: str) -> None:
    target = root / ("_img" + name)
    target.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (16, 16), (10, 20, 30)).save(target)
    (root / (target.name + "_copy.png")).write_bytes(target.read_bytes())


def test_records_outside_the_last_scan_root_are_excluded(tmp_path):
    other = tmp_path / "other"
    make_pair(other, "o.png")
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        service.dispatch(Request("o0", "start", {"root": str(other)}), lambda r: None)
        service._thread.join()
        target = tmp_path / "target"
        make_pair(target, "t.png")
        service.dispatch(Request("t0", "start", {"root": str(target)}), lambda r: None)
        service._thread.join()
        got: list = []
        service.dispatch(Request("d1", "duplicates", {"mode": "exact"}), lambda r: got.append(r.data))
    members = [m["path"] for group in got[0]["groups"] for m in group["members"]]
    assert all(str(target) in path for path in members)
    assert not any(str(other) in path for path in members)


def test_nested_files_follow_the_subfolder_setting(tmp_path):
    make_pair(tmp_path, "top.png")
    nested = tmp_path / "deep_sub"
    make_pair(nested, "deep.png")
    nested_members = lambda groups: [m["path"] for g in groups for m in g["members"] if m["path"].startswith(str(nested))]
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        service.dispatch(Request("s1", "start", {"root": str(tmp_path), "include_subdirectories": True}), lambda r: None)
        service._thread.join()
        on: list = []
        service.dispatch(Request("d1", "duplicates", {"mode": "exact"}), lambda r: on.append(r.data))
        assert nested_members(on[0]["groups"]), "with subfolders on the nested pair must be visible"

        service.dispatch(Request("s2", "start", {"root": str(tmp_path), "include_subdirectories": False}), lambda r: None)
        service._thread.join()
        off: list = []
        service.dispatch(Request("d2", "duplicates", {"mode": "exact"}), lambda r: off.append(r.data))
        assert nested_members(off[0]["groups"]) == [], "with subfolders off the nested pair must be hidden"
        top_members = [m["path"] for g in off[0]["groups"] for m in g["members"]]
        assert top_members, "the top level pair must still be reported"
        assert all(not m.startswith(str(nested)) for m in top_members)


def test_a_scan_root_never_leaks_into_a_siblings_prefix(tmp_path):
    pics = tmp_path / "pics"
    photos = tmp_path / "photos"
    make_pair(pics, "p.png")
    make_pair(photos, "h.png")
    scoped = _scope_records(
        [record(str(pics / "p.png")), record(str(photos / "h.png"))],
        str(pics),
        True,
    )
    assert [r.path for r in scoped] == [str(pics / "p.png")]


def test_no_scan_yet_keeps_the_full_library_visible(tmp_path):
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        got: list = []
        service.dispatch(Request("d0", "duplicates", {"mode": "exact"}), lambda r: got.append(r.data))
    assert got[0]["groups"] == []
    # Seeded records are returned unsuppressed until a scan fixes the scope.
    records = [record(str(tmp_path / "x.png")), record(str(tmp_path / "y.png"))]
    assert _scope_records(records, None, True) == records


def test_duplicate_results_are_idempotent_for_repeat_calls(tmp_path):
    make_pair(tmp_path, "a.png")
    with Database(tmp_path / "cache.db") as db:
        service = EngineService(db)
        service.dispatch(Request("s0", "start", {"root": str(tmp_path)}), lambda r: None)
        service._thread.join()
        first: list = []
        service.dispatch(Request("d1", "duplicates", {"mode": "exact"}), lambda r: first.append(r.data))
        second: list = []
        service.dispatch(Request("d2", "duplicates", {"mode": "exact"}), lambda r: second.append(r.data))
    assert first[0]["groups"] == second[0]["groups"]


@pytest.mark.known_gap(
    "_scope_records prefixes are case sensitive, so on a case insensitive "
    "filesystem a root whose case differs from the cached paths hides them; "
    "the comparison should follow the filesystem case rules"
)
def test_case_differing_root_hides_records_as_a_known_gap(tmp_path):
    records = [record(str(tmp_path / "Top.png"))]
    # Same casing as the records: everything under the root stays visible.
    assert _scope_records(records, str(tmp_path), True) == records
    # A root spelled with different casing does not match the record paths, so
    # the record is hidden. This pins the case sensitivity the engine relies on:
    # if a future filesystem or scan reports the root with different casing than
    # the cached paths, its results silently vanish.
    twin = _scope_records(records, str(tmp_path).upper() + "\\", True)
    assert twin == []
