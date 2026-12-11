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


def test_folder_named_like_an_image_is_not_yielded(tmp_path):
    """A directory whose name ends in a supported extension is walked, not read."""
    make(tmp_path, "real.jpg")
    folder = tmp_path / "archive.jpg"
    folder.mkdir()
    make(folder, "inside.jpg")
    # With subfolders off the folder is pruned; only the top file remains.
    assert [path.name for path in discover_images(tmp_path, False)] == ["real.jpg"]
    # With subfolders on the folder is descended into; the folder name is not an image.
    found = {path.name for path in discover_images(tmp_path)}
    assert found == {"real.jpg", "inside.jpg"}


def test_deep_nesting_respects_the_subfolder_flag(tmp_path):
    make(tmp_path, "top.jpg")
    make(tmp_path / "a" / "b" / "c", "deep.jpg")
    assert [path.name for path in discover_images(tmp_path, False)] == ["top.jpg"]
    assert {path.name for path in discover_images(tmp_path)} == {"top.jpg", "deep.jpg"}


def test_extension_embedded_mid_name_is_not_treated_as_an_image(tmp_path):
    make(tmp_path, "archive.jpg.zip")
    make(tmp_path, "photo")
    assert list(discover_images(tmp_path)) == []


def test_batched_splits_and_flushes():
    # The helper yields fresh list objects; the reset after a full batch
    # must not mutate the list the caller already received.
    assert list(batched(iter(range(5)), 2)) == [[0, 1], [2, 3], [4]]
    # Collecting eagerly is the common caller pattern and must see each
    # batch unchanged.
    eager = list(batched(iter(range(4)), 2))
    assert eager == [[0, 1], [2, 3]]
