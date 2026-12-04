import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import type { ImageRecord } from "@/types";
import { ImagePreview } from "./ImagePreview";

const image: ImageRecord = {
  id: "i1",
  name: "IMG_2041.jpg",
  path: "C:/Users/Admin/Pictures/IMG_2041.jpg",
  width: 4032,
  height: 3024,
  sizeBytes: 4230000,
  tone: "ocean",
  takenAt: "2026-08-14T17:22:00Z",
};

describe("ImagePreview", () => {
  it("shows file information and the original path", () => {
    render(<ImagePreview image={image} onClose={() => undefined} />);
    expect(screen.getByRole("dialog", { name: "Preview IMG_2041.jpg" })).toBeTruthy();
    expect(screen.getByText("C:/Users/Admin/Pictures/IMG_2041.jpg")).toBeTruthy();
    expect(screen.getByText("4032 x 3024 px")).toBeTruthy();
  });

  it("zooms and closes", () => {
    const onClose = vi.fn();
    render(<ImagePreview image={image} onClose={onClose} />);
    fireEvent.click(screen.getByRole("button", { name: "Zoom in" }));
    expect(screen.getByAltText("IMG_2041.jpg").getAttribute("data-zoom")).toBe("1.25");
    fireEvent.click(screen.getByRole("button", { name: "Close preview" }));
    expect(onClose).toHaveBeenCalled();
  });

  it("renders nothing without an image", () => {
    const { container } = render(<ImagePreview image={null} onClose={() => undefined} />);
    expect(container.firstChild).toBeNull();
  });
});
