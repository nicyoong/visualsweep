"""Warm the perceptual hash stack once so scan workers never pay first use."""
from __future__ import annotations

from PIL import Image


def warm_hashing() -> None:
    """Eagerly import the heavy hashing stack and run one throwaway phash.

    imagehash.phash imports numpy and scipy.fftpack lazily on first use.
    Doing that once on the main thread means scan pool workers never block
    on the first use import (which otherwise stalls the first scan batch).
    """
    import imagehash
    import numpy
    import scipy.fftpack  # noqa: F401  (the lazy import phash triggers)

    # One trivial phash fully initializes the native DCT path; keeping the
    # modules in sys.modules means no scan worker pays the first-use import.
    imagehash.phash(Image.new("L", (8, 8)), hash_size=8)
