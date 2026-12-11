// Launch the most recent VisualSweep NSIS installer from the Tauri build output.
// Usage: npm run release:install
import { execSync } from "node:child_process";
import { existsSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const bundleDir = join(root, "src-tauri", "target", "release", "bundle", "nsis");

if (!existsSync(bundleDir)) {
  console.error("No NSIS build found. Run 'npm run release' first.");
  process.exit(1);
}

// Find the setup exe (not the uninstaller).
const setup = readdirSync(bundleDir).find(
  (f) => f.endsWith("-setup.exe")
);

if (!setup) {
  console.error("No -setup.exe found in the NSIS bundle directory.");
  process.exit(1);
}

const installerPath = join(bundleDir, setup);
console.log(`Launching installer: ${setup}`);

// Open the installer so the user sees the standard NSIS wizard.
execSync(`start "" "${installerPath}"`, { stdio: "inherit" });
