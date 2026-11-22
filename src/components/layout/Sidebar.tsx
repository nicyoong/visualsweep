import { LayoutDashboard, ListChecks, ScanSearch, Settings } from "lucide-react";
import { cn } from "@/lib/utils";

export const navItems = [
  { label: "Dashboard", href: "#dashboard", icon: LayoutDashboard },
  { label: "Scan", href: "#scan", icon: ScanSearch },
  { label: "Results", href: "#results", icon: ListChecks },
  { label: "Settings", href: "#settings", icon: Settings },
] as const;

type SidebarProps = {
  active?: string;
};

export function Sidebar({ active = "Dashboard" }: SidebarProps) {
  return (
    <aside className="flex w-60 shrink-0 flex-col border-r border-border bg-sidebar p-4">
      <div className="mb-8 px-3 text-lg font-semibold tracking-tight">VisualSweep</div>
      <nav aria-label="Primary" className="flex flex-col gap-1">
        {navItems.map((item) => (
          <a
            key={item.label}
            href={item.href}
            aria-current={active === item.label ? "page" : undefined}
            className={cn(
              "flex items-center gap-3 rounded-md px-3 py-2 text-sm hover:bg-muted",
              active === item.label && "bg-accent text-accent-foreground",
            )}
          >
            <item.icon className="h-4 w-4" aria-hidden="true" />
            {item.label}
          </a>
        ))}
      </nav>
    </aside>
  );
}
