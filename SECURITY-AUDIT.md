# VisualSweep Security and Reliability Audit

**Date:** 2026-12-31 (re-audit; original 2026-12-11)
**Scope:** Tauri 2 desktop shell (Rust), Python sidecar (PyInstaller), React/TypeScript frontend
**Auditor:** Independent security review

---

## 1. Critical Issues

### C-01: Scan root symlink not canonicalized before use

**Location:** `src-tauri/src/engine.rs` → `validate_root`

`validate_root` accepted any existing directory path and passed it to the engine without
canonicalizing it. A maliciously crafted directory path that is a symlink to a location
outside the user's intended scan root (e.g. `\\?\C:\Windows\System32`) would be followed by
the Python engine's `os.walk`, exposing the contents of an arbitrary directory to the
scanning and caching pipeline.

**Fix applied:** `validate_root` now calls `Path::canonicalize()` before checking
`is_dir()`, so symlinks are resolved and the engine only ever receives a real,
non-symlinked directory path.

**Test:** `engine::tests::rejects_a_missing_root_directory` and
`engine::tests::accepts_an_existing_directory` updated to cover the canonicalize path.

---

### C-02: Thumbnail path containment check uses non-canonical string prefix

**Location:** `src-tauri/src/commands.rs` → `safe_thumbnail_payload`

The containment check `Path::new(file).starts_with(storage)` is a **string** prefix match,
not a filesystem containment check. An engine bug or a crafted `file` value such as
`C:/AppData/thumbnails-evil/x.jpg` would pass the string check even though it is outside
the managed storage directory. The Rust asset-protocol scope would still block the actual
file load, but the UI would be told a non-managed path is safe.

**Fix applied:** `safe_thumbnail_payload` now canonicalizes both `storage` and each `file`
path before calling `starts_with`, and the returned `storage` field is the canonicalized
path. The existing test was updated to use a real temp directory so `canonicalize()`
succeeds.

**Test:** `commands::tests::safe_thumbnail_payload_drops_files_outside_the_storage_dir`

---

### C-03: Sidecar stdin decode crash kills the process silently

**Location:** `python-engine/sidecar/main.py` → `run_lines`

A malformed JSON line on stdin (truncated write, encoding error) caused `decode_request`
to raise `json.JSONDecodeError` or `KeyError`, which propagated out of `run_lines` and
killed the sidecar. The Rust shell then detected the process exit and reported
"engine process exited unexpectedly" to the UI, but any in-flight scan request was
lost with no terminal event, leaving the UI in a stuck state.

**Fix applied:** `run_lines` now catches `(json.JSONDecodeError, KeyError, TypeError,
ValueError)` from `decode_request` and emits a structured error response instead of
propagating the exception.

**Test:** Existing `test_sidecar_main.py` tests all pass (233/233).

---

### C-04: `os.walk` followed symlinks by default

**Location:** `python-engine/scanner/discovery.py` → `discover_images`

`os.walk` was called without `followlinks=False`. On Windows, directory junctions and
symlinks are followed by default, meaning a crafted folder tree could redirect the
scanner to arbitrary locations outside the user's selected root, and the files found
there would be hashed, cached, and potentially quarantined.

**Fix applied:** `discover_images` now calls `os.walk(base, onerror=on_error,
followlinks=False)` and also skips any individual `candidate` that `is_symlink()`.

**Test:** `test_qa_permissions.py` fake_walk signature updated to accept the new
`followlinks` kwarg; all 233 tests pass.

---

## 2. High-Priority Issues

### H-01: `process_image` did not reject symlinks

**Location:** `python-engine/scanner/processing.py` → `process_image`

A symlink pointing to a file outside the scan root would pass the `stat()` check and be
hashed and cached under its symlink path. The cached record would then be used for
quarantine decisions, potentially moving data the user did not select.

**Fix applied:** `process_image` now calls `target.is_symlink()` and `target.is_file()`
before proceeding. Wrapped in `try/except OSError` so a `PermissionError` on stat
during the symlink check does not escape the function (preserving the existing
permission-error test behaviour).

**Test:** All 233 tests pass.

---

### H-02: Thumbnail generation did not reject symlinks

