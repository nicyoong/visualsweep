import { describe, expect, it } from "vitest";
import { appReducer, initialState } from "./appStore";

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
  const config = { folder: "C:/Users/Admin/Pictures", includeSubfolders: true, mode: "similar", threshold: 90 } as const;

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
});
