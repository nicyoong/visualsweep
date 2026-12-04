import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import type { ImageRecord } from "@/types";
import { DuplicateImageCard } from "./DuplicateImageCard";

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

describe("DuplicateImageCard", () => {
  it("shows metadata and a keep label", () => {
    render(<DuplicateImageCard image={image} selected={false} keep onToggle={() => undefined} onPreview={() => undefined} />);
    expect(screen.getByText("4032 x 3024 - 4.0 MB")).toBeTruthy();
    expect(screen.getByTitle("4032 by 3024 pixels")).toBeTruthy();
    expect(screen.getByText("Keep")).toBeTruthy();
  });

  it("toggles selection and opens preview", () => {
    const onToggle = vi.fn();
    const onPreview = vi.fn();
    render(<DuplicateImageCard image={image} selected keep={false} onToggle={onToggle} onPreview={onPreview} />);
    fireEvent.click(screen.getByRole("checkbox", { name: "Select IMG_2041.jpg" }));
    fireEvent.click(screen.getByRole("button", { name: "Preview IMG_2041.jpg" }));
    expect(onToggle).toHaveBeenCalled();
    expect(onPreview).toHaveBeenCalled();
  });
});
