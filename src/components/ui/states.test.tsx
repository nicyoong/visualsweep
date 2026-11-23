import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { Images } from "lucide-react";
import { EmptyState, ErrorState, LoadingState } from "./states";

describe("workspace states", () => {
  it("shows an empty state with guidance", () => {
    render(<EmptyState icon={Images} title="No groups yet" description="Run a scan to find matches." />);
    expect(screen.getByText("No groups yet")).toBeTruthy();
    expect(screen.getByText("Run a scan to find matches.")).toBeTruthy();
  });

  it("announces errors", () => {
    render(<ErrorState title="Scan failed" description="The folder could not be read." />);
    expect(screen.getByRole("alert").textContent).toContain("Scan failed");
  });

  it("announces loading", () => {
    render(<LoadingState label="Reading folders" />);
    expect(screen.getByRole("status").textContent).toContain("Reading folders");
  });
});
