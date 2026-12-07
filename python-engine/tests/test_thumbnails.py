"""Verify the application managed thumbnail generator."""
from __future__ import annotations

import os

from PIL import Image, ImageDraw

from thumbnails import ThumbnailItem, generate_thumbnails, thumbnail_key
from tests.image_fixtures import make_scene, save_image


def _scene_image(size, seed=3):
    image = make_scene(seed, size)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, size[0] // 3, size[1] // 3), fill=(200, 30, 30))
    return image


def test_generates_jpeg_from_all_supported_formats(tmp_path):
    extensions = [".jpg", ".png", ".webp", ".bmp", ".tiff"]
    sources = []
    for index, ext in enumerate(extensions):
        source = tmp_path / f"src{index}{ext}"
        save_image(_scene_image((400, 300), index), source)
        sources.append(str(source))

    results = generate_thumbnails([ThumbnailItem(p, 200, 200) for p in sources], tmp_path / "thumbs")
    by_ext = {ext: r for r, ext in zip(results, extensions)}
    for ext, result in by_ext.items():
        assert result.status in ("generated", "cached"), ext
        with Image.open(result.file) as produced:
            assert produced.format == "JPEG", ext
            assert produced.size[0] <= 200 and produced.size[1] <= 200


def test_wide_image_keeps_its_aspect_ratio(tmp_path):
    source = save_image(_scene_image((600, 100)), tmp_path / "wide.png")
    [result] = generate_thumbnails([ThumbnailItem(str(source), 256, 256)], tmp_path / "thumbs")
    with Image.open(result.file) as produced:
        width, height = produced.size
        assert width > height, "a wide source must produce a wide thumbnail"
        assert abs((width / height) - (600 / 100)) < 0.35


def test_exif_orientation_is_corrected_before_sizing(tmp_path):
    portrait = _scene_image((300, 600))
    # Save a rotated capture: the raw pixels are landscape but EXIF says portrait.
    image = Image.frombytes("RGB", (600, 300), portrait.tobytes())
    exif = image.getexif()
    exif[274] = 8  # orientation: rotated 90 CW
    source = save_image(image, tmp_path / "shot.jpg", exif=exif)

    [result] = generate_thumbnails([ThumbnailItem(str(source), 256, 256)], tmp_path / "thumbs")
    with Image.open(result.file) as produced:
        # The upright portrait must be taller than it is wide.
        assert produced.size[1] >= produced.size[0]


def test_unchanged_source_is_not_regenerated(tmp_path):
    source = save_image(_scene_image((400, 300)), tmp_path / "a.jpg")
    storage = tmp_path / "thumbs"
    items = [ThumbnailItem(str(source), 256, 256)]
    first = generate_thumbnails(items, storage)[0]
    stamp = os.stat(first.file).st_mtime_ns
    second = generate_thumbnails(items, storage)[0]
    assert second.status == "cached"
    assert second.file == first.file
    assert os.stat(second.file).st_mtime_ns == stamp, "a cache hit must not rewrite the file"


def test_missing_source_reports_missing_without_crashing(tmp_path):
    [result] = generate_thumbnails([ThumbnailItem(str(tmp_path / "nope.png"), 128, 128)], tmp_path / "thumbs")
    assert result.status == "missing"
    assert result.file is None


def test_corrupt_source_reports_corrupt_without_crashing(tmp_path):
    bad = tmp_path / "broken.jpg"
    bad.write_bytes(b"\xff\xd8\xff not really a jpeg")
    [result] = generate_thumbnails([ThumbnailItem(str(bad), 128, 128)], tmp_path / "thumbs")
    assert result.status == "corrupt"
    assert result.file is None


def test_keys_are_content_addressed(tmp_path):
    source = save_image(_scene_image((400, 300)), tmp_path / "a.jpg")
    item = ThumbnailItem(str(source), 256, 256)
    assert thumbnail_key(item) == thumbnail_key(ThumbnailItem(str(source), 256, 256))
    # A different target box produces a different key.
    assert thumbnail_key(item) != thumbnail_key(ThumbnailItem(str(source), 128, 128))


def test_many_items_generate_in_parallel(tmp_path):
    paths = [
        str(save_image(_scene_image((300, 300), i), tmp_path / f"i{i}.jpg")) for i in range(40)
    ]
    seen: list[str] = []
    results = generate_thumbnails(
        [ThumbnailItem(p, 96, 96) for p in paths],
        tmp_path / "thumbs",
        max_workers=8,
        progress=lambda r: seen.append(r.status),
    )
    assert len(results) == 40
    assert all(r.status == "generated" for r in results)
    assert len(seen) == 40
