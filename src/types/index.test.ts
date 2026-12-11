import { describe, expect, it } from "vitest";
import { pageNames, type AppSettings, type DuplicateGroup } from "./index";

describe("domain types", () => {
  it("lists every navigable page", () => {
    expect(pageNames).toEqual([
      "Dashboard", "Scan", "Results", "Quarantine", "Settings",
      "License", "About", "Version", "Privacy", "Eula",
      "Install", "Guide", "Troubleshoot", "Changelog",
    ]);
  });

  it("accepts realistic mock shapes", () => {
    const group: DuplicateGroup = {
      id: "g1",
      kind: "exact",
      score: 1,
      savingsBytes: 2048,
      images: [],
    };
    const settings: AppSettings = {
      threshold: 90,
      threads: 4,
      cacheThumbnails: true,
      cacheLimitMb: 500,
      quarantinePath: "C:/Users/Admin/Pictures/VisualSweep Quarantine",
      theme: "Dark",
    };
    expect(group.kind).toBe("exact");
    expect(settings.threads).toBe(4);
  });
});
