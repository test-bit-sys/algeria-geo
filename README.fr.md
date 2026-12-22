<a id="top"></a>

<p align="right">
  <a href="./README.md">English</a> &nbsp;|&nbsp;
  <a href="./README.ar.md">العربية</a> &nbsp;|&nbsp;
  <strong>Français</strong>
</p>

<div align="center">

  <a href="https://github.com/test-bit-sys/algeria-geo">
    <img src="assets/logo.png" alt="Logo algeria-geo" width="720" style="border-radius: 16px; max-width: 100%; box-shadow: 0 10px 30px rgba(0,0,0,0.3);" />
  </a>

  <br/><br/>

  # 🇩🇿 algeria-geo

  **La bibliothèque géospatiale et administrative de référence pour l'Algérie, sans dépendances d'exécution.**<br/>
  *69 Wilayas, 538 Daïras et 1 541 Communes avec gestion des découpages historiques (48, 58, 69) et recherche multilingue.*

  <br/>

  [![CI](https://github.com/test-bit-sys/algeria-geo/actions/workflows/ci.yml/badge.svg)](https://github.com/test-bit-sys/algeria-geo/actions/workflows/ci.yml)
  [![PyPI](https://img.shields.io/pypi/v/algeria-geo?logo=pypi&color=blue)](https://pypi.org/project/algeria-geo/)
  [![npm](https://img.shields.io/npm/v/algeria-geo?logo=npm&color=red)](https://www.npmjs.com/package/algeria-geo/)
  [![Licence : MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
  [![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](https://pypi.org/project/algeria-geo/)
  [![TypeScript](https://img.shields.io/badge/typescript-ready-3178C6?logo=typescript&logoColor=white)](https://www.npmjs.com/package/algeria-geo/)
  [![Dépendances](https://img.shields.io/badge/runtime%20deps-0-brightgreen.svg)](#fonctionnalités)
  [![Démo interactive](https://img.shields.io/badge/Démo_en_ligne-Atlas_Interactif-10B981?logo=githubpages&logoColor=white)](https://test-bit-sys.github.io/algeria-geo/)
  [![Static REST API](https://img.shields.io/badge/REST_API-v1_JSON-0EA5E9?logo=json&logoColor=white)](https://test-bit-sys.github.io/algeria-geo/api/v1/index.json)

  <br/>

  [![Telegram Channel](https://img.shields.io/badge/Telegram_Channel-Join-2CA5E0?logo=telegram&logoColor=white)](https://t.me/+WeiJNOn1gJkzNzFk)
  [![Telegram](https://img.shields.io/badge/Telegram-@safouanedz1-2CA5E0?logo=telegram&logoColor=white)](https://t.me/safouanedz1)
  [![Discord](https://img.shields.io/badge/Discord-bin4ary-5865F2?logo=discord&logoColor=white)](https://discord.com)

</div>

---

## Sommaire

- [Fonctionnalités](#fonctionnalités)
- [Couverture administrative](#couverture-administrative)
- [Installation](#installation)
- [Démarrage rapide](#démarrage-rapide)
  - [TypeScript / JavaScript](#typescript--javascript)
  - [Python](#python)
- [Référence de l'API](#référence-de-lapi)
- [API REST JSON statique gratuite (v1)](#api-rest-json-statique-gratuite-v1)
- [Carte vectorielle SVG et GeoJSON](#carte-vectorielle-svg-et-geojson)
- [Découpages historiques (48, 58, 69)](#découpages-historiques-48-58-69)
- [Distributions prêtes à l'emploi (JSON, CSV, SQL)](#distributions-prêtes-à-lemploi)
- [Sources de données et attributions](#sources-de-données-et-attributions)
- [Compilation depuis les sources](#compilation-depuis-les-sources)
- [Contribution](#contribution)
- [Licence & Mentions légales](#licence--mentions-légales)

---

## Fonctionnalités

- 🇩🇿 **Couverture officielle exhaustive** : Les **69 wilayas** (y compris la réorganisation administrative de 2026 : Wilayas 59 à 69), **538 daïras** et **1 541 communes**.
- ⏳ **Gestion des découpages historiques** : Interrogez les limites territoriales selon les découpages à **48** (1984), **58** (2019) et **69** wilayas (actuel).
- 🔍 **Recherche floue et phonétique** : Recherche tolérante aux accents, diacritiques arabes (tashkeel), variantes de lettres et translittérations (`Warqla` = `Ouargla` = `ورقلة`).
- ⚡ **Zéro dépendance d'exécution** : Implémentation basée sur les bibliothèques standard, ultra-légère avec recherches en mémoire instantanées en $O(1)$.
- 📦 **Parité absolue des écosystèmes** : Mêmes signatures, modèles et performances en **TypeScript** (ESM + CommonJS) et **Python** (strictement typé).
- 🗺️ **Carte vectorielle SVG et GeoJSON** : Carte interactive des 69 wilayas avec attributs sémantiques (`data-code`, `data-name-ar`, `data-name-fr`) pour CSS/JS et polygones GeoJSON.
- 🗄️ **Exports multi-formats** : Fichiers SQL prêts à l'emploi (PostgreSQL, SQLite, MySQL / MariaDB), JSON minifiés, arborescence hiérarchique et CSV UTF-8.

---

## Couverture administrative

| Niveau | Nombre | Identifiants | Noms disponibles |
|---|:---:|---|---|
| **Wilayas** | **69** | `01` à `69` (Code ONS à 2 chiffres) | Arabe, Français, Romanisé ASCII |
| **Daïras** | **538** | `0101` à `5801` (Code ONS à 4 chiffres) | Arabe, Français, Romanisé ASCII |
| **Communes** | **1 541** | `0101` à `5803` (Code ONS à 4 chiffres) | Arabe, Français, Romanisé ASCII |

> [!NOTE]
> Les nouvelles wilayas (59–69) conservent les codes ONS à 4 chiffres d'origine de leurs daïras et communes. Les noms sont fournis en arabe (`name_ar`) et en français (`name_fr`). Le champ `name_en` correspond à une translittération ASCII dérivée de la graphie officielle. Les codes postaux officiels à 5 chiffres (`post_code`) et les coordonnées GPS (`latitude`, `longitude`) sont vérifiés et disponibles pour les 1 541 communes. Les indicatifs téléphoniques régionaux (`phone_code`) sont renseignés pour l'ensemble des 69 wilayas.

---

## Installation

### Node.js / TypeScript

```bash
# npm
npm install algeria-geo

# pnpm
pnpm add algeria-geo

# yarn
yarn add algeria-geo

# bun
bun add algeria-geo
```

### Python

```bash
# pip
pip install algeria-geo

# uv
uv add algeria-geo

# poetry
poetry add algeria-geo
```

### Excel & Access (Téléchargement direct)

Pour un usage bureautique, administratif ou en base de données relationnelle sans programmation :

- 🟢 **[algeria_communes_69_simple.xlsx](https://github.com/test-bit-sys/algeria-geo/raw/main/exports/algeria_communes_69_simple.xlsx)** — **Tableau simplifié à 5 colonnes** (`البلدية` | `Commune` | `الرمز البريدي` | `الولاية` | `رقم الولاية`) couvrant les **69 Wilayas**, trié de la wilaya 01 à 69.
- 📊 **[algeria_geo_69_wilayas.xlsx](https://github.com/test-bit-sys/algeria-geo/raw/main/exports/algeria_geo_69_wilayas.xlsx)** — Classeur Excel complet à 4 onglets (tableau plat complet, 69 Wilayas, 538 Daïras et 1 541 Communes).
- 📄 **[algeria_communes_69_simple.csv](https://github.com/test-bit-sys/algeria-geo/raw/main/exports/algeria_communes_69_simple.csv)** — Version CSV UTF-8 (avec BOM) du tableau simplifié.
- 📄 **[algeria_complete.csv](https://github.com/test-bit-sys/algeria-geo/raw/main/exports/algeria_complete.csv)** — Fichier CSV complet UTF-8 (avec BOM) compatible directement avec Microsoft Excel.

---

## Démarrage rapide

### TypeScript / JavaScript

Compatible Node.js, Bun, Deno, Next.js, Nuxt, Vite et navigateurs :

```ts
import {
  getWilaya,
  getDaira,
  getCommune,
  getCommunes,
  getWilayaByPhoneCode,
  getWilayaByCommune,
  search,
  toDropdownOptions,
} from "algeria-geo";

// 1. Recherche directe par code ou par nom multilingue
const alger = getWilaya(16); // accepte 16, "16", "Alger" ou "الجزائر"
console.log(alger?.name_fr); // "Alger"
console.log(alger?.communes_count); // 57

// 2. Recherche de daïra et de commune
const daira = getDaira("0301");
console.log(daira?.name_ar); // "الأغواط"

const commune = getCommune("0319");
console.log(commune?.name_fr); // "Aflou"
console.log(commune?.wilaya_code); // "59" (Nouvelle wilaya dans la réforme 2026)

// 3. Résolution inverse : À quelle wilaya appartient une commune selon l'époque ?
console.log(getWilayaByCommune("0319", 69)?.name_fr); // "Aflou" (Découpage 69)
console.log(getWilayaByCommune("0319", 58)?.name_fr); // "Laghouat" (Découpage 58)

// 4. Recherche par indicatif téléphonique
console.log(getWilayaByPhoneCode("021")?.name_fr); // "Alger"

// 5. Recherche floue, phonétique, alias, Arabizi et par codes
const results = search("Warqla", { limit: 5 });
console.log(results.wilayas[0]?.item.name_fr); // "Ouargla"
console.log(results.wilayas[0]?.score); // 0.8229

// 6. Options pour les menus déroulants HTML / React / Vue
const options = toDropdownOptions("fr");
// [{ value: "01", label: "Adrar" }, { value: "02", label: "Chlef" }, ...]
```

### Python

```python
import algeria_geo as geo

# 1. Recherche directe par code ou par nom
alger = geo.get_wilaya(16)  # accepte int ou str: "16", "Alger", "الجزائر"
print(alger.name_fr)         # "Alger"
print(alger.communes_count)  # 57

# 2. Recherche de daïra et de commune
daira = geo.get_daira("0301")
print(daira.name_fr)  # "Laghouat"

commune = geo.get_commune("0319")
print(commune.name_fr)       # "Aflou"
print(commune.wilaya_code)   # "59" (Aflou dans le découpage 69)

# 3. Résolution inverse de wilaya selon l'époque historique
print(geo.get_wilaya_by_commune("0319", era=69).name_fr)  # "Aflou"
print(geo.get_wilaya_by_commune("0319", era=58).name_fr)  # "Laghouat"

# 4. Recherche par indicatif téléphonique
print(geo.get_wilaya_by_phone_code("021").name_fr)  # "Alger"

# 5. Recherche floue intelligente
res = geo.search("Ouargla")
print(res.wilayas[0].item.name_fr)  # "Ouargla"
print(res.best.score)               # 1.0

# 6. Sérialisation JSON pour FastAPI / Django / Flask
import json
print(json.dumps(commune.to_dict(), ensure_ascii=False))

# 7. Préparation des options de formulaire web
dropdown = geo.to_dropdown_options(lang="fr")
# [{"value": "01", "label": "Adrar"}, {"value": "02", "label": "Chlef"}, ...]
```

---

## Référence de l'API

### Fonctions unifiées

| API Python | API TypeScript | Description |
|---|---|---|
| `get_wilaya(id, era=69)` | `getWilaya(id, era = 69)` | Trouve une wilaya par code (`16`, `"16"`) ou nom (Ar/Fr/En) |
| `get_wilayas(era=69)` | `getWilayas(era = 69)` | Liste les wilayas valides pour une époque administrative |
| `get_wilayas_by_region(region, era)` | `getWilayasByRegion(region, era)` | Filtre les wilayas par région (`"north"`, `"highlands"`, `"south"`) |
| `get_daira(code)` | `getDaira(code)` | Trouve une daïra par son code à 4 chiffres |
| `get_dairas(wilaya_code, era=69)` | `getDairas(wilayaCode, era = 69)` | Liste les daïras rattachées à une wilaya |
| `get_all_dairas(era=69)` | `getAllDairas(era = 69)` | Liste l'ensemble des daïras d'Algérie pour une époque |
| `get_commune(code)` | `getCommune(code)` | Trouve une commune par son code ONS à 4 chiffres |
| `get_communes(wilaya_code, era=69)`| `getCommunes(wilayaCode, era = 69)`| Liste les communes rattachées à une wilaya |
| `get_all_communes(era=69)` | `getAllCommunes(era = 69)` | Liste l'ensemble des communes d'Algérie pour une époque |
| `get_communes_by_daira(daira_code)`| `getCommunesByDaira(dairaCode)` | Liste les communes rattachées à une daïra |
| `get_communes_by_postal_code(post)`| `getCommunesByPostalCode(post)` | Recherche inverse : liste les communes pour un code postal à 5 chiffres |
| `get_wilaya_by_commune(code, era=69)`| `getWilayaByCommune(code, era = 69)`| Trouve la wilaya parente d'une commune |
| `get_wilaya_by_phone_code(phone)` | `getWilayaByPhoneCode(phone)` | Trouve la wilaya principale par son indicatif téléphonique (`"021"`) |
| `get_wilayas_by_phone_code(phone)` | `getWilayasByPhoneCode(phone)` | Liste toutes les wilayas partageant un indicatif (`"025"`, `"029"`) |
| `search(query, lang, limit)` | `search(query, langOrOptions, limit)` | Recherche floue multilingue, Arabizi, alias et codes numériques |
| `get_postal_code(name, wilaya, era)` | `getPostalCode(name, wilaya, era)` | Recherche le code postal (filtre wilaya et époque optionnels) |
| `get_distance_km(origin, dest)` | `getDistanceKm(origin, dest)` | Distance Haversine en km entre deux communes ou coordonnées GPS |
| `get_nearest_commune(lat, lon, era)` | `getNearestCommune(lat, lon, era)` | Trouve la commune (et sa wilaya) la plus proche de coordonnées WGS84 |
| `to_dropdown_options(lang, era)` | `toDropdownOptions(lang, era)` | Prépare les options `{ value, label }` des wilayas pour selects HTML |
| `to_daira_dropdown_options(w, lang, era)` | `toDairaDropdownOptions(w, lang, era)` | Prépare les options `{ value, label }` des daïras d'une wilaya |
| `to_commune_dropdown_options(w, lang, era)` | `toCommuneDropdownOptions(w, lang, era)` | Prépare les options `{ value, label }` des communes d'une wilaya |
| `get_map_svg(era=69, ...)` | `getMapSvg(options?)` | Génère la carte SVG avec frontières historiques fusionnées (48, 58, 69) |
| `get_wilaya_svg_path(code, era=69)` | `getWilayaSvgPath(code, era = 69)` | Renvoie la géométrie vectorielle (`d`) d'une wilaya pour une époque |
| `WILAYA_SVG_PATHS` | `WILAYA_SVG_PATHS` | Dictionnaire associant chaque code de wilaya (69) à son tracé SVG |

---

## API REST JSON statique gratuite (v1)

Pour consommer directement les données depuis **PHP/Laravel, Flutter/Dart, Go, Rust ou un simple `fetch()`** sans installer de paquet (hébergée sur GitHub Pages avec CORS activé) :

- **Catalogue des endpoints :** [`https://test-bit-sys.github.io/algeria-geo/api/v1/index.json`](https://test-bit-sys.github.io/algeria-geo/api/v1/index.json)

| Endpoint | Description |
|---|---|
| `GET /api/v1/wilayas.json` | Les 69 wilayas avec `region`, effectifs et indicatifs téléphoniques |
| `GET /api/v1/wilayas/{code}.json` | Détail d'une wilaya (`01`–`69`) avec ses daïras et communes |
| `GET /api/v1/dairas.json` | Les 538 daïras avec affiliation historique |
| `GET /api/v1/communes.json` | Les 1 541 communes avec codes postaux et coordonnées GPS |
| `GET /api/v1/tree.json` | Arborescence complète (`Wilayas → Daïras → Communes`) |
| `GET /api/v1/eras/{48\|58\|69}/wilayas.json` | Wilayas selon les découpages 1984, 2019 ou 2026 |
| `GET /api/v1/regions/{north\|highlands\|south}.json` | Wilayas filtrées par grande région géographique |
| `GET /api/v1/maps/algeria-69.simplified.geojson` | GeoJSON allégé optimisé pour le web (`79 KB`) |

---

## Carte vectorielle SVG et GeoJSON

`algeria-geo` intègre une carte vectorielle de haute précision (projection Web Mercator) couvrant l'ensemble des **69 wilayas**, avec des frontières alignées et des attributs sémantiques complets (`id="wilaya-XX"`, `data-code="XX"`, `data-name-ar`, `data-name-fr`, `data-phone-code`, etc.).

### Cartes sources et distributions vectorielles :

Les cartes canoniques se trouvent dans [`data/maps/`](data/maps/) (les versions historiques, minifiées et simplifiées sont publiées dans les [GitHub Releases](https://github.com/test-bit-sys/algeria-geo/releases/latest) ou générées dans `dist/maps/` via `python scripts/build.py`) :

- [`data/maps/algeria-69.svg`](data/maps/algeria-69.svg) : SVG autonome et responsive (69 wilayas) avec styles CSS de survol intégrés.
- [`data/maps/algeria-69.geojson`](data/maps/algeria-69.geojson) : Polygones WGS84 (RFC 7946) compatibles avec Leaflet, Mapbox, D3 et QGIS.
- `dist/maps/algeria-{69,58,48}.svg` et `*.min.svg` : Cartes SVG historiques aux frontières fusionnées (48, 58, 69).
- `dist/maps/algeria-69.simplified.geojson` : Version GeoJSON allégée pour le chargement rapide côté web.

### Utilisation en TypeScript / JavaScript

```typescript
import { getMapSvg, getWilayaSvgPath, WILAYA_SVG_PATHS } from "algeria-geo";
// Import direct via sous-chemin également disponible :
// import { getMapSvg } from "algeria-geo/map";

// 1. Générer le SVG complet (compatible époques : 48, 58, 69)
const svg = getMapSvg({ era: 69 });

// 2. Ou récupérer le tracé d'une wilaya pour React / Vue / Svelte
const algerPath = getWilayaSvgPath(16); // "M5752 253l6-1..."
```

### Exemple de composant React / Next.js

```tsx
import { getWilayas, WILAYA_SVG_PATHS } from "algeria-geo";

export function AlgeriaMap({ onSelect }: { onSelect: (code: string) => void }) {
  const wilayas = getWilayas();

  return (
    <svg viewBox="0 0 10000 9999" width="100%" height="100%">
      {wilayas.map((w) => (
        <path
          key={w.code}
          id={`wilaya-${w.code}`}
          d={WILAYA_SVG_PATHS[w.code]}
          className="fill-slate-200 stroke-white stroke-[1.5] hover:fill-emerald-500 cursor-pointer transition-colors"
          onClick={() => onSelect(w.code)}
        >
          <title>{w.name_ar} - {w.name_fr}</title>
        </path>
      ))}
    </svg>
  );
}
```

### Utilisation en Python

```python
import algeria_geo as geo

# 1. Générer la carte SVG complète
svg_map = geo.get_map_svg(era=69)

# 2. Récupérer le tracé vectoriel d'une wilaya
alger_d = geo.get_wilaya_svg_path(16)
```

---

## Découpages historiques (48, 58, 69)

L'organisation territoriale de l'Algérie a connu trois réorganisations législatives majeures :

```mermaid
flowchart LR
    A["Système de 1984 (Loi 84-09)<br/><b>48 Wilayas</b>"] --> B["Système de 2019 (Loi 19-12)<br/><b>58 Wilayas</b>"]
    B --> C["Système de 2026<br/><b>69 Wilayas</b>"]
```

`algeria-geo` préserve l'affiliation historique intégrale. En renseignant `era=48` ou `era=58`, vos requêtes reflètent les découpages passés :

```python
# Dans le système à 58 wilayas, Aflou appartenait à Laghouat (03)
communes_58 = geo.get_communes("03", era=58)

# Dans le système actuel à 69 wilayas, Aflou est sa propre wilaya (59)
communes_69 = geo.get_communes("59", era=69)
```

---

## Distributions prêtes à l'emploi

Les archives de distribution précompilées sont jointes aux [GitHub Releases](https://github.com/test-bit-sys/algeria-geo/releases/latest) et peuvent être générées localement dans `dist/` via `python scripts/build.py` :

| Fichier | Format | Description |
|---|:---:|---|
| `dist/wilayas.min.json` | JSON | Tableau minifié des 69 wilayas avec décompte des daïras/communes |
| `dist/dairas.min.json` | JSON | Tableau minifié des 538 daïras avec affiliation historique |
| `dist/communes.min.json` | JSON | Tableau minifié des 1 541 communes avec affiliation historique |
| `dist/tree.min.json` | JSON | Arbre hiérarchique imbriqué : Wilayas ➔ Daïras ➔ Communes |
| `dist/csv/*.csv` | CSV | Exports CSV en UTF-8 avec BOM (compatible Excel) |
| `dist/algeria_geo.sql` | SQL | Script DDL et INSERT prêt pour PostgreSQL et SQLite |
| `dist/algeria_geo.mysql.sql` | SQL | Script optimisé pour MySQL 8 et MariaDB (`utf8mb4`) |
| `dist/maps/algeria-{69,58,48}.svg` | SVG | Cartes vectorielles par époque avec attributs sémantiques (et `.min.svg`) |
| `dist/maps/algeria-69.geojson` | GeoJSON | Polygones WGS84 haute précision (plus `algeria-69.simplified.geojson` pour le web) |

---

## Sources de données et attributions

Les limites administratives, la nomenclature, les codes postaux et les coordonnées d'**algeria-geo** sont compilés et vérifiés à partir des textes officiels et de jeux de données géographiques ouverts :

1. **Découpage administratif et nomenclature :**
   - Transcrits fidèlement depuis les textes légaux publiés au *Journal officiel de la République algérienne démocratique et populaire*, avec pour socle initial [djazairdev/wilayas](https://github.com/djazairdev/wilayas/tree/0b3b6ab2ac1b1569469285d8fe5e7df18666fcdf).
   - Les 57 communes d'Alger (16) relèvent du statut particulier des circonscriptions administratives et conservent `daira_code: null` dans la nomenclature statistique officielle.

2. **Codes postaux et coordonnées vérifiées (GeoAlgeria) :**
   - Les codes postaux officiels à 5 chiffres et les coordonnées des centres communaux sont issus du projet [GeoAlgeria](https://github.com/yasserstudio/geoalgeria) de Yasser Studio, sous **licence MIT**. Copyright (c) 2026 Yasser Studio.

3. **Données OpenStreetMap (ODbL 1.0) :**
   - 323 des 1 541 coordonnées communales sont dérivées des relations OpenStreetMap via GeoAlgeria et sont mises à disposition sous licence [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/) : **© les contributeurs d'OpenStreetMap**.

4. **Cartes vectorielles et limites (SVG et GeoJSON) :**
   - Les géométries des wilayas sont dérivées des relations OpenStreetMap via le projet [Algeria69WilayaMap](https://github.com/chemsallioua/Algeria69WilayaMap), sous licence **MIT**. Données de limites © les contributeurs d'OpenStreetMap sous licence ODbL 1.0.

Consultez [NOTICE](NOTICE) et [LICENSE](LICENSE) pour plus de détails.

---

## Compilation depuis les sources

```bash
# 1. Valider strictement l'intégrité des données canoniques
python scripts/build.py --check --strict

# 2. Générer les distributions (JSON, CSV, SQL, cartes, packages)
python scripts/build.py

# 3. Régénérer les exports Excel et CSV
python scripts/export_excel.py

# 4. Réimporter les dernières sources officielles
python scripts/import_source.py
python scripts/build.py
```

---

## Contribution

Les contributions sont les bienvenues ! Consultez [CONTRIBUTING.md](CONTRIBUTING.md) pour les règles de citation des décrets officiels et les consignes de tests.

---

## Licence & Mentions légales

- **Logiciel & Bibliothèques :** Publiés sous licence [MIT](LICENSE). Copyright (c) 2026 test-bit-sys.
- **Compilation des données et codes postaux :** Dérivés du projet [GeoAlgeria](https://github.com/yasserstudio/geoalgeria) sous licence [MIT](https://opensource.org/licenses/MIT). Copyright (c) 2025-2026 Yasser's studio (https://yasser.studio).
- **Coordonnées dérivées d'OpenStreetMap :** 323 coordonnées de centres communaux proviennent d'OpenStreetMap via GeoAlgeria et sont régies par la licence [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/) (**© contributeurs OpenStreetMap**), et ne sont pas sous CC0.
- **Nomenclature administrative officielle :** Transcrite directement à partir du Journal officiel de la République algérienne.

Consultez le fichier [NOTICE](NOTICE) pour tous les détails d'attribution et de licences.

<p align="right"><a href="#top">Haut de page ↑</a></p>
