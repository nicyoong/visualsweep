import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { navItems, Sidebar } from "./Sidebar";

describe("Sidebar", () => {
  it("renders every navigation link", () => {
    render(<Sidebar />);
    for (const item of navItems) {
      expect(screen.getByRole("link", { name: item.label })).toBeTruthy();
    }
  });

  it("marks the active page", () => {
    render(<Sidebar active="Scan" />);
    expect(screen.getByRole("link", { name: "Scan" }).getAttribute("aria-current")).toBe("page");
  });

  it("explains that scanning is private", () => {
    render(<Sidebar />);
    expect(screen.getByText("Private by design")).toBeTruthy();
  });
});
