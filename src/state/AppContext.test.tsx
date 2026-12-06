import { act, renderHook } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import type { ReactNode } from "react";
import { AppProvider, useApp } from "./AppContext";

const wrapper = ({ children }: { children: ReactNode }) => <AppProvider>{children}</AppProvider>;
const config = { folder: "C:/Users/Admin/Pictures", includeSubfolders: true, threads: 4, mode: "exact", threshold: 90 } as const;

describe("AppProvider", () => {
  beforeEach(() => vi.useFakeTimers());
  afterEach(() => vi.useRealTimers());

  it("runs a scan to completion", () => {
    const { result } = renderHook(() => useApp(), { wrapper });
    act(() => result.current.startScan(config));
    act(() => vi.advanceTimersByTime(2000));
    expect(result.current.state.scan.status).toBe("complete");
    expect(result.current.state.scan.progress).toBe(100);
  });

  it("stops a scan on cancel", () => {
    const { result } = renderHook(() => useApp(), { wrapper });
    act(() => result.current.startScan(config));
    act(() => vi.advanceTimersByTime(250));
    act(() => result.current.cancelScan());
    act(() => vi.advanceTimersByTime(1000));
    expect(result.current.state.scan.status).toBe("cancelled");
  });

  it("updates settings", () => {
    const { result } = renderHook(() => useApp(), { wrapper });
    act(() => result.current.updateSettings({ threads: 6 }));
    expect(result.current.state.settings.threads).toBe(6);
  });

  it("resolves the folder picker to null outside the desktop app", async () => {
    const { result } = renderHook(() => useApp(), { wrapper });
    await expect(result.current.pickFolder()).resolves.toBeNull();
  });
});
