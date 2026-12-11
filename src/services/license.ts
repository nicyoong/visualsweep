import { invoke, isTauri } from "@tauri-apps/api/core";
import type { ActivateLicenseResult, LicenseStateView } from "@/types";

export type LicenseBridge = {
  available: boolean;
  status(): Promise<LicenseStateView | null>;
  activate(key: string): Promise<ActivateLicenseResult | null>;
  deactivate(): Promise<ActivateLicenseResult | null>;
};

/**
 * The license bridge. Inside the Tauri app it forwards to the Rust commands;
 * outside it (tests, plain browser) it resolves with trial-mode values so
 * the UI still renders and no filesystem or network access is attempted.
 */
export const license: LicenseBridge = {
  get available(): boolean {
    return isTauri();
  },

  async status(): Promise<LicenseStateView | null> {
    if (!this.available) return null;
    const raw = await invoke<Record<string, unknown>>("license_status");
    return {
      ok: Boolean(raw.ok),
      status: (raw.status as LicenseStateView["status"]) ?? "unactivated",
      key: (raw.key as string | null) ?? null,
      fingerprint: (raw.fingerprint as string | null) ?? null,
      lastValidatedAt: (raw.lastValidatedAt as number | null) ?? null,
      graceSeconds: Number(raw.graceSeconds) || 0,
      productName: (raw.productName as string) ?? "VisualSweep",
    };
  },

  async activate(key: string): Promise<ActivateLicenseResult | null> {
    if (!this.available) return null;
    return await invoke<ActivateLicenseResult>("license_activate", { key });
  },

  async deactivate(): Promise<ActivateLicenseResult | null> {
    if (!this.available) return null;
    const raw = await invoke<Record<string, unknown>>("license_deactivate");
    return {
      ok: Boolean(raw.ok),
      status: "unactivated",
      detail: "License cleared on this machine.",
      error: null,
    };
  },
};
