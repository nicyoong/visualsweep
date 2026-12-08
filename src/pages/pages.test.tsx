import { fireEvent, render, screen } from "@testing-library/react";
import type { ReactNode } from "react";
import { describe, expect, it, vi } from "vitest";
import { AppProvider } from "@/state/AppContext";
import { DashboardPage } from "./Dashboard";
import { QuarantinePage } from "./Quarantine";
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

  it("renders and controls a scan", () => {
    vi.useFakeTimers();
    renderPage(<ScanPage />);
    fireEvent.click(screen.getByRole("button", { name: "Start Scan" }));
    expect(screen.getByText("Scan progress")).toBeTruthy();
    fireEvent.click(screen.getByRole("button", { name: "Cancel" }));
    expect(screen.getByText("Cancelled")).toBeTruthy();
    vi.useRealTimers();
  });

  it("renders the Scan page", () => {
    renderPage(<ScanPage />);
    expect(screen.getByRole("heading", { name: "Scan" })).toBeTruthy();
  });

  it("reviews and quarantines selected results", () => {
    renderPage(<ResultsPage />);
    expect(screen.getAllByText("Exact duplicate").length).toBeGreaterThan(0);
    expect(screen.getByText("Visually similar")).toBeTruthy();
    expect(screen.getByLabelText("Duplicate group group-1")).toBeTruthy();
    fireEvent.click(screen.getByRole("checkbox", { name: "Select IMG_2041 (1).jpg" }));
    const move = screen.getByRole("button", { name: "Move 1 to Quarantine" });
    expect(move.getAttribute("disabled")).toBeNull();
    fireEvent.click(move);
    // The confirmation dialog previews the file and its total size before anything moves.
    expect(screen.getByRole("dialog", { name: "Confirm quarantine" })).toBeTruthy();
    expect(screen.getByText(/total size/)).toBeTruthy();
    // Cancel leaves the file in place.
    fireEvent.click(screen.getByRole("button", { name: "Cancel" }));
    expect(screen.queryByRole("dialog", { name: "Confirm quarantine" })).toBeNull();
    expect(screen.getByText("IMG_2041 (1).jpg")).toBeTruthy();
    // Confirming the second time moves the file out of the group.
    fireEvent.click(move);
    fireEvent.click(screen.getByRole("button", { name: "Move to Quarantine" }));
    expect(screen.queryByText("IMG_2041 (1).jpg")).toBeNull();
  });

  it("renders the Results page", () => {
    renderPage(<ResultsPage />);
    expect(screen.getByRole("heading", { name: "Results" })).toBeTruthy();
  });

  it("restores quarantined files", () => {
    renderPage(<QuarantinePage />);
    expect(screen.getByRole("heading", { name: "Quarantine" })).toBeTruthy();
    expect(screen.getByText("IMG_2041 copy.jpg")).toBeTruthy();
    fireEvent.click(screen.getAllByRole("button", { name: "Restore" })[0]);
    expect(screen.queryByText("IMG_2041 copy.jpg")).toBeNull();
  });

  it("renders and updates settings", () => {
    renderPage(<SettingsPage />);
    expect(screen.getByRole("heading", { name: "Settings" })).toBeTruthy();
    fireEvent.change(screen.getByLabelText("Maximum processing threads"), { target: { value: "8" } });
    fireEvent.click(screen.getByRole("switch", { name: "Cache thumbnails" }));
    expect(screen.queryByLabelText("Cache size limit")).toBeNull();
  });
});
