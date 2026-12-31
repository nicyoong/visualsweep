import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { LicensePage } from "./License";
import { AboutPage } from "./About";
import { VersionPage } from "./Version";
import { PrivacyPage } from "./Privacy";
import { EulaPage } from "./Eula";
import { InstallPage } from "./Install";
import { GuidePage } from "./Guide";
import { TroubleshootPage } from "./Troubleshoot";
import { ChangelogPage } from "./Changelog";

describe("license and information pages", () => {
  it("renders the License page with an activation form", () => {
    render(<LicensePage />);
    expect(screen.getByRole("heading", { name: "License" })).toBeTruthy();
    expect(screen.getByLabelText("License key")).toBeTruthy();
    expect(screen.getByRole("button", { name: "Activate" })).toBeTruthy();
  });

  it("renders the About page", () => {
    render(<AboutPage />);
    expect(screen.getByRole("heading", { name: "About" })).toBeTruthy();
    expect(screen.getByText("Version")).toBeTruthy();
  });

  it("renders the Version page", () => {
    render(<VersionPage />);
    expect(screen.getByRole("heading", { name: "Version and updates" })).toBeTruthy();
    expect(screen.getByText("Installed")).toBeTruthy();
  });

  it("renders the Privacy page", () => {
    render(<PrivacyPage />);
    expect(screen.getByRole("heading", { name: "Privacy policy" })).toBeTruthy();
    expect(screen.getByText("What VisualSweep never does")).toBeTruthy();
  });

  it("renders the EULA page", () => {
    render(<EulaPage />);
    expect(screen.getByRole("heading", { name: "End User License Agreement" })).toBeTruthy();
    expect(screen.getByText("1. License grant")).toBeTruthy();
  });

  it("renders the Install page", () => {
    render(<InstallPage />);
    expect(screen.getByRole("heading", { name: "Installation" })).toBeTruthy();
  });

  it("renders the Guide page", () => {
    render(<GuidePage />);
    expect(screen.getByRole("heading", { name: "User guide" })).toBeTruthy();
  });

  it("renders the Troubleshoot page", () => {
    render(<TroubleshootPage />);
    expect(screen.getByRole("heading", { name: "Troubleshooting" })).toBeTruthy();
  });

  it("renders the Changelog page", () => {
    render(<ChangelogPage />);
    expect(screen.getByRole("heading", { name: "Changelog" })).toBeTruthy();
    expect(screen.getByText("1.0.0")).toBeTruthy();
  });
});
