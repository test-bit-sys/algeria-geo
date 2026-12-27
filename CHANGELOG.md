# Changelog

All notable changes to **algeria-geo** are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed
- TypeScript: `اليزي` (Illizi without the hamza) no longer loses its first two letters as if they were the article `ال`. `search("اليزي")` finds the daira and commune `3301` again, and short names such as `za` no longer resolve to wilaya `33`. Python was not affected.

## [1.3.0] - 2026-12-22

### Added
- **Free Static JSON REST API v1** hosted on GitHub Pages (`https://test-bit-sys.github.io/algeria-geo/api/v1/`), CORS-enabled and zero-install for PHP/Laravel, Flutter/Dart, Go, Rust, C#, and web clients:
  - `/api/v1/index.json` (endpoint discovery manifest)
  - `/api/v1/wilayas.json`, `/api/v1/wilayas/{01..69}.json`
  - `/api/v1/dairas.json`, `/api/v1/communes.json`, `/api/v1/tree.json`
  - `/api/v1/eras/{48|58|69}/wilayas.json`
  - `/api/v1/regions/{north|highlands|south}.json`
  - `/api/v1/maps/algeria-{69|58|48}.svg` & `algeria-69{.simplified,}.geojson`
- **Geographic Region Classification (`region`)** on all 69 wilayas (`"north"` — 25, `"highlands"` — 25, `"south"` — 19) for shipping/e-commerce zone logic, plus:
  - TypeScript: `REGIONS`, `Region`, `getWilayasByRegion(region, era = 69)`
  - Python: `REGIONS`, `Region`, `get_wilayas_by_region(region, era=69)`
  - SVG `data-region` attribute, SQL `wilayas.region` column, Excel/CSV `region` column, and **Region** layer mode in the Interactive Atlas.
- Full-viewport Swiss Cartographic Interactive Atlas (`docs/`) with native SVG `viewBox` pan/zoom (razor-sharp vector rendering at 700%+ zoom), on-map Haversine flight arcs, zoom-invariant GPS radar pins, and light/dark themes.

### Fixed
- Normalized remaining ALL-CAPS French/English records (`Mohamed Belouizdad` `1604`, `Houari Boumediene` `2427`) and unified Arabic hamza for Wilaya `03` (`الأغواط`).

## [1.2.0] - 2026-12-22

### Added
- **Topologically Merged Historical SVG Maps (`era=48` & `era=58`):** Exact edge-cancellation union of adjacent wilayas eliminates blank holes in historical SVG maps; `getWilayaSvgPath(code, era)` and `getMapSvg({ era })` now return complete contiguous boundaries across 48, 58, and 69 wilayas.
- **Spatial & Reverse Lookup APIs (Node & Python parity):**
  - `getCommunesByPostalCode` / `get_communes_by_postal_code`
  - `getDistanceKm` / `get_distance_km` (Haversine)
  - `getNearestCommune` / `get_nearest_commune`
  - `toDairaDropdownOptions` / `to_daira_dropdown_options`
  - `toCommuneDropdownOptions` / `to_commune_dropdown_options`
- **Curated Aliases & Numeric Search:** Direct support for `Algiers`, `الجزائر العاصمة`, `Tamanrasset`, `تمنراست`, `Tipasa`, `Tebesa`, `وادي سوف`, `Bgayet`, `BBA`, `SBA`, `عين صالح`, and numeric wilaya/phone/ONS/postal codes inside `search()`.
- Simplified RFC 7946 web GeoJSON (`algeria-69.simplified.geojson`), automated GitHub Release asset uploads, and GitHub Pages Interactive Demo workflow.

### Fixed
- Era-accurate `dairas_count` and `communes_count` on `Wilaya` objects for eras 48, 58, and 69.
- `getPostalCode` no longer ignores invalid `wilayaCode` filters (and now accepts optional `era`).
- XML attribute escaping and CSS class sanitization in `getMapSvg`.
- Corrected Arabic `ى` → `ي` typos across 4 wilayas (`أم البواقي`, `تيزي وزو`, `سيدي بلعباس`, `الوادي`), 9 dairas, and 37 communes; unified Illizi (`3301`).
- Broke circular import in Node (`core.ts` / `map.ts`), lazy-loaded Python `WILAYA_SVG_PATHS`, preserved JSDoc in `.d.ts`, included `NOTICE` in npm/PyPI packages, and consolidated Excel export scripts into `scripts/export_excel.py`.

## [1.1.0] - 2026-11-24

### Added
- Excel (`.xlsx`) and UTF-8 BOM CSV office exports (`exports/`), sorted logically from Wilaya 01 to 69.
- Automated npm and PyPI publish workflow.
- 69-wilaya SVG & GeoJSON maps, verified postal codes, and GPS coordinates across all 1,541 communes.

## [1.0.0] - 2026-10-01

### Added
- Initial release with 69 wilayas, 538 dairas, 1,541 communes, historical eras (48/58/69), and dual TypeScript/Python zero-dependency packages.
