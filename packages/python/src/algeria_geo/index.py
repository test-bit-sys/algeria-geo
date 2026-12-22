"""In-memory index: O(1) lookups by code, O(N) fuzzy search, spatial helpers."""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, replace
from functools import lru_cache
from importlib import resources
from typing import Any, Dict, Generic, List, Optional, Sequence, Tuple, TypeVar, Union

from ._text import normalize, phonetic_key, similarity
from .models import Commune, Daira, Match, NearestCommune, SearchResult, Wilaya

ERAS = (48, 58, 69)
REGIONS = ("north", "highlands", "south")
MIN_SCORE = 0.6
_LANGS = ("ar", "fr", "en")
_EARTH_RADIUS_KM = 6371.0088
T = TypeVar("T", Wilaya, Daira, Commune)
Identifier = Union[str, int]
CoordInput = Union[Commune, Tuple[float, float], Identifier]

_WILAYA_ALIASES: Dict[str, Tuple[Tuple[str, str], ...]] = {
    "06": (("en", "Bgayet"), ("en", "Vgayet"), ("fr", "Bougie")),
    "11": (("en", "Tamanrasset"), ("fr", "Tamenghasset"), ("ar", "تمنراست"), ("en", "Tam")),
    "12": (("fr", "Tebesa"), ("fr", "Tébessa"), ("ar", "تبيسة")),
    "15": (("fr", "Tizi"), ("ar", "تيزي")),
    "16": (("en", "Algiers"), ("en", "Dzayer"), ("en", "Djazair"), ("ar", "الجزائر العاصمة"), ("ar", "العاصمة")),
    "22": (("fr", "SBA"),),
    "25": (("en", "Cirta"),),
    "31": (("en", "Wahran"),),
    "33": (("ar", "إيليزي"), ("ar", "ايليزي"), ("ar", "اليزي")),
    "34": (("fr", "BBA"),),
    "39": (("fr", "Oued Souf"), ("fr", "Souf"), ("ar", "وادي سوف")),
    "42": (("fr", "Tipasa"), ("ar", "تيباسة")),
    "46": (("ar", "عين تموشنت"), ("fr", "Aïn Témouchent")),
    "53": (("ar", "عين صالح"),),
    "54": (("ar", "عين قزام"),),
    "57": (("en", "El Mghair"), ("fr", "El Meghaier"), ("fr", "El M'Ghair")),
    "58": (("fr", "El Menea"), ("fr", "El Menia"), ("fr", "El Golea")),
    "68": (("fr", "Boussaada"), ("fr", "Bou Saada")),
    "69": (("fr", "El Abiodh"), ("ar", "البيض سيدي الشيخ")),
}


@dataclass(frozen=True)
class _Entry(Generic[T]):
    item: T
    names: Tuple[Tuple[str, str, str], ...]  # (lang, normalized, phonetic)


def _entry(item: T, extra: Sequence[Tuple[str, str]] = ()) -> "_Entry[T]":
    raw = [(lang, getattr(item, f"name_{lang}")) for lang in _LANGS]
    raw.extend(extra)
    return _Entry(item, tuple((lang, normalize(s), phonetic_key(s)) for lang, s in raw))


def _score(qn: str, qp: str, norm: str, phon: str) -> float:
    if norm == qn:
        return 1.0
    if norm.startswith(qn):
        return 0.92
    if qn in norm:
        return 0.85
    if len(qp) >= 2 and phon == qp:
        return 0.8 + 0.04 * similarity(norm, qn)
    return max(similarity(norm, qn), similarity(phon, qp) * 0.9) * 0.75


def _rank(entries: Sequence["_Entry[T]"], qn: str, qp: str, langs: Sequence[str],
          limit: int) -> Tuple[Match[T], ...]:
    out: List[Match[T]] = []
    for e in entries:
        best, field = 0.0, "ar"
        for lang, norm, phon in e.names:
            if lang in langs:
                s = _score(qn, qp, norm, phon)
                if s > best:
                    best, field = s, lang
        if best >= MIN_SCORE:
            out.append(Match(e.item, round(best, 4), field))
    out.sort(key=lambda m: (-m.score, m.item.code))
    return tuple(out[:limit])


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r_lat1, r_lat2 = math.radians(lat1), math.radians(lat2)
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = math.sin(d_lat / 2) ** 2 + math.cos(r_lat1) * math.cos(r_lat2) * math.sin(d_lon / 2) ** 2
    return 2.0 * _EARTH_RADIUS_KM * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))


