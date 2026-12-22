import { COMMUNES, DAIRAS, WILAYAS } from "./data.js";
import { normalize, phoneticKey, similarity } from "./text.js";
import type {
  Commune, Coordinates, Daira, DropdownOption, Era, Lang, Match,
  NearestCommune, Region, SearchLang, SearchOptions, SearchResult, Wilaya,
} from "./types.js";

export const ERAS: readonly Era[] = [48, 58, 69];
export const REGIONS: readonly Region[] = ["north", "highlands", "south"];
const LANGS: readonly Lang[] = ["ar", "fr", "en"];
const MIN_SCORE = 0.6;
const EARTH_RADIUS_KM = 6371.0088;

const WILAYA_ALIASES: Readonly<Record<string, ReadonlyArray<readonly [Lang, string]>>> = {
  "06": [["en", "Bgayet"], ["en", "Vgayet"], ["fr", "Bougie"]],
  "11": [["en", "Tamanrasset"], ["fr", "Tamenghasset"], ["ar", "تمنراست"], ["en", "Tam"]],
  "12": [["fr", "Tebesa"], ["fr", "Tébessa"], ["ar", "تبيسة"]],
  "15": [["fr", "Tizi"], ["ar", "تيزي"]],
  "16": [["en", "Algiers"], ["en", "Dzayer"], ["en", "Djazair"], ["ar", "الجزائر العاصمة"], ["ar", "العاصمة"]],
  "22": [["fr", "SBA"]],
  "25": [["en", "Cirta"]],
  "31": [["en", "Wahran"]],
  "33": [["ar", "إيليزي"], ["ar", "ايليزي"], ["ar", "اليزي"]],
  "34": [["fr", "BBA"]],
  "39": [["fr", "Oued Souf"], ["fr", "Souf"], ["ar", "وادي سوف"]],
  "42": [["fr", "Tipasa"], ["ar", "تيباسة"]],
  "46": [["ar", "عين تموشنت"], ["fr", "Aïn Témouchent"]],
  "53": [["ar", "عين صالح"]],
  "54": [["ar", "عين قزام"]],
  "57": [["en", "El Mghair"], ["fr", "El Meghaier"], ["fr", "El M'Ghair"]],
  "58": [["fr", "El Menea"], ["fr", "El Menia"], ["fr", "El Golea"]],
  "68": [["fr", "Boussaada"], ["fr", "Bou Saada"]],
  "69": [["fr", "El Abiodh"], ["ar", "البيض سيدي الشيخ"]],
};

interface Name { readonly lang: Lang; readonly norm: string; readonly phon: string }
interface Entry<T> { readonly item: T; readonly names: readonly Name[] }
interface Named { readonly name_ar: string; readonly name_fr: string; readonly name_en: string }

interface Index {
  readonly wilayas: readonly Wilaya[];
  readonly wilayasByEra: Map<Era, readonly Wilaya[]>;
  readonly wilayaByEraCode: Map<string, Wilaya>;
  readonly dairas: readonly Daira[];
  readonly communes: readonly Commune[];
  readonly wilayaByCode: Map<string, Wilaya>;
  readonly dairaByCode: Map<string, Daira>;
  readonly communeByCode: Map<string, Commune>;
  readonly communesByPostCode: Map<string, readonly Commune[]>;
  readonly dairasByEra: Map<string, readonly Daira[]>;
  readonly communesByEra: Map<string, readonly Commune[]>;
  readonly communesByDaira: Map<string, readonly Commune[]>;
  readonly wilayaCodeByName: Map<string, string>;
  readonly wilayaCodesByPhon: Map<string, string[]>;
  readonly wilayaByPhoneCode: Map<string, Wilaya>;
  readonly wilayasByPhoneCode: Map<string, Wilaya[]>;
  readonly communeByName: Map<string, Commune[]>;
  readonly wEntries: readonly Entry<Wilaya>[];
  readonly dEntries: readonly Entry<Daira>[];
  readonly cEntries: readonly Entry<Commune>[];
}

let cache: Index | undefined;

