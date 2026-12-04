from __future__ import annotations

"""Shared country/region color palettes for the analysis notebooks.

Standards used:
- Region colors: Okabe-Ito palette (Okabe & Ito 2008), the de facto
  colorblind-safe standard for categorical data.
- Regions: UN M49-inspired macro-regions (8 classes + Unknown).
- Country colors: deterministic lightness variations of the region hue,
  so countries of the same region share a color family and remain
  distinguishable; major countries have fixed anchor shades.
"""

import colorsys
import hashlib
import re
import unicodedata

# ---------------------------------------------------------------- regions ---

# Okabe-Ito assignments (one standard color per macro-region)
REGION_COLORS: dict[str, str] = {
    "North America": "#0072B2",            # blue
    "Europe": "#009E73",                   # bluish green
    "East Asia": "#D55E00",                # vermillion
    "South & Southeast Asia": "#E69F00",   # orange
    "Middle East & North Africa": "#CC79A7",  # reddish purple
    "Latin America & Caribbean": "#56B4E9",   # sky blue
    "Oceania": "#F0E442",                  # yellow
    "Sub-Saharan Africa": "#000000",       # black
    "Unknown": "#999999",                  # neutral gray
}

REGION_ORDER = list(REGION_COLORS)

_REGION_BY_KEY: dict[str, str] = {}

def _register(region: str, *names: str) -> None:
    for name in names:
        _REGION_BY_KEY[country_key(name)] = region

# ------------------------------------------------------------- name utils ---

def country_key(value: str) -> str:
    if value is None:
        return ""
    text = str(value).strip().lower()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", "", text)

# ------------------------------------------------------ country -> region ---

_register("North America", "United States", "USA", "US", "Etats-Unis", "Canada")
_register("Latin America & Caribbean",
          "Mexico", "Brazil", "Bresil", "Argentina", "Chile", "Colombia", "Peru",
          "Uruguay", "Costa Rica", "British Virgin Islands", "Cayman Islands")
_register("Europe",
          "Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czech Republic",
          "Czechia", "Denmark", "Danemark", "Estonia", "Finland", "France", "Germany",
          "Greece", "Hungary", "Iceland", "Ireland", "Italy", "Latvia", "Lithuania",
          "Luxembourg", "Malta", "Netherlands", "North Macedonia", "Norway", "Poland",
          "Portugal", "Romania", "Russia", "Serbia", "Slovakia", "Slovenia", "Spain",
          "Sweden", "Switzerland", "Ukraine", "United Kingdom", "UK", "UK (Jersey)",
          "European Union", "Jersey", "Monaco", "Liechtenstein")
_register("Middle East & North Africa",
          "Israel", "United Arab Emirates", "Emirats Arabes Unis", "Saudi Arabia",
          "Qatar", "Kuwait", "Bahrain", "Oman", "Jordan", "Lebanon", "Turkey",
          "Turkiye", "Egypt", "Morocco", "Tunisia", "Algeria", "Iran")
_register("Sub-Saharan Africa",
          "South Africa", "Nigeria", "Kenya", "Ghana", "Rwanda", "Senegal",
          "Ethiopia", "Ivory Coast", "Cote d Ivoire", "Mauritius")
_register("East Asia",
          "China", "Chine", "Japan", "Japon", "South Korea", "Coree du Sud",
          "Taiwan", "Hong Kong", "Macau", "Mongolia")
_register("South & Southeast Asia",
          "India", "Inde", "Pakistan", "Bangladesh", "Sri Lanka", "Nepal",
          "Singapore", "Singapour", "Indonesia", "Malaysia", "Thailand", "Vietnam",
          "Philippines", "Cambodia", "Myanmar")
_register("Oceania", "Australia", "Australie", "New Zealand", "Nouvelle-Zelande")

def country_to_region(country: str) -> str:
    """Map a country label to its macro-region (``Unknown`` if unmapped)."""
    key = country_key(country)
    if not key:
        return "Unknown"
    region = _REGION_BY_KEY.get(key)
    if region:
        return region
    # composite labels such as "Netherlands / France & Germany"
    for name_key, reg in _REGION_BY_KEY.items():
        if len(name_key) >= 5 and name_key in key:
            return reg
    return "Unknown"

# ------------------------------------------------- analytical blocs (4) -----

# Primary analytical lens of the project: US vs China vs Europe vs the rest.
# Hues stay consistent with the Okabe-Ito region palette.
BLOC_COLORS: dict[str, str] = {
    "United States": "#0072B2",   # blue
    "China": "#D55E00",           # vermillion
    "Europe": "#009E73",          # bluish green
    "Rest of World": "#8C8C8C",   # neutral gray
}

BLOC_ORDER = list(BLOC_COLORS)


def country_to_bloc(country: str) -> str:
    """Map a country label to the US / China / Europe / Rest-of-World bloc."""
    key = country_key(country)
    if key in {"unitedstates", "usa", "us", "etatsunis", "usaunitedstates"}:
        return "United States"
    if key in {"china", "chine"}:
        return "China"
    if country_to_region(country) == "Europe":
        return "Europe"
    return "Rest of World"


