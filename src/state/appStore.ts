import { defaultSettings, mockGroups, mockActivity, mockQuarantine } from "@/lib/mockData";
import type { AppSettings, DuplicateGroup, DuplicateKind, QuarantineItem, ScanActivity, ScanConfig, ScanStatus } from "@/types";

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
  error: string | null;
};

export type AppAction =
  | { type: "settings/update"; patch: Partial<AppSettings> }
  | { type: "scan/start"; config: ScanConfig }
  | { type: "scan/tick"; processed: number; discovered: number; current: string }
  | { type: "scan/finish"; at: string }
  | { type: "scan/cancel"; at: string }
  | { type: "scan/error"; message: string }
  | { type: "selection/toggle"; id: string }
  | { type: "selection/clear" }
  | { type: "quarantine/selected"; at: string }
  | { type: "quarantine/restore"; id: string; at: string };

export const initialState: AppState = {
  settings: defaultSettings,
  groups: mockGroups,
  activity: mockActivity,
  quarantine: mockQuarantine,
  scan: { status: "idle", folder: "", mode: "similar", processed: 0, discovered: 0, current: "", progress: 0 },
  selected: [],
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
    default:
      return state;
  }
}
