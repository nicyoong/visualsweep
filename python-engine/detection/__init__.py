"""Duplicate detection for VisualSweep."""
from .candidates import candidate_pairs
from .crop import find_crop_candidates, region_hashes, variant_hashes
from .exact import find_exact_duplicates
from .index import HashIndex
from .metrics import DetectionConfig, band_for, hash_to_int, hamming_distance, int_to_hash
from .results import DuplicateGroup, GroupMember, build_group, make_member
from .service import detect_duplicates
from .visual import find_visual_duplicates

__all__ = [
    "DetectionConfig",
    "DuplicateGroup",
    "GroupMember",
    "HashIndex",
    "band_for",
    "build_group",
    "candidate_pairs",
    "detect_duplicates",
    "find_crop_candidates",
    "find_exact_duplicates",
    "find_visual_duplicates",
    "hash_to_int",
    "hamming_distance",
    "int_to_hash",
    "make_member",
    "region_hashes",
    "variant_hashes",
]
