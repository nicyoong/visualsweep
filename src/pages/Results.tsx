import { useState } from "react";
import { ListChecks, ShieldCheck } from "lucide-react";
import { DuplicateImageCard } from "@/components/results/DuplicateImageCard";
import { ImagePreview } from "@/components/results/ImagePreview";
import { QuarantineConfirm } from "@/components/quarantine/QuarantineConfirm";
import { Button } from "@/components/ui/button";
import { PageHeader } from "@/components/ui/PageHeader";
import { EmptyState } from "@/components/ui/states";
import { Badge, Card, CardContent, CardHeader } from "@/components/ui/surface";
import { formatBytes, formatScore } from "@/lib/format";
import { useApp } from "@/state/AppContext";
import type { ImageRecord } from "@/types";

export function ResultsPage() {
  const { state, dispatch, requestQuarantineConfirm, confirmQuarantine, cancelQuarantineConfirm } = useApp();
  const [preview, setPreview] = useState<ImageRecord | null>(null);
  const images = state.groups.flatMap((group) => group.images);
  const selected = images.filter((image) => state.selected.includes(image.id));
  const savings = state.groups.reduce((total, group) => total + group.savingsBytes, 0);

  return (
    <section>
      <PageHeader
        title="Results"
        description="Review each group. Only files you select will be moved."
        actions={
          <>
            <Button variant="outline" disabled={selected.length === 0} onClick={() => dispatch({ type: "selection/clear" })}>
              Clear selection
            </Button>
            <Button variant="destructive" disabled={selected.length === 0} onClick={requestQuarantineConfirm}>
              Move {selected.length} to Quarantine
            </Button>
          </>
        }
      />
      <div className="mb-5 flex items-center gap-5 rounded-lg border border-border bg-surface px-5 py-3 text-xs">
        <span><strong className="mr-1.5 text-sm">{state.groups.length}</strong>groups found</span>
        <span className="h-4 w-px bg-border" />
        <span><strong className="mr-1.5 text-sm">{selected.length}</strong>selected for review</span>
        <span className="h-4 w-px bg-border" />
        <span className="ml-auto text-muted-foreground">{formatBytes(savings)} possible savings</span>
      </div>
      {state.groups.length === 0 ? (
        <EmptyState
          icon={ListChecks}
          title="No duplicate groups"
          description="Run a scan to find exact copies and visually similar images."
          action={<Button onClick={() => { window.location.hash = "scan"; }}>Go to Scan</Button>}
        />
      ) : (
        <div className="space-y-5">
          {state.groups.map((group) => (
            <Card key={group.id} aria-label={`Duplicate group ${group.id}`}>
              <CardHeader className="flex-row items-center justify-between gap-4">
                <div className="flex items-center gap-2">
                  <Badge variant={group.kind === "exact" ? "success" : "accent"}>
                    {group.kind === "exact" ? "Exact duplicate" : "Visually similar"}
                  </Badge>
                  <span className="text-xs text-muted-foreground">{formatScore(group.score)} similarity</span>
                </div>
                <span className="text-xs text-muted-foreground">{formatBytes(group.savingsBytes)} potential savings</span>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-3 gap-3">
                  {group.images.map((image, index) => (
                    <DuplicateImageCard
                      key={image.id}
                      image={image}
                      keep={index === 0}
                      selected={state.selected.includes(image.id)}
                      onToggle={() => dispatch({ type: "selection/toggle", id: image.id })}
                      onPreview={() => setPreview(image)}
                    />
                  ))}
                </div>
                <p className="mt-3 flex items-center gap-1.5 text-[11px] text-muted-foreground">
                  <ShieldCheck className="h-3 w-3 text-success" />
                  Keep at least one image. Nothing is deleted until you confirm and files go to quarantine.
                </p>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
      <ImagePreview image={preview} onClose={() => setPreview(null)} />
      {state.pending && (
        <QuarantineConfirm
          images={state.pending}
          quarantinePath={state.settings.quarantinePath}
          onConfirm={confirmQuarantine}
          onCancel={cancelQuarantineConfirm}
        />
      )}
    </section>
  );
}
