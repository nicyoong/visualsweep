import { useEffect, useRef, useState, type CSSProperties } from "react";
import { thumbnailStore } from "@/lib/thumbnail-store";
import { cn } from "@/lib/utils";

/**
 * A lazy, progressive image tile. It shows a lightweight tone placeholder
 * (or a smaller already-loaded thumbnail) immediately, only asks the engine
 * for a managed thumbnail once the tile nears the viewport, and swaps in the
 * real file when generation completes. Source photos are never loaded.
 */
export function ManagedThumbnail({
  path,
  name,
  tone,
  size,
  startAt,
  workers = 4,
  className,
  style,
  dataZoom,
}: {
  path: string;
  name: string;
  tone: string;
  size: number;
  /** Seed the tile with a smaller already-loaded size before upgrading. */
  startAt?: number;
  workers?: number;
  className?: string;
  style?: CSSProperties;
  dataZoom?: number;
}) {
  const ref = useRef<HTMLImageElement | null>(null);
  const requested = useRef(false);

  // The URL to show right now: the target size when ready, else a smaller
  // ready seed when we have one, else the tone placeholder while it is made.
  const resolve = () => {
    if (thumbnailStore.status(path, size) === "ready") {
      return { src: thumbnailStore.url(path, tone, size), ready: true };
    }
    if (startAt !== undefined && thumbnailStore.status(path, startAt) === "ready") {
      return { src: thumbnailStore.url(path, tone, startAt), ready: false };
    }
    return { src: thumbnailStore.url(path, tone, size), ready: false };
  };
  const [state, setState] = useState(resolve);

  useEffect(() => {
    const element = ref.current;
    if (!element || requested.current) return;

    const request = () => {
      if (requested.current) return;
      requested.current = true;
      void thumbnailStore.enqueue([path], size, workers);
      setState(resolve());
    };

    // In the desktop webview we only request thumbnails once the tile nears
    // the viewport. Where there is no IntersectionObserver (tests, browser
    // demo), request immediately so a placeholder still resolves.
    if (typeof IntersectionObserver === "undefined") {
      request();
      return;
    }
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((entry) => entry.isIntersecting)) request();
      },
      { rootMargin: "400px 0px" },
    );
    observer.observe(element);
    return () => observer.disconnect();
  }, [path, size, workers]);

  useEffect(() => {
    const unsubscribe = thumbnailStore.subscribe(path, () => setState(resolve()));
    // Re-evaluate on mount in case the target size is already ready.
    setState(resolve());
    return unsubscribe;
  }, [path, size, startAt, tone]);

  return (
    <img
      ref={ref}
      src={state.src}
      alt={name}
      data-zoom={dataZoom}
      loading="lazy"
      style={{ ...style, opacity: state.ready ? 1 : 0.9 }}
      className={cn("bg-surface-raised", className)}
      // While a real thumbnail is still being generated we keep the seed or
      // placeholder slightly dim, which makes the progressive swap visible.
    />
  );
}
