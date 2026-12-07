import { useState } from "react";
import { RotateCcw, X, ZoomIn, ZoomOut } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/surface";
import { ManagedThumbnail } from "@/components/image/ManagedThumbnail";
import { formatBytes } from "@/lib/format";
import type { ImageRecord } from "@/types";

export function ImagePreview({ image, onClose }: { image: ImageRecord | null; onClose: () => void }) {
  const [zoom, setZoom] = useState(1);
  if (!image) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-8" onClick={onClose}>
      <div
        role="dialog"
        aria-modal="true"
        aria-label={`Preview ${image.name}`}
        className="w-full max-w-4xl overflow-hidden rounded-xl border border-border bg-surface shadow-2xl"
        onClick={(event) => event.stopPropagation()}
      >
        <div className="flex items-center justify-between border-b border-border px-5 py-3">
          <div className="min-w-0">
            <h2 className="truncate text-sm font-semibold">{image.name}</h2>
            <p className="text-[11px] text-muted-foreground">Image preview</p>
          </div>
          <Button variant="ghost" size="icon" aria-label="Close preview" onClick={onClose}><X className="h-4 w-4" /></Button>
        </div>
        <div className="flex h-[420px] items-center justify-center overflow-hidden bg-background/60 p-6">
          <ManagedThumbnail
            path={image.path}
            name={image.name}
            tone={image.tone}
            size={1024}
            startAt={256}
            dataZoom={zoom}
            style={{ transform: `scale(${zoom})` }}
            className="max-h-full max-w-full rounded-lg object-contain shadow-xl transition-transform duration-200"
          />
        </div>
        <div className="flex items-center justify-between border-t border-border px-5 py-3">
          <div className="flex items-center gap-2">
            <Button variant="secondary" size="icon" aria-label="Zoom out" onClick={() => setZoom(Math.max(0.5, zoom - 0.25))}>
              <ZoomOut className="h-3.5 w-3.5" />
            </Button>
            <span className="w-12 text-center font-mono text-xs text-muted-foreground">{Math.round(zoom * 100)}%</span>
            <Button variant="secondary" size="icon" aria-label="Zoom in" onClick={() => setZoom(Math.min(2, zoom + 0.25))}>
              <ZoomIn className="h-3.5 w-3.5" />
            </Button>
            <Button variant="ghost" size="icon" aria-label="Reset zoom" onClick={() => setZoom(1)}>
              <RotateCcw className="h-3.5 w-3.5" />
            </Button>
          </div>
          <Badge>{image.width} x {image.height}</Badge>
        </div>
        <div className="space-y-2 border-t border-border px-5 py-4 text-xs">
          <p className="flex justify-between"><span className="text-muted-foreground">Dimensions</span><span>{image.width} x {image.height} px</span></p>
          <p className="flex justify-between"><span className="text-muted-foreground">File size</span><span>{formatBytes(image.sizeBytes)}</span></p>
          <p className="flex justify-between gap-6"><span className="text-muted-foreground">Original path</span><span className="truncate text-right">{image.path}</span></p>
        </div>
      </div>
    </div>
  );
}
