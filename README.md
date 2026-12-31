# VisualSweep

VisualSweep is a Windows desktop application for finding duplicate
photos with perceptual hashing. This milestone is the first commercial
release, version 1.0.0, with license activation via Keygen, a 30-day
offline grace period, and the in-app About, Version, Privacy, EULA,
Installation, Guide and Troubleshooting pages.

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
