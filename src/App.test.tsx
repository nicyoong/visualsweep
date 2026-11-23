import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import App from "./App";

describe("App", () => {
  it("renders the sidebar and the Dashboard page", () => {
    window.location.hash = "";
    render(<App />);
    expect(screen.getByRole("navigation", { name: "Primary" })).toBeTruthy();
    expect(screen.getByRole("heading", { name: "Dashboard" })).toBeTruthy();
  });

  it("navigates to Quarantine through the hash", () => {
    window.location.hash = "#quarantine";
    render(<App />);
    fireEvent(window, new Event("hashchange"));
    expect(screen.getByRole("heading", { name: "Quarantine" })).toBeTruthy();
  });
});
