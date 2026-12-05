"""File discovery, hashing and scanning for VisualSweep."""
from .discovery import SUPPORTED_EXTENSIONS, discover_images
from .engine import scan_directory
from .hashing import image_signature, sha256_file
from .logging_config import configure_logging
from .models import FileResult, ScanOutcome, ScanProgress
from .processing import HASH_ALGORITHM_VERSION, needs_rescan, process_image
from .warmup import warm_hashing

__all__ = [
    "FileResult",
    "HASH_ALGORITHM_VERSION",
    "SUPPORTED_EXTENSIONS",
    "ScanOutcome",
    "ScanProgress",
    "configure_logging",
    "discover_images",
    "image_signature",
    "needs_rescan",
    "process_image",
    "scan_directory",
    "sha256_file",
    "warm_hashing",
]
