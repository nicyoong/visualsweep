import { Archive, LayoutDashboard, ListChecks, ScanSearch, Settings, ShieldCheck, Sparkles } from "lucide-react";
import { cn } from "@/lib/utils";

export const navItems = [
  { label: "Dashboard", href: "#dashboard", icon: LayoutDashboard },
  { label: "Scan", href: "#scan", icon: ScanSearch },
  { label: "Results", href: "#results", icon: ListChecks },
  { label: "Quarantine", href: "#quarantine", icon: Archive },
  { label: "Settings", href: "#settings", icon: Settings },
] as const;

type SidebarProps = {
  active?: string;
};

export function Sidebar({ active = "Dashboard" }: SidebarProps) {
  return (
    <aside className="flex w-60 shrink-0 flex-col border-r border-border bg-sidebar">
      <div className="flex h-12 items-center gap-2 border-b border-border px-5" aria-hidden="true">
        <span className="h-2.5 w-2.5 rounded-full bg-[#ff5f57]" />
        <span className="h-2.5 w-2.5 rounded-full bg-[#febc2e]" />
        <span className="h-2.5 w-2.5 rounded-full bg-[#28c840]" />
      </div>
      <div className="flex items-center gap-3 px-5 py-6">
        <div className="flex h-9 w-9 items-center justify-center rounded-[10px] bg-accent text-accent-foreground shadow-lg shadow-accent/20">
          <Sparkles className="h-4 w-4" />
        </div>
        <div>
          <div className="text-sm font-semibold tracking-tight">VisualSweep</div>
          <div className="text-[11px] text-muted-foreground">Photo workspace</div>
        </div>
      </div>
      <nav aria-label="Primary" className="flex flex-1 flex-col gap-1 px-3">
        {navItems.map((item) => {
          const selected = active === item.label;
          return (
            <a
              key={item.label}
              href={item.href}
              aria-current={selected ? "page" : undefined}
              className={cn(
                "relative flex items-center gap-3 rounded-lg px-3 py-2 text-[13px] transition-colors",
                selected
                  ? "bg-surface-raised font-medium text-foreground shadow-sm"
                  : "text-muted-foreground hover:bg-surface hover:text-foreground",
              )}
            >
              {selected ? <span className="absolute left-0 top-2 h-5 w-0.5 rounded-r bg-accent" /> : null}
              <item.icon className={cn("h-4 w-4", selected && "text-accent")} aria-hidden="true" />
              {item.label}
            </a>
          );
        })}
      </nav>
      <div className="m-3 rounded-lg border border-border bg-surface p-3">
        <div className="flex items-center gap-2 text-xs font-medium">
          <ShieldCheck className="h-3.5 w-3.5 text-success" />
          Private by design
        </div>
        <p className="mt-1 text-[11px] leading-relaxed text-muted-foreground">
          Scans stay on this device. Nothing is uploaded.
        </p>
      </div>
    </aside>
  );
}
