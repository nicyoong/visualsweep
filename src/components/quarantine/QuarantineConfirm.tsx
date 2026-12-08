import { ShieldCheck } from "lucide-react";
import { ManagedThumbnail } from "@/components/image/ManagedThumbnail";
import { Button } from "@/components/ui/button";
import { Badge, Card } from "@/components/ui/surface";
import { formatBytes } from "@/lib/format";
import type { ImageRecord } from "@/types";

export function QuarantineConfirm({
  images,
  quarantinePath,
  onConfirm,
  onCancel,
}: {
  images: ImageRecord[];
  quarantinePath: string;
  onConfirm: () => void;
  onCancel: () => void;
}) {
  const total = images.reduce((sum, image) => sum + image.sizeBytes, 0);

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-8">
      <Card role="dialog" aria-modal="true" aria-label="Confirm quarantine"
        className="max-h-[80vh] w-full max-w-2xl overflow-hidden shadow-2xl">
        <div className="flex items-center gap-2 border-b border-border px-5 py-3">
          <Badge variant="warning">Confirm</Badge>
          <h2 className="text-sm font-semibold">Move {images.length} file{images.length === 1 ? "" : "s"} to quarantine</h2>
        </div>
        <div className="flex items-center gap-4 border-b border-border px-5 py-3 text-xs">
          <span><strong className="mr-1.5 text-sm">{images.length}</strong>files selected</span>
          <span className="h-4 w-px bg-border" />
          <span><strong className="mr-1.5 text-sm">{formatBytes(total)}</strong>total size</span>
          <Badge variant="success" className="ml-auto"><ShieldCheck className="h-3 w-3" />No deletions</Badge>
        </div>
        <div className="max-h-[38vh] space-y-2 overflow-y-auto px-5 py-4">
          {images.map((image) => (
            <div key={image.id} className="flex items-center gap-3">
              <ManagedThumbnail path={image.path} name={image.name} tone={image.tone}
                size={128} className="h-10 w-10 shrink-0 rounded object-cover" />
              <div className="min-w-0 flex-1">
                <p className="truncate text-xs font-medium">{image.name}</p>
                <p className="truncate text-[11px] text-muted-foreground">{image.path}</p>
              </div>
              <p className="shrink-0 text-xs text-muted-foreground">{formatBytes(image.sizeBytes)}</p>
            </div>
          ))}
        </div>
        <p className="px-5 text-[11px] leading-relaxed text-muted-foreground">
          Files move to <span className="font-mono">{quarantinePath}</span>. Nothing is deleted;
          you can restore them at any time.
        </p>
        <div className="flex items-center justify-end gap-2 border-t border-border px-5 py-3">
          <Button variant="secondary" size="sm" onClick={onCancel}>Cancel</Button>
          <Button variant="destructive" size="sm" onClick={onConfirm}>Move to Quarantine</Button>
        </div>
      </Card>
    </div>
  );
}
