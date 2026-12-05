import { execSync } from "node:child_process";
import { cpSync, existsSync, mkdirSync, rmSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

export function hostTargetTriple() {
  return execSync("rustc --print host-tuple").toString().trim();
}

export function stagedSidecarPath(root) {
  const triple = hostTargetTriple();
  const extension = process.platform === "win32" ? ".exe" : "";
  return join(root, "src-tauri", "binaries", `visualsweep-engine-${triple}${extension}`);
}

export function buildSidecar(root, { copy = false } = {}) {
  const triple = hostTargetTriple();
  const extension = process.platform === "win32" ? ".exe" : "";
  const source = join(root, "python-engine", "dist", `visualsweep-engine${extension}`);
  const target = stagedSidecarPath(root);
  if (!existsSync(source)) {
    throw new Error(`sidecar binary not found at ${source}. Run the PyInstaller build first.`);
  }
  if (copy) {
    mkdirSync(dirname(target), { recursive: true });
    rmSync(target, { force: true });
    cpSync(source, target, { force: true });
  }
  return target;
}

const isMain = process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1];
if (isMain) {
  const root = join(dirname(fileURLToPath(import.meta.url)), "..");
  console.log(`staged sidecar at ${buildSidecar(root, { copy: true })}`);
}
