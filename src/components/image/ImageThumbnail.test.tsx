import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { thumbnailUrl } from "@/lib/thumbnails";
import { ImageThumbnail } from "./ImageThumbnail";

describe("ImageThumbnail", () => {
  it("renders an image element tagged with the tone placeholder in the demo", () => {
    render(<ImageThumbnail path="C:/Pics/a.jpg" name="a.jpg" tone="ocean" />);
    const image = screen.getByRole("img", { name: "a.jpg" });
    expect(image).toBeTruthy();
    // Outside the desktop app isTauri() is false, so the gradient placeholder is used.
    expect(image.getAttribute("src")).toBe(thumbnailUrl("ocean"));
  });

  it("falls back to the placeholder when the real file fails to load", () => {
    const { container } = render(<ImageThumbnail path="C:/Pics/a.jpg" name="a.jpg" tone="forest" />);
    const image = container.querySelector("img") as HTMLImageElement;
    fireEvent.error(image);
    expect(image.getAttribute("src")).toBe(thumbnailUrl("forest"));
  });
});
