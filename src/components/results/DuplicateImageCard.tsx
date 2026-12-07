import { Maximize2 } from "lucide-react";
import { ManagedThumbnail } from "@/components/image/ManagedThumbnail";
import { Badge } from "@/components/ui/surface";
import { formatBytes } from "@/lib/format";
import { cn } from "@/lib/utils";
import type { ImageRecord } from "@/types";

export function DuplicateImageCard({
  image,
  selected,
  keep,
  onToggle,
  onPreview,
}: {
  image: ImageRecord;
  selected: boolean;
  keep: boolean;
  onToggle: () => void;
  onPreview: () => void;
}) {
  return (
    <div className={cn("overflow-hidden rounded-lg border bg-surface-raised transition-colors", selected ? "border-accent" : "border-border")}>
      <div className="relative h-36 bg-background">
        <button type="button" aria-label={`Preview ${image.name}`} onClick={onPreview} className="group block h-full w-full">
          <ManagedThumbnail path={image.path} name={image.name} tone={image.tone} size={256} className="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105" />
          <span className="absolute bottom-2 right-2 rounded-md bg-black/60 p-1.5 text-white opacity-0 transition-opacity group-hover:opacity-100">
            <Maximize2 className="h-3 w-3" />
          </span>
        </button>
        <label className="absolute left-2 top-2 flex items-center gap-1.5 rounded-md bg-black/60 px-2 py-1 text-[11px] text-white backdrop-blur">
          <input
            type="checkbox"
            aria-label={`Select ${image.name}`}
            checked={selected}
            onChange={onToggle}
            className="h-3.5 w-3.5 accent-accent"
          />
          Select
        </label>
        {keep ? <span className="absolute right-2 top-2"><Badge variant="success">Keep</Badge></span> : null}
      </div>
      <div className="space-y-1 p-3">
        <p className="truncate text-xs font-medium" title={image.name}>{image.name}</p>
        <p className="truncate text-[11px] text-muted-foreground" title={`${image.width} by ${image.height} pixels`}>{image.width} x {image.height} - {formatBytes(image.sizeBytes)}</p>
        <p className="truncate text-[11px] text-muted-foreground" title={image.path}>{image.path}</p>
      </div>
    </div>
  );
}
