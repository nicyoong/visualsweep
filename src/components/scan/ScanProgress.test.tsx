import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import type { ScanState } from "@/state/appStore";
import { ScanProgress } from "./ScanProgress";

const scan: ScanState = {
  status: "running",
  folder: "C:/Users/Admin/Pictures",
  mode: "similar",
  processed: 6,
  discovered: 24,
  current: "IMG_2041.jpg",
  progress: 25,
};

describe("ScanProgress", () => {
  it("shows an empty prompt before scanning", () => {
    render(<ScanProgress scan={{ ...scan, status: "idle" }} error={null} />);
    expect(screen.getByText("No scan running")).toBeTruthy();
  });

  it("shows live counts and the current filename", () => {
    render(<ScanProgress scan={scan} error={null} />);
    expect(screen.getByText("IMG_2041.jpg")).toBeTruthy();
    expect(screen.getByRole("progressbar").getAttribute("aria-valuenow")).toBe("25");
    expect(screen.getByText("24")).toBeTruthy();
  });

  it("shows a failure state", () => {
    render(<ScanProgress scan={scan} error="Folder unavailable" />);
    expect(screen.getByRole("alert").textContent).toContain("Folder unavailable");
  });
});
