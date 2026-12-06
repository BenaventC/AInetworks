---
name: notebook-analyses
description: "Author, run, and publish the analysis notebooks and LaTeX deliverables of Réseaux d'Acteurs IA: cell structure rules, execution, exports layout, images and latex folders."
---

# Notebook Analyses

Governs the notebooks under `analyses/` and their deliverables.

## Authoring Rules

- Notebooks live at the root of `analyses/`, numbered in recommended execution order
  (`01_…` to `08_…`); auxiliary Python modules imported by notebooks live in
  `analyses/utils/`, database-maintenance scripts in `scripts/`.
- Short code cells, one function definition per cell.
- Every code cell is preceded by a markdown cell explaining what it does.
- Graph titles and figure text in English; notebooks follow a reproducible structure:
  load → checks → analysis → visualization → exports.
- Robustness first: notebooks must survive database growth (deduplicate generated labels,
  cycle palettes, soft-merge micro-communities) rather than assert on current counts.

## Execution

- Kernel: the project venv (`reseaux-acteurs-venv`); run from the repository with the
  notebook's folder as working directory so `../database.db` resolves.
- Prefer on-disk editing (nbformat) plus `jupyter nbconvert --execute --inplace` or
  nbclient when the interactive editor is unavailable.
- A notebook change is only done when the notebook re-executes end to end without error.

## Outputs Layout

- Raster images (PNG) → `analyses/images/` — all notebooks write images there.
- Tables (CSV), interactive maps (HTML), graphs (GEXF) → `analyses/exports/`.
- LaTeX deliverables (Beamer decks, reports) and their logos → `analyses/latex/`
  (images referenced via `\graphicspath{{../images/}{assets/}}`); compile with two
  `pdflatex` passes from that folder and remove auxiliary files afterwards.
- For the data paper, `document/data_paper_ai_networks.tex` is the canonical French
  master and `document/data_paper_ai_networks_en.tex` is its English derivative.
  Propagate every content, data, or reference change from French to English; if they
  differ, the French version is authoritative. Compile both PDFs from their matching
  `.tex` sources and keep figures, dates, version, and reported values consistent.
- The root `README.md` stays at the repository root; update its header image
  cache-buster (`?v=YYYYMMDD`) when the competition map changes.

## Publication

Record every notebook change in `JOURNAL.md` (see `traceability`), update
`analyses/README.md` when notebooks or structure change, commit and push.
