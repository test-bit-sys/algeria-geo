export type {
  Commune,
  Coordinates,
  Daira,
  DropdownOption,
  Era,
  Lang,
  Match,
  NearestCommune,
  Region,
  SearchLang,
  SearchOptions,
  SearchResult,
  Wilaya,
} from "./types.js";

export {
  ERAS,
  REGIONS,
  getAllCommunes,
  getAllDairas,
  getCommune,
  getCommunes,
  getCommunesByDaira,
  getCommunesByPostalCode,
  getDaira,
  getDairas,
  getDistanceKm,
  getNearestCommune,
  getPostalCode,
  getWilaya,
  getWilayaByCommune,
  getWilayaByPhoneCode,
  getWilayas,
  getWilayasByPhoneCode,
  getWilayasByRegion,
  search,
  toCommuneDropdownOptions,
  toDairaDropdownOptions,
  toDropdownOptions,
} from "./core.js";

export { getMapSvg, getWilayaSvgPath, WILAYA_SVG_PATHS } from "./map.js";
export type { MapSvgOptions } from "./map.js";
