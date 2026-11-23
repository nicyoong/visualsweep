# Duplicate detection

## Categories

Category 1 is exact duplicates. Two records match when their SHA-256 digests are equal. This is byte level identity.

Category 2 is visual duplicates. Matching uses the 64 bit perceptual hash and Hamming distance.

Category 3 is crop aware candidates. It is disabled unless `DetectionConfig(crop_enabled=True)` is passed. It returns candidates only, never a claim of certainty.

## Threshold bands

| Distance | Band | Default behaviour |
| --- | --- | --- |
| 0 | identical | Included |
| 1 to 5 | strong | Included |
| 6 to 10 | review | Included but lower confidence |
| above 10 | excluded | Never returned |

`strong_max`, `review_max` and `include_review` are configurable. Hamming distance counts differing bits. It is not a percentage of visual similarity and must not be presented as one to users.

## Candidate retrieval

A BK tree indexes 64 bit perceptual hashes under Hamming distance. Each record queries the tree for hashes inside the review radius, so the engine does not compare every image against every other image. Results are deduplicated and each pair is emitted once in deterministic path order.

The BK tree prunes well for small radii. At radius 10 over 64 bit hashes the pruning becomes weaker because many branches satisfy the triangle inequality bound. For collections in the hundreds of thousands, add a multi block or locality sensitive index before increasing the radius further.

## Grouping and consistency

Groups are built from a deterministic seed order. Every candidate must be within the review radius of every existing group member when `consistency="all"`, which is the default. This prevents unbounded transitive chaining where A resembles B and B resembles C but A does not resemble C.

`consistency="representative"` only checks the group seed. It is faster and produces wider groups, but it can chain. Use it only when that behaviour is acceptable.

Each record is assigned to at most one group. Exact groups are formed first, then visual groups from the remaining records, then crop candidates if enabled.

The suggested keeper is the highest resolution member, then the largest file, then the lexicographically smallest path. This is a suggestion only. Recoverable storage is the sum of all other member sizes.

## Crop mode limitations

Region hashes are computed from two centered crops at 50 percent and 80 percent of each side. A candidate is reported when any stored hash variant is within `crop_max_distance` of any other variant. This can find some centered crops and reframings.

It cannot find arbitrary crops, off center crops, rotated images, heavy occlusion, mirrored images, large scale changes or images with different aspect ratios. It is an experiment, not a general crop detector. Region hashing also reopens each file, so the mode is I/O bound.

## Performance

Perceptual hashes are computed once by the scanner and cached in SQLite. Detection itself keeps only record metadata and hash integers in memory, not decoded images. Exact grouping is linear in the number of records. Visual retrieval is sub quadratic in typical collections through the BK tree, with a worst case that approaches all pairs comparisons when hashes are dense. Crop mode adds one file decode per record.

There is no automatic delete or quarantine action anywhere in this engine. All results are advisory.
