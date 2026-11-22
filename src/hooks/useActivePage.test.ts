import { renderHook, waitFor } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { useActivePage } from "./useActivePage";

describe("useActivePage", () => {
  it("defaults to Dashboard", () => {
    const { result } = renderHook(() => useActivePage());
    expect(result.current).toBe("Dashboard");
  });

  it("follows the location hash", async () => {
    const { result } = renderHook(() => useActivePage());
    window.location.hash = "#results";
    await waitFor(() => expect(result.current).toBe("Results"));
  });
});
