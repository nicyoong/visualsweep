import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { CheckboxField, SwitchField } from "./controls";

describe("form controls", () => {
  it("toggles a checkbox", () => {
    const onChange = vi.fn();
    render(<CheckboxField label="Include subfolders" checked={false} onChange={onChange} />);
    fireEvent.click(screen.getByRole("checkbox"));
    expect(onChange).toHaveBeenCalledWith(true);
  });

  it("exposes the switch state", () => {
    const onChange = vi.fn();
    render(<SwitchField label="Cache thumbnails" checked onChange={onChange} />);
    const control = screen.getByRole("switch", { name: "Cache thumbnails" });
    expect(control.getAttribute("aria-checked")).toBe("true");
    fireEvent.click(control);
    expect(onChange).toHaveBeenCalledWith(false);
  });
});
