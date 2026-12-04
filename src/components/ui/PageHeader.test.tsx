import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { PageHeader, SegmentedControl, type SegmentOption } from "./PageHeader";

const options: readonly SegmentOption<"a" | "b">[] = [
  { value: "a", label: "First" },
  { value: "b", label: "Second" },
];

describe("page header and segmented control", () => {
  it("renders a title, description and actions", () => {
    render(<PageHeader title="Results" description="Review matches" actions={<button type="button">Apply</button>} />);
    expect(screen.getByRole("heading", { name: "Results" })).toBeTruthy();
    expect(screen.getByRole("button", { name: "Apply" })).toBeTruthy();
  });

  it("marks the selected segment", () => {
    const onChange = vi.fn();
    render(<SegmentedControl label="Mode" options={options} value="a" onChange={onChange} />);
    expect(screen.getByRole("button", { name: "First" }).getAttribute("aria-pressed")).toBe("true");
    fireEvent.click(screen.getByRole("button", { name: "Second" }));
    expect(onChange).toHaveBeenCalledWith("b");
  });
});
