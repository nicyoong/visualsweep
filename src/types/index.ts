import type { ThemePreference } from "@/lib/theme";

export const pageNames = ["Dashboard", "Scan", "Results", "Quarantine", "Settings"] as const;
export type PageName = (typeof pageNames)[number];

export type DuplicateKind = "exact" | "similar";
export type ScanStatus = "idle" | "running" | "complete" | "cancelled";

export type ImageRecord = {
  id: string;
  name: string;
  path: string;
  width: number;
  height: number;
  sizeBytes: number;
  tone: string;
  takenAt: string;
};

export type DuplicateGroup = {
  id: string;
  kind: DuplicateKind;
  score: number;
  images: ImageRecord[];
  savingsBytes: number;
};

export type ScanActivity = {
  id: string;
  label: string;
  detail: string;
  at: string;
  status: "complete" | "cancelled" | "warning";
};

export type QuarantineItem = {
  id: string;
  name: string;
  originalPath: string;
  quarantinePath: string;
  sizeBytes: number;
  at: string;
  groupId?: string;
  image?: ImageRecord;
};

export type ScanConfig = {
  folder: string;
  includeSubfolders: boolean;
  threads: number;
  mode: DuplicateKind;
  threshold: number;
};

export type AppSettings = {
  threshold: number;
  threads: number;
  cacheThumbnails: boolean;
  cacheLimitMb: number;
  quarantinePath: string;
  theme: ThemePreference;
};
