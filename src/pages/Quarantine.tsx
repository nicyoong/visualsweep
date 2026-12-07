import { Archive, RotateCcw } from "lucide-react";
import { Button } from "@/components/ui/button";
import { PageHeader } from "@/components/ui/PageHeader";
import { ManagedThumbnail } from "@/components/image/ManagedThumbnail";
import { EmptyState } from "@/components/ui/states";
import { Badge, Card } from "@/components/ui/surface";
import { formatBytes, formatDate } from "@/lib/format";
import { useApp } from "@/state/AppContext";

export function QuarantinePage() {
  const { state, restore } = useApp();
  const total = state.quarantine.reduce((sum, item) => sum + item.sizeBytes, 0);

  return (
    <section>
      <PageHeader
        title="Quarantine"
        description="Moved files stay here until you restore them. Nothing is deleted."
        actions={
          <Button
            variant="outline"
            disabled={state.quarantine.length === 0}
            onClick={() => state.quarantine.forEach((item) => restore(item.id))}
          >
            <RotateCcw className="h-3.5 w-3.5" />Restore all
          </Button>
        }
      />
      <div className="mb-5 flex items-center gap-5 rounded-lg border border-border bg-surface px-5 py-3 text-xs">
        <span><strong className="mr-1.5 text-sm">{state.quarantine.length}</strong>quarantined files</span>
        <span className="h-4 w-px bg-border" />
        <span><strong className="mr-1.5 text-sm">{formatBytes(total)}</strong>held safely</span>
        <Badge variant="success" className="ml-auto">No deletions</Badge>
      </div>
      {state.quarantine.length === 0 ? (
        <EmptyState
          icon={Archive}
          title="Quarantine is empty"
          description="Files you move from Results appear here until you restore them."
          action={<Button onClick={() => { window.location.hash = "results"; }}>Go to Results</Button>}
        />
      ) : (
        <div className="space-y-3">
          {state.quarantine.map((item) => (
            <Card key={item.id} className="flex items-center gap-4 p-4">
              <ManagedThumbnail
                path={item.image?.path ?? item.quarantinePath}
                name={item.name}
                tone={item.image?.tone ?? "ocean"}
                size={128}
                className="h-14 w-14 shrink-0 rounded-lg object-cover"
              />
              <div className="min-w-0 flex-1">
                <p className="truncate text-sm font-medium">{item.name}</p>
                <p className="truncate text-[11px] text-muted-foreground">Original: {item.originalPath}</p>
                <p className="truncate text-[11px] text-muted-foreground">Held: {item.quarantinePath}</p>
              </div>
              <div className="hidden shrink-0 text-right md:block">
                <p className="text-xs">{formatBytes(item.sizeBytes)}</p>
                <p className="text-[11px] text-muted-foreground">{formatDate(item.at)}</p>
              </div>
              <Button variant="secondary" size="sm" onClick={() => restore(item.id)}>
                <RotateCcw className="h-3 w-3" />Restore
              </Button>
            </Card>
          ))}
        </div>
      )}
    </section>
  );
}