def build_bloc_colors(blocs: list[str] | None = None) -> dict[str, str]:
    """Color map for the four analytical blocs."""
    if blocs is None:
        return dict(BLOC_COLORS)
    return {bloc: BLOC_COLORS.get(bloc, BLOC_COLORS["Rest of World"]) for bloc in blocs}

# ------------------------------------------------------------ shade logic ---

# Fixed lightness multipliers so major countries keep stable, telling shades.
_ANCHOR_SHADES: dict[str, float] = {
    "unitedstates": 1.00, "usa": 1.00, "us": 1.00, "etatsunis": 1.00,
    "canada": 1.45,
    "germany": 1.00, "france": 0.72, "unitedkingdom": 0.50, "uk": 0.50,
    "sweden": 1.35, "netherlands": 1.65, "switzerland": 0.88, "spain": 1.18,
    "italy": 1.50, "finland": 1.80,
    "china": 1.00, "chine": 1.00, "japan": 1.40, "japon": 1.40,
    "southkorea": 0.70, "taiwan": 1.70, "hongkong": 0.50,
    "india": 1.00, "inde": 1.00, "singapore": 1.40, "indonesia": 0.70,
    "israel": 1.00, "unitedarabemirates": 1.40, "turkey": 0.70, "saudiarabia": 1.70,
    "brazil": 1.00, "bresil": 1.00, "argentina": 1.40, "mexico": 0.70,
    "australia": 0.95, "newzealand": 0.70,
}

# Deterministic fallback ladder (kept for API stability in ad hoc uses).
_SHADE_LADDER = [1.00, 1.30, 0.75, 1.55, 0.58, 1.15, 0.88, 1.70, 0.65, 1.45]

def _hex_to_hls(color: str) -> tuple[float, float, float]:
    color = color.lstrip("#")
    r, g, b = (int(color[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return colorsys.rgb_to_hls(r, g, b)

def _hls_to_hex(h: float, l: float, s: float) -> str:
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return "#{:02X}{:02X}{:02X}".format(round(r * 255), round(g * 255), round(b * 255))

def _shade(base_hex: str, factor: float) -> str:
    h, l, s = _hex_to_hls(base_hex)
    return _hls_to_hex(h, min(max(l * factor, 0.14), 0.86), s)

def _stable_slot(key: str) -> int:
    digest = hashlib.sha1(key.encode("utf-8")).hexdigest()
    return int(digest[:8], 16) % len(_SHADE_LADDER)

# -------------------------------------------------------------- public API ---

def build_country_colors(countries: list[str]) -> dict[str, str]:
    """Color map for a list of country labels.

    Countries share their region hue (Okabe-Ito); anchor countries keep fixed
    shades, the others receive evenly spaced lightness values within the
    region, so any requested set stays collision-free and deterministic.
    """
    labels: list[str] = []
    seen = set()
    for country in countries:
        if country is None:
            continue
        label = str(country).strip()
        if label and label not in seen:
            labels.append(label)
            seen.add(label)

    by_region: dict[str, list[str]] = {}
    for label in labels:
        by_region.setdefault(country_to_region(label), []).append(label)

    color_map: dict[str, str] = {}
    used: set[str] = set()
    for region, members in by_region.items():
        base = REGION_COLORS[region]
        if region == "Unknown":
            for label in members:
                color_map[label] = base
            continue
        h, base_l, s = _hex_to_hls(base)
        anchors = [m for m in sorted(members, key=country_key) if country_key(m) in _ANCHOR_SHADES]
        others = [m for m in sorted(members, key=country_key) if country_key(m) not in _ANCHOR_SHADES]
        assignments: list[tuple[str, float]] = [
            (m, min(max(base_l * _ANCHOR_SHADES[country_key(m)], 0.16), 0.84)) for m in anchors
        ]
        if others:
            lo, hi = 0.26, 0.80
            if len(others) == 1:
                levels = [min(max(base_l, lo), hi)]
            else:
                step = (hi - lo) / (len(others) - 1)
                levels = [lo + i * step for i in range(len(others))]
            assignments += list(zip(others, levels))
        for label, lightness in assignments:
            color = _hls_to_hex(h, lightness, s)
            while color in used:  # nudge until unique
                lightness = lightness + 0.015 if lightness < 0.83 else lightness - 0.3
                color = _hls_to_hex(h, lightness, s)
            used.add(color)
            color_map[label] = color

    return {label: color_map[label] for label in labels}

def country_color(country: str) -> str:
    """Deterministic color for one country (region hue, country shade)."""
    label = str(country).strip() if country is not None else ""
    if not label:
        return REGION_COLORS["Unknown"]
    return build_country_colors([label])[label]

def build_region_colors(regions: list[str] | None = None) -> dict[str, str]:
    """Color map for macro-regions (Okabe-Ito); defaults to every region."""
    if regions is None:
        return dict(REGION_COLORS)
    return {region: REGION_COLORS.get(region, REGION_COLORS["Unknown"]) for region in regions}
