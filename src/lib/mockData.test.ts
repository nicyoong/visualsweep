import { describe, expect, it } from "vitest";
import { mockGroups } from "./mockData";

describe("mock duplicate groups", () => {
  it("mixes exact and visually similar groups", () => {
    expect(mockGroups.some((group) => group.kind === "exact")).toBe(true);
    expect(mockGroups.some((group) => group.kind === "similar")).toBe(true);
  });

  it("keeps only plausible similarity scores", () => {
    for (const group of mockGroups) {
      expect(group.score).toBeGreaterThan(0);
      expect(group.score).toBeLessThanOrEqual(1);
      expect(group.images.length).toBeGreaterThan(1);
    }
  });

  it("reports savings smaller than the sum of its images", () => {
    for (const group of mockGroups) {
      const total = group.images.reduce((sum, item) => sum + item.sizeBytes, 0);
      expect(group.savingsBytes).toBeLessThan(total);
    }
  });
});
