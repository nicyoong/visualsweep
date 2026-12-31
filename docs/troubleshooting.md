# Troubleshooting VisualSweep

Answers to the problems users report most often. If none of these
apply, open a support ticket from the app.

## License and activation

### The activation says "Invalid" or "Suspended"

- Check the key character by character. The format is
  `XXXXXX-XXXXXX-XXXXXX-XXXXXX-V3`.
- If the key is correct, the key may have been revoked by the vendor,
  or the product policy may be suspended. Open a support ticket with
  the error code shown on the License page.
- If you are on a new machine, deactivate on the old machine first.
  One installation is active at a time.

### The activation fails when I am offline

- If a previously activated license is cached on this machine, the
  app will keep working for 30 days without the network. After that,
  reconnect to revalidate, or import the offline license file you
  received with your purchase.
- To import an offline license file, use the License page and select
  the file from your receipt.

### I want to move the license to a new PC

- Deactivate on the old machine (License page).
- Install VisualSweep on the new machine.
- Activate with the same key.

## Scans

### The scan finds nothing in a folder that has duplicates

- Switch to Visual similarity. Exact only finds byte-identical files.
- Lower the similarity threshold. The default of 90 is a good
  starting point.
- Heavily cropped, rotated or different aspect ratio images may not
  match. The detection is advisory, not a guarantee.

### The scan is slow

- The first scan over a folder computes a perceptual hash for every
  image and caches it. Later scans over the same folder are much
  faster.
- Increase the thread count in Settings, up to the number of logical
  processors on your machine.
- If the folder has a very large number of images, split it into
  smaller scans.

### The scan reports some images as failed

- A corrupted image file is reported as a failure, not deleted. The
  engine keeps the raw bytes so the file is not lost.
- An unsupported file type is skipped. VisualSweep works on common
  raster formats: JPEG, PNG, WebP, BMP, TIFF, HEIC.

## Results

### A duplicate group looks wrong

- Visual similarity is a heuristic. A lower threshold finds fewer,
  more confident groups.
- The suggested keeper is the highest resolution member. You can
  pick a different one.
- If a group mixes two different photos, lower the threshold and
  re-scan.

### The thumbnail does not match the file

- Thumbnails are cached by file path, size and modification time. If
  a file is replaced in place with different content, the cache entry
  may be stale. The next scan re-hashes every image and the
  thumbnails regenerate.

## Quarantine

### A restored file did not go back where it was

- If the original path now holds a different file, VisualSweep will
  not overwrite it. The file stays in the quarantine folder.
- Check the original path before re-scanning.

### I moved the quarantine folder but the app still shows the old one

- Change the quarantine location in Settings. Existing files are not
  moved automatically. Only new quarantine operations use the new
  location. The old location keeps its files.

### I want to empty the quarantine folder permanently

- Open the Quarantine page and review every entry.
- Delete the files in the quarantine folder manually.
- The manifest entries are removed when the files are gone.

## Data and privacy

### Where does VisualSweep store my data

- Application data: `%APPDATA%\com.visualsweep.app\` - the SQLite
  cache, the thumbnail cache, the license state.
- Quarantine: `%USERPROFILE%\Pictures\VisualSweep Quarantine\` - the
  held files and their manifest.

### How do I delete every trace of VisualSweep

- Run the uninstaller.
- Delete `%APPDATA%\com.visualsweep.app\`.
- Delete `%USERPROFILE%\Pictures\VisualSweep Quarantine\`.

### What does VisualSweep send to the network

- The only network call is to the Keygen licensing service, to
  validate the license key. It sends the key, a coarse machine
  fingerprint, and a nonce. It does not send your files, file names,
  paths or any photograph.

## Performance

### VisualSweep is using a lot of RAM or disk

- Increase the thumbnail cache limit in Settings if the cache is
  small.
- Decrease the thread count if the machine is small.
- Re-scan only the folders you changed. The cache reuses the hashes
  for the ones you did not.
