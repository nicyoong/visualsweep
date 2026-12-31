import type { DuplicateGroup, ImageRecord } from "@/types";

const TONES = ["ocean", "sunset", "forest", "dusk"];

export interface ProgressEnvelope {
  request_id: string;
  payload: { found: number; processed: number; cached: number; failed: number; current: string };
}

export interface TerminalEnvelope {
  request_id: string;
  payload: Record<string, unknown>;
}

export type TerminalKind = "complete" | "cancel" | "error";

/** Decide how a terminal scan event should update the UI state. */
export function routeTerminal(payload: Record<string, unknown>): TerminalKind {
  if (payload.terminated || payload.error) return "error";
  if (Boolean(payload.cancelled)) return "cancel";
  return "complete";
}

/** Build the human readable error message for a terminal event.
 *
 * The engine forwards either a plain string error or a structured
 * `{ code, message }` object. Both must render as readable text, never as
 * `[object Object]`.
 */
export function terminalError(payload: Record<string, unknown>): string {
  const raw = payload.error ?? "The engine process exited unexpectedly";
  if (typeof raw === "string") return raw;
  if (raw && typeof raw === "object") {
    const detail = String((raw as { message?: unknown }).message ?? "");
    if (detail) return detail;
  }
  return "The engine process exited unexpectedly";
}

/** Count of images the engine has finished with, including cache hits and failures. */
export function progressHandled(payload: { processed: number; cached: number; failed: number }): number {
  return payload.processed + payload.cached + payload.failed;
}

function nameFromPath(path: string): string {
  return path.split(/[\\/]/).pop() || path;
}

export function toGroups(raw: unknown): DuplicateGroup[] {
  // The engine returns either a bare group array or a { groups: [...] } envelope.
  const source: unknown = raw && !Array.isArray(raw) && Array.isArray((raw as { groups?: unknown }).groups)
    ? (raw as { groups: unknown }).groups
    : raw;
  if (!Array.isArray(source)) return [];
  return source.map((group, index) => {
    const members: unknown[] = Array.isArray(group?.members) ? group.members : [];
    const images: ImageRecord[] = members.map((item, i) => {
      const member = item as Record<string, unknown>;
      const path = String(member?.path ?? "");
      return {
        id: path,
        name: nameFromPath(path),
        path,
        width: Number(member?.width ?? 0),
        height: Number(member?.height ?? 0),
        sizeBytes: Number(member?.fileSize ?? 0),
        tone: TONES[(index + i) % TONES.length],
        takenAt: "1970-01-01T00:00:00Z",
      };
    });
    const kind = group?.kind === "exact" ? "exact" : "similar";
    return {
      id: String(group?.id ?? ""),
      kind,
      score: kind === "exact" ? 1 : 0.9,
      savingsBytes: Number(group?.savingsBytes ?? 0),
      images,
    };
  });
}
