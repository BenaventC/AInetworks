# Analyses Statistiques - Réseaux d'Acteurs IA

Ce dossier contient le notebook d'analyse principal et ses exports.

## Structure

```text
analyses/
├── 01_statistiques_entreprises.ipynb
├── 02_competition_analysis.ipynb
├── 03_semantic_similarity_analysis.ipynb
├── 04_procrustes_alignment_analysis.ipynb
├── 05_sector_positioning_ca.ipynb
├── 06_value_concentration.ipynb
├── 07_evolution_capitalisation_meta_google_nvidia.ipynb
├── 08_investor_network_map.ipynb
├── 09_journal_modifications_entreprises.ipynb
├── utils/                  # modules Python auxiliaires importés par les notebooks
│   ├── city_geocode.py
│   ├── country_palette.py
│   └── domain_palette.py
├── latex/                  # livrables LaTeX/PDF (présentations) + logos
│   ├── investor_network_beamer.tex / .pdf
│   └── assets/
├── images/                 # toutes les images générées (PNG)
├── exports/                # tables CSV, cartes HTML, GEXF
└── README.md
```

Les notebooks restent à la racine de `analyses/`, numérotés dans l'ordre d'exécution
recommandé ; les codes Python auxiliaires vivent dans `utils/` (modules de notebooks)
ou dans `scripts/` à la racine du dépôt (maintenance de la base).

## Pré requis

- environnement Python avec:

```bash
pip install pandas numpy matplotlib seaborn plotly umap-learn requests jupyter ipywidgets
```

## Notebooks

Les notebooks sont en anglais pour les titres de graphiques et suivent une structure reproductible : chargement, contrôles, analyse, visualisation et exports. Règle de rédaction : cellules courtes (une définition par cellule), chaque cellule de code précédée d'une cellule markdown expliquant ce qu'elle fait.

- `01_statistiques_entreprises.ipynb` : qualité, couverture, pays et secteurs.
- `02_competition_analysis.ipynb` : réseau de concurrence, communautés et cartes 2D.
- `03_semantic_similarity_analysis.ipynb` : proximité sémantique des descriptions.
- `04_procrustes_alignment_analysis.ipynb` : comparaison des espaces concurrentiel et sémantique.
- `05_sector_positioning_ca.ipynb` : positionnement sectoriel et projection UMAP.
- `06_value_concentration.ipynb` : concentration cumulative de la capitalisation du Top 200.
- `07_evolution_capitalisation_meta_google_nvidia.ipynb` : évolution de capitalisation des grands acteurs technologiques.
- `08_investor_network_map.ipynb` : graphe biparti orienté investisseurs → participations/ownership ; cartes PNG (taille = fonds gérés, couleur = zone géopolitique), exports CSV et GEXF. Une présentation Beamer dérivée est maintenue dans `latex/investor_network_beamer.tex` (logos sous `latex/assets/`).
- `09_journal_modifications_entreprises.ipynb` : évolution quotidienne des modifications de champs, fiches distinctes, suppressions et fusions identifiables dans `change_log` ; panneau interactif de sélection des indicateurs, graphique PNG et tableaux CSV agrégés. Les fusions sont un sous-ensemble incomplet des suppressions. Les modifications `api_enterprises` proviennent de l'API (dont l'interface) ; les autres sources attribuées incluent les lots et la curation ; les sources non attribuées restent inconnues.

Les livrables LaTeX/PDF (présentations, rapports) sont regroupés dans le sous-dossier `latex/` ; compiler avec deux passes `pdflatex` depuis ce dossier (les images sont lues dans `../images/`).

## Notebook principal historique

Le notebook `01_statistiques_entreprises.ipynb` est structuré en 8 sections.
Chaque section suit un format lisible: introduction, résultats (table/graphique), début d'analyse.

Points clés actuels:

- chargement direct des entreprises depuis `database.db`
- conversion de `capitalization` vers `capitalization_millions`
- section méthodologique en amont avec schéma Mermaid
- analyse sectorielle par label normalisé: les fiches multi-labels sont comptées pour chaque label, le tableau complet et l'export sont alphabétiques, et `Aerospace`, `Defence` et `Public Sector` sont distincts

## Exports générés

Les images générées sont stockées dans `analyses/images/`, quel que soit leur format.

Le notebook génère:

- `analyses/exports/statistiques_par_pays.csv`
- `analyses/exports/statistiques_par_secteur.csv`
- `analyses/exports/donnees_completes.csv`

## Carte sectorielle UMAP

Le notebook `05_sector_positioning_ca.ipynb` construit une projection UMAP de profils
entreprises × labels sectoriels pondérés en TF-IDF pour les entreprises dont
`capitalization > 100` (USD millions). Les entreprises sont projetées avec la
distance cosinus; les secteurs sont positionnés à leur barycentre TF-IDF dans le
même espace. Les labels entreprises sont dimensionnés selon leur capitalisation;
les points secteurs sont dimensionnés selon leur fréquence dans la population analysée.

Exports:

- `analyses/exports/sector_umap_company_coordinates.csv`
- `analyses/exports/sector_umap_sector_coordinates.csv`
- `analyses/exports/sector_umap_summary.csv`
- `analyses/exports/sector_positioning_umap.html`
- `analyses/images/sector_positioning_umap.png`

Exécution:

```bash
jupyter nbconvert --to notebook --execute analyses/05_sector_positioning_ca.ipynb --output sector_positioning_ca_output.ipynb
```

## Exécution

Depuis VS Code: ouvrir le notebook et exécuter toutes les cellules.

Depuis la ligne de commande:

```bash
jupyter nbconvert --to notebook --execute 01_statistiques_entreprises.ipynb --output output.ipynb
```

## Dépannage rapide

1. Vérifier que `database.db` existe à la racine du projet.
2. Vérifier que les dépendances Python sont installées dans l'environnement actif.
3. Redémarrer le kernel si les cellules échouent.

Dernière mise à jour: 14/08/2026

