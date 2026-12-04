import { describe, expect, it } from "vitest";
import { resolveTheme, themePreferences, themeTokens } from "./theme";

describe("theme tokens", () => {
  it("defines a dark charcoal palette with a blue accent", () => {
    expect(themeTokens.background).toBe("#0d1117");
    expect(themeTokens.surface).toBe("#141a22");
    expect(themeTokens.accent).toBe("#3b82f6");
  });

  it("offers system, dark and light preferences", () => {
    expect(themePreferences).toEqual(["System", "Dark", "Light"]);
    expect(resolveTheme("System", true)).toBe("dark");
    expect(resolveTheme("System", false)).toBe("light");
    expect(resolveTheme("Light")).toBe("light");
  });
});
