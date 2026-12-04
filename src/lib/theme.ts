export const themeTokens = {
  background: "#0d1117",
  surface: "#141a22",
  surfaceRaised: "#1b232e",
  border: "#273141",
  foreground: "#e8eef7",
  muted: "#8a97a9",
  accent: "#3b82f6",
  accentForeground: "#ffffff",
  success: "#34d399",
  warning: "#fbbf24",
  danger: "#f87171",
} as const;

export const themePreferences = ["System", "Dark", "Light"] as const;
export type ThemePreference = (typeof themePreferences)[number];

export function resolveTheme(preference: ThemePreference, systemDark = true): "dark" | "light" {
  if (preference === "System") return systemDark ? "dark" : "light";
  return preference.toLowerCase() as "dark" | "light";
}
