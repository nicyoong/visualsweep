# VisualSweep User Guide

A practical, task-based guide for using VisualSweep to clean up
duplicate and near-duplicate photos on Windows.

## The big idea

VisualSweep is a local tool. It scans the folders you choose on this
machine, builds a local index, groups images that look the same, and
moves the copies you pick into a reversible quarantine. Your photos
never leave this device.

## A typical cleanup

### 1. Scan a folder

- Open the Scan page.
- Click Browse and choose a folder that has a lot of photos. Tick
  Include subfolders to scan everything under it.
- Pick a detection mode:
  - Exact only finds byte-identical files. Use this when you know the
    duplicates are straight copies.
  - Visual similarity also finds near duplicates: resized photos,
    slight crops, JPEG re-encodes. This is the default and the most
    useful mode.
- The similarity threshold controls how loose Visual similarity is.
  The default of 90 is a good starting point.
- Press Start Scan.
- You can cancel a scan at any time. The engine writes progress to
  disk, so a later scan over the same folder reuses the cached
  hashes and is much faster.

### 2. Review the results

- Open the Results page.
- Each group is one photo with its copies.
- The suggested keeper is the highest resolution member. The
  recoverable storage is the total size of all the other members.
- Tick the copies you want to move out of your library.

### 3. Quarantine

- Press Quarantine selected.
- VisualSweep moves each chosen file into
  `%USERPROFILE%\Pictures\VisualSweep Quarantine\` and records the
  original path in a local manifest.
- The original file is released only after a byte-identical copy is
  confirmed in quarantine. Existing files are never overwritten.

### 4. Restore

- Open the Quarantine page.
- Restore a single file or restore all.
- A restore moves the file back to its recorded original path. If the
  original path now holds a different file, the file stays in
  quarantine and the conflict is reported.

### 5. Repeat

- When a new batch of photos lands, scan the folder again.
- The cached hashes make the second scan much faster.
- Re-scan periodically to keep your library clean.

## Settings

| Setting | What it does |
| --- | --- |
| Similarity threshold | How loose the visual similarity match is. Higher is stricter. |
| Maximum processing threads | How many workers the scan uses. The default is the machine core count. |
| Cache thumbnails | Cached previews keep the Results page fast. |
| Cache size limit | How much disk the thumbnail cache may use. |
| Quarantine location | Where the held files go. Defaults to Pictures. |
| Theme | System, Dark or Light. |

## Keyboard shortcuts

The interface is mouse driven. The scan progress has a Cancel button.
Use the keyboard to jump between pages: `F6` cycles through the
sidebar items.

## What VisualSweep will not do

- It will not delete your photos. Quarantine is move only.
- It will not scan folders you did not pick.
- It will not upload anything to a server.

## When to use it

- After a photo shoot: raw + processed + thumbnails + screen shots.
- After moving to a new phone: the import folder plus the old
  backup.
- After an external drive: the drive's folder plus the local copy.

## Support

If something does not behave as described here, open a support
ticket from the app. Include the version number from the Version page
and, if relevant, the license key (not the photographs).
