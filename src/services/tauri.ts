import { invoke, isTauri } from "@tauri-apps/api/core";
import { listen, type UnlistenFn } from "@tauri-apps/api/event";

export type { UnlistenFn };
import type { ScanConfig } from "@/types";

export interface ThumbnailResult {
  path: string;
  key: string;
  status: "generated" | "cached" | "missing" | "corrupt";
  file: string | null;
  width: number;
  height: number;
}

export interface ProgressEnvelope {
  request_id: string;
  payload: { found: number; processed: number; cached: number; failed: number; current: string };
}

export interface TerminalEnvelope {
  request_id: string;
  payload: Record<string, unknown>;
}

export interface EngineCallbacks {
  onProgress: (envelope: ProgressEnvelope) => void;
  onTerminal: (envelope: TerminalEnvelope) => void;
}

export interface QuarantineHeldItem {
  opId: string;
  seq: number;
  originalPath: string;
  quarantinePath: string;
  size: number;
}

/**
 * The engine bridge. Inside the Tauri app it forwards to the Rust commands;
 * outside it (tests, plain browser) it resolves with empty values so the UI
 * still renders and no filesystem access is attempted.
 */
export const engine = {
  get available(): boolean {
    return isTauri();
  },

  async pickFolder(): Promise<string | null> {
    if (!this.available) return null;
    return await invoke<string | null>("pick_folder");
  },

  async startScan(config: ScanConfig): Promise<void> {
    if (!this.available) return;
    await invoke("start_scan", { root: config.folder, includeSubdirectories: config.includeSubfolders, threads: config.threads });
  },

  async cancelScan(): Promise<void> {
    if (!this.available) return;
    await invoke("cancel_scan");
  },

  /** Report the thread cap the engine enforces on this machine. */
  async cpuThreads(): Promise<number | null> {
    if (!this.available) return null;
    return await invoke<number>("cpu_threads");
  },

  async duplicateGroups(mode: string, threshold: number): Promise<unknown> {
    if (!this.available) return [];
    return await invoke("duplicate_groups", { mode, threshold });
  },

  /** Move explicitly selected photos into the application managed quarantine. */
  async quarantineFiles(paths: string[]): Promise<Record<string, unknown> | null> {
    if (!this.available) return null;
    return await invoke<Record<string, unknown>>("quarantine_files", { paths });
  },

  /** Move a quarantined operation's files back to their recorded originals. */
  async restoreOperation(opId: string): Promise<Record<string, unknown> | null> {
    if (!this.available) return null;
    return await invoke<Record<string, unknown>>("restore_operation", { opId });
  },

  /** Restore a single quarantined file back to its recorded original path. */
  async restoreQuarantineFile(opId: string, seq: number): Promise<Record<string, unknown> | null> {
    if (!this.available) return null;
    return await invoke<Record<string, unknown>>("restore_quarantine_file", { opId, seq });
  },

  /** List the files currently held in the quarantine folder. */
  async quarantineList(): Promise<{ items: QuarantineHeldItem[]; quarantineRoot: string } | null> {
    if (!this.available) return null;
    return await invoke<{ items: QuarantineHeldItem[]; quarantineRoot: string }>("quarantine_list");
  },

  /** Report the recorded quarantine operation history. */
  async quarantineHistory(limit = 20): Promise<Record<string, unknown> | null> {
    if (!this.available) return null;
    return await invoke<Record<string, unknown>>("quarantine_history", { limit });
  },

  /** Generate application managed thumbnails and report each safe result path. */
  async generateThumbnails(paths: string[], size: number, workers = 4): Promise<ThumbnailResult[]> {
    if (!this.available) return [];
    const payload = await invoke<{ thumbnails: ThumbnailResult[]; storage: string }>(
      "generate_thumbnails",
      { images: paths, size, workers },
    );
    return Array.isArray(payload?.thumbnails) ? payload.thumbnails : [];
  },

  async scanStats(): Promise<Record<string, unknown> | null> {
    if (!this.available) return null;
    return await invoke<Record<string, unknown>>("scan_stats");
  },

  async subscribe(callbacks: EngineCallbacks): Promise<UnlistenFn[]> {
    if (!this.available) return [];
    const progress = await listen<ProgressEnvelope>("scan:progress", (event) => callbacks.onProgress(event.payload as ProgressEnvelope));
    const terminal = await listen<TerminalEnvelope>("scan:terminal", (event) => callbacks.onTerminal(event.payload as TerminalEnvelope));
    return [progress, terminal];
  },
};
