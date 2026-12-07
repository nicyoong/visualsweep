import { describe, expect, it, vi } from "vitest";
import type { Mock } from "vitest";
import type { ThumbnailResult } from "@/services/tauri";

type GenerateFn = (paths: string[], size: number, workers?: number) => Promise<ThumbnailResult[]>;

// The mock factories are hoisted above the imports, so the shared functions
// they call must live in vi.hoisted to be initialised in time.
const { convertFileSrc, generateThumbnailsRef } = vi.hoisted(() => ({
  convertFileSrc: vi.fn((path: string) => `asset://${path}`),
  generateThumbnailsRef: { fn: undefined as unknown as Mock<GenerateFn> },
}));

vi.mock("@tauri-apps/api/core", () => ({
  convertFileSrc: convertFileSrc,
  isTauri: () => true,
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

import { ThumbnailStore } from "./thumbnail-store";

function readyResults(paths: string[], size: number): ThumbnailResult[] {
  return paths.map((path) => ({
    path,
    key: `k-${path}-${size}`,
    status: "generated",
    file: `/managed/${path.replace(/[\\/]/g, "-")}-${size}.jpg`,
    width: size,
    height: size,
  }));
}

function corruptResults(paths: string[], _size = 0, _workers = 0): ThumbnailResult[] {
  return paths.map((path) => ({ path, key: "k", status: "corrupt", file: null, width: 0, height: 0 }));
}

function useGenerate(fn: GenerateFn): Mock<GenerateFn> {
  const mock = vi.fn(fn);
  generateThumbnailsRef.fn = mock;
  return mock;
}

describe("ThumbnailStore", () => {
  it("coalesces overlapping enqueues into one engine call", async () => {
    const generateThumbnails = useGenerate(async (slice, size) => readyResults(slice, size));
    const store = new ThumbnailStore();
    const a = store.enqueue(["C:/pics/a.jpg", "C:/pics/b.jpg"], 256, 4);
    const b = store.enqueue(["C:/pics/a.jpg"], 256, 4);
    await a;
    await b;
    expect(generateThumbnails).toHaveBeenCalledTimes(1);
  });

  it("splits a large request into bounded chunks", async () => {
    const generateThumbnails = useGenerate(async (slice, size) => readyResults(slice, size));
    const store = new ThumbnailStore();
    const paths = Array.from({ length: 120 }, (_, i) => `C:/pics/i${i}.jpg`);
    await store.enqueue(paths, 64, 4);
    expect(generateThumbnails.mock.calls.length).toBe(3);
    expect(generateThumbnails.mock.calls.map((call) => call[0].length)).toEqual([48, 48, 24]);
  });

  it("never regenerates an image that is already ready", async () => {
    const generateThumbnails = useGenerate(async (slice, size) => readyResults(slice, size));
    const store = new ThumbnailStore();
    await store.enqueue(["C:/pics/a.jpg"], 256, 4);
    expect(store.status("C:/pics/a.jpg", 256)).toBe("ready");
    const callsSoFar = generateThumbnails.mock.calls.length;
    await store.enqueue(["C:/pics/a.jpg"], 256, 4);
    expect(generateThumbnails.mock.calls.length).toBe(callsSoFar);
  });

  it("returns a managed URL when ready and a placeholder while pending", async () => {
    useGenerate(async (slice, size) => readyResults(slice, size));
    const store = new ThumbnailStore();
    expect(store.url("C:/pics/a.jpg", "ocean", 256).startsWith("data:image/svg+xml")).toBe(true);
    await store.enqueue(["C:/pics/a.jpg"], 256, 4);
    expect(store.url("C:/pics/a.jpg", "ocean", 256)).toBe("asset:///managed/C:-pics-a.jpg-256.jpg");
    expect(convertFileSrc).toHaveBeenCalled();
  });

  it("reports a corrupt source without crashing the store", async () => {
    useGenerate(async (slice, size, workers) => corruptResults(slice, size, workers));
    const store = new ThumbnailStore();
    await store.enqueue(["C:/pics/broken.jpg"], 256, 4);
    expect(store.status("C:/pics/broken.jpg", 256)).toBe("corrupt");
    expect(store.url("C:/pics/broken.jpg", "ocean", 256).startsWith("data:image/svg+xml")).toBe(true);
  });

  it("notifies subscribers when a requested path resolves", async () => {
    useGenerate(async (slice, size) => readyResults(slice, size));
    const store = new ThumbnailStore();
    const seen: string[] = [];
    const unsubscribe = store.subscribe("C:/pics/a.jpg", () => {
      seen.push(store.status("C:/pics/a.jpg", 256));
    });
    await store.enqueue(["C:/pics/a.jpg"], 256, 4);
    unsubscribe();
    expect(seen).toEqual(["ready"]);
  });

  it("keeps card and preview sizes as separate cache entries", async () => {
    const generateThumbnails = useGenerate(async (slice, size) => readyResults(slice, size));
    const store = new ThumbnailStore();
    await store.enqueue(["C:/pics/a.jpg"], 256, 4);
    await store.enqueue(["C:/pics/a.jpg"], 1024, 4);
    expect(generateThumbnails.mock.calls.length).toBe(2);
    expect(store.sizeOf(256)).toBe(1);
    expect(store.sizeOf(1024)).toBe(1);
  });

  it("bounds the engine calls for a several thousand result gallery", async () => {
    const generateThumbnails = useGenerate(async (slice, size) => readyResults(slice, size));
    const store = new ThumbnailStore();
    // Simulate a results page painting 5,000 cards at once. Each card enqueues
    // its own path, but the store coalesces them, so the engine is hit in
    // bounded chunks, never once per card.
    const cardCount = 5000;
    const paths = Array.from({ length: cardCount }, (_, i) => `C:/pics/${i}.jpg`);
    const promises = paths.map((path) => store.enqueue([path], 256, 4));
    await Promise.all(promises);

    expect(generateThumbnails.mock.calls.length).toBe(Math.ceil(cardCount / 48));
    expect(store.sizeOf(256)).toBe(cardCount);
    // Every card ends up ready, which is what the UI needs to swap tiles in.
    expect(store.status(paths[0], 256)).toBe("ready");
    expect(store.status(paths[cardCount - 1], 256)).toBe("ready");
  });
});
