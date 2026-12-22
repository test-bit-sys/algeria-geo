"""algeria-geo: Algerian administrative divisions (69 wilayas), dairas and communes."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, List, Optional, Union

from .index import CoordInput, GeoIndex, REGIONS, default_index
from .map import get_map_svg, get_wilaya_svg_path, load_svg_paths
from .models import Commune, Daira, Match, NearestCommune, Region, SearchResult, Wilaya

if TYPE_CHECKING:
    WILAYA_SVG_PATHS: Dict[str, str]

__version__ = "1.3.0"
__all__ = [
    "Commune",
    "Daira",
    "GeoIndex",
    "Match",
    "NearestCommune",
    "REGIONS",
    "Region",
    "SearchResult",
    "WILAYA_SVG_PATHS",
    "Wilaya",
    "default_index",
    "get_all_communes",
    "get_all_dairas",
    "get_commune",
    "get_communes",
    "get_communes_by_daira",
    "get_communes_by_postal_code",
    "get_daira",
    "get_dairas",
    "get_distance_km",
    "get_map_svg",
    "get_nearest_commune",
    "get_postal_code",
    "get_wilaya",
    "get_wilaya_by_commune",
    "get_wilaya_by_phone_code",
    "get_wilaya_svg_path",
    "get_wilayas_by_phone_code",
    "get_wilayas_by_region",
    "get_wilayas",
    "search",
    "to_commune_dropdown_options",
    "to_daira_dropdown_options",
    "to_dropdown_options",
]

Identifier = Union[str, int]


def __getattr__(name: str) -> Any:
    if name == "WILAYA_SVG_PATHS":
        return load_svg_paths()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def get_wilaya(identifier: Identifier, era: int = 69) -> Optional[Wilaya]:
    """Look up a wilaya by code (16, '16'), or by exact/transliterated name or alias in Arabic/French/English."""
    return default_index().get_wilaya(identifier, era)


def get_wilayas(era: int = 69) -> List[Wilaya]:
    """List all wilayas defined in a given boundary era (48, 58, or 69) with era-accurate counts."""
    return default_index().get_wilayas(era)


def get_wilayas_by_region(region: str, era: int = 69) -> List[Wilaya]:
    """List all wilayas belonging to a geographic region ('north', 'highlands', or 'south') in a given era."""
    return default_index().get_wilayas_by_region(region, era)


def get_daira(code: Identifier) -> Optional[Daira]:
    """Look up a daira by its 4-digit code (e.g. '0301', 301)."""
    return default_index().get_daira(code)


def get_dairas(wilaya_code: Identifier, era: int = 69) -> List[Daira]:
    """List all dairas of a wilaya in a given era."""
    return default_index().get_dairas(wilaya_code, era)


def get_all_dairas(era: int = 69) -> List[Daira]:
    """List all dairas across all wilayas for a given boundary era."""
    return default_index().get_all_dairas(era)


def get_commune(code: Identifier) -> Optional[Commune]:
    """Look up a commune by its 4-digit ONS code."""
    return default_index().get_commune(code)


def get_communes(wilaya_code: Identifier, era: int = 69) -> List[Commune]:
    """Communes of a wilaya as it was defined in `era` (48, 58 or 69)."""
    return default_index().get_communes(wilaya_code, era)


def get_all_communes(era: int = 69) -> List[Commune]:
    """List all communes across all wilayas for a given boundary era."""
    return default_index().get_all_communes(era)


def get_communes_by_daira(daira_code: Identifier) -> List[Commune]:
    """List all communes belonging to a specific daira."""
    return default_index().get_communes_by_daira(daira_code)


def get_communes_by_postal_code(post_code: Identifier) -> List[Commune]:
    """Reverse lookup: list all communes matching a 5-digit postal code (e.g. '16000')."""
    return default_index().get_communes_by_postal_code(post_code)


def get_wilayas_by_phone_code(phone_code: Union[str, int]) -> List[Wilaya]:
    """Look up all wilayas sharing a telephone area code (e.g. '025' or '25')."""
    return default_index().get_wilayas_by_phone_code(phone_code)


def get_wilaya_by_phone_code(phone_code: Union[str, int]) -> Optional[Wilaya]:
    """Look up a wilaya by its telephone area code (e.g. '021' or '21')."""
    return default_index().get_wilaya_by_phone_code(phone_code)


def get_wilaya_by_commune(commune_code: Identifier, era: int = 69) -> Optional[Wilaya]:
    """Find the wilaya that a commune belongs to in a given era."""
    return default_index().get_wilaya_by_commune(commune_code, era)


def search(query: str, lang: str = "any", limit: int = 20) -> SearchResult:
    """Fuzzy search across wilayas, dairas and communes (supports Arabic, French, English, Arabizi, and numeric codes)."""
    return default_index().search(query, lang, limit)


def get_postal_code(
    commune_name: str, wilaya_code: Optional[Identifier] = None, era: int = 69
) -> Optional[str]:
    """Look up a postal code for a commune (optional wilaya constraint and era)."""
    return default_index().get_postal_code(commune_name, wilaya_code, era)


def get_distance_km(origin: CoordInput, destination: CoordInput) -> Optional[float]:
    """Calculate great-circle Haversine distance in kilometers between two communes or (lat, lon) pairs."""
    return default_index().get_distance_km(origin, destination)


def get_nearest_commune(latitude: float, longitude: float, era: int = 69) -> Optional[NearestCommune]:
    """Find the nearest Algerian commune to the given WGS84 latitude and longitude."""
    return default_index().get_nearest_commune(latitude, longitude, era)


def to_dropdown_options(lang: str = "ar", era: int = 69) -> List[Dict[str, str]]:
    """Format wilayas for select dropdowns: [{'value': '01', 'label': 'Adrar'}, ...]."""
    return default_index().to_dropdown_options(lang, era)


def to_daira_dropdown_options(
    wilaya_code: Identifier, lang: str = "ar", era: int = 69
) -> List[Dict[str, str]]:
    """Format dairas of a wilaya for select dropdowns."""
    return default_index().to_daira_dropdown_options(wilaya_code, lang, era)


def to_commune_dropdown_options(
    wilaya_code: Identifier, lang: str = "ar", era: int = 69
) -> List[Dict[str, str]]:
    """Format communes of a wilaya for select dropdowns."""
    return default_index().to_commune_dropdown_options(wilaya_code, lang, era)
