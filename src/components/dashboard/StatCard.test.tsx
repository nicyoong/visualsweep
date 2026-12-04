import { render, screen } from "@testing-library/react";
import { Images } from "lucide-react";
import { describe, expect, it } from "vitest";
import { StatCard } from "./StatCard";

describe("StatCard", () => {
  it("shows a label, value and hint", () => {
    render(<StatCard label="Indexed" value="12,486" hint="Across 4 folders" icon={Images} />);
    expect(screen.getByText("Indexed")).toBeTruthy();
    expect(screen.getByText("12,486")).toBeTruthy();
    expect(screen.getByText("Across 4 folders")).toBeTruthy();
  });
});
