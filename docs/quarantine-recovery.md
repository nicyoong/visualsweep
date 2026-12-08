# Quarantine recovery procedure

How VisualSweep keeps quarantined photos recoverable, and what to do when an
operation is interrupted or a file fails to move.

## Guarantees

- A user photo is never deleted. Quarantine copies it into the application
  managed quarantine folder and records its original path.
- A source file is released only after a byte identical copy is confirmed in
  quarantine by matching SHA-256 digest and size.
- Existing files are never overwritten. Colliding names get a free suffix.
- Every batch is written to a SQLite manifest before any file is touched, so an
  interrupted operation can be inspected and finished.

## Where the data lives

- `cache.db` holds the manifest: `quarantine_ops` (one row per batch) and
  `quarantine_op_files` (one row per file, with its state and digest).
- The quarantine folder is `cache.db/../quarantine`, created by the app.
- `cache.db/../thumbnails` holds only generated thumbnails, never sources.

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

## If the manifest is missing or damaged

- A file in quarantine whose operation record is lost is still a normal copy in
  the quarantine folder; move it back manually and re-index the library.
- `DatabaseCorruptionError` triggers a rename of the damaged cache to
  `cache.db.corrupt` and a fresh start, so the quarantine folder and its files
  are preserved independently of the cache.
