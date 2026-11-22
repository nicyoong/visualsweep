import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const pkg = JSON.parse(readFileSync(join(root, "package.json"), "utf8"));
const required = {
  dependencies: ["react", "react-dom", "lucide-react", "@tauri-apps/api", "@tauri-apps/plugin-opener", "class-variance-authority", "clsx", "tailwind-merge", "@radix-ui/react-slot"],
  devDependencies: ["vite", "typescript", "vitest", "tailwindcss", "@tailwindcss/vite", "@tauri-apps/cli", "@vitejs/plugin-react", "jsdom", "@testing-library/react"],
};
for (const [group, names] of Object.entries(required)) {
  for (const name of names) {
    if (!pkg[group]?.[name]) throw new Error(`missing ${group} entry: ${name}`);
  }
}
for (const script of ["dev", "build", "test", "tauri"]) {
  if (!pkg.scripts?.[script]) throw new Error(`missing script: ${script}`);
}
const lock = JSON.parse(readFileSync(join(root, "package-lock.json"), "utf8"));
if (lock.lockfileVersion < 3) throw new Error("unexpected lockfile version");
console.log("manifest and lockfile verified");
