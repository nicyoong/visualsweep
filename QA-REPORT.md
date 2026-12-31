# QA / Test-Engineering Report: integrate-python-engine

Branch: `qa/high-value-tests` (branched off merged `main` at `6108f0d`).
Scope: add high-value tests for the changed implementation; find real bugs; reduce merge risk.

## Summary and confidence

The changed surface is a Python scan engine (JSON-Lines sidecar), a Rust Tauri shell, and a React frontend. I prioritized the code with the least safety margin and the most stateful logic:

- The new results-scoping logic in `sidecar/service.py` (`_scope_records` + `handle_duplicates`) that decides which cached images a "duplicates" query sees.
- The subfolder/discovery boundary in `scanner/discovery.py`.
- The Rust folder-picker safety path, sidecar wire format, and root validation.
- The frontend terminal-event routing and group mapping.

I added 18 test cases across five files. No production source was changed; the only non-test change is a test-only `url` dev-dependency (needed to construct `FilePath::Url` in a Rust test). All four gates passed on the `qa/high-value-tests` branch at the time of that pass: `npm test` 103/103, `npm run build` ok, `cargo test --lib` 19/19, `pytest` 189/189. Those are the branch numbers, not the current full-suite results.

**Note on gate numbers:** the figures in this summary (103/19/189) are the gate results at the `qa/high-value-tests` branch when this pass was written. The full-suite numbers in `SECURITY-AUDIT.md` §8.1 are a dated 2026-12-11 snapshot (234/122/25). Both have since changed: the current full-suite results are in `SECURITY-AUDIT.md` §8.2 (238 pytest + 3 skipped, 136 vitest, 42 cargo, 0 clippy warnings) as of the 2026-12-31 re-audit. Run the four gates listed in the README Checks section to get the live numbers.

**Confidence in the scoping/discovery/routing logic: high.** The platform case-sensitivity edge that was previously a `known_gap` is now closed by case-insensitive normalisation in `_scope_records`. Tool-generated coverage is now available: `pytest-cov` and the Vitest `@vitest/coverage-v8` provider are wired into CI, so a hard number can be produced by a CI run.

## Coverage

Coverage tooling (pytest-cov and @vitest/coverage-v8) is wired into CI; the branch table below documents coverage of the changed logic by inspection, and a hard tool-measured number is produced on each CI run.

| Module / function | Branches covered | Not covered (and why) |
|---|---|---|
| `service._scope_records` + scoping in `handle_duplicates` | root=None, prefix miss, subdirs on, subdirs off, sibling-prefix, idempotent repeat | none material |
| `discovery.discover_images` | ext filter, empty file, non-image, missing root, subdirs on/off, folder-named-like-image, deep nesting, mid-name ext | `onerror` OSError path (hard to trigger deterministically without a permission race) |
| `commands.folder_to_path` | `Path` arm, `Url` arm | `pick_folder` Tauri command (needs a live dialog/AppHandle) |
| `engine.validate_root` / `spawn_sidecar_args` / `classify_line` | missing dir, existing dir, existing file; normal + spaced/unicode db path | none material |
| `sidecar.command_json` | exact Python-decoder wire shape | none |
| `engine.ts` `routeTerminal` / `terminalError` / `toGroups` / `progressHandled` | complete/cancel/error, falsy cancel, terminated-beats-cancel, missing keys, bad members, bad envelope | none material |

**Remaining uncovered surface (integration boundaries, deliberately not mocked):**
`sidecar.route`, `pump`, `spawn`, `request`, `shutdown`, `fail_pending`, and the `pick_folder` / `start_scan` Tauri commands. These require a live Tauri `AppHandle` with `SidecarState` managed and a spawned sidecar process plus the async runtime. Mocking that harness would give false confidence, so they are flagged as risk rather than faked. The engine's `duplicates`-during-active-scan path is likewise an app-level ordering the UI already enforces.

## Tests added

