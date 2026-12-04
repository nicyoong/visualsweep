import type { ReactNode } from "react";
import { APP_VERSION } from "@/lib/appInfo";

type AppLayoutProps = {
  sidebar: ReactNode;
  children: ReactNode;
  title?: string;
};

export function AppLayout({ sidebar, children, title = "Workspace" }: AppLayoutProps) {
  return (
    <div className="flex h-screen w-full overflow-hidden bg-background text-foreground">
      {sidebar}
      <div className="flex min-w-0 flex-1 flex-col">
        <div className="flex h-12 shrink-0 items-center justify-between border-b border-border px-8">
          <span className="text-xs text-muted-foreground">VisualSweep / {title}</span>
          <span className="flex items-center gap-2 text-xs text-muted-foreground">
            <span className="h-1.5 w-1.5 rounded-full bg-success shadow-[0_0_8px_#34d399]" />
            Local engine ready
          </span>
        </div>
        <main className="flex-1 overflow-auto px-8 py-7">{children}</main>
        <footer className="flex h-8 shrink-0 items-center justify-between border-t border-border px-8 text-[11px] text-muted-foreground">
          <span>VisualSweep {APP_VERSION}</span>
          <span>Files never leave this device</span>
        </footer>
      </div>
    </div>
  );
}
