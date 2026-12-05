---
name: data-import
description: "Import external CSV/XLSX batches or research files into the Réseaux d'Acteurs IA database with the preview→apply workflow, fill-only updates, and replayability."
---

# Data Import

Governs every import of external data (CSV, XLSX, research batches, relation-derived
records) into `enterprises` or `investors`. Cross-cutting invariants live in the
`database-completion` hub skill.

## Workflow

1. Inspect the source: encoding, headers, row count, provenance, duplicate files. If two
   files are identical, select one canonical source. Watch for cp1252 sources and decimal
   commas in numeric columns.
2. Resolve the canonical entity before writing: compare normalized names, inspect close
   variants, and record ambiguous matches instead of merging automatically. Normalize names
   only for matching — never overwrite a canonical name with a normalized key without review.
3. Produce a read-only preview with decisions `created`, `updated`, `skipped`, `ambiguous`.
   Never treat a preview as an applied update. Ask the owner before applying when the batch
   is large or contains replacements.
4. Apply in one transaction. New records require at least `name`, a controlled sector when
   known, a confirmed country when available, and a factual description when the source
   provides one. New automated records keep `is_validated = 3`.
5. Fill missing fields only, unless the source-arbitration policy explicitly supports a
   replacement. Never erase an existing value because the source is blank. Manual owner
   edits always win over replays.
6. Keep provenance and field-level decisions in an audit file under `exports/`.
7. Re-run the preview after applying: a replayable import must produce zero new creations
   and zero new updates.
8. Move applied source files to the local archive folder
   `Complement_data/complement_Iren/Archives_Iren/` (this folder is intentionally
   **not versioned** — owner decision 2026-12-05; sources remain in git history up to
   that date); import scripts must keep a
   read fallback to that folder so imports stay replayable after archiving.

## Tooling

- Maintained utilities: `scripts/import_af_complements.js`, `scripts/import_complement_iren.py`,
  `scripts/import_europe_ai_infographic.py` — all preview by default, apply with `--apply`.
  The full inventory lives in `scripts/README.md`; do not duplicate it here.
- Attribute writes through the change-log context (see the `traceability` skill).
- Regenerate `sector_domains` after every bulk import (see the `sector-ontology` skill).
- Record the batch in `JOURNAL.md` and publish (see `traceability` and
  `validation-publication`).
