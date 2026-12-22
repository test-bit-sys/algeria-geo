import {
  WILAYA_SVG_PATHS,
  WILAYA_SVG_PATHS_48_DELTA,
  WILAYA_SVG_PATHS_58_DELTA,
} from "./map-data.js";
import { checkEra, getWilayas } from "./core.js";
import type { Era } from "./types.js";

export interface MapSvgOptions {
  /** Boundary era: 48 (1984), 58 (2019), or 69 (2026). Defaults to 69. */
  readonly era?: Era;
  /** Width attribute of root svg. Defaults to "100%". */
  readonly width?: number | string;
  /** Height attribute of root svg. Defaults to "100%". */
  readonly height?: number | string;
  /** CSS class assigned to each <path>. Defaults to "wilaya". */
  readonly className?: string;
  /** HTML id of root svg element. Defaults to "algeria-map". */
  readonly id?: string;
  /** Whether to embed default hover and stroke styles in <defs>. Defaults to true. */
  readonly includeStyles?: boolean;
}

export { WILAYA_SVG_PATHS };

function escapeXml(value: string | number): string {
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&apos;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function sanitizeCssClass(name: string): string {
  const safe = name.trim().replace(/[^a-zA-Z0-9_-]/g, "");
  return safe || "wilaya";
}

/** Return the SVG path geometry (`d` attribute) for a wilaya code in the given boundary era (48, 58, or 69). */
export function getWilayaSvgPath(code: string | number, era: Era = 69): string | null {
  checkEra(era);
  const s = String(code).trim();
  const c = /^\d{1,2}$/.test(s) ? s.padStart(2, "0") : null;
  if (!c || Number(c) > era) return null;
  if (era === 48) {
    return WILAYA_SVG_PATHS_48_DELTA[c] ?? WILAYA_SVG_PATHS_58_DELTA[c] ?? WILAYA_SVG_PATHS[c] ?? null;
  }
  if (era === 58) {
    return WILAYA_SVG_PATHS_58_DELTA[c] ?? WILAYA_SVG_PATHS[c] ?? null;
  }
  return WILAYA_SVG_PATHS[c] ?? null;
}

/** Generate a complete standalone SVG map string of Algeria with accurate boundaries for era 48, 58, or 69. */
export function getMapSvg(options: MapSvgOptions = {}): string {
  const {
    era = 69,
    width = "100%",
    height = "100%",
    className = "wilaya",
    id = "algeria-map",
    includeStyles = true,
  } = options;

  checkEra(era);
  const wilayas = getWilayas(era);
  const safeClass = sanitizeCssClass(className);
  const safeAttrClass = escapeXml(safeClass);
  const safeId = escapeXml(id);
  const safeWidth = escapeXml(width);
  const safeHeight = escapeXml(height);

  const styles = includeStyles
    ? "  <defs>\n" +
      "    <style>\n" +
      `      .${safeClass} { fill: #cbd5e1; stroke: #ffffff; stroke-width: 1.5; stroke-linejoin: round; vector-effect: non-scaling-stroke; transition: fill 0.2s ease; }\n` +
      `      .${safeClass}:hover { fill: #10b981; cursor: pointer; }\n` +
      "    </style>\n" +
      "  </defs>\n"
    : "";

  const paths = wilayas
    .map((w) => {
      const d = getWilayaSvgPath(w.code, era) ?? "";
      const phone = escapeXml(w.phone_code ?? "");
      return (
        `    <path id="wilaya-${w.code}" class="${safeAttrClass}" data-code="${w.code}" ` +
        `data-name-ar="${escapeXml(w.name_ar)}" data-name-fr="${escapeXml(w.name_fr)}" data-name-en="${escapeXml(w.name_en)}" ` +
        `data-phone-code="${phone}" data-era="${w.era}" data-region="${escapeXml(w.region)}" data-dairas="${w.dairas_count}" ` +
        `data-communes="${w.communes_count}" d="${d}" />`
      );
    })
    .join("\n");

  return (
    `<?xml version="1.0" encoding="UTF-8"?>\n` +
    `<svg id="${safeId}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10000 9999" ` +
    `data-bbox="-8.6689,18.9681,11.9973,37.0883" width="${safeWidth}" height="${safeHeight}">\n` +
    `  <!-- algeria-geo: ${era} Wilayas SVG Map (Web Mercator projection). Boundaries © OpenStreetMap contributors under ODbL 1.0. -->\n` +
    styles +
    `  <g id="wilayas">\n` +
    paths +
    `\n  </g>\n` +
    `</svg>\n`
  );
}
