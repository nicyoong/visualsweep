import { describe, expect, it } from "vitest";
import { engine } from "./tauri";

describe("engine bridge outside the Tauri runtime", () => {
  it("reports itself unavailable and returns safe empty values", async () => {
    expect(engine.available).toBe(false);
    await expect(engine.pickFolder()).resolves.toBeNull();
    await expect(engine.scanStats()).resolves.toBeNull();
    await expect(engine.duplicateGroups("similar", 90)).resolves.toEqual([]);
    const unlisten = await engine.subscribe({ onProgress: () => {}, onTerminal: () => {} });
    expect(unlisten).toEqual([]);
  });

  it("lets lifecycle calls resolve without touching the filesystem", async () => {
    await expect(engine.startScan({ folder: "C:/x", includeSubfolders: true, mode: "similar", threshold: 90 })).resolves.toBeUndefined();
    await expect(engine.cancelScan()).resolves.toBeUndefined();
  });
});
