import { describe, expect, it } from "vitest";
import { formatBytes, formatCount, formatDate, formatRelative, formatScore } from "./format";

describe("format helpers", () => {
  it("formats byte sizes", () => {
    expect(formatBytes(512)).toBe("512 B");
    expect(formatBytes(2048)).toBe("2.0 KB");
    expect(formatBytes(5 * 1024 * 1024)).toBe("5.0 MB");
    expect(formatBytes(2 * 1024 * 1024 * 1024)).toBe("2.0 GB");
  });

  it("groups large counts", () => {
    expect(formatCount(1234567)).toBe("1,234,567");
  });

  it("rounds similarity scores to five percent steps", () => {
    expect(formatScore(0.973)).toBe("95%");
    expect(formatScore(1)).toBe("100%");
    expect(formatScore(0.84)).toBe("85%");
  });

  it("formats scan dates and relative times", () => {
    const iso = "2026-11-24T09:30:00Z";
    const now = new Date("2026-11-24T10:00:00Z");
    expect(formatDate(iso)).toContain("Nov 24");
    expect(formatRelative(iso, now)).toBe("30 min ago");
    expect(formatRelative("2026-11-24T09:59:30Z", now)).toBe("Just now");
  });
});
