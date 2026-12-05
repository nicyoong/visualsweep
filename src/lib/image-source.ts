import { convertFileSrc, isTauri } from "@tauri-apps/api/core";
import { thumbnailUrl } from "@/lib/thumbnails";

/**
 * The URL to display for one image. Inside the desktop app the real file is
 * served through the Tauri asset protocol so thumbnails show the actual
 * photo. Elsewhere (browser demo, unit tests) there is no file to load, so
 * the tone placeholder stands in.
 */
export function imageSource(image: { path: string; tone: string }): string {
  if (isTauri() && image.path) {
    return convertFileSrc(image.path);
  }
  return thumbnailUrl(image.tone);
}
