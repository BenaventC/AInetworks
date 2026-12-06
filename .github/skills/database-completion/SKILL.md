---
name: database-completion
description: "Hub skill for the Réseaux d'Acteurs IA project: cross-cutting data invariants and routing to the specialized operation skills (import, investors, ontology, traceability, validation, notebooks)."
---

# Database Completion (Hub)

Entry point for durable work on the Réseaux d'Acteurs IA project. `conventions.md` is the
domain authority. This hub keeps only the cross-cutting invariants; each major operation
has its own specialized skill.

## Specialized Skills

| Operation | Skill |
|---|---|
| Import external CSV/XLSX or research batches | `data-import` |
| Arbitrate sources, justify replacements | `source-arbitration` |
| Sector vocabulary and derived domains | `sector-ontology` |
| Investors: classify, migrate, merge, complete | `investor-management` |
| Change log, JOURNAL.md, audits, backups | `traceability` |
| Post-write quality checks, git publication | `validation-publication` |
| Notebooks, images/, latex/ deliverables | `notebook-analyses` |

## Cross-Cutting Invariants

- `enterprises` holds operational entities; `investors` holds capital-deploying entities.
  Resolve ambiguous cases with `conventions.md` before writing.
- Store project data in English: `country`, `headquarter_city`, sector labels, and
  descriptions (factual, ≥ 70 characters). Exception: `investors.description` is in French.
- Unknown values are `NULL` in the database, `NA` in working files. Never infer an
  unconfirmed fact; never erase an existing value because a source is blank.
- Monetary values are numeric USD millions (EUR×1.13 when converting). Historical values go
  to `enterprise_metrics_history` (indicator `capitalization`, unit `usd_m`).
- Automatically imported records keep `is_validated = 3` until human validation.
- Preserve existing values by default; replacements follow `source-arbitration`.
- Acquisition entries may end with a parenthesized date. Match and deduplicate on the
  entity name while preserving dates and flagging conflicts; non-date parentheses are
  part of the name. Verify current control and entity status before setting `Subsidiary`;
  a historical acquisition or licence alone is not proof of an existing subsidiary.
- Every database or notebook change is journaled (see `traceability`) and published through
  `validation-publication`. The local repository and its `database.db` are the source of
  truth.
- Never treat a preview as an applied update; back up before destructive operations.

Do not add one-off patches, temporary filenames, or session-specific observations to any
skill.
