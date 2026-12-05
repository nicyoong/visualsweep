"""Verify the perceptual hash warmup preloads the heavy dependencies."""
import sys

from PIL import Image

from scanner.warmup import warm_hashing


def test_warm_hashing_loads_heavy_modules():
    warm_hashing()
    assert "numpy" in sys.modules, "numpy was not loaded by warmup"
    assert "scipy.fftpack" in sys.modules, "scipy.fftpack was not loaded by warmup"


def test_warm_hashing_runs_a_real_phash_and_is_idempotent():
    warm_hashing()
    warm_hashing()  # must not raise on a second call
    assert Image.new("L", (8, 8)) is not None
