"""Verify detection package exports."""
import detection

EXPECTED = (
    "DetectionConfig", "DuplicateGroup", "GroupMember", "HashIndex",
    "band_for", "build_group", "candidate_pairs", "detect_duplicates",
    "find_crop_candidates", "find_exact_duplicates", "find_visual_duplicates",
    "hash_to_int", "hamming_distance", "int_to_hash", "make_member",
    "region_hashes", "variant_hashes",
)


def test_public_api_is_exported():
    assert set(EXPECTED) <= set(detection.__all__)
    for name in EXPECTED:
        assert hasattr(detection, name), f"missing export: {name}"
