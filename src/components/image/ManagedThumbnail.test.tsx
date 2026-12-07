import { act, render } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import type { Mock } from "vitest";
import type { ThumbnailResult } from "@/services/tauri";

type GenerateFn = (paths: string[], size: number, workers?: number) => Promise<ThumbnailResult[]>;

const { generateThumbnailsRef } = vi.hoisted(() => ({
  generateThumbnailsRef: { fn: undefined as unknown as Mock<GenerateFn> },
}));

vi.mock("@/services/tauri", () => ({
  get engine() {
    return {
      available: true,
      generateThumbnails: (...args: [string[], number, number?]) =>
        generateThumbnailsRef.fn(args[0], args[1], args[2]),
    };
  },
}));

vi.mock("@tauri-apps/api/core", () => ({
  convertFileSrc: (path: string) => `asset://${path}`,
  isTauri: () => true,
}));

import { ManagedThumbnail } from "./ManagedThumbnail";

// The thumbnail store is a module singleton, so each test gets a fresh engine
// mock; the paths used are unique per test to keep cache entries from leaking.
function readyMock() {
  const mock: Mock<GenerateFn> = vi.fn(async (slice, requested) =>
    slice.map((path) => ({
      path,
      key: `k-${path}-${requested}`,
      status: "generated" as const,
      file: `/managed/${path.replace(/[\\/]/g, "-")}-${requested}.jpg`,
      width: requested,
      height: requested,
    })),
  );
  generateThumbnailsRef.fn = mock;
  return mock;
}

describe("ManagedThumbnail", () => {
  it("starts from a placeholder and swaps in the managed file when ready", async () => {
    const path = "C:/pics/swap-a.jpg";
    const generateThumbnails = readyMock();
    const { container } = render(<ManagedThumbnail path={path} name="a" tone="ocean" size={256} />);
    const img = container.querySelector("img") as HTMLImageElement;
    expect(img.getAttribute("src")).toMatch(/^data:image\/svg\+xml/);

    // Flush the coalesced queue so the engine call completes.
    await act(async () => {
      await new Promise((resolve) => setTimeout(resolve, 0));
      void generateThumbnails;
    });
    expect(generateThumbnails).toHaveBeenCalled();
    expect(img.getAttribute("src")).toBe("asset:///managed/C:-pics-swap-a.jpg-256.jpg");
  });

  it("keeps a corrupt source on its placeholder and never loads a managed file", async () => {
    const path = "C:/pics/corrupt-b.jpg";
    generateThumbnailsRef.fn = vi.fn(async (slice) =>
      slice.map((item) => ({ path: item, key: "k", status: "corrupt" as const, file: null, width: 0, height: 0 })),
    );
    const { container } = render(<ManagedThumbnail path={path} name="b" tone="ocean" size={256} />);
    await act(async () => {
      await new Promise((resolve) => setTimeout(resolve, 0));
    });
    const img = container.querySelector("img") as HTMLImageElement;
    expect(img.getAttribute("src")).toMatch(/^data:image\/svg\+xml/);
  });

  it("opens exactly one coalesced engine call when IntersectionObserver is unavailable", async () => {
    const path = "C:/pics/offscreen-c.jpg";
    const generateThumbnails = readyMock();
    // In jsdom there is no IntersectionObserver, so the tile requests at once;
    // this pins that behaviour and that a single tile opens one coalesced call.
    render(<ManagedThumbnail path={path} name="c" tone="ocean" size={256} />);
    await act(async () => {
      await new Promise((resolve) => setTimeout(resolve, 0));
    });
    expect(generateThumbnails.mock.calls.length).toBe(1);
    expect(generateThumbnails.mock.calls[0][0]).toEqual([path]);
  });
});
