import { FileImage, ScanSearch } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge, Card, CardContent, CardDescription, CardHeader, CardTitle, ProgressBar } from "@/components/ui/surface";
import { EmptyState, ErrorState } from "@/components/ui/states";
import type { ScanState } from "@/state/appStore";

export function ScanProgress({ scan, error }: { scan: ScanState; error: string | null }) {
  if (error) return <ErrorState title="Scan failed" description={error} />;
  if (scan.status === "idle") {
    return <EmptyState icon={ScanSearch} title="No scan running" description="Choose a folder and start a scan to see live progress." />;
  }

  const status = scan.status === "running" ? "Scanning" : scan.status === "complete" ? "Complete" : "Cancelled";
  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle>Scan progress</CardTitle>
          <Badge variant={scan.status === "complete" ? "success" : scan.status === "cancelled" ? "neutral" : "accent"}>
            {status}
          </Badge>
        </div>
        <CardDescription>{scan.folder || "No folder selected"}</CardDescription>
      </CardHeader>
      <CardContent>
        <ProgressBar value={scan.progress} />
        <div className="mt-5 grid grid-cols-2 gap-3">
          <div className="rounded-lg border border-border bg-background/40 p-3">
            <p className="text-[11px] text-muted-foreground">Images processed</p>
            <p className="mt-1 text-lg font-semibold">{scan.processed}</p>
          </div>
          <div className="rounded-lg border border-border bg-background/40 p-3">
            <p className="text-[11px] text-muted-foreground">Discovered</p>
            <p className="mt-1 text-lg font-semibold">{scan.discovered}</p>
          </div>
        </div>
        <div className="mt-3 flex items-center gap-3 rounded-lg border border-border bg-background/40 p-3">
          <FileImage className="h-4 w-4 shrink-0 text-muted-foreground" />
          <div className="min-w-0">
            <p className="text-[11px] text-muted-foreground">Current file</p>
            <p className="truncate text-xs">{scan.current || "Waiting to start"}</p>
          </div>
        </div>
        {scan.status === "complete" ? (
          <Button className="mt-4 w-full" onClick={() => { window.location.hash = "results"; }}>View results</Button>
        ) : null}
      </CardContent>
    </Card>
  );
}
