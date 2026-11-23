const palettes: Record<string, [string, string]> = {
  ocean: ["#0c3b5e", "#67e8f9"],
  sunset: ["#7c2d5a", "#fbbf7a"],
  forest: ["#123f35", "#86efac"],
  desert: ["#7c3f22", "#fcd9a8"],
  dusk: ["#1e2a5a", "#c4b5fd"],
  stone: ["#2b3440", "#cbd5e1"],
};

export const thumbnailTones = Object.keys(palettes);

export function thumbnailUrl(tone: string): string {
  const [from, to] = palettes[tone] ?? palettes.ocean;
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="800" height="600" viewBox="0 0 800 600"><defs><linearGradient id="sky" x1="0" y1="0" x2="0.7" y2="1"><stop stop-color="${from}"/><stop offset="1" stop-color="${to}"/></linearGradient></defs><rect width="800" height="600" fill="url(#sky)"/><circle cx="620" cy="130" r="70" fill="#fff" opacity="0.28"/><path d="M0 430 L200 240 L350 400 L520 210 L800 470 L800 600 L0 600 Z" fill="#000" opacity="0.32"/><path d="M0 500 L250 340 L430 490 L640 320 L800 460 L800 600 L0 600 Z" fill="#000" opacity="0.22"/></svg>`;
  return `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`;
}
