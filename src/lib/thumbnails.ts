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
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="800" height="600" viewBox="0 0 800 600">
    <defs>
      <linearGradient id="sky" x1="0" y1="0" x2="0.65" y2="1">
        <stop stop-color="${from}"/><stop offset="0.55" stop-color="${to}"/><stop offset="1" stop-color="${from}"/>
      </linearGradient>
      <radialGradient id="glow"><stop stop-color="#fff" stop-opacity="0.75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
      <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>
    </defs>
    <rect width="800" height="600" fill="url(#sky)"/>
    <circle cx="620" cy="120" r="150" fill="url(#glow)"/>
    <circle cx="620" cy="120" r="46" fill="#fff" opacity="0.5"/>
    <g fill="#fff" opacity="0.16"><ellipse cx="180" cy="150" rx="130" ry="26"/><ellipse cx="300" cy="185" rx="95" ry="18"/><ellipse cx="660" cy="245" rx="120" ry="20"/></g>
    <path d="M0 440 L180 250 L330 405 L500 205 L800 460 L800 600 L0 600 Z" fill="#000" opacity="0.30"/>
    <path d="M0 505 L250 345 L430 495 L640 325 L800 470 L800 600 L0 600 Z" fill="#000" opacity="0.20"/>
    <path d="M0 545 Q200 505 400 545 T800 545 L800 600 L0 600 Z" fill="#fff" opacity="0.08"/>
    <rect width="800" height="600" filter="url(#grain)" opacity="0.06"/>
  </svg>`;
  return `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`;
}
