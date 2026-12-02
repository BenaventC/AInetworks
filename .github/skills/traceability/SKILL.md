---
name: traceability
description: "Trace and journal every change to the Réseaux d'Acteurs IA database and notebooks: change_log triggers, script attribution, JOURNAL.md entries, audits, and backups."
---

# Traceability

Every durable change to `database.db` or to the analysis notebooks must be traceable.

## Change Log (automatic, enterprises only)

Every write to `enterprises` is journaled by SQLite triggers into `change_log`: one row per
creation, per modified business field, per deletion (timestamp, source, description).
Scripts must attribute their writes by setting the context before writing and resetting it
afterwards — `set_context` / `reset_context` from `scripts/setup_change_log.py` (works for
Node scripts too: the context lives in the database). Unattributed writes are logged as
`unattributed`; that is the expected signature of direct manual edits.

The `investors` table is **not** covered by triggers: trace its bulk changes through audit
files and the journal.

## JOURNAL.md (mandatory, human-readable)

Record every operation on the database or the notebooks in the root `JOURNAL.md`, newest
entry first: date, scope (base/notebook/both), operation summary with script and volumes,
backup/audit files, commit. This is required before publishing.

## Audits

Each import or completion batch keeps a machine-readable audit under `exports/` with
field-level decisions and provenance. Preserve the research files that justify an import.

## Backups

Create a `database_backups/` copy (untracked) before bulk imports, destructive merges,
deletions, deduplication, or replacement of existing values. Small non-destructive imports
rely on the single-transaction workflow instead.