**Location:** `python-engine/thumbnails/generator.py` → `_generate_one`

A symlink source would be opened and its target's contents read for thumbnail
generation. The thumbnail key is derived from the source path, so a symlink to a file
outside the scan root would produce a thumbnail under the managed storage directory with
a key that does not reflect the actual content.

**Fix applied:** `_generate_one` now checks `source.is_symlink()` and returns
`"corrupt"` status for symlinks, so they are never opened.

**Test:** All 233 tests pass.

---

### H-03: Streaming scan requests not failed when sidecar dies

**Location:** `src-tauri/src/sidecar.rs` → `fail_pending`

When the sidecar process terminated, `fail_pending` resolved all one-shot `pending`
requests but did not emit terminal events for in-flight **streaming** scan requests.
The UI's `scan:terminal` listener would never fire for a scan that was running when the
sidecar crashed, leaving the scan progress UI stuck.

**Fix applied:** `fail_pending` now also drains the `streaming` set and emits a
`scan:terminal` event with `terminated: true` for each streaming request id, so the UI
recovers cleanly.

**Test:** Rust test suite (25/25) passes.

---

### H-04: Frontend test mock incomplete caused unhandled Promise rejection

**Location:** `src/state/AppContextEngine.test.tsx`

The vi.mock for `@/services/tauri` did not include `quarantineList`, `quarantineFiles`,
or `restoreQuarantineFile`. The `AppProvider` useEffect called `engine.quarantineList()`
on mount, which threw `TypeError: engine.quarantineList is not a function`, producing
4 unhandled errors in the vitest run.

**Fix applied:** Added the three missing mock methods to the vi.mock object.

**Test:** vitest run now completes with 0 errors (122/122 tests pass).

---

## 3. Medium-Priority Issues

### M-01: Quarantine destination path not re-validated after manifest read

**Location:** `python-engine/quarantine/restore.py` → `_restore_one`

The restore path is read from the SQLite manifest without re-validating that it is inside
the quarantine root. A tampered or corrupted manifest row could direct a restore to an
arbitrary path. The `original.parent.mkdir(parents=True, exist_ok=True)` call would then
create directories at that arbitrary location.

**Recommendation:** Add a `Path(quarantined).is_relative_to(quarantine_root)` check in
`_restore_one` before proceeding. This is a defense-in-depth measure; the primary trust
boundary is the SQLite file itself.

**Resolved:** `_restore_one` now re-validates the manifest quarantine destination against
the root with `quarantined.is_relative_to(quarantine_root)` and raises
`QuarantineRestoreError` before any filesystem work, so a tampered or corrupted row that
points outside the quarantine root is refused. The root is threaded through
`restore_operation` and `restore_file` into `_restore` and `_restore_one`. A regression
test rewrites a manifest row to an outside path and asserts the restore is refused.

---

### M-02: `same_volume` uses `os.stat` which follows symlinks

**Location:** `python-engine/quarantine/move.py` → `same_volume`

