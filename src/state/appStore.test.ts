import { describe, expect, it } from "vitest";
import { appReducer, initialState } from "./appStore";
import type { DuplicateGroup, QuarantineItem } from "@/types";

describe("quarantine load replaces the held list", () => {
  it("swaps in the engine held files and clears the previous list", () => {
    const held: QuarantineItem[] = [
      { id: "quarantine-op1-0", name: "a.jpg", originalPath: "C:/P/a.jpg", quarantinePath: "C:/Q/a.jpg", sizeBytes: 10, at: "2026-01-01T00:00:00Z" },
    ];
    const next = appReducer(initialState, { type: "quarantine/load", items: held, at: "2026-01-01T00:00:00Z" });
    expect(next.quarantine).toEqual(held);
  });
});

describe("app store settings and selection", () => {
  it("updates settings without losing other values", () => {
    const next = appReducer(initialState, { type: "settings/update", patch: { threads: 8 } });
    expect(next.settings.threads).toBe(8);
    expect(next.settings.threshold).toBe(initialState.settings.threshold);
  });

  it("toggles and clears image selection", () => {
    const selected = appReducer(initialState, { type: "selection/toggle", id: "i1" });
    expect(selected.selected).toEqual(["i1"]);
    const removed = appReducer(selected, { type: "selection/toggle", id: "i1" });
    expect(removed.selected).toEqual([]);
    const again = appReducer(removed, { type: "selection/toggle", id: "i2" });
    expect(appReducer(again, { type: "selection/clear" }).selected).toEqual([]);
  });

  it("never mutates the original state", () => {
    appReducer(initialState, { type: "settings/update", patch: { threads: 2 } });
    expect(initialState.settings.threads).toBe(4);
  });
});

describe("scan state transitions", () => {
  const config = { folder: "C:/Users/Admin/Pictures", includeSubfolders: true, threads: 4, mode: "similar", threshold: 90 } as const;

  it("starts and advances a scan", () => {
    let state = appReducer(initialState, { type: "scan/start", config });
    expect(state.scan.status).toBe("running");
    state = appReducer(state, { type: "scan/tick", processed: 3, discovered: 4, current: "IMG_2041.jpg" });
    expect(state.scan.progress).toBe(75);
    expect(state.scan.current).toBe("IMG_2041.jpg");
  });

  it("records completion and exact mode results", () => {
    let state = appReducer(initialState, {
      type: "scan/start",
      config: { ...config, mode: "exact" },
    });
    state = appReducer(state, { type: "scan/finish", at: "2026-11-24T09:00:00Z" });
    expect(state.scan.status).toBe("complete");
    expect(state.groups.every((group) => group.kind === "exact")).toBe(true);
    expect(state.activity[0].label).toBe("Scan complete");
  });

  it("records cancellation and errors", () => {
    let state = appReducer(initialState, { type: "scan/start", config });
    state = appReducer(state, { type: "scan/cancel", at: "2026-11-24T09:01:00Z" });
    expect(state.scan.status).toBe("cancelled");
    state = appReducer(state, { type: "scan/error", message: "Folder unavailable" });
    expect(state.error).toBe("Folder unavailable");
  });

  it("marks a scan complete and applies real groups", () => {
    let state = appReducer(initialState, { type: "scan/start", config });
    state = appReducer(state, { type: "scan/complete", at: "2026-11-24T09:02:00Z" });
    expect(state.scan.status).toBe("complete");
    const group: DuplicateGroup = { id: "g9", kind: "similar", score: 0.9, savingsBytes: 5, images: [] };
    state = appReducer(state, { type: "groups/apply", groups: [group] });
    expect(state.groups).toEqual([group]);
    expect(state.activity[0].label).toBe("Scan complete");
  });
});

describe("safe quarantine workflow", () => {
  it("moves only selected files and never deletes them", () => {
    let state = appReducer(initialState, { type: "selection/toggle", id: "i1" });
    state = appReducer(state, { type: "quarantine/selected", at: "2026-11-24T09:10:00Z" });
    expect(state.selected).toEqual([]);
    expect(state.quarantine[0].name).toBe("IMG_2041.jpg");
    expect(state.quarantine[0].originalPath).not.toBe(state.quarantine[0].quarantinePath);
    expect(state.groups.flatMap((group) => group.images).some((image) => image.id === "i1")).toBe(false);
  });

  it("drops groups that no longer have a pair", () => {
    const selected = ["i7", "i8"].reduce(
      (state, id) => appReducer(state, { type: "selection/toggle", id }),
      initialState,
    );
    const next = appReducer(selected, { type: "quarantine/selected", at: "2026-11-24T09:11:00Z" });
    expect(next.groups.some((group) => group.id === "group-3")).toBe(false);
  });

  it("restores a quarantined file to its group", () => {
    let state = appReducer(initialState, { type: "selection/toggle", id: "i1" });
    state = appReducer(state, { type: "quarantine/selected", at: "2026-11-24T09:12:00Z" });
    const id = state.quarantine[0].id;
    state = appReducer(state, { type: "quarantine/restore", id, at: "2026-11-24T09:13:00Z" });
    expect(state.quarantine.some((item) => item.id === id)).toBe(false);
    expect(state.groups[0].images.some((image) => image.id === "i1")).toBe(true);
    expect(state.activity[0].label).toBe("File restored");
  });

  it("requires an explicit confirmation before moving files", () => {
    let state = appReducer(initialState, { type: "selection/toggle", id: "i1" });
    state = appReducer(state, { type: "quarantine/request-confirm" });
    expect(state.pending?.map((image) => image.id)).toEqual(["i1"]);
    expect(state.quarantine).toEqual(initialState.quarantine);
    state = appReducer(state, { type: "quarantine/cancel-confirm" });
    expect(state.pending).toBeNull();
    state = appReducer(state, { type: "quarantine/request-confirm" });
    state = appReducer(state, { type: "quarantine/selected", at: "2026-11-24T09:14:00Z" });
    expect(state.pending).toBeNull();
    expect(state.quarantine.some((item) => item.id === "quarantine-i1")).toBe(true);
  });
});
