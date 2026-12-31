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

  it("maps a group missing its optional keys to safe defaults", () => {
    const [mapped] = toGroups([{ kind: "exact" }]);
    expect(mapped).toMatchObject({ id: "", kind: "exact", score: 1, savingsBytes: 0, images: [] });
  });

  it("drops non string members into an empty group instead of throwing", () => {
    const [mapped] = toGroups([{ id: "g3", kind: "exact", savingsBytes: 5, members: [null, undefined, 42] }]);
    expect(mapped.images).toHaveLength(3);
    expect(mapped.images[0]).toMatchObject({ id: "", name: "", path: "" });
  });

  it("rejects an envelope whose groups key is not a list", () => {
    expect(toGroups({ groups: "nope" })).toEqual([]);
    expect(toGroups({ groups: 7 })).toEqual([]);
  });
});

describe("terminal routing", () => {
  it("maps each terminal payload to the right action", () => {
    expect(routeTerminal({})).toBe("complete");
    expect(routeTerminal({ cancelled: true })).toBe("cancel");
    expect(routeTerminal({ terminated: true })).toBe("error");
    expect(routeTerminal({ error: "boom" })).toBe("error");
  });

  it("keeps a falsy cancel flag on the complete path", () => {
    // A successful scan reports cancelled as false and must not be treated as a cancel.
    expect(routeTerminal({ cancelled: false })).toBe("complete");
    expect(routeTerminal({})).toBe("complete");
  });

  it("lets a terminated process beat a concurrent cancel flag", () => {
    // If the engine dies while a cancel is in flight the error surface wins, so
    // the UI shows a failure rather than a clean cancel.
    expect(routeTerminal({ terminated: true, cancelled: true })).toBe("error");
  });

  it("builds a readable error message with a fallback", () => {
    expect(terminalError({ error: "no db" })).toBe("no db");
    expect(terminalError({})).toContain("unexpectedly");
  });

  it("renders a structured error object as its message, not [object Object]", () => {
    // The engine may forward { code, message } on a terminal event; the UI must
    // surface the message text rather than stringify the whole object.
    expect(terminalError({ error: { code: "scan_failed", message: "engine exploded" } })).toBe("engine exploded");
    // A structured error with no message falls back to the generic text.
    expect(terminalError({ error: { code: "scan_failed" } })).toContain("unexpectedly");
    // A non object error that is not a string is treated as the fallback.
    expect(terminalError({ error: 42 })).toContain("unexpectedly");
  });
});
