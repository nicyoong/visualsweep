# VisualSweep

VisualSweep is a Windows desktop application for finding duplicate photos with perceptual hashing. This milestone contains the runnable shell only. The scanner, detection and quarantine modules are placeholders.

## Requirements

- Windows 10 or newer
- Node.js 24 or newer with npm
- Python 3.11 or newer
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
- Python tests: `py -3.12 -m pytest python-engine/tests -q`

## Layout

- `src`: React, TypeScript, Tailwind, shadcn/ui and Lucide frontend
- `src-tauri`: Tauri 2 Rust shell and capabilities
- `python-engine`: scanner, database, detection and quarantine packages
- `public`: static assets
- `docs`: documentation

## Safety

VisualSweep must never delete user files. Quarantine is move only and always reversible.
