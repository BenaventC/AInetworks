---
name: sector-ontology
description: "Maintain the controlled three-level sector vocabulary of the Réseaux d'Acteurs IA database and keep enterprise sector labels and derived domains consistent."
---

# Sector Ontology

`public/sector_ontology.csv` is the **only** sector vocabulary. `enterprises.sector`
accepts canonical labels only, with a maximum of five labels per enterprise.

## Three Levels

- `canonical_label`: fine-grained label stored on the enterprise (56 labels).
- `group`: intermediate grouping (6).
- `domain`: higher-level aggregation used for filtering and charts (12).

Design goal: keep fine-grained labels while offering a coarse reading — aggregate at the
domain level rather than merging labels.

## Rules

- Add aliases in `alias_terms` instead of creating near-duplicate labels.
- `sector_domains` is derived from `sector`: regenerate it after every bulk import or
  ontology edit with `node scripts/backfill_sector_domains.js --apply` (preview first).
- The backfill preview lists labels without a declared domain: treat that list as the
  backlog of uncontrolled labels to reconcile with the ontology.
- When normalizing entity lists with `scripts/normalize_all_entity_lists.js`, check case
  conflicts first: its canonical map picks the first name in binary order.
- Legacy labels outside the ontology were reconciled on 2026-12-04 (see
  `exports/ontology_cleanup_audit.json`): map any new stray label through `alias_terms`
  rather than reintroducing it.
