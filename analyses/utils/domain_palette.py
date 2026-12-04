from __future__ import annotations

"""Shared palette for the 12 sector domains of the ontology.

Standard used: ColorBrewer qualitative "Paired" scheme (12 classes), the
reference palette for twelve categorical classes, with a fixed semantic
assignment so every chart colors a domain the same way.
"""

DOMAIN_COLORS: dict[str, str] = {
    "Artificial Intelligence": "#E31A1C",   # strong red (flagship domain)
    "Compute & Infrastructure": "#1F78B4",  # strong blue
    "Software & Delivery": "#A6CEE3",       # light blue
    "Data & Knowledge": "#6A3D9A",          # purple
    "Commercial Functions": "#FF7F00",      # orange
    "Consumer & Society": "#FDBF6F",        # light orange
    "Health & Life Sciences": "#33A02C",    # green
    "Environment & Resources": "#B2DF8A",   # light green
    "Industry & Manufacturing": "#B15928",  # brown
    "Mobility Space & Defence": "#CAB2D6",  # light purple
    "Finance & Capital": "#FB9A99",         # pink
    "Public Research & Trust": "#FFFF99",   # pale yellow
    "Unknown": "#BFBFBF",                   # neutral gray
}

DOMAIN_ORDER = [d for d in DOMAIN_COLORS if d != "Unknown"]


def build_domain_colors(domains: list[str] | None = None) -> dict[str, str]:
    """Color map for sector domains; defaults to the full fixed mapping."""
    if domains is None:
        return dict(DOMAIN_COLORS)
    return {
        str(domain).strip(): DOMAIN_COLORS.get(str(domain).strip(), DOMAIN_COLORS["Unknown"])
        for domain in domains
        if domain is not None and str(domain).strip()
    }
