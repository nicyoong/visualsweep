# Installing VisualSweep on Windows

This guide covers installing VisualSweep 1.0 on Windows 10 and 11.

## System requirements

- Windows 10 or newer, 64-bit.
- Microsoft Edge WebView2 Runtime. Preinstalled on Windows 11.
  If you are on Windows 10 and the runtime is missing, the installer
  will prompt you to download it.
- About 950 MB of free space for the application and the bundled
  engine.
- A local user account. VisualSweep installs to your user profile;
  you do not need administrator rights.

## Installing

1. Download the installer:
   `VisualSweep_1.0.0_x64-setup.exe`.
2. Run the installer. The NSIS wizard offers a per-user and a
   per-machine install. Per-user is the default and works for most
   people.
3. The installer places the application in
   `%LOCALAPPDATA%\VisualSweep\`.
4. Launch VisualSweep from the Start menu.

## First launch

On first launch, VisualSweep:

- creates the application data directory
  `%APPDATA%\com.visualsweep.app\`,
- prepares the local engine,
- opens the License page so you can enter your key.

The first launch can take up to a minute while the engine starts.
Do not close the window during that time.

## Activating your license

1. Open the License page (it is the first page you see after launch).
2. Enter the key from your purchase receipt.
3. Press Activate.

If the network is reachable, VisualSweep validates the key against
Keygen, caches the signed response, and unlocks the app. If you are
offline, the activation falls back to a cached validation, if one
exists on this machine.

## What the installer does not do

- It does not require administrator rights.
- It does not change any system settings.
- It does not install a service.
- It does not change any other application's data.

## Uninstalling

Run `%LOCALAPPDATA%\VisualSweep\uninstall.exe` or use the
uninstaller from the Start menu. The uninstaller removes the
application and the sidecar binary. It does not remove the
application data directory or the quarantine folder, so your photos
and your scan history stay where they were.

To remove every trace of VisualSweep, delete:

- `%APPDATA%\com.visualsweep.app\`
- `%USERPROFILE%\Pictures\VisualSweep Quarantine\`
