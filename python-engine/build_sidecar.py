"""Build the VisualSweep engine into a standalone sidecar executable."""
from __future__ import annotations

import sys
from pathlib import Path

ENGINE_ROOT = Path(__file__).resolve().parent

# Modules PyInstaller cannot always infer from the frozen entry point.
HIDDEN_IMPORTS = [
    "scanner", "database", "detection", "quarantine", "sidecar", "thumbnails",
    "PIL", "PIL.Image", "imagehash", "numpy", "scipy", "scipy.fftpack",
]
ENTRY_POINT = str(ENGINE_ROOT / "sidecar" / "main.py")


def configure(options: dict) -> dict:
    """Populate a PyInstaller option mapping for the engine build."""
    options["name"] = "visualsweep-engine"
    options["script"] = ENTRY_POINT
    options["paths"] = [str(ENGINE_ROOT)]
    options["hiddenimports"] = list(HIDDEN_IMPORTS)
    options["onefile"] = True
    options["console"] = True  # keep stdin/stdout open for JSON Lines.
    options["distpath"] = str(ENGINE_ROOT / "dist")
    options["workpath"] = str(ENGINE_ROOT / "build")
    options["specpath"] = str(ENGINE_ROOT)
    return options


def build_argv(options: dict) -> list[str]:
    """Translate a configured mapping into PyInstaller command arguments."""
    argv = ["--name", options["name"], "--noconfirm"]
    if options["onefile"]:
        argv.append("--onefile")
    if options["console"]:
        argv.append("--console")
    for path in options["paths"]:
        argv.extend(["--paths", path])
    for module in options["hiddenimports"]:
        argv.extend(["--hidden-import", module])
    argv.extend(["--distpath", options["distpath"]])
    argv.extend(["--workpath", options["workpath"]])
    argv.extend(["--specpath", options["specpath"]])
    argv.append(options["script"])
    return argv


def main() -> int:
    from PyInstaller.__main__ import run

    argv = build_argv(configure({}))
    return 0 if run(argv) is None else 1


if __name__ == "__main__":
    sys.exit(main())
