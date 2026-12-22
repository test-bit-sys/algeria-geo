#!/usr/bin/env python3
"""algeria-geo build pipeline: validate canonical data, emit every distribution."""
from __future__ import annotations

import argparse
import csv
import html
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
LAT_RANGE = (18.9, 37.2)
LON_RANGE = (-8.7, 12.0)
# Wilaya 16 (Alger) operates under special administrative circumscriptions without dairas.
WILAYAS_WITHOUT_DAIRAS = {"16"}
REGIONS = ("north", "highlands", "south")
API_VERSION = "1.3.0"
PAGES_API_BASE = "https://test-bit-sys.github.io/algeria-geo/api/v1"
REPO_RAW_BASE = "https://raw.githubusercontent.com/test-bit-sys/algeria-geo/main"
REPO_BLOB_BASE = "https://github.com/test-bit-sys/algeria-geo/blob/main"

Row = dict[str, Any]

W_FIELDS = ("code", "name_ar", "name_fr", "name_en", "dairas_count", "communes_count",
            "phone_code", "is_new_wilaya", "era", "region")
D_FIELDS = ("code", "wilaya_code", "name_ar", "name_fr", "name_en",
            "wilaya_code_58", "wilaya_code_48")
C_FIELDS = ("code", "daira_code", "wilaya_code", "name_ar", "name_fr", "name_en",
            "post_code", "latitude", "longitude", "wilaya_code_58", "wilaya_code_48")

CODE2 = re.compile(r"\d{2}")
CODE4 = re.compile(r"\d{4}")
POST = re.compile(r"\d{5}")
PHONE = re.compile(r"0\d{2}")
ASCII = re.compile(r"[\x20-\x7E]+")


def era_of(code: int) -> int:
    return 48 if code <= 48 else 58 if code <= 58 else 69


def load(path: Path) -> list[Row]:
    with path.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, list):
        raise SystemExit(f"{path}: expected a JSON array")
    return data


def validate(wilayas: list[Row], dairas: list[Row], communes: list[Row],
             strict: bool) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    def names(kind: str, row: Row) -> None:
        for f in ("name_ar", "name_fr", "name_en"):
            if not isinstance(row.get(f), str) or not row[f].strip():
                errors.append(f"{kind} {row.get('code')}: empty {f}")
        if isinstance(row.get("name_en"), str) and not ASCII.fullmatch(row["name_en"]):
            errors.append(f"{kind} {row.get('code')}: name_en must be printable ASCII")

    def lineage(kind: str, row: Row, wset: set[str]) -> None:
        code = row.get("code")
        w, w58, w48 = row.get("wilaya_code"), row.get("wilaya_code_58"), row.get("wilaya_code_48")
        for label, v in (("wilaya_code", w), ("wilaya_code_58", w58), ("wilaya_code_48", w48)):
            if v not in wset:
                errors.append(f"{kind} {code}: {label}={v!r} is not a known wilaya")
                return
        if int(w58) > 58:
            errors.append(f"{kind} {code}: wilaya_code_58 must be <= 58")
        if int(w48) > 48:
            errors.append(f"{kind} {code}: wilaya_code_48 must be <= 48")
        if int(w) <= 58 and w58 != w:
            errors.append(f"{kind} {code}: wilaya_code_58 must equal wilaya_code for pre-59 wilayas")
        if int(w) <= 48 and w48 != w:
            errors.append(f"{kind} {code}: wilaya_code_48 must equal wilaya_code for pre-49 wilayas")

    expected = [f"{i:02d}" for i in range(1, 70)]
    if [w.get("code") for w in wilayas] != expected:
        errors.append("wilayas: codes must be exactly '01'..'69', in order, without duplicates")
    wset = {w.get("code") for w in wilayas}
    for w in wilayas:
        c = w.get("code")
        if not (isinstance(c, str) and CODE2.fullmatch(c)):
            continue
        names("wilaya", w)
        if w.get("era") != era_of(int(c)):
            errors.append(f"wilaya {c}: era must be {era_of(int(c))}")
        pc = w.get("phone_code")
        if pc is not None and not (isinstance(pc, str) and PHONE.fullmatch(pc)):
            errors.append(f"wilaya {c}: phone_code must be null or like '021'")
        if w.get("region") not in REGIONS:
            errors.append(f"wilaya {c}: region must be one of {REGIONS}, got {w.get('region')!r}")

    dmap: dict[str, Row] = {}
    for d in dairas:
        c = d.get("code")
        if not (isinstance(c, str) and CODE4.fullmatch(c)):
            errors.append(f"daira {c!r}: code must be 4 digits")
            continue
        if c in dmap:
            errors.append(f"daira {c}: duplicate code")
        dmap[c] = d
        names("daira", d)
        lineage("daira", d, wset)

    seen: set[str] = set()
    per_daira: Counter[str] = Counter()
    missing_geo = missing_post = 0
    for c in communes:
        code = c.get("code")
        if not (isinstance(code, str) and CODE4.fullmatch(code)):
            errors.append(f"commune {code!r}: code must be 4 digits")
            continue
        if code in seen:
            errors.append(f"commune {code}: duplicate code")
        seen.add(code)
        names("commune", c)
        lineage("commune", c, wset)
        parent = dmap.get(c.get("daira_code")) if c.get("daira_code") is not None else None
        if c.get("daira_code") is not None and parent is None:
            errors.append(f"commune {code}: orphan, unknown daira_code {c.get('daira_code')!r}")
        elif parent is not None:
            per_daira[parent["code"]] += 1
            for f in ("wilaya_code", "wilaya_code_58", "wilaya_code_48"):
                if c.get(f) != parent.get(f):
                    errors.append(f"commune {code}: {f} differs from its daira {parent['code']}")
        pc = c.get("post_code")
        if pc is None:
            missing_post += 1
        elif not (isinstance(pc, str) and POST.fullmatch(pc)):
            errors.append(f"commune {code}: post_code {pc!r} is not a 5-digit string")
        lat, lon = c.get("latitude"), c.get("longitude")
        if lat is None and lon is None:
            missing_geo += 1
        elif not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (lat, lon)):
            errors.append(f"commune {code}: latitude/longitude must both be numbers or both null")
        elif not (LAT_RANGE[0] <= lat <= LAT_RANGE[1] and LON_RANGE[0] <= lon <= LON_RANGE[1]):
            errors.append(f"commune {code}: GPS ({lat}, {lon}) is outside Algeria's bounding box")

    problems = warnings if not strict else errors
    for d in dmap:
        if per_daira[d] == 0:
            problems.append(f"daira {d}: has no communes")
    with_daira = {d.get("wilaya_code") for d in dairas}
    empty = [w.get("code") for w in wilayas
             if w.get("code") not in with_daira and w.get("code") not in WILAYAS_WITHOUT_DAIRAS]
    if empty:
        problems.append(f"{len(empty)} wilaya(s) without dairas: {', '.join(empty)}")
    if missing_post:
        problems.append(f"{missing_post} commune(s) without post_code")
    if missing_geo:
        problems.append(f"{missing_geo} commune(s) without coordinates")
    return errors, warnings


