import { fireEvent, render, screen } from "@testing-library/react";
import type { ReactNode } from "react";
import { describe, expect, it } from "vitest";
import { AppProvider } from "@/state/AppContext";
import { DashboardPage } from "./Dashboard";
import { ResultsPage } from "./Results";
import { ScanPage } from "./Scan";
import { SettingsPage } from "./Settings";

const renderPage = (page: ReactNode) => render(<AppProvider>{page}</AppProvider>);

describe("workspace pages", () => {
  it("renders the Dashboard page", () => {
    renderPage(<DashboardPage />);
    expect(screen.getByRole("heading", { name: "Dashboard" })).toBeTruthy();
    expect(screen.getByText("Images indexed")).toBeTruthy();
  });

  it("starts a scan from the Dashboard", () => {
    window.location.hash = "";
    renderPage(<DashboardPage />);
    fireEvent.click(screen.getAllByRole("button", { name: "Start Scan" })[0]);
    expect(window.location.hash).toBe("#scan");
  });

  it("renders the Scan page", () => {
    renderPage(<ScanPage />);
    expect(screen.getByRole("heading", { name: "Scan" })).toBeTruthy();
  });

  it("renders the Results page", () => {
    renderPage(<ResultsPage />);
    expect(screen.getByRole("heading", { name: "Results" })).toBeTruthy();
  });

  it("renders the Settings page", () => {
    renderPage(<SettingsPage />);
    expect(screen.getByRole("heading", { name: "Settings" })).toBeTruthy();
  });
});
