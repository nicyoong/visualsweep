import { describe, expect, it } from "vitest";
import { dirname } from "node:path";
import { buildSidecar, hostTargetTriple, stagedSidecarPath } from "../scripts/stage-sidecar.mjs";

describe("sidecar staging script", () => {
  it("targets the binaries folder with the host triple suffix", () => {
    const target = stagedSidecarPath("C:/repo");
    const base = target.split(/[\\/]/).pop();
    expect(base).toBe(`visualsweep-engine-${hostTargetTriple()}.exe`);
    expect(target).toContain("binaries");
  });

  it("throws when the built binary is missing and does not write", () => {
    expect(() => buildSidecar("C:/definitely/missing", { copy: false })).toThrow(/not found/);
  });
});