def enrich(wilayas: list[Row], dairas: list[Row], communes: list[Row], era: int = 69) -> list[Row]:
    field = "wilaya_code" if era == 69 else f"wilaya_code_{era}"
    dc = Counter(d[field] for d in dairas)
    cc = Counter(c[field] for c in communes)
    return [{
        "code": w["code"], "name_ar": w["name_ar"], "name_fr": w["name_fr"], "name_en": w["name_en"],
        "dairas_count": dc[w["code"]], "communes_count": cc[w["code"]],
        "phone_code": w.get("phone_code"), "is_new_wilaya": int(w["code"]) > 58, "era": w["era"],
        "region": w["region"],
    } for w in wilayas if int(w["code"]) <= era]


def project(rows: list[Row], fields: tuple[str, ...]) -> list[Row]:
    return [{f: r.get(f) for f in fields} for r in sorted(rows, key=lambda r: r["code"])]


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


def write_csv(path: Path, fields: tuple[str, ...], rows: list[Row]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(fields)
        for r in rows:
            wr.writerow(["" if r[f] is None else str(r[f]).lower() if isinstance(r[f], bool) else r[f]
                         for f in fields])


def build_tree(wil: list[Row], dai: list[Row], com: list[Row]) -> dict[str, Any]:
    by_daira: dict[str, list[Row]] = {}
    unassigned: dict[str, list[Row]] = {}
    for c in com:
        if c["daira_code"] is None:
            unassigned.setdefault(c["wilaya_code"], []).append(c)
        else:
            by_daira.setdefault(c["daira_code"], []).append(c)
    by_wilaya: dict[str, list[Row]] = {}
    for d in dai:
        by_wilaya.setdefault(d["wilaya_code"], []).append({**d, "communes": by_daira.get(d["code"], [])})
    return {"wilayas": [{**w, "dairas": by_wilaya.get(w["code"], []),
                         "unassigned_communes": unassigned.get(w["code"], [])} for w in wil]}


# ---------------------------------------------------------------- SQL

SQL_COLS = {"wilayas": W_FIELDS, "dairas": D_FIELDS, "communes": C_FIELDS}


def literal(v: Any, mysql: bool) -> str:
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, (int, float)):
        return repr(v)
    s = str(v)
    if mysql:
        s = s.replace("\\", "\\\\")
    return "'" + s.replace("'", "''") + "'"


