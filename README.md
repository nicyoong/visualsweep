# VisualSweep

VisualSweep is a Windows desktop application that finds duplicate
photos with perceptual hashing. It scans local image libraries, groups
exact and visually similar files for review, and moves chosen
duplicates into a reversible quarantine without deleting anything.
License activation is handled by Keygen with a 30 day offline grace
period, and the app ships the About, Version, License, Privacy, EULA,
Install, Guide and Troubleshooting pages in app.

## Requirements

- Windows 10 or newer
- Node.js 24 or newer with npm
- Python 3.12 (via the `py` launcher)
- Rust and Cargo via rustup with the MSVC toolchain
- Visual Studio 2022 Build Tools with Desktop development with C++
- Microsoft Edge WebView2 Runtime
- Git

## Install

1. Clone the repository.
2. Install frontend packages:

   ```bash
   npm install
   ```

3. Install Python packages:

   ```bash
   py -3.12 -m pip install -r python-engine/requirements.txt
   ```

## Development

Start the Tauri development window:

```bash
npm run tauri dev
```

Run only the web frontend:

```bash
npm run dev
```

## Checks

- Frontend unit tests: `npm test`
- Frontend build: `npm run build`
- Rust check: `cd src-tauri && cargo check`
- Rust tests: `cd src-tauri && cargo test --lib`
- Python tests: `py -3.12 -m pytest python-engine/tests -q`

## Layout

- `src`: React, TypeScript, Tailwind, shadcn/ui and Lucide frontend
- `src-tauri`: Tauri 2 Rust shell and capabilities
- `src-tauri/src/license.rs`: the Keygen licensing module and offline cache
- `python-engine`: scanner, database, detection and quarantine packages
- `public`: static assets, including the marketing landing page
- `docs`: documentation, including the privacy policy, EULA, install
  guide, user guide and troubleshooting guide
- `QA-REPORT.md`: the QA and test-engineering report; see the
  Engineering section below for status
- `SECURITY-AUDIT.md`: the independent security and reliability audit;
  see the Engineering section below for status

## Licensing

- Provider: Keygen (https://keygen.sh). See
  <https://keygen.sh/docs/validating-licenses/> for the documented
  validate-key action we use.
- No private API secrets live in the desktop frontend or in the
  packaged Python sidecar. Only the public account id and verify key
  are embedded in `src-tauri/src/license.rs`.
- The license key entered by the user is the only credential. It is
  sent to Keygen's documented `validate-key` endpoint, which requires
  no admin token.
- Offline: on startup, if the cached signed validation response
  passes its signature check and has not exceeded its TTL, the app
  runs without contacting the network. The 30-day grace period is the
  offline revalidation window.

## Safety

VisualSweep must never delete user files. Quarantine is move only
and always reversible.

## Engineering

Two reports track the quality and security state of the codebase. Both
live at the repository root and are updated as findings are closed:

- `QA-REPORT.md` — QA and test-engineering report. It records the
test coverage of the changed logic, the suspected bugs and gaps that
were found, and their current status. The case-sensitivity scoping gap
(`known_gap` #1) and the write-only `streaming` set are now resolved;
the remaining risks are integration-boundary functions that only a live
`tauri dev` run exercises.

- `SECURITY-AUDIT.md` — independent security and reliability audit.
  It lists the critical, high, medium and low findings, the fixes
  applied, and the recommendations. All medium findings (M-01 through
  M-05) and low findings (L-01, L-02, L-05) are now marked Resolved.
  The 2026-12-31 re-audit (section 10) re-verified the original fixes
  are still in place, fixed three new clippy warnings (L-05), and
  surfaced two new blocking dependency CVEs: three Rust transitive
  advisories (zbus / zvariant, Linux-only) and one Pillow advisory
  (CVE-2026-137940). The Rust ones clear with `cargo update`; the
  Pillow one has no released fix as of 2026-12-31, so it cannot be
  cleared by a version bump. It is allowlisted in the CI audit step with a
  targeted `--ignore-vuln` entry (specific to this one CVE id, so any other
  vulnerability still fails the build), with a review note to remove it once a
  fixed Pillow release ships.

These reports are the source of truth for what has been verified and
what is still open, so a reviewer can read the current state without
re-running the full gate suite. The current full-suite numbers are in
`SECURITY-AUDIT.md` §8.2; run the four gates listed in the Checks
section above to get live results.
