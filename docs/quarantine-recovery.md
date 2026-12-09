# Quarantine recovery procedure

How VisualSweep keeps quarantined photos recoverable, and what to do when an
operation is interrupted or a file fails to move.

## Guarantees

- A user photo is never deleted. Quarantine copies it into the user's Pictures
  quarantine folder and records its original path.
- A source file is released only after a byte identical copy is confirmed in
  quarantine by matching SHA-256 digest and size.
- Existing files are never overwritten. Colliding names get a free suffix.
- Every batch is written to a SQLite manifest before any file is touched, so an
  interrupted operation can be inspected and finished.
- The Quarantine page is rebuilt from that manifest on startup, so the held
  files remain visible and restorable even after the app has been closed.

## Where the data lives

- `cache.db` holds the manifest: `quarantine_ops` (one row per batch) and
  `quarantine_op_files` (one row per file, with its state and digest).
- The quarantine folder is the user's Pictures directory under a dedicated
  subfolder: `Pictures/VisualSweep Quarantine` (resolved through the OS home
  folder so it follows OneDrive and renamed profiles, and overridable with the
  `VISUALSWEEP_QUARANTINE_DIR` environment variable).
- `cache.db` and its thumbnails live in the application data directory, which
  is separate from the Pictures quarantine folder.
- Note: a Pictures based quarantine folder is a third, user visible location
  outside the app data directory. It is treated as the explicitly chosen
  quarantine destination, not a general write target.

## Operation states

An operation is `running`, then `complete` or `interrupted`. Each file row
moves through `pending -> copying -> verifying -> moved`, or `failed` on error.
`restored` marks a file moved back to its original path.

## Resume an interrupted batch

1. Call `resume_operation(db, op_id, quarantine_root)`.
2. Files already `moved` are skipped; only `pending`, `copying`, `verifying`
   and `failed` rows are retried.
3. A partial cross volume copy is completed and its source released only after
   the digest matches. A failed file keeps its original and is reported.
4. The operation is marked `complete` when nothing fails, else `interrupted`.

## Restore

`restore_operation(db, op_id, quarantine_root)` moves every `moved` file back to
its recorded original path. It refuses to overwrite a file that reappeared and
rejects any copy whose digest no longer matches, so a restore can never corrupt
or lose a user photo.

The interface offers three restore paths, all backed by the manifest:

- **Per file.** `restore_file(db, op_id, seq, quarantine_root)` restores a single
  held row. The Quarantine page calls this per row, keyed by `opId` and `seq`.
- **Restore all.** Restoring every held file runs `restore_operation` for each
  affected operation, then refreshes the held list.
- **Durable listing.** `held_files(db)` lists every row still in the `moved`
  state across all operations. The Quarantine page loads it on startup through
  the `quarantine_list` sidecar command, so the folder contents survive closing
  the app. After any restore, the page re-loads this list.

A file restored while its original path has been re-occupied is left in
quarantine and reported in the restore result, never clobbered.

## Moving existing held files between locations

When the quarantine destination moved from the application data directory to
the Pictures folder, a one time migration re-homed files already held under the
old location and repointed their manifest rows:

```
py -3.12 python-engine/scripts/migrate_quarantine_to_pictures.py
```

The script is idempotent and never overwrites; run it only when the destination
location has changed. After it runs, the manifest `quarantine_path` values and
the files on disk both point at the Pictures folder, so in app restores keep
working.

## If the manifest is missing or damaged

- A file in quarantine whose operation record is lost is still a normal copy in
  the quarantine folder; move it back manually and re-index the library.
- `DatabaseCorruptionError` triggers a rename of the damaged cache to
  `cache.db.corrupt` and a fresh start, so the quarantine folder and its files
  are preserved independently of the cache.
