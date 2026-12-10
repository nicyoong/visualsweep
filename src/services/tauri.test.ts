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

  it("forwards the managed thumbnail request and unwraps the engine payload", async () => {
    vi.mocked(isTauri).mockReturnValue(true);
    const results = [{ path: "C:/a.jpg", key: "k", status: "generated", file: "/managed/k.jpg", width: 256, height: 256 }];
    // The Rust command returns a wrapped object, not a bare array. The bridge
    // must unwrap it, or the store iterates an object and no thumbnail records.
    vi.mocked(invoke).mockResolvedValue({ thumbnails: results, storage: "/managed" } as never);
    const got = await engine.generateThumbnails(["C:/a.jpg"], 256, 8);
    expect(invoke).toHaveBeenCalledWith("generate_thumbnails", { images: ["C:/a.jpg"], size: 256, workers: 8 });
    expect(got).toEqual(results);
  });

  it("returns an empty list when the engine omits the thumbnail array", async () => {
    vi.mocked(isTauri).mockReturnValue(true);
    vi.mocked(invoke).mockResolvedValue({ thumbnails: undefined, storage: "/managed" } as never);
    await expect(engine.generateThumbnails(["C:/a.jpg"], 256, 8)).resolves.toEqual([]);
  });
});

describe("engine bridge quarantine calls outside the Tauri runtime", () => {
  it("resolves to null without touching the filesystem", async () => {
    vi.mocked(isTauri).mockReturnValue(false);
    await expect(engine.quarantineFiles(["C:/a.jpg"])).resolves.toBeNull();
    await expect(engine.restoreOperation("op-1")).resolves.toBeNull();
    await expect(engine.quarantineHistory(5)).resolves.toBeNull();
    await expect(engine.restoreQuarantineFile("op-1", 2)).resolves.toBeNull();
    await expect(engine.quarantineList()).resolves.toBeNull();
  });
});

describe("engine bridge quarantine calls inside the Tauri runtime", () => {
  it("forwards quarantine, restore and history to the matching commands", async () => {
    vi.mocked(isTauri).mockReturnValue(true);
    vi.mocked(invoke).mockResolvedValue({} as never);
    await engine.quarantineFiles(["C:/a.jpg", "C:/b.jpg"]);
    expect(invoke).toHaveBeenLastCalledWith("quarantine_files", { paths: ["C:/a.jpg", "C:/b.jpg"] });
    await engine.restoreOperation("op-1");
    expect(invoke).toHaveBeenLastCalledWith("restore_operation", { opId: "op-1" });
    await engine.quarantineHistory(5);
    expect(invoke).toHaveBeenLastCalledWith("quarantine_history", { limit: 5 });
    await engine.restoreQuarantineFile("op-1", 2);
    expect(invoke).toHaveBeenLastCalledWith("restore_quarantine_file", { opId: "op-1", seq: 2 });
    vi.mocked(invoke).mockResolvedValue({ items: [], quarantineRoot: "C:/Pics/VisualSweep Quarantine" } as never);
    const got = await engine.quarantineList();
    expect(invoke).toHaveBeenLastCalledWith("quarantine_list");
    expect(got?.items).toEqual([]);
  });
});

describe("engine bridge thumbnail call outside the Tauri runtime", () => {
  it("returns an empty thumbnail list instead of touching the filesystem", async () => {
    vi.mocked(isTauri).mockReturnValue(false);
    await expect(engine.generateThumbnails(["C:/a.jpg"], 256, 4)).resolves.toEqual([]);
  });
});
