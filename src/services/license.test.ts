import { describe, expect, it } from "vitest";
import { license } from "./license";

describe("license service", () => {
  it("reports availability from the Tauri runtime", () => {
    expect(license.available).toBe(false);
  });

  it("returns null from status() when not in Tauri", async () => {
    expect(await license.status()).toBeNull();
  });

  it("returns null from activate() when not in Tauri", async () => {
    expect(await license.activate("XXXXXX")).toBeNull();
  });

  it("returns null from deactivate() when not in Tauri", async () => {
    expect(await license.deactivate()).toBeNull();
  });
});
