import { createContext, useContext, useReducer, useRef, type Dispatch, type ReactNode } from "react";
import { mockScanFiles } from "@/lib/mockData";
import { appReducer, initialState, type AppAction, type AppState } from "@/state/appStore";
import type { AppSettings, ScanConfig } from "@/types";

type AppContextValue = {
  state: AppState;
  dispatch: Dispatch<AppAction>;
  updateSettings: (patch: Partial<AppSettings>) => void;
  startScan: (config: ScanConfig) => void;
  cancelScan: () => void;
  quarantineSelected: () => void;
  restore: (id: string) => void;
};

const AppContext = createContext<AppContextValue | null>(null);
const TOTAL_MOCK_IMAGES = 24;

export function AppProvider({ children }: { children: ReactNode }) {
  const [state, dispatch] = useReducer(appReducer, initialState);
  const timer = useRef<number | null>(null);
  const stop = () => {
    if (timer.current !== null) {
      window.clearInterval(timer.current);
      timer.current = null;
    }
  };
  const startScan = (config: ScanConfig) => {
    stop();
    dispatch({ type: "scan/start", config });
    let processed = 0;
    timer.current = window.setInterval(() => {
      processed = Math.min(TOTAL_MOCK_IMAGES, processed + 2);
      const current = mockScanFiles[processed % mockScanFiles.length];
      dispatch({ type: "scan/tick", processed, discovered: TOTAL_MOCK_IMAGES, current });
      if (processed === TOTAL_MOCK_IMAGES) {
        stop();
        dispatch({ type: "scan/finish", at: new Date().toISOString() });
      }
    }, 120);
  };

  const value: AppContextValue = {
    state,
    dispatch,
    updateSettings: (patch) => dispatch({ type: "settings/update", patch }),
    startScan,
    cancelScan: () => {
      stop();
      dispatch({ type: "scan/cancel", at: new Date().toISOString() });
    },
    quarantineSelected: () => dispatch({ type: "quarantine/selected", at: new Date().toISOString() }),
    restore: (id) => dispatch({ type: "quarantine/restore", id, at: new Date().toISOString() }),
  };

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
}

export function useApp(): AppContextValue {
  const context = useContext(AppContext);
  if (!context) throw new Error("useApp must be used inside AppProvider");
  return context;
}
