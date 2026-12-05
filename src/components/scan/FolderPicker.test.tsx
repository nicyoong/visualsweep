import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { FolderPicker } from "./FolderPicker";

describe("FolderPicker", () => {
  it("chooses a recent folder", () => {
    const onChange = vi.fn();
    render(<FolderPicker value="" onChange={onChange} />);
    fireEvent.click(screen.getByRole("button", { name: "Browse" }));
    fireEvent.click(screen.getByRole("option", { name: "C:/Users/Admin/Pictures" }));
    expect(onChange).toHaveBeenCalledWith("C:/Users/Admin/Pictures");
  });

  it("hides the picker after selection", () => {
    render(<FolderPicker value="" onChange={() => undefined} />);
    fireEvent.click(screen.getByRole("button", { name: "Browse" }));
    fireEvent.click(screen.getByRole("option", { name: "C:/Users/Admin/Desktop" }));
    expect(screen.queryByRole("listbox")).toBeNull();
  });

  it("delegates to the native picker when onBrowse is provided", () => {
    const onBrowse = vi.fn();
    render(<FolderPicker value="" onChange={() => undefined} onBrowse={onBrowse} />);
    fireEvent.click(screen.getByRole("button", { name: "Browse" }));
    expect(onBrowse).toHaveBeenCalled();
    expect(screen.queryByRole("listbox")).toBeNull();
  });
});
