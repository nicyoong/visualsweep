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

function nameFromPath(path: string): string {
  return path.split(/[\\/]/).pop() || path;
}

export function toGroups(raw: unknown): DuplicateGroup[] {
  if (!Array.isArray(raw)) return [];
  return raw.map((group, index) => {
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
