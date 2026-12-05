import { useState, type CSSProperties } from "react";
import { imageSource } from "@/lib/image-source";
import { thumbnailUrl } from "@/lib/thumbnails";
import { cn } from "@/lib/utils";

/**
 * Shows the real scanned photo through the Tauri asset protocol and falls back
 * to the tone placeholder when the file cannot be loaded.
 */
export function ImageThumbnail({
  path,
  name,
  tone,
  className,
  style,
  dataZoom,
}: {
  path: string;
  name: string;
  tone: string;
  className?: string;
  style?: CSSProperties;
  dataZoom?: number;
}) {
  const [broken, setBroken] = useState(false);
  const src = broken ? thumbnailUrl(tone) : imageSource({ path, tone });
  return (
    <img
      src={src}
      alt={name}
      data-zoom={dataZoom}
      style={style}
      className={cn(className)}
      onError={() => setBroken(true)}
    />
  );
}