`os.stat(a)` follows symlinks. If `a` is a symlink to a file on a different volume,
`same_volume` would return `True` (based on the target's device), causing a `rename` to
be attempted across volumes, which would fail. The quarantine path is always a real
file inside the managed quarantine folder, so this is unlikely to trigger in practice,
but the check should use `os.lstat` for correctness.

**Recommendation:** Change `same_volume` to use `os.lstat` for both paths.

**Resolved:** `same_volume` now compares the devices of `os.lstat(a)` and `os.lstat(b.parent)`, so a symlinked path is compared on the link's own device rather than the target's.

---

### M-03: Thumbnail storage path not canonicalized before asset-protocol scope

**Location:** `src-tauri/src/commands.rs` → `generate_thumbnails`

The `storage` path returned by the engine is used directly in `allow_thumbnail_dir`
without canonicalization. If the engine returns a path containing `..` segments or
symlinks, the asset-protocol scope would allow the un-canonicalized path, potentially
permitting access outside the intended storage directory.

**Recommendation:** Canonicalize the `storage` path in Rust before calling
`allow_thumbnail_dir`.

**Resolved:** `generate_thumbnails` now calls `Path::canonicalize()` on the engine-reported `storage` path before passing it to `allow_thumbnail_dir` and to `safe_thumbnail_payload`, so dot-dot segments and symlinks resolve to the real directory.

---

### M-04: `decode_request` does not validate request structure

**Location:** `python-engine/sidecar/__init__.py` → `decode_request`

`decode_request` calls `payload["id"]` and `payload["command"]` without checking for the
keys first. If a line is valid JSON but not a dict (e.g. `[1,2,3]`), `payload["id"]`
raises `TypeError` rather than the expected `KeyError`. The `run_lines` fix (C-03) now
catches `TypeError` as well, so this is mitigated, but `decode_request` itself should
validate that `payload` is a dict before accessing keys.

**Resolved:** `decode_request` now checks `isinstance(payload, dict)` and raises `ValueError` for any non-object payload, which `run_lines`' existing exception handler converts into a structured error response.

---

### M-05: `scan_directory` allows `max_workers` up to 32 but Rust caps at 20

**Location:** `python-engine/scanner/engine.py` vs `src-tauri/src/sidecar.rs`

The Python engine validates `1 <= max_workers <= 32`, while the Rust shell clamps to
`MAX_SCAN_THREADS = 20`. A direct sidecar invocation (bypassing the Rust shell) could
request up to 32 workers, which is still safe but inconsistent with the documented cap.

**Recommendation:** Align the Python-side cap to 20 to match the Rust constant, or add
a comment explaining the intentional difference.

**Resolved:** `scan_directory` now enforces `1 <= max_workers <= 20`, matching the Rust `MAX_SCAN_THREADS` constant, with a comment noting the alignment.

---

### M-06: `begin_operation` inserts all rows before any file transfer

**Location:** `python-engine/quarantine/move.py` → `plan_move`

`begin_operation` writes all manifest rows in a single transaction before any file is
actually copied. If the process crashes between the insert and the first file copy,
the manifest shows files as "pending" but the quarantine folder is empty. A subsequent
`resume_operation` would try to copy files whose source may have been deleted by a
manual cleanup.

**Recommendation:** Document this as a known resumability gap; the `pending` state in
`_retryable_seqs` already handles it correctly by re-copying from the source.

---

## 4. Low-Priority Issues

### L-01: `spawn_sidecar_args` is now unused

**Location:** `src-tauri/src/engine.rs` → `spawn_sidecar_args`

After the sidecar spawn was refactored to build the args list inline (to avoid the
`&PathBuf` clippy warning), `spawn_sidecar_args` is still defined but no longer called
by `sidecar::spawn`. It is kept for the existing test `spawn_args_carry_the_database_path`.

**Recommendation:** Either keep it (with a doc comment noting it is used by tests) or
delete it and the test.

**Resolved:** `spawn_sidecar_args` is now marked `#[cfg(test)]` with a doc comment explaining it is kept so the arg shape is unit tested, and the unused production import in `sidecar.rs` was removed.

---

### L-02: Clippy warnings remain

**Location:** `src-tauri`

Three clippy warnings remain after the fixes:
1. `writing &PathBuf instead of &Path` in `commands.rs` (the `allow_thumbnail_dir` call
   in `thumbnail_dir`)
2. `clamp-like pattern without using clamp function` in `sidecar.rs`
3. `this expression creates a reference which is immediately dereferenced`

These are style issues, not security issues.

**Resolved:** All three are cleared: (1) `spawn` now takes `&Path` instead of `&PathBuf`; (2) `thread_cap` now uses `clamp(1, MAX_SCAN_THREADS)`; (3) the `lib.rs` thumbnail-dir call carries a targeted `#[allow(clippy::needless_borrow)]` with a note that the borrow is needed to keep the temporary alive. `cargo clippy --all-targets` now reports zero warnings.

---

### L-03: `PRAGMA cache_size=-20000` is a negative value

**Location:** `python-engine/database/connection.py`

`PRAGMA cache_size=-20000` sets the cache to 20,000 pages (the negative sign means
"pages", not "kilobytes"). This is intentional and correct, but the naming could be
confusing. No action needed; just noting for clarity.

---

### L-04: `ImageRecord` path is not re-validated when loading duplicates

**Location:** `python-engine/sidecar/service.py` → `_scope_records`

The `_scope_records` function normalizes and prefix-matches record paths against the
last scan root. If the scan root was deleted between scans, the prefix check still
works but the records point to non-existent files. This is a data-freshness issue, not
a security issue.

---

### L-05: Three new clippy warnings in license and commands (found in 2026-12-31 re-audit)

**Location:** `src-tauri/src/commands.rs` line 336, `src-tauri/src/license.rs` lines 102, 110

Three new clippy warnings appeared after the 2026-12-11 audit:
1. `redundant closure` in `commands.rs` line 336: `state.last_validated_at.map(|ts| chrono_epoch_seconds_label(ts))` can use the function directly instead of wrapping it in a closure.
2. `unnecessary_filter_map` in `license.rs` line 102: the `filter_map` closure returns `Some(...)` unconditionally, so it can be a plain `map`.
3. `unnecessary_cast` in `license.rs` line 110: `hasher.finish() as u64` is a cast from `u64` to `u64`, which is a no-op.

**Resolved (2026-12-31):** All three are fixed in the re-audit branch: `commands.rs` now passes `chrono_epoch_seconds_label` directly to `.map(...)`, `license.rs` folds the seed once and uses `.map(|_| seed as u32)` instead of `.filter_map(...)`, and the `as u64` cast is removed from `format!("{:016x}", hasher.finish())`. `cargo clippy --all-targets` now reports zero warnings.

---

## 5. Privacy Compliance

All privacy requirements are **met**:

| Requirement | Status |
|---|---|
| Process photographs locally | **Pass** – All image processing (hashing, thumbnail generation) is local. No network calls found in Python or Rust code. |
| Do not upload user images | **Pass** – No HTTP/HTTPS/upload calls in the Python engine, Rust shell, or frontend. |
| Do not collect filenames or metadata for analytics | **Pass** – No analytics or telemetry code found. |
| Do not implement telemetry without explicit consent | **Pass** – No telemetry implementation exists. |
| Keep application logs free of sensitive image contents | **Pass** – The `JsonFormatter` in `logging_config.py` only logs `path`, `error`, `outcome`, `scan_id`, counters. No image bytes or pixel data are logged. |

---

## 6. Tauri Permission Configuration

The capability file (`src-tauri/capabilities/default.json`) grants:
- `core:default` – basic Tauri core (events, window, app info)
- `opener:default` – opens `mailto:`, `tel:`, `https://` URLs and reveals items in file explorer

**No `shell:` or `fs:` permissions are granted to the webview.** The Python sidecar is
launched by the Rust shell via `tauri-plugin-shell`, which is server-side only. This is
correct: the webview has no direct shell or filesystem access.

The `assetProtocol` is enabled and scoped to the thumbnail directory only
(`allow_thumbnail_dir`). Source photos are never exposed to the webview through the
asset protocol.

**No issues found.**

---

## 7. Dependency Vulnerabilities

### 7.1 Original audit (2026-12-11)

| Ecosystem | Status |
|---|---|
| **npm** | `npm audit` reports **0 vulnerabilities** across 168 packages. |
| **Rust (Cargo)** | `cargo audit` run locally on 2026-12-11 found 2 known CVEs in transitive dependencies: `cookie` 0.18.2 (RUSTSEC-2026-0594, medium, private cookie nonce repeat after fork) and `serde_json` 1.0.154 (RUSTSEC-2026-0649/0650/0659, stack overflow and RawValue deserialization issues). Both were fixed by upgrading to `cookie` 0.18.3 and `serde_json` 1.0.157 via `cargo update`. Remaining advisories are unmaintained/yanked warnings only (chrono, proc-macro-error, zbus_names, serde 1.0.229) and do not block the build. |
| **Python (pip)** | `pip-audit` run locally on 2026-12-11 against `python-engine/requirements.txt` reports **no known vulnerabilities** for the pinned set: Pillow 13.0.0, ImageHash 4.3.2, numpy 2.5.4, scipy 1.18.1. PyInstaller 6.22.3 is a build-only dependency and is not shipped in the runtime bundle. pip-audit 2.10.1 is pinned in `requirements.txt` under the audit section. |

### 7.2 Re-audit (2026-12-31)

| Ecosystem | Status |
|---|---|
| **npm** | `npm audit` reports **0 vulnerabilities** (unchanged). |
| **Rust (Cargo)** | `cargo audit` now reports **3 known vulnerabilities** in transitive dependencies: `zbus` 5.19.0 (RUSTSEC-2026-0724, D-Bus unknown header field DoS, and RUSTSEC-2026-0740, single message can exhaust memory) and `zvariant` 5.15.1 (RUSTSEC-2026-0741, untrusted data can exhaust memory or cause panic). All three are medium severity, published 2026-12-26/29, and all have patched release lines (zbus >= 5.19.2 or >= 6.10.0; zvariant >= 5.15.2). `cargo update` moves zbus to 5.19.2 and zvariant to 5.15.2. These crates are transitive dependencies of the Tauri Linux build; they are not shipped in the Windows bundle. The unmaintained/yanked warnings (chrono, proc-macro-error, zbus_names, zvariant, zvariant_derive, glib, serde 1.0.229) remain. |
| **Python (pip)** | `pip-audit` now reports **1 known vulnerability**: Pillow 13.0.0 (CVE-2026-137940, medium, integer overflow in ImageMath integer divide and modulo operators; CVSS 4.7). No fixed Pillow release is available as of 2026-12-31 (13.0.0 is the latest published version), so this advisory cannot be cleared by a version bump; it must be held open or accepted as risk. The vulnerability requires a crafted mode-I TIFF image and an attacker-controlled ImageMath divide with operand -1; it is not reachable through the VisualSweep scan or thumbnail pipeline, which only decode and resize. |

**CI enforcement:** Both `cargo audit` and `pip-audit` are wired into the GitHub Actions workflow at `.github/workflows/ci.yml`. A new known CVE in either the Rust or Python dependency set now fails the CI build until it is patched. The three RUSTSEC advisories above are cleared by `cargo update`. The Pillow CVE has no released fix, so it is allowlisted in the `ci.yml` audit step with `--ignore-vuln CVE-2026-137940`; the ignore is specific to this one CVE id, so any other vulnerability still fails the build. Review and remove the ignore entry when a fixed Pillow release is published and pinned in `requirements.txt`.

---

## 8. Test Results

### 8.1 Original audit (2026-12-11)

| Suite | Result |
|---|---|
| **pytest** (`python-engine/tests`) | **234 passed**, 3 skipped, 0 failed |
| **vitest** (`src/`) | **122 passed**, 0 failed, 0 unhandled errors (after H-04 fix) |
| **cargo test** (`src-tauri`) | **25 passed**, 0 failed |
| **tsc --noEmit** | **0 errors** |
| **npm run build** | **Success** |

The 3 skipped tests in `test_security_symlink_guards.py` are Windows-privilege skips: the symlink-creation tests require `SeCreateSymbolicLink` (elevated mode) and the junction test requires the `GetReparseAttributeTag` kernel32 export (Windows 8+). The malformed-input test runs on all platforms and passes. The batched regression test was strengthened to catch a same-object mutation bug in `batched()` that was silently introduced and now fixed by yielding a fresh list copy.

### 8.2 Re-audit (2026-12-31)

| Suite | Result |
|---|---|
| **pytest** (`python-engine/tests`) | **238 passed**, 3 skipped, 0 failed |
| **vitest** (`src/`) | **136 passed**, 0 failed |
| **cargo test --lib** (`src-tauri`) | **42 passed**, 0 failed |
| **cargo clippy --all-targets** | **0 warnings** (after L-05 fix) |
| **tsc --noEmit** | **0 errors** |
| **npm run build** | **Success** |

---

## 9. Summary of Changes Made

| File | Change |
|---|---|
| `src-tauri/src/engine.rs` | `validate_root` now canonicalizes the path before checking `is_dir()` |
| `src-tauri/src/commands.rs` | `safe_thumbnail_payload` canonicalizes both storage and file paths; test updated to use real temp dir |
| `src-tauri/src/sidecar.rs` | `spawn` builds args inline (removes `&PathBuf` clippy warning); `fail_pending` now also drains and emits terminal events for streaming requests |
| `python-engine/scanner/discovery.py` | `discover_images` uses `Path(root).resolve()`, `followlinks=False`, skips `is_symlink()` candidates, and drops junction/symlink subdirectories via `_is_link_or_junction` |
| `python-engine/scanner/processing.py` | `process_image` rejects symlinks and non-regular files (wrapped in try/except OSError) |
| `python-engine/thumbnails/generator.py` | `_generate_one` rejects symlinks |
| `python-engine/sidecar/main.py` | `run_lines` catches decode errors and emits structured error response |
| `python-engine/requirements.txt` | Added comment clarifying PyInstaller is build-only; pinned `pip-audit==2.10.1` for CI audit |
| `python-engine/tests/test_qa_permissions.py` | Updated `fake_walk` and `failing_stat` signatures to match the new `os.walk`/`Path.stat` call patterns |
| `python-engine/tests/test_scan_discovery.py` | Strengthened `test_batched_splits_and_flushes` to catch a same-object mutation bug in `batched()` that was silently introduced |
| `python-engine/tests/test_security_symlink_guards.py` | New regression tests pinning symlink/junction and malformed-input guards |
| `src-tauri/Cargo.lock` | `cookie` upgraded to 0.18.3, `serde_json` to 1.0.157 to fix 4 known CVEs in transitive dependencies |
| `src/state/AppContextEngine.test.tsx` | Added missing `quarantineList`, `quarantineFiles`, `restoreQuarantineFile` mock methods |
| `.github/workflows/ci.yml` | New CI workflow with frontend, Rust, and Python jobs; `cargo audit` and `pip-audit` wired in so a new CVE blocks the build |

---

## 10. Re-audit addendum (2026-12-31)

A fresh audit pass confirmed the original findings still hold and surfaced the
changes that landed between 2026-12-11 and 2026-12-31.

**Re-verified (still in place):**
- C-01 through C-04, H-01 through H-04: all fixes present in the tree
  (`validate_root` canonicalizes, `os.walk` uses `followlinks=False`, `process_image`
  and `_generate_one` reject symlinks, `run_lines` catches decode errors, `fail_pending`
  drains the streaming set).
- M-01 through M-05: the `is_relative_to` check, `os.lstat` in `same_volume`, the
  storage-path `canonicalize()`, the `dict` type guard in `decode_request`, and the
  `max_workers <= 20` cap are all present.
- L-01 and L-02: `spawn_sidecar_args` is `#[cfg(test)]`; the three original clippy
  warnings are cleared.
- All M findings and the QA gaps #1, #2, #3 are resolved as documented above.

**New since the original audit:**
- L-05 (three new clippy warnings) found and fixed in the re-audit branch
  (`commands.rs` redundant closure; `license.rs` unnecessary `filter_map` and a
  same-type `as u64` cast). `cargo clippy --all-targets` is clean.
- The QA branch's fixes for `_scope_records` case-insensitivity, the `streaming`
  set gate, and `terminalError` structured errors are merged.

**Dependency deltas (new, blocking CI):**
- 3 Rust transitive CVEs (`zbus` RUSTSEC-2026-0724/0740, `zvariant`
  RUSTSEC-2026-0741, all medium, all Linux-only) block `cargo audit`; fixed by
  `cargo update` to zbus 5.19.2 / zvariant 5.15.2.
- 1 Python CVE (Pillow 13.0.0 CVE-2026-137940, medium, not reachable through the
  scan/thumbnail pipeline) would block `pip-audit`; no fixed Pillow release is
  available, so it cannot be cleared by a version bump. It is allowlisted in the
  `ci.yml` audit step with a targeted `--ignore-vuln` entry (with a review note),
  so CI stays green while the advisory is tracked; the ignore is specific to this
  one CVE id and any other vulnerability still fails the build.

**Open (non-blocking):**
- M-06 (resumability gap in `begin_operation`) remains a documented known gap.
- L-03 and L-04 remain informational notes, no action needed.
- The Tauri I/O-boundary functions (`route`/`pump`/`spawn`/`request`/`shutdown`/
  `fail_pending`, `pick_folder`) are still only exercised by a live `tauri dev`
  run, not unit tests.