def ddl(mysql: bool) -> str:
    tail = " ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci" if mysql else ""
    return f"""DROP TABLE IF EXISTS communes;
DROP TABLE IF EXISTS dairas;
DROP TABLE IF EXISTS wilayas;

CREATE TABLE wilayas (
  code CHAR(2) NOT NULL PRIMARY KEY,
  name_ar VARCHAR(100) NOT NULL,
  name_fr VARCHAR(100) NOT NULL,
  name_en VARCHAR(100) NOT NULL,
  dairas_count SMALLINT NOT NULL,
  communes_count SMALLINT NOT NULL,
  phone_code VARCHAR(4),
  is_new_wilaya SMALLINT NOT NULL,
  era SMALLINT NOT NULL,
  region VARCHAR(16) NOT NULL
){tail};

CREATE TABLE dairas (
  code CHAR(4) NOT NULL PRIMARY KEY,
  wilaya_code CHAR(2) NOT NULL,
  name_ar VARCHAR(100) NOT NULL,
  name_fr VARCHAR(100) NOT NULL,
  name_en VARCHAR(100) NOT NULL,
  wilaya_code_58 CHAR(2) NOT NULL,
  wilaya_code_48 CHAR(2) NOT NULL,
  FOREIGN KEY (wilaya_code) REFERENCES wilayas (code),
  FOREIGN KEY (wilaya_code_58) REFERENCES wilayas (code),
  FOREIGN KEY (wilaya_code_48) REFERENCES wilayas (code)
){tail};
CREATE INDEX idx_dairas_wilaya ON dairas (wilaya_code);
CREATE INDEX idx_dairas_wilaya_58 ON dairas (wilaya_code_58);
CREATE INDEX idx_dairas_wilaya_48 ON dairas (wilaya_code_48);

CREATE TABLE communes (
  code CHAR(4) NOT NULL PRIMARY KEY,
    daira_code CHAR(4),
  wilaya_code CHAR(2) NOT NULL,
  name_ar VARCHAR(100) NOT NULL,
  name_fr VARCHAR(100) NOT NULL,
  name_en VARCHAR(100) NOT NULL,
  post_code CHAR(5),
  latitude DOUBLE PRECISION,
  longitude DOUBLE PRECISION,
  wilaya_code_58 CHAR(2) NOT NULL,
  wilaya_code_48 CHAR(2) NOT NULL,
  FOREIGN KEY (daira_code) REFERENCES dairas (code),
  FOREIGN KEY (wilaya_code) REFERENCES wilayas (code),
  FOREIGN KEY (wilaya_code_58) REFERENCES wilayas (code),
  FOREIGN KEY (wilaya_code_48) REFERENCES wilayas (code)
){tail};
CREATE INDEX idx_communes_daira ON communes (daira_code);
CREATE INDEX idx_communes_wilaya ON communes (wilaya_code);
CREATE INDEX idx_communes_wilaya_58 ON communes (wilaya_code_58);
CREATE INDEX idx_communes_wilaya_48 ON communes (wilaya_code_48);
CREATE INDEX idx_communes_post_code ON communes (post_code);
"""


def inserts(table: str, rows: list[Row], mysql: bool, chunk: int = 500) -> list[str]:
    cols = SQL_COLS[table]
    out = []
    for i in range(0, len(rows), chunk):
        values = ",\n".join("  (" + ", ".join(literal(r[c], mysql) for c in cols) + ")"
                            for r in rows[i:i + chunk])
        out.append(f"INSERT INTO {table} ({', '.join(cols)}) VALUES\n{values};")
    return out


def build_sql(wil: list[Row], dai: list[Row], com: list[Row], mysql: bool) -> str:
    head = ("-- algeria-geo: 69 wilayas, dairas, communes (UTF-8)\n"
            + ("-- Target: MySQL / MariaDB\nSET NAMES utf8mb4;\n\n" if mysql else
               "-- Target: PostgreSQL and SQLite (MySQL 8 works if the database default is utf8mb4;\n"
               "-- otherwise use algeria_geo.mysql.sql)\n\n"))
    body = [ddl(mysql), "BEGIN;"]
    for table, rows in (("wilayas", wil), ("dairas", dai), ("communes", com)):
        body.extend(inserts(table, rows, mysql))
    body.append("COMMIT;")
    return head + "\n".join(body) + "\n"


