"""SVG map generation and vector paths for Algerian wilayas across eras (48, 58, 69)."""
from __future__ import annotations

import html
import json
import re
from functools import lru_cache
from importlib import resources
from typing import Dict, Optional, Union

Identifier = Union[str, int]
_CSS_CLASS_STRIP = re.compile(r"[^a-zA-Z0-9_-]")


def _escape_xml(value: Union[str, int]) -> str:
    return html.escape(str(value), quote=True)


def _sanitize_css_class(name: str) -> str:
    safe = _CSS_CLASS_STRIP.sub("", name.strip())
    return safe or "wilaya"


@lru_cache(maxsize=1)
def load_svg_paths() -> Dict[str, str]:
    """Return dictionary of official 2-digit wilaya codes mapped to era-69 SVG path strings."""
    base = resources.files("algeria_geo") / "data"
    raw = (base / "map_paths.json").read_text(encoding="utf-8")
    return json.loads(raw)


@lru_cache(maxsize=1)
def load_era_svg_deltas() -> Dict[str, Dict[str, str]]:
    """Return merged SVG path overrides for historical eras ('58' and '48')."""
    base = resources.files("algeria_geo") / "data"
    path = base / "map_paths_eras.json"
    if not path.is_file():
        return {"58": {}, "48": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def get_wilaya_svg_path(code: Identifier, era: int = 69) -> Optional[str]:
    """Return the SVG path geometry (`d` attribute) for a wilaya code in the given boundary era (48, 58, 69)."""
    from .index import check_era
    check_era(era)
    if isinstance(code, bool):
        return None
    s = str(code).strip()
    c = s.zfill(2) if s.isdigit() and len(s) <= 2 else None
    if not c or int(c) > era:
        return None
    paths = load_svg_paths()
    if era == 69:
        return paths.get(c)
    deltas = load_era_svg_deltas()
    if era == 58:
        return deltas.get("58", {}).get(c) or paths.get(c)
    return deltas.get("48", {}).get(c) or deltas.get("58", {}).get(c) or paths.get(c)


def get_map_svg(
    era: int = 69,
    width: Union[str, int] = "100%",
    height: Union[str, int] = "100%",
    svg_id: str = "algeria-map",
    class_name: str = "wilaya",
    include_styles: bool = True,
) -> str:
    """Generate a complete standalone SVG map of Algeria with accurate boundaries for era 48, 58, or 69."""
    from .index import check_era, default_index
    check_era(era)
    idx = default_index()
    wilayas = idx.get_wilayas(era=era)
    safe_class = _sanitize_css_class(class_name)
    safe_attr_class = _escape_xml(safe_class)
    safe_id = _escape_xml(svg_id)
    safe_width = _escape_xml(width)
    safe_height = _escape_xml(height)

    styles = (
        "  <defs>\n"
        "    <style>\n"
        f"      .{safe_class} {{ fill: #cbd5e1; stroke: #ffffff; stroke-width: 1.5; stroke-linejoin: round; vector-effect: non-scaling-stroke; transition: fill 0.2s ease; }}\n"
        f"      .{safe_class}:hover {{ fill: #10b981; cursor: pointer; }}\n"
        "    </style>\n"
        "  </defs>\n"
        if include_styles
        else ""
    )

    path_lines = []
    for w in wilayas:
        d = get_wilaya_svg_path(w.code, era=era) or ""
        phone = _escape_xml(w.phone_code or "")
        path_lines.append(
            f'    <path id="wilaya-{w.code}" class="{safe_attr_class}" data-code="{w.code}" '
            f'data-name-ar="{_escape_xml(w.name_ar)}" data-name-fr="{_escape_xml(w.name_fr)}" '
            f'data-name-en="{_escape_xml(w.name_en)}" data-phone-code="{phone}" data-era="{w.era}" '
            f'data-region="{_escape_xml(w.region)}" data-dairas="{w.dairas_count}" data-communes="{w.communes_count}" d="{d}" />'
        )

    paths_str = "\n".join(path_lines)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg id="{safe_id}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10000 9999" '
        f'data-bbox="-8.6689,18.9681,11.9973,37.0883" width="{safe_width}" height="{safe_height}">\n'
        f'  <!-- algeria-geo: {era} Wilayas SVG Map (Web Mercator projection). Boundaries © OpenStreetMap contributors under ODbL 1.0. -->\n'
        f'{styles}'
        '  <g id="wilayas">\n'
        f'{paths_str}\n'
        '  </g>\n'
        '</svg>\n'
    )
