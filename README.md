# AI Networks

<p align="center">
  <a href="analyses/exports/competition_map_2d_voronoi.html">
    <img src="analyses/images/competition_map_2d_voronoi.png?v=20261202b" alt="AI competition map (Voronoi)" width="100%" />
  </a>
</p>

<p align="center"><em>2D competition map of AI actors (click to open the interactive version).</em></p>

An open, documented database of the artificial-intelligence ecosystem - the companies and
organizations that make it, the investors that fund it, and the relationships that connect
them - together with ready-to-use analyses and a simple local interface to explore it all.

> [!WARNING]
> ⚠️ **Database under construction.** The content is being built and reviewed iteratively:
> coverage is uneven, many records are incomplete or awaiting validation, and errors may
> remain. Verify any critical fact against primary sources before reusing it.

## What is in the database

- **~4,400 companies and organizations**: name, country, sector, description, and financial
  signals (capitalization, funding, revenue, employees) when available.
- **~440 investors**: type (VC, sovereign fund, corporate, etc.), country, assets under
  management, and portfolio companies.
- **Thousands of relationships**: partnerships, competition links, and investments.
- A **controlled sector vocabulary** at three levels (56 fine-grained labels, grouped into
  12 broad domains) so you can read the data at the granularity you need
  ([`public/sector_ontology.csv`](public/sector_ontology.csv)).

Everything lives in a single SQLite file, `database.db`, at the root of the repository.

### Database structure

```mermaid
erDiagram
    ENTERPRISES {
        int     id PK
        text    name
        text    country
        text    sector "controlled labels, max 5"
        text    description
        real    capitalization "USD millions"
        real    funds_raised "USD millions"
        text    main_investors
        text    main_competitors
        text    strategic_partnerships
    }
    INVESTORS {
        int     id PK
        text    name
        text    investor_type "VC, sovereign fund, corporate..."
        text    country
        real    capital_investi "AUM, USD millions"
        text    participations "minority stakes"
        text    acquisitions "majority stakes"
    }
    PARTNERSHIPS {
        int     id PK
        int     enterprise1_id FK
        int     enterprise2_id FK
        text    partnership_type
        real    value_millions
    }
    ENTERPRISE_METRICS_HISTORY {
        text    enterprise_name
        text    indicator "e.g. capitalization"
        int     year
        real    value
    }
    CHANGE_LOG {
        int     enterprise_id
        text    field
        text    old_value
        text    new_value
        text    source "originating script or user"
    }
    ENTERPRISES ||--o{ PARTNERSHIPS : "linked pairs"
    ENTERPRISES ||--o{ ENTERPRISE_METRICS_HISTORY : "yearly metrics"
    ENTERPRISES ||--o{ CHANGE_LOG : "every change journaled"
    INVESTORS }o--o{ ENTERPRISES : "participations and acquisitions"
```

In short: `enterprises` and `investors` are the two entity tables; `partnerships` connects
companies to each other; `enterprise_metrics_history` keeps yearly financial values; and
`change_log` automatically records every change made to a company record.

## How the database is built

The dataset is the product of an iterative, documented process rather than a one-shot
scrape. Five steps, repeated batch after batch:

1. **Collect.** Public lists are merged: Forbes AI 50, CB Insights AI 100, Crunchbase,
   regional and thematic lists, Wikipedia categories, market-capitalization rankings, plus
   curated research batches on specific segments (robotics, photonics, neurotech, video
   games, AI data annotation...).
2. **Clean.** Names, countries, and cities are normalized; duplicates and spelling variants
   are merged into one canonical record per entity.
3. **Enrich.** Missing fields are completed through AI-assisted research, company by
   company, always keeping the sources consulted. A fact that cannot be confirmed stays
   empty: the project prefers an honest `NA` to a guess.
4. **Review.** Every profile gets a human pass; the biggest actors get repeated, deeper
   review, with documented arbitration when sources disagree.
5. **Trace.** Every change to the database is recorded - a change log inside the database
   itself, audit files for each import batch, backups before any large operation, and a
   human-readable [`JOURNAL.md`](JOURNAL.md). The construction of the base is therefore
   auditable and replayable.

Two rules govern all writes: never overwrite a value without a more reliable and more
recent source, and keep the provenance of every fact.

## What you can analyse with it

The [`analyses/`](analyses/) folder contains ready-made notebooks; their maps, tables, and
images are exported to [`analyses/exports/`](analyses/exports/). Among the questions the
base lets you explore:

- **Who competes with whom?** A competition network of the AI field, with communities and
  2D maps (`02_competition_analysis.ipynb`).
- **Who funds whom?** The investment network linking investors to their participations and
  acquisitions - a bipartite map where node size reflects funds under management and color
  the geopolitical zone (`08_investor_network_map.ipynb`, with a companion slide deck).
- **How do actors position themselves?** Semantic similarity of company descriptions and
  sector positioning across the 12 domains (`03_semantic_similarity_analysis.ipynb`,
  `05_sector_positioning_ca.ipynb`).
- **Where is the value?** Concentration of market capitalization, evolution of the largest
  actors over time, and descriptive statistics of the whole base
  (`06_value_concentration.ipynb`, `07_evolution_capitalisation_meta_google_nvidia.ipynb`,
  `01_statistiques_entreprises.ipynb`).

Notebook conventions are described in [`analyses/README.md`](analyses/README.md).

## Explore it yourself

A small local web application lets you browse companies, investors, and relationships.

```bash
git clone https://github.com/BenaventC/AInetworks.git
cd AInetworks
npm install
npm start
```

Then open http://localhost:3000 (requires Node.js 18+; `database.db` must be at the
repository root). Press Ctrl+C to stop the server.

## Repository map

```text
.
|-- database.db        # the data (SQLite)
|-- server.js          # local web app
|-- public/            # web UI + sector ontology
|-- analyses/          # notebooks, exports, slide deck
|-- scripts/           # maintenance and import utilities
|-- exports/           # audits and research files
|-- JOURNAL.md         # log of changes to the base and notebooks
|-- conventions.md     # data conventions
```

Data-maintenance utilities are documented in [`scripts/README.md`](scripts/README.md) and
project conventions in [`conventions.md`](conventions.md).

## Limitations

The data is a work in progress: the effort focuses first on the ~200 companies with the
highest capitalization and funding. Information compiled from public sources may be
incomplete, outdated, or inaccurate, and no guarantee is given. For professional, academic,
or commercial use, verify critical facts against primary sources. When uncertain, the
project records `NA` rather than an unverified assumption.

## License

All repository content - data, exports, analyses, and documents - is released under
Creative Commons Attribution 4.0 International (CC BY 4.0). You may share and adapt it with
proper attribution, including a reference to `BenaventC/AInetworks` and an indication of
changes.

## Contributors

The database is enriched and reviewed with the contribution of the students of:

- [**Master 116 — IREN (Industries de Réseau et Économie Numérique)**](https://www.linkedin.com/company/masteriren), Université Paris Dauphine-PSL
- [**Master 101 — Stratégie & Organisation**](https://www.linkedin.com/company/master-101-strategie-et-organisation-universite-parisdauphine/), Université Paris Dauphine-PSL
- [**Master MIA — Management de l'Intelligence Artificielle**](https://www.linkedin.com/company/146203012/), Université Paris Dauphine-PSL

## Acknowledgments

Thanks to all contributors and public sources that supported data collection,
normalization, and enrichment.
