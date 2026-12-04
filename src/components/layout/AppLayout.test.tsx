import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { AppLayout } from "./AppLayout";

describe("AppLayout", () => {
  it("renders chrome around page content", () => {
    render(
      <AppLayout sidebar={<aside>sidebar</aside>} title="Dashboard">
        <p>page content</p>
      </AppLayout>,
    );
    expect(screen.getByText("VisualSweep / Dashboard")).toBeTruthy();
    expect(screen.getByText("Local engine ready")).toBeTruthy();
    expect(screen.getByText("Files never leave this device")).toBeTruthy();
    expect(screen.getByText("page content")).toBeTruthy();
  });
});
