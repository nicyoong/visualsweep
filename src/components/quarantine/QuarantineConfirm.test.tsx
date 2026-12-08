import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { QuarantineConfirm } from "./QuarantineConfirm";

const images = [
  { id: "i1", name: "IMG_2041.jpg", path: "C:/Pics/IMG_2041.jpg", width: 4, height: 3, sizeBytes: 4200000, tone: "ocean", takenAt: "2026-08-14T00:00:00Z" },
  { id: "i2", name: "IMG_2041 copy.jpg", path: "C:/Pics/IMG_2041 copy.jpg", width: 4, height: 3, sizeBytes: 4200000, tone: "ocean", takenAt: "2026-08-14T00:00:00Z" },
];

function renderDialog() {
  return render(
    <QuarantineConfirm images={images} quarantinePath="C:/Pics/VisualSweep Quarantine" onConfirm={() => {}} onCancel={() => {}} />,
  );
}

describe("QuarantineConfirm", () => {
  it("shows the file preview, count and total size", () => {
    renderDialog();
    expect(screen.getByRole("dialog", { name: "Confirm quarantine" })).toBeTruthy();
    expect(screen.getByText(/files selected/)).toBeTruthy();
    expect(screen.getByText(/total size/)).toBeTruthy();
    expect(screen.getByText("8.0 MB")).toBeTruthy();
    expect(screen.getByText("IMG_2041.jpg")).toBeTruthy();
    expect(screen.getByText("IMG_2041 copy.jpg")).toBeTruthy();
  });

  it("asks for explicit confirmation and offers a cancel path", () => {
    const onCancel = vi.fn();
    const onConfirm = vi.fn();
    render(
      <QuarantineConfirm images={images} quarantinePath="Q" onConfirm={onConfirm} onCancel={onCancel} />,
    );
    expect(screen.getByRole("button", { name: "Move to Quarantine" })).toBeTruthy();
    screen.getByRole("button", { name: "Cancel" }).click();
    expect(onCancel).toHaveBeenCalled();
    expect(onConfirm).not.toHaveBeenCalled();
  });
});
