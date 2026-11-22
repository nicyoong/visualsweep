# AGENTS.md

Persistent instructions for VisualSweep work. Read this before changing the codebase.

## Architecture

VisualSweep is a Tauri 2 desktop application. The Rust shell in `src-tauri` owns native windows, capabilities and process lifecycle. The React 19 and TypeScript frontend in `src` renders the UI with Vite, Tailwind CSS v4, shadcn/ui components and Lucide icons. Navigation uses URL hashes read by `useActivePage`. The Python 3 sidecar in `python-engine` provides scanning, SQLite caching, perceptual hash detection and quarantining. It will be packaged with PyInstaller.

Data flow: the frontend calls Tauri commands through `@tauri-apps/api`. Commands delegate to the Python sidecar. Results are cached in SQLite and returned to React as typed objects from `src/types`.

## Development conventions

- Use exact pinned npm versions and commit package-lock.json.
- Use Python 3.12 through the `py -3.12` launcher.
- Keep frontend unit tests in `src` with Vitest and Testing Library.
- Keep engine and configuration tests in `python-engine/tests` with pytest.
- Keep Rust unit tests beside the code in `src-tauri`.
- Run `npm test`, `npm run build`, `cargo check` and pytest before finishing a change.
- Never commit generated directories such as `src-tauri/gen` or `target`.
- Use two spaces for indentation in TypeScript and four spaces in Python and Rust.
- Name files in PascalCase for components and kebab-case for other modules.

## Commit rules

- Fewer than 100 changed lines in the complete diff, unless the content must exceed it.
- Every commit contains implementation code and its corresponding test.
- Every commit has a descriptive title and one short sentence description.
- Titles and descriptions contain no em dashes or en dashes.
- Source code and comments contain no em dashes or en dashes.

## Safety requirements

- Never delete user photos. Quarantine moves files into a dedicated folder and records the original path.
- Never write outside the user selected folders and the application data directory.
- Treat every scanned path as untrusted input and validate it before use.
- Ask for permission before changing system settings or installing software.
- Do not implement destructive behavior in this milestone.