function entry<T extends Named>(item: T, extra?: ReadonlyArray<readonly [Lang, string]>): Entry<T> {
  const raw: Array<readonly [Lang, string]> = [
    ["ar", item.name_ar], ["fr", item.name_fr], ["en", item.name_en],
  ];
  if (extra) raw.push(...extra);
  return { item, names: raw.map(([lang, s]) => ({ lang, norm: normalize(s), phon: phoneticKey(s) })) };
}

function push<K, V>(map: Map<K, V[]>, key: K, value: V): void {
  const bucket = map.get(key);
  if (bucket) {
    if (!bucket.includes(value)) bucket.push(value);
  } else {
    map.set(key, [value]);
  }
}

function build(): Index {
  const dairas: Daira[] = DAIRAS.map((r) => Object.freeze({
    code: r[0], wilaya_code: r[1], name_ar: r[2], name_fr: r[3], name_en: r[4],
    wilaya_code_58: r[5], wilaya_code_48: r[6],
  })).sort((a, b) => (a.code < b.code ? -1 : 1));
  const communes: Commune[] = COMMUNES.map((r) => Object.freeze({
    code: r[0], daira_code: r[1], wilaya_code: r[2], name_ar: r[3], name_fr: r[4], name_en: r[5],
    post_code: r[6], latitude: r[7], longitude: r[8], wilaya_code_58: r[9], wilaya_code_48: r[10],
  })).sort((a, b) => (a.code < b.code ? -1 : 1));

  const dairasByEra = new Map<string, Daira[]>();
  for (const d of dairas) {
    push(dairasByEra, `69:${d.wilaya_code}`, d);
    push(dairasByEra, `58:${d.wilaya_code_58}`, d);
    push(dairasByEra, `48:${d.wilaya_code_48}`, d);
  }
  const communesByEra = new Map<string, Commune[]>();
  const communesByDaira = new Map<string, Commune[]>();
  const communesByPostCode = new Map<string, Commune[]>();
  for (const c of communes) {
    push(communesByEra, `69:${c.wilaya_code}`, c);
    push(communesByEra, `58:${c.wilaya_code_58}`, c);
    push(communesByEra, `48:${c.wilaya_code_48}`, c);
    if (c.daira_code) push(communesByDaira, c.daira_code, c);
    if (c.post_code) push(communesByPostCode, c.post_code, c);
  }

  const sortedRows = [...WILAYAS].sort((a, b) => (a[0] < b[0] ? -1 : 1));
  const wilayasByEra = new Map<Era, readonly Wilaya[]>();
  const wilayaByEraCode = new Map<string, Wilaya>();
  for (const era of ERAS) {
    const list: Wilaya[] = [];
    for (const r of sortedRows) {
      if (Number(r[0]) > era) continue;
      const w: Wilaya = Object.freeze({
        code: r[0],
        name_ar: r[1],
        name_fr: r[2],
        name_en: r[3],
        dairas_count: dairasByEra.get(`${era}:${r[0]}`)?.length ?? 0,
        communes_count: communesByEra.get(`${era}:${r[0]}`)?.length ?? 0,
        phone_code: r[4],
        is_new_wilaya: Number(r[0]) > 58,
        era: r[5],
        region: r[6],
      });
      list.push(w);
      wilayaByEraCode.set(`${era}:${w.code}`, w);
    }
    wilayasByEra.set(era, list);
  }

  const wilayas = wilayasByEra.get(69)!;
  const wilayaCodeByName = new Map<string, string>();
  const wilayaCodesByPhon = new Map<string, string[]>();
  const wilayaByPhoneCode = new Map<string, Wilaya>();
  const wilayasByPhoneCode = new Map<string, Wilaya[]>();

  for (const w of wilayas) {
    const rawNames = [w.name_ar, w.name_fr, w.name_en];
    const aliases = WILAYA_ALIASES[w.code];
    if (aliases) {
      for (const [, a] of aliases) rawNames.push(a);
    }
    for (const raw of rawNames) {
      const key = normalize(raw);
      if (!wilayaCodeByName.has(key)) wilayaCodeByName.set(key, w.code);
      push(wilayaCodesByPhon, phoneticKey(raw), w.code);
    }
    if (w.phone_code) {
      if (!wilayaByPhoneCode.has(w.phone_code)) wilayaByPhoneCode.set(w.phone_code, w);
      push(wilayasByPhoneCode, w.phone_code, w);
      if (w.phone_code.startsWith("0")) {
        const short = w.phone_code.slice(1);
        if (!wilayaByPhoneCode.has(short)) wilayaByPhoneCode.set(short, w);
        push(wilayasByPhoneCode, short, w);
      }
    }
  }

  const communeByName = new Map<string, Commune[]>();
  for (const c of communes) {
    for (const raw of [c.name_ar, c.name_fr, c.name_en]) push(communeByName, normalize(raw), c);
  }

  return {
    wilayas,
    wilayasByEra,
    wilayaByEraCode,
    dairas,
    communes,
    wilayaByCode: new Map(wilayas.map((w) => [w.code, w])),
    dairaByCode: new Map(dairas.map((d) => [d.code, d])),
    communeByCode: new Map(communes.map((c) => [c.code, c])),
    communesByPostCode,
    dairasByEra,
    communesByEra,
    communesByDaira,
    wilayaCodeByName,
    wilayaCodesByPhon,
    wilayaByPhoneCode,
    wilayasByPhoneCode,
    communeByName,
    wEntries: wilayas.map((w) => entry(w, WILAYA_ALIASES[w.code])),
    dEntries: dairas.map((d) => entry(d)),
    cEntries: communes.map((c) => entry(c)),
  };
}

