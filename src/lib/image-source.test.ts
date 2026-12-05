import { describe, expect, it, vi, beforeEach, afterEach } from "vitest";
import { imageSource } from "./image-source";

const isTauri = vi.fn();
const convertFileSrc = vi.fn();
vi.mock("@tauri-apps/api/core", () => ({
  isTauri: (...args: unknown[]) => isTauri(...args),
  convertFileSrc: (...args: unknown[]) => convertFileSrc(...args),
}));

describe("imageSource", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });
  afterEach(() => {
    vi.resetModules();
  });

  it("uses the asset protocol URL inside the desktop app", () => {
    isTauri.mockReturnValue(true);
    convertFileSrc.mockReturnValue("http://asset.localhost/C%3A%2Fphoto.jpg");
    const source = imageSource({ path: "C:\\photo.jpg", tone: "ocean" });
    expect(source).toBe("http://asset.localhost/C%3A%2Fphoto.jpg");
    expect(convertFileSrc).toHaveBeenCalledWith("C:\\photo.jpg");
  });

  it("falls back to the tone placeholder outside the app", () => {
    isTauri.mockReturnValue(false);
    const source = imageSource({ path: "C:\\photo.jpg", tone: "ocean" });
    expect(source.startsWith("data:image/svg+xml")).toBe(true);
    expect(convertFileSrc).not.toHaveBeenCalled();
  });

  it("falls back to a placeholder when there is no real path", () => {
    isTauri.mockReturnValue(true);
    const source = imageSource({ path: "", tone: "sunset" });
    expect(source.startsWith("data:image/svg+xml")).toBe(true);
    expect(convertFileSrc).not.toHaveBeenCalled();
  });
});
