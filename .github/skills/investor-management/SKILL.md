---
name: investor-management
description: "Classify, migrate, merge, and complete investors in the Réseaux d'Acteurs IA database: investor_type taxonomy, venture/capital rule, participations vs acquisitions, AUM."
---

# Investor Management

Governs the `investors` table and the enterprise→investor boundary. Operational entities
stay in `enterprises`; capital-deploying entities belong in `investors`. Resolve ambiguous
cases with `conventions.md` before writing.

## Classification

- An enterprise whose name contains "venture" or "capital" is an investor to migrate —
  watch for operational false positives (e.g. `Sub Capitals`).
- Classify `investor_type` first, using the taxonomy of `conventions.md` §2.2 (VC,
  Gestionnaire d'actifs, Industriel stratégique, Fonds souverain, Accélérateur/Incubateur,
  Université/Recherche, Fondation…).
- Then record `ownership`, minority `participations`, majority `acquisitions`, and
  `capital_investi` (AUM) in USD millions. In uncertain cases prefer `participations`
  over `acquisitions`.
- Language exception: `investors.description` is maintained in **French** (owner decision,
  2026-12). All other fields follow the English convention.
- Record `capitalization` only for listed entities.
- In `acquisitions`, preserve parenthesized dates when normalizing or deduplicating
  names; flag conflicting dates. A historical acquisition alone does not establish
  that an enterprise is currently a subsidiary: verify current control and status.

## Migration and Merging

- Migrate flagged enterprises with `scripts/migrate_investors_from_enterprises.js`
  (`organization_type='Investor'`, or `--ids`). It merges into an existing investor when
  the normalized name matches (normalizeKey strips parentheses — renaming `X` to `Y(Z)`
  forces a merge), and carries `main_investors`/`partnerships` citations into
  `participations`.
- Check name uniqueness before pre-migration renames (UNIQUE constraint collisions).
- Preview first, ask the owner before applying mass migrations.

## Traceability

`investors` is **not** covered by the change-log triggers: trace bulk changes through audit
files under `exports/` and `JOURNAL.md` (see the `traceability` skill).
