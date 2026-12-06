import { beforeEach, describe, expect, it, vi } from "vitest";
import { invoke, isTauri } from "@tauri-apps/api/core";
import { engine } from "./tauri";

vi.mock("@tauri-apps/api/core", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@tauri-apps/api/core")>();
  return { ...actual, invoke: vi.fn(), isTauri: vi.fn() };
});

beforeEach(() => {
  vi.mocked(invoke).mockReset();
  vi.mocked(isTauri).mockReturnValue(false);
});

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
    await expect(engine.startScan({ folder: "C:/x", includeSubfolders: true, threads: 4, mode: "similar", threshold: 90 })).resolves.toBeUndefined();
    await expect(engine.cancelScan()).resolves.toBeUndefined();
  });
});

describe("engine bridge forwarding inside the Tauri runtime", () => {
  it("passes the thread count through to the scan command", async () => {
    vi.mocked(isTauri).mockReturnValue(true);
    vi.mocked(invoke).mockResolvedValue(undefined);
    await engine.startScan({ folder: "C:/pics", includeSubfolders: false, threads: 16, mode: "exact", threshold: 85 });
    expect(invoke).toHaveBeenCalledWith("start_scan", { root: "C:/pics", includeSubdirectories: false, threads: 16 });
  });
});
