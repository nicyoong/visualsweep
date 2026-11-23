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
