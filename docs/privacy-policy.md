# VisualSweep Privacy Policy

Version 1.0 (first release) - December 2026

This policy describes what VisualSweep stores on your device and when it
contacts the network. It applies to the VisualSweep Windows desktop
application, version 1.0.0 and later.

## What VisualSweep never does

- VisualSweep does not sell, rent or transmit your photographs.
- VisualSweep does not upload scan results, file paths, file names, image
  content, or any byte of your media to a server.
- VisualSweep does not collect advertising or analytics identifiers.
- VisualSweep does not track your browsing or use the Microsoft advertising
  identifier on your device.

## What VisualSweep stores on your machine

All data lives in two locations on the machine you install VisualSweep:

1. **Application data** (`%APPDATA%\com.visualsweep.app\`):
   - `cache.db` - a local SQLite database that indexes the images you scan:
     file path, file size, modification time, SHA-256 digest, 64-bit
     perceptual hash, and grouping state.
   - `thumbnails\` - cached preview images for the thumbnails you browse in
     the app.
   - `license.json` - the local record of the license key you activated,
     when it was last validated, and the signed validation response.
   - `license.lic` - an optional offline license file you imported.

2. **Quarantine folder** (`%USERPROFILE%\Pictures\VisualSweep Quarantine\`):
   - a copy of any files you explicitly chose to move out of your library.
   - the original path of each quarantined file, recorded so it can be
     restored.

You can delete the application data directory at any time. VisualSweep will
rebuild its cache on the next scan. You can also move the quarantine folder
from the Settings page.

## What VisualSweep sends to the network

VisualSweep makes exactly one kind of network call: it validates the
license key on first activation and on app startup, against the Keygen
licensing service at `https://api.keygen.sh`. That call sends:

- the license key you entered (the key is yours, not ours),
- a coarse machine fingerprint used to count activations. The
  fingerprint is a 64-bit hash of stable, non-identifying properties. It
  does not include a MAC address, volume serial, or any other hardware
  identifier.
- a nonce.

It does not send:

- your license key hash in a form that identifies you,
- any information about the files you scan,
- any photograph, file name, or file path,
- any telemetry or crash report.

The license validation is the only time VisualSweep touches the network.
If you are offline, the previously validated license keeps working for up
to 30 days.

## Data you can request or delete

Because VisualSweep stores data only on your machine, you have full control.
To delete every trace of VisualSweep:

1. Run the VisualSweep uninstaller (Start menu, or
   `%LOCALAPPDATA%\VisualSweep\uninstall.exe`).
2. Delete the application data directory `%APPDATA%\com.visualsweep.app`.
3. Delete the quarantine folder `%USERPROFILE%\Pictures\VisualSweep
   Quarantine`.

If you want a copy of your data first, the application data directory
contains the SQLite cache and the license state file, both of which are
plain files you can back up with your preferred tool.

## Children's data

VisualSweep is not directed at children under 13 and does not knowingly
process the data of children under 13.

## Contact

If you have a privacy question, or want a copy or deletion of data you
stored in VisualSweep, open a support ticket from the app or email the
address on the download page.

## Changes to this policy

We will post material changes to this policy on the download page, and we
will bump the VisualSweep version number when we do. This policy is
effective as of the first public release of VisualSweep 1.0.0.
