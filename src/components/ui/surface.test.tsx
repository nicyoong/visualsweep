import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { Badge, Card, CardContent, CardTitle, ProgressBar } from "./surface";

describe("surface components", () => {
  it("renders a card with title and content", () => {
    render(
      <Card>
        <CardTitle>Storage</CardTitle>
        <CardContent>Details</CardContent>
      </Card>,
    );
    expect(screen.getByText("Storage")).toBeTruthy();
    expect(screen.getByText("Details")).toBeTruthy();
  });

  it("labels badge variants through their text", () => {
    render(<Badge variant="success">Exact match</Badge>);
    expect(screen.getByText("Exact match").className).toContain("emerald");
  });

  it("exposes progress for assistive technology", () => {
    render(<ProgressBar value={42.4} />);
    const bar = screen.getByRole("progressbar", { name: "Scan progress" });
    expect(bar.getAttribute("aria-valuenow")).toBe("42");
  });
});