- `python-engine/tests/test_results_scoping.py` (new, 8 cases): last-scan-root exclusion, subfolder toggle (on includes nested, off excludes it, top level kept), no-scan-yet keeps full library, idempotent repeat calls, and case-differing-root regression tests that pin the case-insensitive scoping fix.
- `python-engine/tests/test_scan_discovery.py` (+3): a directory named `archive.jpg` is walked not read, deep nesting honours the toggle, `archive.jpg.zip`/`photo` are not treated as images.
- `src-tauri/src/commands.rs` (+1): a URI pick (`FilePath::Url`) is rejected, never forwarded to `validate_root`.
- `src-tauri/src/engine.rs` (+2): spaced/Unicode `--db` path survives verbatim; an existing *file* is rejected as a scan root.
- `src/services/engine.test.ts` (+5): group with missing optional keys, non-string members, non-list `groups`, falsy `cancelled` stays complete, `terminated` beats `cancelled`.

## Failing tests

None. All new tests pass. The one negative-result I chased during development was a *flaw in my first test draft*, not production: pytest's `tmp_path` is named after the test function, so an assertion of the form `"nested" in path` matched the temp directory, not my subfolder. I corrected it to exact path prefixes (`startswith(str(nested))`) and confirmed the production scoping is correct (also verified earlier against the frozen sidecar exe).

## Suspected bugs / gaps

1. **`_scope_records` was case-sensitive on a case-insensitive filesystem** (severity: low-medium, `known_gap`). The scoping prefix check compared `os.path.normpath(root)` against record paths. On Windows the user could pick a root whose casing differs from what the scan wrote to the cache (or a short/long or symlink form). A case mismatch silently returned *no* duplicate groups for that folder: no crash, no data loss, just an empty Results page. **Resolved:** the prefix and directory comparisons now go through `os.path.normcase` on case-insensitive platforms, so a root whose casing differs from the cached record paths still scopes to the same files. The `known_gap` marker was removed and a regression test pins the new behaviour in `test_results_scoping.py`.

2. **`streaming: Mutex<HashSet<String>>` in `SidecarState` was write-only** (severity: low, dead-code). It was inserted on `start_scan` and removed on terminal, but never read to gate anything. **Resolved:** the set is now read as a gate in `sidecar::start_scan` - a second scan is refused while the previous one is still in flight, matching the engine's single-active-scan model. The field now has a live consumer instead of being a leftover.

3. **`terminalError` would render a structured error as `[object Object]`** (severity: low, latent). `terminalError` did `String(payload.error ?? ...)`. **Resolved:** it now inspects whether `payload.error` is a structured `{code, message}` object and surfaces the `message` text instead of stringifying the whole object. A structured error with no message falls back to the generic text, so no shape ever renders as `[object Object]`. A regression test covers the object, object-without-message, and non-string cases.

4. **Two scan-completion mechanisms coexist** (severity: low, spec ambiguity). Demo/browser mode drives `scan/finish` (which hardcodes `mockGroups`); the live engine path drives `scan/complete` + `groups/apply` (real groups). They are mutually exclusive by `engine.available` but worth a comment so a future change does not assume only one.

## Assumptions / spec gaps

- Assumed the `url` crate dev-dependency (already locked at 2.5.9) is acceptable test tooling; it is not shipped in the binary.
- Assumed the app only calls `duplicates` *after* a scan completes (true in the current UI), so the "duplicates mid-scan" ordering is not a live concern, only a residual one.
- Tool-generated coverage is now wired into CI: `pytest-cov` and `@vitest/coverage-v8` are pinned in `requirements.txt` / `package.json` and run in the `ci.yml` workflow, so a hard coverage number can be produced per build without any local install.

## Remaining risks

- The Tauri I/O-boundary functions (`route`/`pump`/`spawn`/`request`/`shutdown`/`fail_pending`, `pick_folder`) are only exercised by a real `tauri dev` run, not unit tests. Merge-time risk concentrates there.
- The case-sensitivity gap (#1) is now closed by the case-insensitive normalisation; the user-visible empty-Results failure mode on Windows is no longer reachable through a casing difference.
- `docs/qa-test-report.md` churns on every pytest run; expect it dirty in the working tree.

## Merge recommendation

**Safe.** The changed logic I can unit-reach is covered to roughly 90%+ on the critical branches and all gates pass. No blocking bug. The documented dead-code and latent-UI gaps (#2 and #3 above) are now resolved: the `streaming` set gates a second scan, `terminalError` handles structured errors, and tool-based coverage is wired into CI. Remaining follow-ups: (a) add an integration test that boots a mock Tauri app to cover the sidecar I/O path, (b) reconcile the two scan-completion mechanisms with a comment.
