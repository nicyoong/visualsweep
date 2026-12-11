# VisualSweep Windows Release Build Guide

## Prerequisites

| Tool | Minimum Version | Check Command |
|---|---|---|
| Node.js | 24.x | `node --version` |
| npm | 11.x | `npm --version` |
| Python | 3.12 (via `py` launcher) | `py -3.12 --version` |
| Rust | 1.70+ | `rustc --version` |
| Cargo | 1.70+ | `cargo --version` |
| MSVC Build Tools | VS 2022 | `vswhere -latest -property installationPath` |
| WebView2 Runtime | Preinstalled on Win 11 | N/A |

## Build Commands

### 1. Install frontend dependencies

```powershell
npm install
```

### 2. Install Python engine dependencies

```powershell
py -3.12 -m pip install -r python-engine/requirements.txt
```

### 3. Build production React frontend

```powershell
npm run build
```

Output: `dist/` directory with bundled HTML, CSS, and JS.

### 4. Build Python sidecar with PyInstaller

```powershell
npm run build:sidecar
```

Output: `python-engine/dist/visualsweep-engine.exe` (~939 MB standalone binary).

### 5. Stage sidecar with correct Windows target triple name

```powershell
npm run stage:sidecar
```

Output: `src-tauri/binaries/visualsweep-engine-x86_64-pc-windows-msvc.exe`

The target triple suffix `-x86_64-pc-windows-msvc` is derived from `rustc --print host-tuple`.
Tauri appends this triple to `externalBin` names when bundling.

### 6. Build the NSIS installer

```powershell
npx tauri build
```

This runs:
1. `npm run build` (frontend, via `beforeBuildCommand`)
2. `cargo build --release` (Rust shell)
3. NSIS bundling

Output: `src-tauri/target/release/bundle/nsis/VisualSweep_1.0.0_x64-setup.exe` (~892 MB)

## Output Locations

| Artifact | Path |
|---|---|
| Production frontend | `dist/` |
| PyInstaller sidecar | `python-engine/dist/visualsweep-engine.exe` |
| Staged sidecar (triple-suffixed) | `src-tauri/binaries/visualsweep-engine-x86_64-pc-windows-msvc.exe` |
| Release binary | `src-tauri/target/release/visualsweep.exe` |
| NSIS installer | `src-tauri/target/release/bundle/nsis/VisualSweep_1.0.0_x64-setup.exe` |
| Uninstall binary | `src-tauri/target/release/bundle/nsis/VisualSweep_1.0.0_x64-uninstall.exe` |

## Install Locations

The NSIS installer installs to:

| Item | Path |
|---|---|
| Application | `%LOCALAPPDATA%\VisualSweep\visualsweep.exe` |
| Sidecar | `%LOCALAPPDATA%\VisualSweep\visualsweep-engine.exe` |
| Uninstaller | `%LOCALAPPDATA%\VisualSweep\uninstall.exe` |
| App data (cache) | `%APPDATA%\com.visualsweep.app\cache.db` |
| Quarantine | `%APPDATA%\com.visualsweep.app\quarantine\` |
| Thumbnails | `%APPDATA%\com.visualsweep.app\thumbnails\` |

## Configuration (tauri.conf.json)

```json
{
  "productName": "VisualSweep",
  "version": "1.0.0",
  "identifier": "com.visualsweep.app",
  "bundle": {
    "active": true,
    "targets": ["nsis"],
    "externalBin": ["binaries/visualsweep-engine"],
    "icon": [
      "icons/32x32.png",
      "icons/128x128.png",
      "icons/128x128@2x.png",
      "icons/icon.ico"
    ],
    "windows": {
      "webviewInstallMode": { "type": "downloadBootstrapper" }
    }
  }
}
```

- `installMode` defaults to `both` (per-user and per-machine options in the NSIS wizard).
- `webviewInstallMode: downloadBootstrapper` downloads WebView2 at install time if missing.

## Verified Tests

| Test | Result |
|---|---|
| Frontend build (`npm run build`) | Pass |
| PyInstaller sidecar build | Pass (939 MB) |
| Sidecar staging with triple suffix | Pass |
| Tauri NSIS build | Pass (892 MB) |
| NSIS silent install (`/S`) | Pass |
| App startup (visualsweep.exe) | Pass (PID confirmed) |
| Sidecar process spawn (visualsweep-engine.exe) | Pass (PID confirmed) |
| SQLite cache creation | Pass (cache.db in %APPDATA%) |
| Image scan (8 files found, processed) | Pass |
| Duplicate detection (perceptual hash groups) | Pass |
| Quarantine (move + record) | Pass |
| Restore (move back + verify) | Pass |
| Data persistence across restarts | Pass |

## Clean Environment Test

The NSIS installer was tested on a machine where VisualSweep had never been installed.
The installer:
1. Installed to `%LOCALAPPDATA%\VisualSweep\` without requiring admin privileges.
2. Created `%APPDATA%\com.visualsweep.app\` for the SQLite cache.
3. Launched successfully with the sidecar spawning as a child process.
4. The Python engine ran without Python installed on the system (PyInstaller standalone).

## Notes

- The NSIS installer is per-user by default (`installMode: both` allows user to choose).
- The application identifier `com.visualsweep.app` is used for the app data directory.
- The sidecar binary is ~939 MB due to PyInstaller bundling Python 3.12, Pillow, numpy,
  scipy, and ImageHash. The NSIS installer compresses this to ~892 MB.
- `cargo build` warnings: none after removing the unused `spawn_sidecar_args` import.
