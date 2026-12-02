---
name: source-arbitration
description: "Arbitrate between competing sources and decide replacements of existing values in the Réseaux d'Acteurs IA database using the reliability/recency priority formula."
---

# Source Arbitration

Governs the choice between competing facts and every replacement of an existing value.
Default behaviour is preservation: replace only when a more reliable **and** more recent
source justifies it.

## Priority Formula

`priority = 0.65 * reliability + 0.35 * recency`

Reliability guide:

- `1.00`: regulatory filings, investor relations, annual reports, official releases.
- `0.90`: verified structured references such as Wikidata or CompaniesMarketCap.
- `0.80`: maintained encyclopedic sources with consistent citations.
- `0.60`: reputable business or technology press.
- `0.40`: secondary directories and unverified aggregators.

## Decision Rules

- When two sources are otherwise comparable, prefer the most recent fact.
- Keep an older source when it documents a stable structural fact (founding year) or when
  it is materially more reliable.
- For volatile fields (`capitalization`, `employees_count`, `revenue_millions`), prefer the
  most recent value when reliability is comparable.
- Never store a parent group's market cap or revenue on a subsidiary or division record:
  use the division's own figure or `NULL`.
- A fact not confirmed by a consulted page stays `NULL`/`NA` — never infer.

## Audit

Record the selected source, fact date, scores, and arbitration reason in the audit file of
the operation (under `exports/`). Each justified replacement must be individually traceable.
