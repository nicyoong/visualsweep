import { createContext, useContext, useEffect, useReducer, useRef, type Dispatch, type ReactNode } from "react";
import { mockScanFiles } from "@/lib/mockData";
import { progressHandled, routeTerminal, terminalError, toGroups } from "@/services/engine";
import { engine, type UnlistenFn } from "@/services/tauri";
import { appReducer, emptyState, initialState, type AppAction, type AppState } from "@/state/appStore";
import type { AppSettings, ScanConfig } from "@/types";

type AppContextValue = {
  state: AppState;
  dispatch: Dispatch<AppAction>;
  updateSettings: (patch: Partial<AppSettings>) => void;
  startScan: (config: ScanConfig) => void;
  cancelScan: () => void;
  pickFolder: () => Promise<string | null>;
  requestQuarantineConfirm: () => void;
  confirmQuarantine: () => void;
  cancelQuarantineConfirm: () => void;
  restore: (id: string) => void;
};

const AppContext = createContext<AppContextValue | null>(null);
const TOTAL_MOCK_IMAGES = 24;

export function AppProvider({ children }: { children: ReactNode }) {
  const [state, dispatch] = useReducer(appReducer, engine.available ? emptyState : initialState);
  const timer = useRef<number | null>(null);
  const lastConfig = useRef<ScanConfig | null>(null);
  const stop = () => {
    if (timer.current !== null) {
      window.clearInterval(timer.current);
      timer.current = null;
    }
  };

  useEffect(() => {
    let active = true;
    let unlistens: UnlistenFn[] = [];
    engine.subscribe({
      onProgress: (env) => dispatch({ type: "scan/tick", processed: progressHandled(env.payload), discovered: env.payload.found, current: env.payload.current }),
      onTerminal: async (env) => {
        const kind = routeTerminal(env.payload);
        if (kind === "error") {
          dispatch({ type: "scan/error", message: terminalError(env.payload) });
          return;
        }
        if (kind === "cancel") {
          dispatch({ type: "scan/cancel", at: new Date().toISOString() });
          return;
        }
        dispatch({ type: "scan/complete", at: new Date().toISOString() });
        if (lastConfig.current) {
          const raw = await engine.duplicateGroups(lastConfig.current.mode, lastConfig.current.threshold);
          dispatch({ type: "groups/apply", groups: toGroups(raw) });
        }
      },
    }).then((fns) => {
      if (active) unlistens = fns;
      else fns.forEach((fn) => fn());
    });
    return () => {
      active = false;
      unlistens.forEach((fn) => fn());
    };
  }, []);

  const startScan = (config: ScanConfig) => {
    stop();
    lastConfig.current = config;
    dispatch({ type: "scan/start", config });
    if (engine.available) {
      void engine.startScan(config);
      return;
    }
    let processed = 0;
    timer.current = window.setInterval(() => {
      processed = Math.min(TOTAL_MOCK_IMAGES, processed + 2);
      dispatch({ type: "scan/tick", processed, discovered: TOTAL_MOCK_IMAGES, current: mockScanFiles[processed % mockScanFiles.length] });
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
      if (engine.available) {
        void engine.cancelScan();
        return;
      }
      dispatch({ type: "scan/cancel", at: new Date().toISOString() });
    },
    pickFolder: () => engine.pickFolder(),
    requestQuarantineConfirm: () => dispatch({ type: "quarantine/request-confirm" }),
    confirmQuarantine: () => {
      const paths = (state.pending ?? []).map((image) => image.path);
      if (paths.length === 0) return;
      if (engine.available) {
        void engine.quarantineFiles(paths).then((result) => {
          dispatch({ type: "quarantine/selected", at: new Date().toISOString() });
          if (result?.failed && (result.failed as unknown[]).length > 0) {
            dispatch({ type: "scan/error", message: `${(result.failed as unknown[]).length} files could not be quarantined` });
          }
        });
        return;
      }
      dispatch({ type: "quarantine/selected", at: new Date().toISOString() });
    },
    cancelQuarantineConfirm: () => dispatch({ type: "quarantine/cancel-confirm" }),
    restore: (id) => dispatch({ type: "quarantine/restore", id, at: new Date().toISOString() }),
  };

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
}

export function useApp(): AppContextValue {
  const context = useContext(AppContext);
  if (!context) throw new Error("useApp must be used inside AppProvider");
  return context;
}
