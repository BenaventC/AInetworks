---
name: validation-publication
description: "Validate data quality after writes to the Réseaux d'Acteurs IA database and publish: integrity checks, duplicate/encoding scans, git staging, commit and push."
---

# Validation and Publication

Run after every applied database update, before returning control.

## Quality Checks

1. Check for duplicate canonical entities (case-insensitive name match), invalid countries,
   uncontrolled sector labels, empty required names, and encoding artifacts such as `Ã`,
   `â€™`, or `�`.
2. Run `PRAGMA integrity_check` and compare the main table counts before and after the
   operation.
3. Inspect a sample of created and updated records through SQLite or the API.
4. For replayable imports, re-run the preview: expect zero creations and zero updates.

## Encoding

All project text files and exports use UTF-8. API payloads declare
`application/json; charset=utf-8`. After writes, scan text fields for mojibake and fix the
source before continuing.

## Publication

1. Check `git status` and stage only files belonging to the update; preserve unrelated user
   changes.
2. Record the operation in `JOURNAL.md` (see the `traceability` skill) — mandatory.
3. Commit with a message in plain ASCII and the Copilot co-author trailer, then push.
   Confirm the branch is clean and synchronized with the remote.

The local repository and its `database.db` are the source of truth for publication. Do not
add one-off patches, temporary filenames, or session-specific observations to any skill.
