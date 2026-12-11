import { act, renderHook } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import type { ReactNode } from "react";
import { AppProvider, useApp } from "./AppContext";
import { engine } from "@/services/tauri";

vi.mock("@/services/tauri", () => ({
  engine: {
    available: true,
    startScan: vi.fn().mockResolvedValue(undefined),
    cancelScan: vi.fn().mockResolvedValue(undefined),
    duplicateGroups: vi.fn().mockResolvedValue([]),
    pickFolder: vi.fn().mockResolvedValue("C:/Pics"),
    subscribe: vi.fn().mockResolvedValue([]),
    quarantineList: vi.fn().mockResolvedValue(null),
    quarantineFiles: vi.fn().mockResolvedValue(null),
    restoreQuarantineFile: vi.fn().mockResolvedValue(null),
  },
}));

const wrapper = ({ children }: { children: ReactNode }) => <AppProvider>{children}</AppProvider>;
const config = { folder: "C:/Pics", includeSubfolders: true, threads: 4, mode: "similar", threshold: 90 } as const;

describe("AppProvider wired to the engine", () => {
  it("forwards a started scan to the engine instead of the mock timer", () => {
    const { result } = renderHook(() => useApp(), { wrapper });
    act(() => result.current.startScan(config));
    expect(result.current.state.scan.status).toBe("running");
    expect(vi.mocked(engine.startScan)).toHaveBeenCalledWith(config);
  });

  it("forwards a cancel to the engine", () => {
    const { result } = renderHook(() => useApp(), { wrapper });
    act(() => result.current.startScan(config));
    act(() => result.current.cancelScan());
    expect(vi.mocked(engine.cancelScan)).toHaveBeenCalled();
  });

  it("routes the folder picker through the validated Rust command", async () => {
    const { result } = renderHook(() => useApp(), { wrapper });
    await expect(result.current.pickFolder()).resolves.toBe("C:/Pics");
    expect(vi.mocked(engine.pickFolder)).toHaveBeenCalled();
  });

  it("starts the desktop app with no fixture groups so zero results show no tiles", () => {
    const { result } = renderHook(() => useApp(), { wrapper });
    expect(result.current.state.groups).toEqual([]);
    expect(result.current.state.quarantine).toEqual([]);
    expect(result.current.state.activity).toEqual([]);
  });
});
