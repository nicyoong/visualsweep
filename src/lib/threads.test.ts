import { describe, expect, it } from "vitest";
import { machineThreadCap, MAX_SCAN_THREADS } from "./threads";

describe("machine thread cap", () => {
  it("uses the lower of the machine cores and the hard limit", () => {
    expect(machineThreadCap(4)).toBe(4);
    expect(machineThreadCap(8)).toBe(8);
    expect(machineThreadCap(24)).toBe(MAX_SCAN_THREADS);
    expect(machineThreadCap(128)).toBe(MAX_SCAN_THREADS);
  });

  it("falls back to four cores when the core count is broken", () => {
    expect(machineThreadCap(0)).toBe(4);
    expect(machineThreadCap(NaN)).toBe(4);
    expect(machineThreadCap(undefined)).toBe(4);
  });

  it("honours a smaller hard limit for constrained runs", () => {
    expect(machineThreadCap(32, 16)).toBe(16);
    expect(machineThreadCap(4, 16)).toBe(4);
  });
});