function index(): Index {
  return (cache ??= build());
}

export function checkEra(era: number): asserts era is Era {
  if (!ERAS.includes(era as Era)) throw new RangeError(`era must be one of ${ERAS.join(", ")}, got ${era}`);
}

function toCode(id: string | number): string | null {
  const s = String(id).trim();
  return /^\d{1,2}$/.test(s) ? s.padStart(2, "0") : null;
}

function toDairaCode(id: string | number): string | null {
  const s = String(id).trim();
  return /^\d{1,4}$/.test(s) ? s.padStart(4, "0") : null;
}

function toPostCode(id: string | number): string | null {
  const s = String(id).trim();
  return /^\d{1,5}$/.test(s) ? s.padStart(5, "0") : null;
}

function scoreName(qn: string, qp: string, n: Name): number {
  if (n.norm === qn) return 1;
  if (n.norm.startsWith(qn)) return 0.92;
  if (n.norm.includes(qn)) return 0.85;
  if (qp.length >= 2 && n.phon === qp) return 0.8 + 0.04 * similarity(n.norm, qn);
  return Math.max(similarity(n.norm, qn), similarity(n.phon, qp) * 0.9) * 0.75;
}

function rank<T extends { readonly code: string }>(
  entries: readonly Entry<T>[], qn: string, qp: string, langs: readonly Lang[], limit: number,
): Match<T>[] {
  const out: Match<T>[] = [];
  for (const e of entries) {
    let best = 0;
    let field: Lang = "ar";
    for (const n of e.names) {
      if (!langs.includes(n.lang)) continue;
      const s = scoreName(qn, qp, n);
      if (s > best) { best = s; field = n.lang; }
    }
    if (best >= MIN_SCORE) out.push({ item: e.item, score: Math.round(best * 10000) / 10000, field });
  }
  out.sort((a, b) => b.score - a.score || (a.item.code < b.item.code ? -1 : a.item.code > b.item.code ? 1 : 0));
  return out.slice(0, limit);
}

function haversineKm(lat1: number, lon1: number, lat2: number, lon2: number): number {
  const toRad = Math.PI / 180;
  const dLat = (lat2 - lat1) * toRad;
  const dLon = (lon2 - lon1) * toRad;
  const a = Math.sin(dLat / 2) ** 2
    + Math.cos(lat1 * toRad) * Math.cos(lat2 * toRad) * Math.sin(dLon / 2) ** 2;
  return 2 * EARTH_RADIUS_KM * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}