# ---------------------------------------------------------------- maps & geometry


def _parse_svg_path(d: str) -> list[list[tuple[int, int]]]:
    """Parse SVG path strings (M/L/l/z commands) into closed integer vertex rings."""
    tokens = re.findall(r"[MLZmlz]|-?\d+", d)
    rings: list[list[tuple[int, int]]] = []
    ring: list[tuple[int, int]] = []
    i = 0
    cmd: str | None = None
    x = y = sx = sy = 0
    while i < len(tokens):
        tok = tokens[i]
        if tok.isalpha():
            cmd = tok
            i += 1
            if cmd in ("z", "Z"):
                if ring:
                    if ring[-1] != ring[0]:
                        ring.append(ring[0])
                    rings.append(ring)
                    ring = []
                x, y = sx, sy
            continue
        if cmd == "M":
            x, y = int(tokens[i]), int(tokens[i + 1])
            i += 2
            sx, sy = x, y
            if ring:
                rings.append(ring)
            ring = [(x, y)]
            cmd = "L"
        elif cmd == "m":
            x += int(tokens[i])
            y += int(tokens[i + 1])
            i += 2
            sx, sy = x, y
            if ring:
                rings.append(ring)
            ring = [(x, y)]
            cmd = "l"
        elif cmd == "L":
            x, y = int(tokens[i]), int(tokens[i + 1])
            i += 2
            ring.append((x, y))
        elif cmd == "l":
            x += int(tokens[i])
            y += int(tokens[i + 1])
            i += 2
            ring.append((x, y))
        else:
            raise ValueError(f"Unsupported SVG path command: {cmd!r}")
    if ring:
        rings.append(ring)
    return rings


def _signed_area(ring: list[tuple[int, int]]) -> float:
    return sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(ring, ring[1:])) / 2.0


def _encode_svg_rings(rings: list[list[tuple[int, int]]]) -> str:
    parts: list[str] = []
    for ring in rings:
        pts = ring[:-1] if len(ring) > 1 and ring[-1] == ring[0] else ring
        if len(pts) < 3:
            continue
        x0, y0 = pts[0]
        segs = [f"M{x0} {y0}l"]
        px, py = x0, y0
        first = True
        for x, y in pts[1:]:
            dx, dy = x - px, y - py
            if dx == 0 and dy == 0:
                continue
            s_dx, s_dy = str(dx), str(dy)
            if first:
                segs.append(s_dx + (s_dy if dy < 0 else " " + s_dy))
                first = False
            else:
                segs.append((s_dx if dx < 0 else " " + s_dx) + (s_dy if dy < 0 else " " + s_dy))
            px, py = x, y
        segs.append("z")
        parts.append("".join(segs))
    return "".join(parts)


def merge_svg_paths(codes: list[str], map_paths: dict[str, str]) -> str:
    """Exact topological union of adjacent wilaya SVG paths by cancelling shared opposite edges."""
    edges: Counter[tuple[tuple[int, int], tuple[int, int]]] = Counter()
    orig_area = 0.0
    for code in codes:
        for ring in _parse_svg_path(map_paths[code]):
            orig_area += _signed_area(ring)
            for u, v in zip(ring, ring[1:]):
                if u == v:
                    continue
                if edges[(v, u)] > 0:
                    edges[(v, u)] -= 1
                    if edges[(v, u)] == 0:
                        del edges[(v, u)]
                else:
                    edges[(u, v)] += 1
    adj: dict[tuple[int, int], list[tuple[int, int]]] = defaultdict(list)
    for (u, v), cnt in edges.items():
        for _ in range(cnt):
            adj[u].append(v)
    rings: list[list[tuple[int, int]]] = []
    while adj:
        start = next(iter(adj))
        ring = [start]
        cur = start
        while True:
            nxt_list = adj.get(cur)
            if not nxt_list:
                raise ValueError(f"Open boundary chain while merging wilayas {codes} at {cur}")
            nxt = nxt_list.pop()
            if not nxt_list:
                del adj[cur]
            ring.append(nxt)
            cur = nxt
            if cur == start:
                break
        rings.append(ring)
    merged_area = sum(_signed_area(r) for r in rings)
    if abs(orig_area - merged_area) > 1e-6:
        raise ValueError(f"Area mismatch merging wilayas {codes}: {orig_area} vs {merged_area}")
    return _encode_svg_rings(rings)