def to_code(identifier: Any) -> Optional[str]:
    if isinstance(identifier, bool):
        return None
    s = str(identifier).strip()
    return s.zfill(2) if re.fullmatch(r"\d{1,2}", s) else None


def to_daira_code(identifier: Any) -> Optional[str]:
    if isinstance(identifier, bool):
        return None
    s = str(identifier).strip()
    return s.zfill(4) if re.fullmatch(r"\d{1,4}", s) else None


def to_post_code(identifier: Any) -> Optional[str]:
    if isinstance(identifier, bool):
        return None
    s = str(identifier).strip()
    return s.zfill(5) if re.fullmatch(r"\d{1,5}", s) else None


def check_era(era: int) -> None:
    if era not in ERAS:
        raise ValueError(f"era must be one of {ERAS}, got {era!r}")


class GeoIndex:
    def __init__(self, wilayas: Sequence[Wilaya], dairas: Sequence[Daira],
                 communes: Sequence[Commune]) -> None:
        base_wilayas = tuple(sorted(wilayas, key=lambda w: w.code))
        self.dairas: Tuple[Daira, ...] = tuple(sorted(dairas, key=lambda d: d.code))
        self.communes: Tuple[Commune, ...] = tuple(sorted(communes, key=lambda c: c.code))

        d_acc: Dict[Tuple[int, str], List[Daira]] = {}
        c_acc: Dict[Tuple[int, str], List[Commune]] = {}
        for d in self.dairas:
            for era, w in ((69, d.wilaya_code), (58, d.wilaya_code_58), (48, d.wilaya_code_48)):
                d_acc.setdefault((era, w), []).append(d)
        for c in self.communes:
            for era, w in ((69, c.wilaya_code), (58, c.wilaya_code_58), (48, c.wilaya_code_48)):
                c_acc.setdefault((era, w), []).append(c)
        self.dairas_by_era: Dict[Tuple[int, str], Tuple[Daira, ...]] = {k: tuple(v) for k, v in d_acc.items()}
        self.communes_by_era: Dict[Tuple[int, str], Tuple[Commune, ...]] = {k: tuple(v) for k, v in c_acc.items()}

        self.wilayas_by_era: Dict[int, Tuple[Wilaya, ...]] = {}
        self.wilaya_by_era_code: Dict[Tuple[int, str], Wilaya] = {}
        for era in ERAS:
            era_list: List[Wilaya] = []
            for w in base_wilayas:
                if int(w.code) > era:
                    continue
                ew = replace(
                    w,
                    dairas_count=len(self.dairas_by_era.get((era, w.code), ())),
                    communes_count=len(self.communes_by_era.get((era, w.code), ())),
                )
                era_list.append(ew)
                self.wilaya_by_era_code[(era, w.code)] = ew
            self.wilayas_by_era[era] = tuple(era_list)

        self.wilayas: Tuple[Wilaya, ...] = self.wilayas_by_era[69]
        self.wilaya_by_code: Dict[str, Wilaya] = {w.code: w for w in self.wilayas}
        self.daira_by_code: Dict[str, Daira] = {d.code: d for d in self.dairas}
        self.commune_by_code: Dict[str, Commune] = {c.code: c for c in self.communes}

        c_daira_acc: Dict[str, List[Commune]] = {}
        c_post_acc: Dict[str, List[Commune]] = {}
        for c in self.communes:
            if c.daira_code:
                c_daira_acc.setdefault(c.daira_code, []).append(c)
            if c.post_code:
                c_post_acc.setdefault(c.post_code, []).append(c)
        self.communes_by_daira: Dict[str, Tuple[Commune, ...]] = {k: tuple(v) for k, v in c_daira_acc.items()}
        self.communes_by_post: Dict[str, Tuple[Commune, ...]] = {k: tuple(v) for k, v in c_post_acc.items()}

        self.wilaya_code_by_name: Dict[str, str] = {}
        self.wilaya_codes_by_phon: Dict[str, List[str]] = {}
        self.wilaya_by_name: Dict[str, Wilaya] = {}
        self.wilaya_by_phon: Dict[str, List[Wilaya]] = {}
        self.wilaya_by_phone: Dict[str, Wilaya] = {}
        self.wilayas_by_phone: Dict[str, List[Wilaya]] = {}
        for w in self.wilayas:
            raw_names = [getattr(w, f"name_{lang}") for lang in _LANGS]
            raw_names.extend(alias for _, alias in _WILAYA_ALIASES.get(w.code, ()))
            for raw in raw_names:
                nk = normalize(raw)
                self.wilaya_code_by_name.setdefault(nk, w.code)
                self.wilaya_by_name.setdefault(nk, w)
                pk = phonetic_key(raw)
                cbucket = self.wilaya_codes_by_phon.setdefault(pk, [])
                if w.code not in cbucket:
                    cbucket.append(w.code)
                wbucket = self.wilaya_by_phon.setdefault(pk, [])
                if w not in wbucket:
                    wbucket.append(w)
            if w.phone_code:
                self.wilaya_by_phone.setdefault(w.phone_code, w)
                self.wilayas_by_phone.setdefault(w.phone_code, []).append(w)
                if w.phone_code.startswith("0"):
                    short = w.phone_code[1:]
                    self.wilaya_by_phone.setdefault(short, w)
                    self.wilayas_by_phone.setdefault(short, []).append(w)

        self.commune_by_name: Dict[str, List[Commune]] = {}
        for c in self.communes:
            for lang in _LANGS:
                bucket = self.commune_by_name.setdefault(normalize(getattr(c, f"name_{lang}")), [])
                if c not in bucket:
                    bucket.append(c)

        self._w_entries = tuple(_entry(w, _WILAYA_ALIASES.get(w.code, ())) for w in self.wilayas)
        self._d_entries = tuple(_entry(d) for d in self.dairas)
        self._c_entries = tuple(_entry(c) for c in self.communes)

    @classmethod
    def load(cls) -> "GeoIndex":
        base = resources.files("algeria_geo") / "data"

        def read(name: str) -> List[Dict[str, Any]]:
            return json.loads((base / name).read_text(encoding="utf-8"))

        return cls([Wilaya(**r) for r in read("wilayas.json")],
                   [Daira(**r) for r in read("dairas.json")],
                   [Commune(**r) for r in read("communes.json")])

    # ------------------------------------------------------------ helpers

    def _resolve_coords(self, point: CoordInput) -> Optional[Tuple[float, float]]:
        if isinstance(point, Commune):
            if point.latitude is None or point.longitude is None:
                return None
            return (point.latitude, point.longitude)
        if isinstance(point, (tuple, list)) and len(point) == 2:
            lat, lon = point
            if (isinstance(lat, (int, float)) and not isinstance(lat, bool)
                    and isinstance(lon, (int, float)) and not isinstance(lon, bool)
                    and math.isfinite(lat) and math.isfinite(lon)):
                return (float(lat), float(lon))
            return None
        if isinstance(point, (str, int)) and not isinstance(point, bool):
            c = self.get_commune(point)
            if c is None or c.latitude is None or c.longitude is None:
                return None
            return (c.latitude, c.longitude)
        return None

    # ------------------------------------------------------------ queries

    def get_wilaya(self, identifier: Identifier, era: int = 69) -> Optional[Wilaya]:
        check_era(era)
        code = to_code(identifier)
        found_code: Optional[str]
        if code is not None:
            found_code = code if code in self.wilaya_by_code else None
        else:
            key = normalize(str(identifier))
            found_code = self.wilaya_code_by_name.get(key)
            if found_code is None:
                hits = self.wilaya_codes_by_phon.get(phonetic_key(str(identifier)), [])
                found_code = hits[0] if len(hits) == 1 else None
        return self.wilaya_by_era_code.get((era, found_code)) if found_code is not None else None

    def get_wilayas(self, era: int = 69) -> List[Wilaya]:
        check_era(era)
        return list(self.wilayas_by_era.get(era, ()))

    def get_wilayas_by_region(self, region: str, era: int = 69) -> List[Wilaya]:
        check_era(era)
        if region not in REGIONS:
            raise ValueError(f"region must be one of {REGIONS}, got {region!r}")
        return [w for w in self.wilayas_by_era.get(era, ()) if w.region == region]

    def get_daira(self, code: Identifier) -> Optional[Daira]:
        c = to_daira_code(code)
        return self.daira_by_code.get(c) if c else None

    def get_dairas(self, wilaya_code: Identifier, era: int = 69) -> List[Daira]:
        check_era(era)
        code = to_code(wilaya_code)
        return list(self.dairas_by_era.get((era, code), ())) if code and int(code) <= era else []

    def get_all_dairas(self, era: int = 69) -> List[Daira]:
        check_era(era)
        return [
            d for d in self.dairas
            if int(d.wilaya_code_48 if era == 48 else d.wilaya_code_58 if era == 58 else d.wilaya_code) <= era
        ]

    def get_commune(self, code: Identifier) -> Optional[Commune]:
        c = to_daira_code(code)
        return self.commune_by_code.get(c) if c else None

    def get_communes(self, wilaya_code: Identifier, era: int = 69) -> List[Commune]:
        check_era(era)
        code = to_code(wilaya_code)
        return list(self.communes_by_era.get((era, code), ())) if code and int(code) <= era else []

    def get_all_communes(self, era: int = 69) -> List[Commune]:
        check_era(era)
        return [
            c for c in self.communes
            if int(c.wilaya_code_48 if era == 48 else c.wilaya_code_58 if era == 58 else c.wilaya_code) <= era
        ]

    def get_communes_by_daira(self, daira_code: Identifier) -> List[Commune]:
        code = to_daira_code(daira_code)
        return list(self.communes_by_daira.get(code, ())) if code else []

    def get_communes_by_postal_code(self, post_code: Identifier) -> List[Commune]:
        code = to_post_code(post_code)
        return list(self.communes_by_post.get(code, ())) if code else []

    def get_wilayas_by_phone_code(self, phone_code: Union[str, int]) -> List[Wilaya]:
        s = str(phone_code).strip()
        return list(self.wilayas_by_phone.get(s, ()))

    def get_wilaya_by_phone_code(self, phone_code: Union[str, int]) -> Optional[Wilaya]:
        s = str(phone_code).strip()
        return self.wilaya_by_phone.get(s)

    def get_wilaya_by_commune(self, commune_code: Identifier, era: int = 69) -> Optional[Wilaya]:
        check_era(era)
        c = self.get_commune(commune_code)
        if c is None:
            return None
        w_code = c.wilaya_code_48 if era == 48 else c.wilaya_code_58 if era == 58 else c.wilaya_code
        return self.get_wilaya(w_code, era=era)

    def search(self, query: str, lang: str = "any", limit: int = 20) -> SearchResult:
        if lang != "any" and lang not in _LANGS:
            raise ValueError("lang must be 'any', 'ar', 'fr' or 'en'")
        qn = normalize(query)
        if not qn:
            return SearchResult(query, (), (), ())
        field = "ar" if lang == "any" else lang

        if qn.isdigit():
            w_matches: List[Match[Wilaya]] = []
            d_matches: List[Match[Daira]] = []
            c_matches: List[Match[Commune]] = []
            if len(qn) <= 2:
                w = self.wilaya_by_code.get(qn.zfill(2))
                if w is not None:
                    w_matches.append(Match(w, 1.0, field))
            elif len(qn) == 3:
                for w in self.wilayas_by_phone.get(qn, ()):
                    w_matches.append(Match(w, 0.95, field))
            elif len(qn) == 4:
                d = self.daira_by_code.get(qn)
                if d is not None:
                    d_matches.append(Match(d, 1.0, field))
                c = self.commune_by_code.get(qn)
                if c is not None:
                    c_matches.append(Match(c, 1.0, field))
            elif len(qn) == 5:
                for c in self.communes_by_post.get(qn, ()):
                    c_matches.append(Match(c, 1.0, field))
            return SearchResult(
                query,
                tuple(w_matches[:limit]),
                tuple(d_matches[:limit]),
                tuple(c_matches[:limit]),
            )

        qp = phonetic_key(query)
        langs = _LANGS if lang == "any" else (lang,)
        return SearchResult(query,
                            _rank(self._w_entries, qn, qp, langs, limit),
                            _rank(self._d_entries, qn, qp, langs, limit),
                            _rank(self._c_entries, qn, qp, langs, limit))

    def get_postal_code(
        self, commune_name: str, wilaya_code: Optional[Identifier] = None, era: int = 69
    ) -> Optional[str]:
        check_era(era)
        code: Optional[str] = None
        if wilaya_code is not None:
            code = to_code(wilaya_code)
            if code is None or int(code) > era:
                return None
        for c in self.commune_by_name.get(normalize(commune_name), ()):
            c_wilaya = c.wilaya_code_48 if era == 48 else c.wilaya_code_58 if era == 58 else c.wilaya_code
            if c.post_code and (code is None or c_wilaya == code):
                return c.post_code
        return None

    def get_distance_km(self, origin: CoordInput, destination: CoordInput) -> Optional[float]:
        a = self._resolve_coords(origin)
        b = self._resolve_coords(destination)
        if a is None or b is None:
            return None
        return round(_haversine_km(a[0], a[1], b[0], b[1]), 3)

    def get_nearest_commune(
        self, latitude: float, longitude: float, era: int = 69
    ) -> Optional[NearestCommune]:
        check_era(era)
        if isinstance(latitude, bool) or not isinstance(latitude, (int, float)) or not math.isfinite(latitude) or not (-90.0 <= latitude <= 90.0):
            raise ValueError(f"latitude must be between -90 and 90, got {latitude!r}")
        if isinstance(longitude, bool) or not isinstance(longitude, (int, float)) or not math.isfinite(longitude) or not (-180.0 <= longitude <= 180.0):
            raise ValueError(f"longitude must be between -180 and 180, got {longitude!r}")
        best_commune: Optional[Commune] = None
        best_dist = math.inf
        for c in self.communes:
            if c.latitude is None or c.longitude is None:
                continue
            dist = _haversine_km(latitude, longitude, c.latitude, c.longitude)
            if dist < best_dist:
                best_dist = dist
                best_commune = c
        if best_commune is None:
            return None
        w_code = best_commune.wilaya_code_48 if era == 48 else best_commune.wilaya_code_58 if era == 58 else best_commune.wilaya_code
        wilaya = self.wilaya_by_era_code.get((era, w_code))
        if wilaya is None:
            return None
        return NearestCommune(commune=best_commune, wilaya=wilaya, distance_km=round(best_dist, 3))

    def to_dropdown_options(self, lang: str = "ar", era: int = 69) -> List[Dict[str, str]]:
        return [{"value": w.code, "label": w.name(lang)} for w in self.get_wilayas(era)]

    def to_daira_dropdown_options(
        self, wilaya_code: Identifier, lang: str = "ar", era: int = 69
    ) -> List[Dict[str, str]]:
        if lang not in _LANGS:
            raise ValueError(f"lang must be 'ar', 'fr' or 'en', got {lang!r}")
        return [{"value": d.code, "label": d.name(lang)} for d in self.get_dairas(wilaya_code, era)]

    def to_commune_dropdown_options(
        self, wilaya_code: Identifier, lang: str = "ar", era: int = 69
    ) -> List[Dict[str, str]]:
        if lang not in _LANGS:
            raise ValueError(f"lang must be 'ar', 'fr' or 'en', got {lang!r}")
        return [{"value": c.code, "label": c.name(lang)} for c in self.get_communes(wilaya_code, era)]


@lru_cache(maxsize=1)
def default_index() -> GeoIndex:
    return GeoIndex.load()
