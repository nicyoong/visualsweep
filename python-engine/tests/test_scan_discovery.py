"""Verify lazy image discovery."""
from scanner.discovery import batched, discover_images


def make(root, name, content=b"data"):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return path


def test_discovers_supported_extensions(tmp_path):
    for name in ("a.jpg", "b.PNG", "c.webp", "d.bmp", "e.tiff", "f.jpeg"):
        make(tmp_path, name)
    make(tmp_path, "notes.txt")
    make(tmp_path, "anim.gif")
    found = {path.name.lower() for path in discover_images(tmp_path)}
    assert found == {"a.jpg", "b.png", "c.webp", "d.bmp", "e.tiff", "f.jpeg"}


def test_subdirectory_toggle(tmp_path):
    make(tmp_path, "root.jpg")
    make(tmp_path / "sub", "nested.png")
    assert len(list(discover_images(tmp_path))) == 2
    assert [path.name for path in discover_images(tmp_path, False)] == ["root.jpg"]


def test_empty_and_non_image_files_are_skipped(tmp_path):
    make(tmp_path, "empty.jpg", b"")
    make(tmp_path, "text.txt")
    assert list(discover_images(tmp_path)) == []


def test_missing_root_yields_nothing(tmp_path):
    assert list(discover_images(tmp_path / "missing")) == []


def test_batched_splits_and_flushes():
    assert list(batched(iter(range(5)), 2)) == [[0, 1], [2, 3], [4]]
