import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { Button } from "./button";

describe("Button", () => {
  it("renders an accessible label", () => {
    render(<Button>Scan photos</Button>);
    expect(screen.getByRole("button", { name: "Scan photos" })).toBeTruthy();
  });

  it("applies the outline variant", () => {
    render(<Button variant="outline">Cancel</Button>);
    expect(screen.getByRole("button").className).toContain("border-border");
  });
});
