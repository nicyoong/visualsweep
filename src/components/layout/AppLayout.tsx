import type { ReactNode } from "react";

type AppLayoutProps = {
  sidebar: ReactNode;
  children: ReactNode;
};

export function AppLayout({ sidebar, children }: AppLayoutProps) {
  return (
    <div className="flex h-screen w-full bg-background text-foreground">
      {sidebar}
      <main className="flex-1 overflow-auto p-8">{children}</main>
    </div>
  );
}
