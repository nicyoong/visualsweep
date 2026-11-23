import { defaultSettings, mockGroups, mockActivity, mockQuarantine } from "@/lib/mockData";
import type { AppSettings, DuplicateGroup, QuarantineItem, ScanActivity, ScanConfig, ScanStatus } from "@/types";

export type ScanState = {
  status: ScanStatus;
  folder: string;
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
  scan: { status: "idle", folder: "", processed: 0, discovered: 0, current: "", progress: 0 },
  selected: [],
  error: null,
};

export function withActivity(state: AppState, activity: ScanActivity): ScanActivity[] {
  return [activity, ...state.activity];
}

export function appReducer(state: AppState, action: AppAction): AppState {
  switch (action.type) {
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
