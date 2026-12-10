import { defaultSettings, mockGroups, mockActivity, mockQuarantine } from "@/lib/mockData";
import type { AppSettings, DuplicateGroup, DuplicateKind, ImageRecord, QuarantineItem, ScanActivity, ScanConfig, ScanStatus } from "@/types";

export type ScanState = {
  status: ScanStatus;
  folder: string;
  mode: DuplicateKind;
  processed: number;
  discovered: number;
  current: string;
  progress: number;
};

export type AppState = {
  settings: AppSettings;
  groups: DuplicateGroup[];
  activity: ScanActivity[];
  quarantine: QuarantineItem[];
  scan: ScanState;
  selected: string[];
  pending: ImageRecord[] | null;
  error: string | null;
};

export type AppAction =
  | { type: "settings/update"; patch: Partial<AppSettings> }
  | { type: "scan/start"; config: ScanConfig }
  | { type: "scan/tick"; processed: number; discovered: number; current: string }
  | { type: "scan/finish"; at: string }
  | { type: "scan/complete"; at: string }
  | { type: "scan/cancel"; at: string }
  | { type: "scan/error"; message: string }
  | { type: "groups/apply"; groups: DuplicateGroup[] }
  | { type: "selection/toggle"; id: string }
  | { type: "selection/clear" }
  | { type: "quarantine/request-confirm" }
  | { type: "quarantine/selected"; at: string }
  | { type: "quarantine/cancel-confirm" }
  | { type: "quarantine/load"; items: QuarantineItem[]; at: string }
  | { type: "quarantine/restore"; id: string; at: string };

export const initialState: AppState = {
  settings: defaultSettings,
  groups: mockGroups,
  activity: mockActivity,
  quarantine: mockQuarantine,
  scan: { status: "idle", folder: "", mode: "similar", processed: 0, discovered: 0, current: "", progress: 0 },
  selected: [],
  pending: null,
  error: null,
};

// The clean starting state for the live desktop app, with no fixture data.
export const emptyState: AppState = {
  settings: defaultSettings,
  groups: [],
  activity: [],
  quarantine: [],
  scan: { status: "idle", folder: "", mode: "similar", processed: 0, discovered: 0, current: "", progress: 0 },
  selected: [],
  pending: null,
  error: null,
};

export function withActivity(state: AppState, activity: ScanActivity): ScanActivity[] {
  return [activity, ...state.activity];
}

export function appReducer(state: AppState, action: AppAction): AppState {
  switch (action.type) {
    case "scan/start":
      return {
        ...state,
        error: null,
        selected: [],
        scan: {
          status: "running",
          folder: action.config.folder,
          mode: action.config.mode,
          processed: 0,
          discovered: 0,
          current: "Preparing folders",
          progress: 0,
        },
      };
    case "scan/tick":
      return {
        ...state,
        scan: {
          ...state.scan,
          processed: action.processed,
          discovered: action.discovered,
          current: action.current,
          progress: Math.min(100, Math.round((action.processed / Math.max(action.discovered, 1)) * 100)),
        },
      };
    case "scan/finish": {
      const groups = state.scan.mode === "exact" ? mockGroups.filter((group) => group.kind === "exact") : mockGroups;
      return {
        ...state,
        groups,
        scan: { ...state.scan, status: "complete", progress: 100, current: "Scan complete" },
        activity: withActivity(state, {
          id: `activity-${action.at}`,
          label: "Scan complete",
          detail: `${state.scan.folder} - ${groups.length} groups found`,
          at: action.at,
          status: "complete",
        }),
      };
    }
    case "scan/complete":
      return {
        ...state,
        scan: { ...state.scan, status: "complete", progress: 100, current: "Scan complete" },
        activity: withActivity(state, {
          id: `activity-${action.at}`,
          label: "Scan complete",
          detail: `${state.scan.folder} - scan finished`,
          at: action.at,
          status: "complete",
        }),
      };
    case "groups/apply":
      return { ...state, groups: action.groups };
    case "scan/cancel":
      return {
        ...state,
        scan: { ...state.scan, status: "cancelled", current: "Scan cancelled" },
        activity: withActivity(state, {
          id: `activity-${action.at}`,
          label: "Scan cancelled",
          detail: state.scan.folder,
          at: action.at,
          status: "cancelled",
        }),
      };
    case "scan/error":
      return {
        ...state,
        error: action.message,
        scan: { ...state.scan, status: "idle", current: "" },
      };
    case "settings/update":
      return { ...state, settings: { ...state.settings, ...action.patch } };
    case "selection/toggle":
      return {
        ...state,
        selected: state.selected.includes(action.id)
          ? state.selected.filter((id) => id !== action.id)
          : [...state.selected, action.id],
      };
    case "selection/clear":
      return { ...state, selected: [] };
    case "quarantine/request-confirm": {
      const ids = new Set(state.selected);
      const images = state.groups.flatMap((group) => group.images).filter((image) => ids.has(image.id));
      return images.length > 0 ? { ...state, pending: images } : state;
    }
    case "quarantine/cancel-confirm": {
      return { ...state, pending: null };
    }
    case "quarantine/load": {
      return { ...state, quarantine: action.items };
    }
    case "quarantine/selected": {
      const selected = new Set(state.pending ? state.pending.map((image) => image.id) : state.selected);
      const moving: QuarantineItem[] = [];
      const groups = state.groups.flatMap((group) => {
        const kept = group.images.filter((image) => {
          if (!selected.has(image.id)) return true;
          moving.push({
            id: `quarantine-${image.id}`,
            name: image.name,
            originalPath: image.path,
            quarantinePath: `${state.settings.quarantinePath}/${image.name}`,
            sizeBytes: image.sizeBytes,
            at: action.at,
            groupId: group.id,
            image,
          });
          return false;
        });
        return kept.length > 1 ? [{ ...group, images: kept }] : [];
      });
      if (moving.length === 0) return state;
      return {
        ...state,
        groups,
        quarantine: [...moving, ...state.quarantine],
        selected: [],
        pending: null,
        activity: withActivity(state, {
          id: `activity-${action.at}`,
          label: "Files quarantined",
          detail: `${moving.length} selected files moved, none deleted`,
          at: action.at,
          status: "complete",
        }),
      };
    }
    case "quarantine/restore": {
      const item = state.quarantine.find((entry) => entry.id === action.id);
      if (!item) return state;
      const restored = item.image;
      const groups = restored
        ? state.groups.map((group) =>
            group.id === item.groupId && !group.images.some((image) => image.id === restored.id)
              ? { ...group, images: [...group.images, restored] }
              : group,
          )
        : state.groups;
      return {
        ...state,
        groups,
        quarantine: state.quarantine.filter((entry) => entry.id !== action.id),
        activity: withActivity(state, {
          id: `activity-${action.at}`,
          label: "File restored",
          detail: `${item.name} returned to its original folder`,
          at: action.at,
          status: "complete",
        }),
      };
    }
    default:
      return state;
  }
}