def compute_era_map_deltas(
    communes: list[Row], map_paths: dict[str, str]
) -> tuple[dict[str, str], dict[str, str]]:
    """Return minimal delta path overrides for era=58 (vs 69) and era=48 (vs 58)."""
    groups_58: dict[str, set[str]] = defaultdict(set)
    groups_48: dict[str, set[str]] = defaultdict(set)
    for c in communes:
        groups_58[c["wilaya_code_58"]].add(c["wilaya_code"])
        groups_48[c["wilaya_code_48"]].add(c["wilaya_code"])

    delta_58: dict[str, str] = {}
    for parent, members in sorted(groups_58.items()):
        if len(members) > 1:
            delta_58[parent] = merge_svg_paths(sorted(members), map_paths)

    delta_48: dict[str, str] = {}
    for parent, members in sorted(groups_48.items()):
        if len(members) > 1 and members != groups_58.get(parent):
            delta_48[parent] = merge_svg_paths(sorted(members), map_paths)

    return delta_58, delta_48


def _rdp_simplify(points: list[list[float]], eps: float) -> list[list[float]]:
    if len(points) <= 4:
        return points
    # Iterative Ramer-Douglas-Peucker
    keep = [False] * len(points)
    keep[0] = keep[-1] = True
    stack = [(0, len(points) - 1)]
    eps_sq = eps * eps
    while stack:
        lo, hi = stack.pop()
        if hi - lo <= 1:
            continue
        x1, y1 = points[lo][0], points[lo][1]
        x2, y2 = points[hi][0], points[hi][1]
        dx, dy = x2 - x1, y2 - y1
        seg_len_sq = dx * dx + dy * dy
        max_d_sq = -1.0
        idx = -1
        for i in range(lo + 1, hi):
            px, py = points[i][0], points[i][1]
            if seg_len_sq == 0.0:
                d_sq = (px - x1) ** 2 + (py - y1) ** 2
            else:
                t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / seg_len_sq))
                proj_x = x1 + t * dx
                proj_y = y1 + t * dy
                d_sq = (px - proj_x) ** 2 + (py - proj_y) ** 2
            if d_sq > max_d_sq:
                max_d_sq = d_sq
                idx = i
        if max_d_sq > eps_sq and idx != -1:
            keep[idx] = True
            stack.append((lo, idx))
            stack.append((idx, hi))
    out = [[round(p[0], 4), round(p[1], 4)] for p, k in zip(points, keep) if k]
    return out if len(out) >= 4 else [[round(p[0], 4), round(p[1], 4)] for p in points]


def simplify_geojson(gj: dict[str, Any], tolerance: float = 0.015) -> dict[str, Any]:
    """Produce a lightweight RFC 7946 GeoJSON suitable for fast web rendering."""
    def simp_poly(poly: list[list[list[float]]]) -> list[list[list[float]]]:
        return [_rdp_simplify(ring, tolerance) for ring in poly]

    features = []
    for feat in gj.get("features", []):
        geom = feat["geometry"]
        if geom["type"] == "Polygon":
            new_coords = simp_poly(geom["coordinates"])
        elif geom["type"] == "MultiPolygon":
            new_coords = [simp_poly(p) for p in geom["coordinates"]]
        else:
            new_coords = geom["coordinates"]
        features.append({
            "type": "Feature",
            "properties": feat["properties"],
            "geometry": {"type": geom["type"], "coordinates": new_coords},
        })
    return {"type": "FeatureCollection", "features": features}


def render_era_svg(
    era: int, wilayas: list[Row], dairas: list[Row], communes: list[Row],
    map_paths: dict[str, str], delta_58: dict[str, str], delta_48: dict[str, str]
) -> str:
    d_field = "wilaya_code" if era == 69 else f"wilaya_code_{era}"
    dc = Counter(d[d_field] for d in dairas)
    cc = Counter(c[d_field] for c in communes)
    lines = []
    for w in wilayas:
        if int(w["code"]) > era:
            continue
        code = w["code"]
        if era == 48:
            d_attr = delta_48.get(code) or delta_58.get(code) or map_paths[code]
        elif era == 58:
            d_attr = delta_58.get(code) or map_paths[code]
        else:
            d_attr = map_paths[code]
        phone = html.escape(w.get("phone_code") or "", quote=True)
        lines.append(
            f'    <path id="wilaya-{code}" class="wilaya" data-code="{code}" '
            f'data-name-ar="{html.escape(w["name_ar"], quote=True)}" '
            f'data-name-fr="{html.escape(w["name_fr"], quote=True)}" '
            f'data-name-en="{html.escape(w["name_en"], quote=True)}" '
            f'data-phone-code="{phone}" data-era="{w["era"]}" '
            f'data-dairas="{dc[code]}" data-communes="{cc[code]}" d="{d_attr}" />'
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg id="algeria-map" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10000 9999" '
        'data-bbox="-8.6689,18.9681,11.9973,37.0883" width="100%" height="100%">\n'
        f'  <!-- algeria-geo: {era} Wilayas SVG Map (Web Mercator projection). Boundaries © OpenStreetMap contributors under ODbL 1.0. -->\n'
        '  <defs>\n'
        '    <style>\n'
        '      .wilaya { fill: #cbd5e1; stroke: #ffffff; stroke-width: 1.5; stroke-linejoin: round; vector-effect: non-scaling-stroke; transition: fill 0.2s ease; }\n'
        '      .wilaya:hover { fill: #10b981; cursor: pointer; }\n'
        '    </style>\n'
        '  </defs>\n'
        '  <g id="wilayas">\n'
        + "\n".join(lines)
        + '\n  </g>\n'
        '</svg>\n'
    )


