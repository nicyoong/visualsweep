import { describe, expect, it } from "vitest";
import { APP_NAME, windowTitle } from "./appInfo";

describe("appInfo", () => {
  it("exposes the application name", () => {
    expect(APP_NAME).toBe("VisualSweep");
  });

  it("builds a window title", () => {
    expect(windowTitle("Scan")).toBe("VisualSweep - Scan");
  });
});
