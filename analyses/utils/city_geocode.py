from __future__ import annotations

"""Offline city geocoding for the analysis notebooks.

Uses the ``geonamescache`` package (GeoNames cities with population > 500),
so notebooks stay reproducible without network access. Matching strategy:
normalized city name + ISO2 country first, then worldwide best-population
fallback. ``CITY_ALIASES`` fixes frequent dataset spellings.
"""

import re
import unicodedata
from functools import lru_cache

from geonamescache import GeonamesCache

CITY_ALIASES = {
    "new york": "new york city",
    "nyc": "new york city",
    "washington": "washington d c",
    "washington dc": "washington d c",
    "washington d.c.": "washington d c",
    "san francisco bay area": "san francisco",
    "greater london": "london",
    # French spellings
    "londres": "london",
    "copenhague": "copenhagen",
    "hambourg": "hamburg",
    "bucarest": "bucharest",
    "munich": "munich",
    "moscou": "moscow",
    "pekin": "beijing",
    # frequent typos in the dataset
    "beijin": "beijing",
    "abu dahbi": "abu dhabi",
    "cambri": "cambridge",
    # districts / suburbs mapped to their metro anchor
    "haidian district": "beijing",
    "kista": "stockholm",
    "boulogne": "boulogne billancourt",
    "freiburg im breisgau": "freiburg",
    # Korean administrative suffixes
    "seongnam": "seongnam si",
    "ansan": "ansan si",
    "gwacheon": "gwacheon si",
    "bangalore": "bengaluru",
}

COUNTRY_ISO_ALIASES = {
    "south korea": "KR",
    "taiwan": "TW",
    "hong kong": "HK",
    "russia": "RU",
    "czech republic": "CZ",
    "uk": "GB",
    "uk jersey": "JE",
    "united states": "US",
    "united kingdom": "GB",
}


def _norm(value: str) -> str:
    text = unicodedata.normalize("NFKD", str(value or "").strip().lower())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def _clean_city(value: str) -> str:
    # keep the city part of labels such as "San Mateo, CA" or "75005 Paris"
    text = str(value or "").split(",")[0].split("/")[0].split("(")[0]
    text = re.sub(r"^\s*\d{3,}\s*", "", text)  # leading postal codes
    key = _norm(text)
    if key in {"nan", "none", "null", "na", "n a", "unknown"}:
        return ""
    return CITY_ALIASES.get(key, key)


@lru_cache(maxsize=1)
def _indexes():
    gc = GeonamesCache()
    by_name_country: dict[tuple[str, str], dict] = {}
    by_name: dict[str, dict] = {}
    for city in gc.get_cities().values():
        key = _norm(city["name"])
        pop = city.get("population") or 0
        ck = (key, city["countrycode"])
        if ck not in by_name_country or pop > (by_name_country[ck].get("population") or 0):
            by_name_country[ck] = city
        if key not in by_name or pop > (by_name[key].get("population") or 0):
            by_name[key] = city

    iso_by_country: dict[str, str] = {}
    for iso, meta in gc.get_countries().items():
        iso_by_country[_norm(meta["name"])] = iso
    iso_by_country.update({_norm(k): v for k, v in COUNTRY_ISO_ALIASES.items()})
    return by_name_country, by_name, iso_by_country


def resolve_city(city: str, country: str | None = None) -> dict | None:
    """Return ``{'lat', 'lon', 'matched'}`` for a city label, else ``None``."""
    key = _clean_city(city)
    if not key:
        return None
    by_name_country, by_name, iso_by_country = _indexes()
    iso = iso_by_country.get(_norm(country)) if country else None
    record = by_name_country.get((key, iso)) if iso else None
    if record is None:
        record = by_name.get(key)
    if record is None:
        return None
    return {"lat": float(record["latitude"]), "lon": float(record["longitude"]),
            "matched": record["name"]}
