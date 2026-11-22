import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { DashboardPage } from "./Dashboard";
import { ResultsPage } from "./Results";
import { ScanPage } from "./Scan";
import { SettingsPage } from "./Settings";

describe("placeholder pages", () => {
  it("renders the Dashboard page", () => {
    render(<DashboardPage />);
    expect(screen.getByRole("heading", { name: "Dashboard" })).toBeTruthy();
  });

  it("renders the Scan page", () => {
    render(<ScanPage />);
    expect(screen.getByRole("heading", { name: "Scan" })).toBeTruthy();
  });

  it("renders the Results page", () => {
    render(<ResultsPage />);
    expect(screen.getByRole("heading", { name: "Results" })).toBeTruthy();
  });

  it("renders the Settings page", () => {
    render(<SettingsPage />);
    expect(screen.getByRole("heading", { name: "Settings" })).toBeTruthy();
  });
});
