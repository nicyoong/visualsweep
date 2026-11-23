import { describe, expect, it } from "vitest";
import { thumbnailTones, thumbnailUrl } from "./thumbnails";

describe("thumbnail placeholders", () => {
  it("builds a self contained SVG data URL", () => {
    const url = thumbnailUrl("ocean");
    expect(url.startsWith("data:image/svg+xml")).toBe(true);
    expect(decodeURIComponent(url)).toContain("linearGradient");
    expect(decodeURIComponent(url)).toContain("feTurbulence");
  });

  it("uses a fallback for unknown tones", () => {
    expect(thumbnailUrl("unknown")).toBe(thumbnailUrl("ocean"));
  });

  it("covers every palette used by mock data", () => {
    expect(thumbnailTones).toContain("sunset");
    expect(thumbnailTones.length).toBeGreaterThan(3);
  });
});
