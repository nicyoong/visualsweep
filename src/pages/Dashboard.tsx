import { AlertCircle, CheckCircle2, Clock3, HardDrive, Images, Layers, Play, XCircle } from "lucide-react";
import { StatCard } from "@/components/dashboard/StatCard";
import { Button } from "@/components/ui/button";
import { PageHeader } from "@/components/ui/PageHeader";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/surface";
import { EmptyState } from "@/components/ui/states";
import { formatBytes, formatCount, formatDate, formatRelative } from "@/lib/format";
import { useApp } from "@/state/AppContext";

const statusIcons = { complete: CheckCircle2, cancelled: XCircle, warning: AlertCircle };

export function DashboardPage() {
  const { state } = useApp();
  const savings = state.groups.reduce((total, group) => total + group.savingsBytes, 0);
  const last = state.activity[0];
  const go = (page: string) => { window.location.hash = page; };

  return (
    <section>
      <PageHeader
        title="Dashboard"
        description="Your photo library at a glance."
        actions={
          <>
            <Button variant="outline" onClick={() => go("results")}>View results</Button>
            <Button onClick={() => go("scan")}><Play className="h-3.5 w-3.5" />Start Scan</Button>
          </>
        }
      />
      <div className="grid grid-cols-4 gap-4">
        <StatCard label="Images indexed" value={formatCount(12486)} hint="Across 4 selected folders" icon={Images} accent />
        <StatCard label="Duplicate groups" value={String(state.groups.length)} hint="Ready for review" icon={Layers} />
        <StatCard label="Potential savings" value={formatBytes(savings)} hint="If selected files are quarantined" icon={HardDrive} />
        <StatCard label="Last scan" value={last ? formatRelative(last.at) : "Never"} hint={last ? formatDate(last.at) : "No activity yet"} icon={Clock3} />
      </div>
      <div className="mt-5 grid grid-cols-[1.4fr_1fr] gap-5">
        <Card>
          <CardHeader>
            <CardTitle>Recent scan activity</CardTitle>
            <CardDescription>The latest passes over your folders.</CardDescription>
          </CardHeader>
          <CardContent>
            {state.activity.length === 0 ? (
              <EmptyState icon={Clock3} title="No scans yet" description="Start a scan to build your history." />
            ) : (
              <ul className="divide-y divide-border">
                {state.activity.slice(0, 4).map((item) => {
                  const Icon = statusIcons[item.status];
                  return (
                    <li key={item.id} className="flex items-center gap-3 py-3">
                      <Icon className="h-4 w-4 text-muted-foreground" aria-hidden="true" />
                      <div className="min-w-0 flex-1">
                        <p className="truncate text-[13px]">{item.label}</p>
                        <p className="truncate text-[11px] text-muted-foreground">{item.detail}</p>
                      </div>
                      <span className="shrink-0 text-[11px] text-muted-foreground">{item.status} - {formatRelative(item.at)}</span>
                    </li>
                  );
                })}
              </ul>
            )}
          </CardContent>
        </Card>
        <Card className="flex flex-col justify-between p-5">
          <div>
            <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-accent/30 bg-accent/15 text-blue-300">
              <Play className="h-4 w-4" />
            </div>
            <h2 className="mt-4 text-sm font-semibold">Ready for another pass?</h2>
            <p className="mt-2 text-xs leading-relaxed text-muted-foreground">
              Scan a new folder or rescan your library. VisualSweep only groups candidates. You decide what to keep.
            </p>
          </div>
          <Button className="mt-5 w-full" onClick={() => go("scan")}>Start Scan</Button>
        </Card>
      </div>
    </section>
  );
}