function resolveCoords(point: Commune | Coordinates | string | number): Coordinates | null {
  if (typeof point === "string" || typeof point === "number") {
    const c = getCommune(point);
    if (!c || c.latitude === null || c.longitude === null) return null;
    return { latitude: c.latitude, longitude: c.longitude };
  }
  if (
    point &&
    typeof point.latitude === "number" &&
    typeof point.longitude === "number" &&
    Number.isFinite(point.latitude) &&
    Number.isFinite(point.longitude)
  ) {
    return { latitude: point.latitude, longitude: point.longitude };
  }
  return null;
}

/** Look up a wilaya by code (16, "16") or by exact/transliterated name or alias in Arabic, French or English. */
export function getWilaya(identifier: string | number, era: Era = 69): Wilaya | null {
  checkEra(era);
  const idx = index();
  const code = toCode(identifier);
  let foundCode: string | undefined;
  if (code !== null) {
    foundCode = idx.wilayaByCode.has(code) ? code : undefined;
  } else {
    foundCode = idx.wilayaCodeByName.get(normalize(String(identifier)));
    if (!foundCode) {
      const hits = idx.wilayaCodesByPhon.get(phoneticKey(String(identifier)));
      if (hits && hits.length === 1) foundCode = hits[0];
    }
  }
  return foundCode ? (idx.wilayaByEraCode.get(`${era}:${foundCode}`) ?? null) : null;
}

/** List all wilayas in a given boundary era (48, 58, or 69) with era-accurate daira and commune counts. */
export function getWilayas(era: Era = 69): Wilaya[] {
  checkEra(era);
  return [...(index().wilayasByEra.get(era) ?? [])];
}

/** List all wilayas belonging to a geographic region ('north', 'highlands', or 'south') in a given era. */
export function getWilayasByRegion(region: Region, era: Era = 69): Wilaya[] {
  checkEra(era);
  if (!REGIONS.includes(region)) {
    throw new RangeError(`region must be one of ${REGIONS.join(", ")}, got ${String(region)}`);
  }
  return (index().wilayasByEra.get(era) ?? []).filter((w) => w.region === region);
}

/** Look up a daira by its 4-digit code (e.g. "0301", 301). */
export function getDaira(code: string | number): Daira | null {
  const c = toDairaCode(code);
  return c !== null ? (index().dairaByCode.get(c) ?? null) : null;
}

/** List all dairas of a wilaya in a given era. */
export function getDairas(wilayaCode: string | number, era: Era = 69): Daira[] {
  checkEra(era);
  const code = toCode(wilayaCode);
  return code !== null && Number(code) <= era ? [...(index().dairasByEra.get(`${era}:${code}`) ?? [])] : [];
}

/** List all dairas across all wilayas for a given boundary era. */
export function getAllDairas(era: Era = 69): Daira[] {
  checkEra(era);
  return index().dairas.filter((d) => {
    const parent = era === 48 ? d.wilaya_code_48 : era === 58 ? d.wilaya_code_58 : d.wilaya_code;
    return Number(parent) <= era;
  });
}

/** Communes of a wilaya as it was defined in `era` (48, 58 or 69). */
export function getCommunes(wilayaCode: string | number, era: Era = 69): Commune[] {
  checkEra(era);
  const code = toCode(wilayaCode);
  return code !== null && Number(code) <= era ? [...(index().communesByEra.get(`${era}:${code}`) ?? [])] : [];
}

/** List all communes across all wilayas for a given boundary era. */
export function getAllCommunes(era: Era = 69): Commune[] {
  checkEra(era);
  return index().communes.filter((c) => {
    const parent = era === 48 ? c.wilaya_code_48 : era === 58 ? c.wilaya_code_58 : c.wilaya_code;
    return Number(parent) <= era;
  });
}

/** Look up a commune by its 4-digit ONS code. */
export function getCommune(code: string | number): Commune | null {
  const c = toDairaCode(code);
  return c !== null ? (index().communeByCode.get(c) ?? null) : null;
}

