import { describe, expect, it } from "vitest";
import { progressHandled, routeTerminal, terminalError, toGroups } from "./engine";

const group = {
  id: "g1",
  kind: "exact",
  savingsBytes: 200,
  members: [
    { path: "C:/pics/a.jpg", width: 10, height: 8, fileSize: 100 },
    { path: "C:/pics/b.jpg", width: 10, height: 8, fileSize: 100 },
  ],
};

describe("toGroups", () => {
  it("maps engine members into image records", () => {
    const [mapped] = toGroups([group]);
    expect(mapped.id).toBe("g1");
    expect(mapped.kind).toBe("exact");
    expect(mapped.savingsBytes).toBe(200);
    expect(mapped.images[0]).toMatchObject({ id: "C:/pics/a.jpg", name: "a.jpg", width: 10, height: 8, sizeBytes: 100 });
    expect(mapped.images[0].tone).toBeTruthy();
  });

  it("treats a non exact group as similar and keeps a stable score", () => {
    const [mapped] = toGroups([{ id: "g2", kind: "visual", savingsBytes: 10, members: [] }]);
    expect(mapped.kind).toBe("similar");
    expect(mapped.score).toBe(0.9);
    expect(mapped.images).toEqual([]);
  });

  it("unwraps the { groups: [...] } envelope the engine returns", () => {
    const [mapped] = toGroups({ groups: [group] });
    expect(mapped.id).toBe("g1");
    expect(mapped.images).toHaveLength(2);
  });

  it("returns an empty list for malformed payloads", () => {
    expect(toGroups(null)).toEqual([]);
    expect(toGroups({})).toEqual([]);
  });

  it("counts processed, cached and failed as handled images", () => {
    expect(progressHandled({ processed: 0, cached: 249, failed: 0 })).toBe(249);
    expect(progressHandled({ processed: 3, cached: 1, failed: 2 })).toBe(6);
    expect(progressHandled({ processed: 0, cached: 0, failed: 0 })).toBe(0);
  });
});

describe("terminal routing", () => {
  it("maps each terminal payload to the right action", () => {
    expect(routeTerminal({})).toBe("complete");
    expect(routeTerminal({ cancelled: true })).toBe("cancel");
    expect(routeTerminal({ terminated: true })).toBe("error");
    expect(routeTerminal({ error: "boom" })).toBe("error");
  });

  it("builds a readable error message with a fallback", () => {
    expect(terminalError({ error: "no db" })).toBe("no db");
    expect(terminalError({})).toContain("unexpectedly");
  });
});
