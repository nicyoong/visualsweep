"""Byte-distinct labeled dataset with duplicate ground truth."""
from pathlib import Path

from image_fixtures import brighten, make_scene, resize, save_image
from label_fixtures import LabeledFixture, LabeledImage


def build_grouping_fixture(root: Path) -> LabeledFixture:
    """Create byte-distinct variants of two scenes plus two unique scenes.

    Byte-distinct variants keep exact and visual categories from splitting a
    single source scene across two groups during precision and recall scoring.
    """
    source_a = make_scene(7)
    source_b = make_scene(99)
    specs = (
        ("a", "base", save_image(source_a, root / "a" / "base.png")),
        ("a", "resized", save_image(
            resize(source_a, (128, 128)), root / "a" / "resized.png")),
        ("a", "bright", save_image(
            brighten(source_a, 1.4), root / "a" / "bright.png")),
        ("a", "jpeg", save_image(
            source_a, root / "a" / "compressed.jpg", quality=85)),
        ("b", "base", save_image(source_b, root / "b" / "base.png")),
        ("b", "small", save_image(
            resize(source_b, (160, 160)), root / "b" / "small.png")),
        ("c", "unique", save_image(make_scene(31), root / "c" / "unique.png")),
        ("d", "unique", save_image(make_scene(55), root / "d" / "unique.png")),
    )
    return LabeledFixture(tuple(
        LabeledImage(path, source_id, transform)
        for source_id, transform, path in specs
    ))