/** List all communes belonging to a specific daira. */
export function getCommunesByDaira(dairaCode: string | number): Commune[] {
  const code = toDairaCode(dairaCode);
  return code !== null ? [...(index().communesByDaira.get(code) ?? [])] : [];
}

/** Reverse lookup: list all communes matching a 5-digit postal code (e.g. "16000"). */
export function getCommunesByPostalCode(postCode: string | number): Commune[] {
  const code = toPostCode(postCode);
  return code !== null ? [...(index().communesByPostCode.get(code) ?? [])] : [];
}

/** Look up all wilayas sharing a telephone area code (e.g. "025" or "25"). */
export function getWilayasByPhoneCode(phoneCode: string | number): Wilaya[] {
  const s = String(phoneCode).trim();
  return [...(index().wilayasByPhoneCode.get(s) ?? [])];
}

/** Look up a wilaya by its telephone area code (e.g. "021" or "21"). Returns primary/first match. */
export function getWilayaByPhoneCode(phoneCode: string | number): Wilaya | null {
  const s = String(phoneCode).trim();
  return index().wilayaByPhoneCode.get(s) ?? null;
}

/** Find the wilaya that a commune belongs to in a given era. */
export function getWilayaByCommune(communeCode: string | number, era: Era = 69): Wilaya | null {
  checkEra(era);
  const c = getCommune(communeCode);
  if (!c) return null;
  const wCode = era === 48 ? c.wilaya_code_48 : era === 58 ? c.wilaya_code_58 : c.wilaya_code;
  return getWilaya(wCode, era);
}

/**
 * Fuzzy search across wilayas, dairas and communes.
 * Supports Arabic, French, English/aliases, Arabizi, phonetic variations, and numeric codes (wilaya, ONS, postal, phone).
 */
export function search(
  query: string,
  langOrOptions: SearchLang | SearchOptions = "any",
  limit = 20,
): SearchResult {
  let lang: SearchLang = "any";
  let lim = limit;
  if (typeof langOrOptions === "object" && langOrOptions !== null) {
    if (langOrOptions.lang !== undefined) lang = langOrOptions.lang;
    if (langOrOptions.limit !== undefined) lim = langOrOptions.limit;
  } else if (typeof langOrOptions === "string") {
    lang = langOrOptions;
  }
  if (lang !== "any" && !LANGS.includes(lang)) throw new RangeError("lang must be 'any', 'ar', 'fr' or 'en'");
  const qn = normalize(query);
  if (qn === "") return { query, wilayas: [], dairas: [], communes: [] };
  const idx = index();
  const field: Lang = lang === "any" ? "ar" : lang;

  if (/^\d+$/.test(qn)) {
    const wMatches: Match<Wilaya>[] = [];
    const dMatches: Match<Daira>[] = [];
    const cMatches: Match<Commune>[] = [];
    if (qn.length <= 2) {
      const w = idx.wilayaByCode.get(qn.padStart(2, "0"));
      if (w) wMatches.push({ item: w, score: 1, field });
    } else if (qn.length === 3) {
      for (const w of idx.wilayasByPhoneCode.get(qn) ?? []) {
        wMatches.push({ item: w, score: 0.95, field });
      }
    } else if (qn.length === 4) {
      const d = idx.dairaByCode.get(qn);
      if (d) dMatches.push({ item: d, score: 1, field });
      const c = idx.communeByCode.get(qn);
      if (c) cMatches.push({ item: c, score: 1, field });
    } else if (qn.length === 5) {
      for (const c of idx.communesByPostCode.get(qn) ?? []) {
        cMatches.push({ item: c, score: 1, field });
      }
    }
    return {
      query,
      wilayas: wMatches.slice(0, lim),
      dairas: dMatches.slice(0, lim),
      communes: cMatches.slice(0, lim),
    };
  }

  const qp = phoneticKey(query);
  const langs: readonly Lang[] = lang === "any" ? LANGS : [lang];
  return {
    query,
    wilayas: rank(idx.wEntries, qn, qp, langs, lim),
    dairas: rank(idx.dEntries, qn, qp, langs, lim),
    communes: rank(idx.cEntries, qn, qp, langs, lim),
  };
}