def rewrite_package_readme(text: str) -> str:
    """Convert repo-relative asset and document links to absolute GitHub URLs for npm/PyPI."""
    text = text.replace('src="assets/', f'src="{REPO_RAW_BASE}/assets/')
    text = text.replace('href="./README.', f'href="{REPO_BLOB_BASE}/README.')
    for rel in ("LICENSE", "NOTICE", "CONTRIBUTING.md"):
        text = text.replace(f"]({rel})", f"]({REPO_BLOB_BASE}/{rel})")
    text = text.replace("](data/", f"]({REPO_BLOB_BASE}/data/")
    return text


def validate_maps(
    root: Path, wilayas: list[Row], communes: list[Row]
) -> tuple[list[str], dict[str, str], dict[str, str], dict[str, str], str, dict[str, Any]]:
    errors: list[str] = []
    svg_path = root / "data" / "maps" / "algeria-69.svg"
    geojson_path = root / "data" / "maps" / "algeria-69.geojson"

    if not svg_path.exists():
        errors.append(f"missing {svg_path}")
        return errors, {}, {}, {}, "", {}
    if not geojson_path.exists():
        errors.append(f"missing {geojson_path}")
        return errors, {}, {}, {}, "", {}

    svg_text = svg_path.read_text(encoding="utf-8")
    geojson_text = geojson_path.read_text(encoding="utf-8")

    path_matches = re.findall(r'<path\s+[^>]*?id="wilaya-(\d{2})"[^>]*?d="([^"]+)"', svg_text)
    map_paths = dict(path_matches)

    expected = [w["code"] for w in wilayas]
    missing_svg = [c for c in expected if c not in map_paths]
    if missing_svg:
        errors.append(f"SVG map missing wilaya codes: {', '.join(missing_svg)}")

    delta_58: dict[str, str] = {}
    delta_48: dict[str, str] = {}
    if not missing_svg:
        try:
            delta_58, delta_48 = compute_era_map_deltas(communes, map_paths)
        except Exception as ex:
            errors.append(f"Historical SVG merge failed: {ex}")

    gj: dict[str, Any] = {}
    try:
        gj = json.loads(geojson_text)
        gj.pop("crs", None)
        features = gj.get("features", [])
        gj_codes = {str(f.get("properties", {}).get("code", "")).zfill(2) for f in features}
        missing_gj = [c for c in expected if c not in gj_codes]
        if missing_gj:
            errors.append(f"GeoJSON map missing wilaya codes: {', '.join(missing_gj)}")
    except Exception as ex:
        errors.append(f"Invalid GeoJSON: {ex}")

    return errors, map_paths, delta_58, delta_48, svg_text, gj


def emit_maps(
    dist: Path, wil: list[Row], dai: list[Row], com: list[Row],
    map_paths: dict[str, str], delta_58: dict[str, str], delta_48: dict[str, str],
    gj: dict[str, Any]
) -> None:
    maps_dist = dist / "maps"
    maps_dist.mkdir(parents=True, exist_ok=True)
    for era in (69, 58, 48):
        svg_str = render_era_svg(era, wil, dai, com, map_paths, delta_58, delta_48)
        (maps_dist / f"algeria-{era}.svg").write_text(svg_str, encoding="utf-8")
        min_svg = re.sub(r">\s+<", "><", svg_str).strip()
        (maps_dist / f"algeria-{era}.min.svg").write_text(min_svg, encoding="utf-8")
    write_json(maps_dist / "algeria-69.geojson", gj)
    write_json(maps_dist / "algeria-69.simplified.geojson", simplify_geojson(gj))


