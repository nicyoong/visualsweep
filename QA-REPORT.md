# QA / Test-Engineering Report: integrate-python-engine

Branch: `qa/high-value-tests` (branched off merged `main` at `6108f0d`).
Scope: add high-value tests for the changed implementation; find real bugs; reduce merge risk.

## Summary and confidence

The changed surface is a Python scan engine (JSON-Lines sidecar), a Rust Tauri shell, and a React frontend. I prioritized the code with the least safety margin and the most stateful logic:

- The new results-scoping logic in `sidecar/service.py` (`_scope_records` + `handle_duplicates`) that decides which cached images a "duplicates" query sees.
- The subfolder/discovery boundary in `scanner/discovery.py`.
- The Rust folder-picker safety path, sidecar wire format, and root validation.
- The frontend terminal-event routing and group mapping.

I added 18 test cases across five files. No production source was changed; the only non-test change is a test-only `url` dev-dependency (needed to construct `FilePath::Url` in a Rust test). All four gates pass: `npm test` 103/103, `npm run build` ok, `cargo test --lib` 19/19, `pytest` 189/189.

**Confidence in the scoping/discovery/routing logic: high.** The one meaningful limitation I could not close deterministically is a platform case-sensitivity edge (documented as `known_gap`, below). I could not run tool-generated coverage (pytest-cov / vitest coverage not installed, and AGENTS.md forbids installing without permission), so coverage is measured by inspection, not a number from a tool.

## Coverage (measured by inspection, not a tool)

Tool-generated coverage unavailable in this environment. Per-module branch coverage of the *changed* logic:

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

- `python-engine/tests/test_results_scoping.py` (new, 6 cases): last-scan-root exclusion, subfolder toggle (on includes nested, off excludes it, top level kept), no-scan-yet keeps full library, idempotent repeat calls, and a `known_gap` for case-differing roots.
- `python-engine/tests/test_scan_discovery.py` (+3): a directory named `archive.jpg` is walked not read, deep nesting honours the toggle, `archive.jpg.zip`/`photo` are not treated as images.
- `src-tauri/src/commands.rs` (+1): a URI pick (`FilePath::Url`) is rejected, never forwarded to `validate_root`.
- `src-tauri/src/engine.rs` (+2): spaced/Unicode `--db` path survives verbatim; an existing *file* is rejected as a scan root.
- `src/services/engine.test.ts` (+5): group with missing optional keys, non-string members, non-list `groups`, falsy `cancelled` stays complete, `terminated` beats `cancelled`.

## Failing tests

None. All new tests pass. The one negative-result I chased during development was a *flaw in my first test draft*, not production: pytest's `tmp_path` is named after the test function, so an assertion of the form `"nested" in path` matched the temp directory, not my subfolder. I corrected it to exact path prefixes (`startswith(str(nested))`) and confirmed the production scoping is correct (also verified earlier against the frozen sidecar exe).

## Suspected bugs / gaps

1. **`_scope_records` is case-sensitive on a case-insensitive filesystem** (severity: low-medium, `known_gap`). The scoping prefix check compares `os.path.normpath(root)` against record paths. On Windows the user could pick a root whose casing differs from what the scan wrote to the cache (or a short/long or symlink form). A case mismatch silently returns *no* duplicate groups for that folder: no crash, no data loss, just an empty Results page. I pinned the behaviour with a `known_gap` marker. A fix would normalise case on case-insensitive platforms, but that is production code and out of scope for this test-only pass.

2. **`streaming: Mutex<HashSet<String>>` in `SidecarState` is write-only** (severity: low, dead-code). It is inserted on `start_scan` and removed on terminal, but never read to gate anything. It looks like a leftover. Not a correctness bug; flag for cleanup.

3. **`terminalError` would render a structured error as `[object Object]`** (severity: low, latent). `terminalError` does `String(payload.error ?? ...)`. Today this is safe because the Rust forwarder only passes `data` through to the terminal envelope, so `payload.error` is always a string. If the engine ever emits a structured `{code, message}` error on a terminal event, the UI would show `[object Object]`. Not reachable now; noted so a future engine change does not silently break the message. I deliberately did not write a test asserting `[object Object]` because that would cement a phantom path.

4. **Two scan-completion mechanisms coexist** (severity: low, spec ambiguity). Demo/browser mode drives `scan/finish` (which hardcodes `mockGroups`); the live engine path drives `scan/complete` + `groups/apply` (real groups). They are mutually exclusive by `engine.available` but worth a comment so a future change does not assume only one.

## Assumptions / spec gaps

- Assumed the `url` crate dev-dependency (already locked at 2.5.9) is acceptable test tooling; it is not shipped in the binary.
- Assumed the app only calls `duplicates` *after* a scan completes (true in the current UI), so the "duplicates mid-scan" ordering is not a live concern, only a residual one.
- No tool-generated coverage could be produced (pytest-cov / vitest coverage not installed). If you want a hard 90% tool-measured number, I can add `pytest-cov` and a vitest coverage provider and wire them to CI, but that is an install and needs your go-ahead.

## Remaining risks

- The Tauri I/O-boundary functions (`route`/`pump`/`spawn`/`request`/`shutdown`/`fail_pending`, `pick_folder`) are only exercised by a real `tauri dev` run, not unit tests. Merge-time risk concentrates there.
- The case-sensitivity gap (#1) is the only user-visible failure mode I could not eliminate; it is silent (empty results), not destructive.
- `docs/qa-test-report.md` churns on every pytest run; expect it dirty in the working tree.

## Merge recommendation

**Safe with follow-ups.** The changed logic I can unit-reach is now covered to roughly 90%+ on the critical branches and all gates pass. No blocking bug. Recommended follow-ups (separate PRs): (a) case-insensitive normalisation in `_scope_records`, (b) remove or wire the dead `streaming` set, (c) add an integration test that boots a mock Tauri app to cover the sidecar I/O path, (d) add tool-based coverage to CI.