/** Look up a commune's 5-digit postal code by name (optional wilaya constraint and era). */
export function getPostalCode(communeName: string, wilayaCode?: string | number, era: Era = 69): string | null {
  checkEra(era);
  let code: string | null = null;
  if (wilayaCode !== undefined) {
    code = toCode(wilayaCode);
    if (code === null || Number(code) > era) return null;
  }
  for (const c of index().communeByName.get(normalize(communeName)) ?? []) {
    const cWilaya = era === 48 ? c.wilaya_code_48 : era === 58 ? c.wilaya_code_58 : c.wilaya_code;
    if (c.post_code && (code === null || cWilaya === code)) return c.post_code;
  }
  return null;
}

/** Calculate the great-circle Haversine distance in kilometers between two communes or coordinates. */
export function getDistanceKm(
  origin: Commune | Coordinates | string | number,
  destination: Commune | Coordinates | string | number,
): number | null {
  const a = resolveCoords(origin);
  const b = resolveCoords(destination);
  if (!a || !b) return null;
  return Math.round(haversineKm(a.latitude, a.longitude, b.latitude, b.longitude) * 1000) / 1000;
}

/** Find the nearest Algerian commune to the given WGS84 latitude and longitude. */
export function getNearestCommune(latitude: number, longitude: number, era: Era = 69): NearestCommune | null {
  checkEra(era);
  if (!Number.isFinite(latitude) || latitude < -90 || latitude > 90) {
    throw new RangeError(`latitude must be between -90 and 90, got ${latitude}`);
  }
  if (!Number.isFinite(longitude) || longitude < -180 || longitude > 180) {
    throw new RangeError(`longitude must be between -180 and 180, got ${longitude}`);
  }
  const idx = index();
  let bestCommune: Commune | null = null;
  let bestDist = Infinity;
  for (const c of idx.communes) {
    if (c.latitude === null || c.longitude === null) continue;
    const dist = haversineKm(latitude, longitude, c.latitude, c.longitude);
    if (dist < bestDist) {
      bestDist = dist;
      bestCommune = c;
    }
  }
  if (!bestCommune) return null;
  const wCode = era === 48 ? bestCommune.wilaya_code_48 : era === 58 ? bestCommune.wilaya_code_58 : bestCommune.wilaya_code;
  const wilaya = idx.wilayaByEraCode.get(`${era}:${wCode}`);
  if (!wilaya) return null;
  return {
    commune: bestCommune,
    wilaya,
    distance_km: Math.round(bestDist * 1000) / 1000,
  };
}

/** Prepare `{ value, label }` options for wilaya HTML selects. */
export function toDropdownOptions(lang: Lang = "ar", era: Era = 69): DropdownOption[] {
  if (!LANGS.includes(lang)) throw new RangeError("lang must be 'ar', 'fr' or 'en'");
  const key = `name_${lang}` as const;
  return getWilayas(era).map((w) => ({ value: w.code, label: w[key] }));
}

/** Prepare `{ value, label }` options for dairas belonging to a wilaya. */
export function toDairaDropdownOptions(
  wilayaCode: string | number, lang: Lang = "ar", era: Era = 69,
): DropdownOption[] {
  if (!LANGS.includes(lang)) throw new RangeError("lang must be 'ar', 'fr' or 'en'");
  const key = `name_${lang}` as const;
  return getDairas(wilayaCode, era).map((d) => ({ value: d.code, label: d[key] }));
}

/** Prepare `{ value, label }` options for communes belonging to a wilaya. */
export function toCommuneDropdownOptions(
  wilayaCode: string | number, lang: Lang = "ar", era: Era = 69,
): DropdownOption[] {
  if (!LANGS.includes(lang)) throw new RangeError("lang must be 'ar', 'fr' or 'en'");
  const key = `name_${lang}` as const;
  return getCommunes(wilayaCode, era).map((c) => ({ value: c.code, label: c[key] }));
}