def emit_python(
    root: Path, wil: list[Row], dai: list[Row], com: list[Row],
    map_paths: dict[str, str], delta_58: dict[str, str], delta_48: dict[str, str]
) -> None:
    base = root / "packages" / "python" / "src" / "algeria_geo" / "data"
    write_json(base / "wilayas.json", wil)
    write_json(base / "dairas.json", dai)
    write_json(base / "communes.json", com)
    write_json(base / "map_paths.json", map_paths)
    write_json(base / "map_paths_eras.json", {"58": delta_58, "48": delta_48})
    for doc in ("README.md", "NOTICE", "LICENSE"):
        src = root / doc
        if src.exists():
            content = src.read_text(encoding="utf-8")
            if doc == "README.md":
                content = rewrite_package_readme(content)
            (root / "packages" / "python" / doc).write_text(content, encoding="utf-8")


def emit_static_api(
    dist: Path, raw_wilayas: list[Row], wil: list[Row], dai: list[Row], com: list[Row],
    tree: dict[str, Any]
) -> None:
    """Emit a static, CORS-friendly JSON REST API v1 tree under dist/api/v1/."""
    api = dist / "api" / "v1"
    write_json(api / "wilayas.json", wil)
    write_json(api / "dairas.json", dai)
    write_json(api / "communes.json", com)
    write_json(api / "tree.json", tree)

    # Individual wilaya endpoints: /api/v1/wilayas/01.json .. 69.json
    d_by_w: dict[str, list[Row]] = defaultdict(list)
    c_by_w: dict[str, list[Row]] = defaultdict(list)
    for d in dai:
        d_by_w[d["wilaya_code"]].append(d)
    for c in com:
        c_by_w[c["wilaya_code"]].append(c)
    for w in wil:
        write_json(api / "wilayas" / f"{w['code']}.json", {
            **w,
            "dairas": d_by_w.get(w["code"], []),
            "communes": c_by_w.get(w["code"], []),
        })

    # Era endpoints: /api/v1/eras/{48,58,69}/wilayas.json
    for era in (48, 58, 69):
        write_json(api / "eras" / str(era) / "wilayas.json", enrich(raw_wilayas, dai, com, era=era))

    # Region endpoints: /api/v1/regions/{north,highlands,south}.json
    for region in REGIONS:
        write_json(api / "regions" / f"{region}.json", [w for w in wil if w["region"] == region])

    # Discovery manifest: /api/v1/index.json
    write_json(api / "index.json", {
        "name": "algeria-geo",
        "version": API_VERSION,
        "base_url": PAGES_API_BASE,
        "counts": {"wilayas": len(wil), "dairas": len(dai), "communes": len(com)},
        "eras": [48, 58, 69],
        "regions": list(REGIONS),
        "endpoints": {
            "wilayas": f"{PAGES_API_BASE}/wilayas.json",
            "wilaya_detail": f"{PAGES_API_BASE}/wilayas/{{code}}.json",
            "dairas": f"{PAGES_API_BASE}/dairas.json",
            "communes": f"{PAGES_API_BASE}/communes.json",
            "tree": f"{PAGES_API_BASE}/tree.json",
            "era_wilayas": f"{PAGES_API_BASE}/eras/{{48|58|69}}/wilayas.json",
            "region_wilayas": f"{PAGES_API_BASE}/regions/{{north|highlands|south}}.json",
            "map_geojson_simplified": f"{PAGES_API_BASE}/maps/algeria-69.simplified.geojson",
            "map_geojson": f"{PAGES_API_BASE}/maps/algeria-69.geojson",
            "map_svg": f"{PAGES_API_BASE}/maps/algeria-{{69|58|48}}.svg",
        },
        "license": "MIT (code & compilation); OSM-derived coordinates & boundaries under ODbL 1.0",
    })


