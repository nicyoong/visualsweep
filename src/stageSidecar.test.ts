import { describe, expect, it } from "vitest";
import { buildSidecar, hostTargetTriple, stagedSidecarPath } from "../scripts/stage-sidecar.mjs";

describe("sidecar staging script", () => {
  it("targets the binaries folder with the host triple suffix", () => {
    const target = stagedSidecarPath("C:/repo");
    const base = target.split(/[\\/]/).pop();
    const expectedExtension = process.platform === "win32" ? ".exe" : "";
    expect(base).toBe(`visualsweep-engine-${hostTargetTriple()}${expectedExtension}`);
    expect(target).toContain("binaries");
  });

  it("throws when the built binary is missing and does not write", () => {
    expect(() => buildSidecar("C:/definitely/missing", { copy: false })).toThrow(/not found/);
  });
});
