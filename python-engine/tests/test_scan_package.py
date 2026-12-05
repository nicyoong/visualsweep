"""Verify scanner package exports."""
import scanner

EXPECTED = (
    "FileResult", "HASH_ALGORITHM_VERSION", "SUPPORTED_EXTENSIONS",
    "ScanOutcome", "ScanProgress", "configure_logging", "discover_images",
    "image_signature", "needs_rescan", "process_image", "scan_directory",
    "sha256_file", "warm_hashing",
)


def test_public_api_is_exported():
    assert set(EXPECTED) <= set(scanner.__all__)
    for name in EXPECTED:
        assert hasattr(scanner, name), f"missing export: {name}"