def emit_node(
    root: Path, wil: list[Row], dai: list[Row], com: list[Row],
    map_paths: dict[str, str], delta_58: dict[str, str], delta_48: dict[str, str]
) -> None:
    def block(name: str, typ: str, rows: list[list[Any]]) -> str:
        lines = ",\n".join("  " + json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows)
        return f"export const {name}: readonly {typ}[] = [\n{lines}\n];\n" if rows \
            else f"export const {name}: readonly {typ}[] = [];\n"

    w = [[r["code"], r["name_ar"], r["name_fr"], r["name_en"], r["phone_code"], r["era"], r["region"]] for r in wil]
    d = [[r["code"], r["wilaya_code"], r["name_ar"], r["name_fr"], r["name_en"],
          r["wilaya_code_58"], r["wilaya_code_48"]] for r in dai]
    c = [[r["code"], r["daira_code"], r["wilaya_code"], r["name_ar"], r["name_fr"], r["name_en"],
          r["post_code"], r["latitude"], r["longitude"], r["wilaya_code_58"], r["wilaya_code_48"]]
         for r in com]
    text = ("// AUTO-GENERATED by scripts/build.py. Do not edit.\n"
            'import type { CommuneRow, DairaRow, WilayaRow } from "./types.js";\n\n'
            + block("WILAYAS", "WilayaRow", w) + "\n"
            + block("DAIRAS", "DairaRow", d) + "\n"
            + block("COMMUNES", "CommuneRow", c))
    (root / "packages" / "node" / "src").mkdir(parents=True, exist_ok=True)
    (root / "packages" / "node" / "src" / "data.ts").write_text(text, encoding="utf-8")

    map_text = (
        "// AUTO-GENERATED by scripts/build.py. Do not edit.\n"
        "export const WILAYA_SVG_PATHS: Readonly<Record<string, string>> = "
        + json.dumps(map_paths, ensure_ascii=False, separators=(",", ":")) + ";\n"
        "export const WILAYA_SVG_PATHS_58_DELTA: Readonly<Record<string, string>> = "
        + json.dumps(delta_58, ensure_ascii=False, separators=(",", ":")) + ";\n"
        "export const WILAYA_SVG_PATHS_48_DELTA: Readonly<Record<string, string>> = "
        + json.dumps(delta_48, ensure_ascii=False, separators=(",", ":")) + ";\n"
    )
    (root / "packages" / "node" / "src" / "map-data.ts").write_text(map_text, encoding="utf-8")

    for doc in ("README.md", "NOTICE", "LICENSE"):
        src = root / doc
        if src.exists():
            content = src.read_text(encoding="utf-8")
            if doc == "README.md":
                content = rewrite_package_readme(content)
            (root / "packages" / "node" / doc).write_text(content, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build algeria-geo distributions.")
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--check", action="store_true", help="validate only, write nothing")
    ap.add_argument("--strict", action="store_true",
                    help="treat missing dairas/communes/postal codes/coordinates as errors")
    ap.add_argument("--no-packages", action="store_true", help="skip writing package data files")
    args = ap.parse_args(argv)
    root: Path = args.root

    wilayas = load(root / "data" / "wilayas.json")
    dairas = load(root / "data" / "dairas.json")
    communes = load(root / "data" / "communes.json")

    errors, warnings = validate(wilayas, dairas, communes, args.strict)
    map_errors, map_paths, delta_58, delta_48, _, gj = validate_maps(root, wilayas, communes)
    errors.extend(map_errors)

    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)
    for e in errors:
        print(f"error: {e}", file=sys.stderr)
    if errors:
        print(f"validation failed: {len(errors)} error(s)", file=sys.stderr)
        return 1
    print(
        f"validation ok: {len(wilayas)} wilayas, {len(dairas)} dairas, {len(communes)} communes, "
        f"69 map paths (+{len(delta_58)} era-58, +{len(delta_48)} era-48 deltas)"
    )
    if args.check:
        return 0

    wil = enrich(wilayas, dairas, communes)
    dai = project(dairas, D_FIELDS)
    com = project(communes, C_FIELDS)
    tree = build_tree(wil, dai, com)
    dist = root / "dist"

    write_json(dist / "wilayas.min.json", wil)
    write_json(dist / "dairas.min.json", dai)
    write_json(dist / "communes.min.json", com)
    write_json(dist / "tree.min.json", tree)
    write_csv(dist / "csv" / "wilayas.csv", W_FIELDS, wil)
    write_csv(dist / "csv" / "dairas.csv", D_FIELDS, dai)
    write_csv(dist / "csv" / "communes.csv", C_FIELDS, com)
    dist.mkdir(parents=True, exist_ok=True)
    (dist / "algeria_geo.sql").write_text(build_sql(wil, dai, com, mysql=False), encoding="utf-8")
    (dist / "algeria_geo.mysql.sql").write_text(build_sql(wil, dai, com, mysql=True), encoding="utf-8")
    emit_maps(dist, wil, dai, com, map_paths, delta_58, delta_48, gj)
    emit_static_api(dist, wilayas, wil, dai, com, tree)

    if not args.no_packages:
        emit_python(root, wil, dai, com, map_paths, delta_58, delta_48)
        emit_node(root, wil, dai, com, map_paths, delta_58, delta_48)
    print(f"wrote distributions to {dist}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
