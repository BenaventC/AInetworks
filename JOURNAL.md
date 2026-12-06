# Journal des modifications — base, notebooks & data paper

Journal de bord du projet *Réseaux d'acteurs IA*. **Toute modification de la base
(`database.db`), des notebooks d'analyse ou du data paper doit y être consignée** :
date, objet, script ou méthode, volumes touchés, sauvegarde et commit associés.

## 2026-12-06 — Références aux sciences des réseaux

**Objet** : fondements de la représentation relationnelle.

**Opération** : ajout, dans l'introduction théorique, d'un paragraphe sur
l'apport de Watts (2004) aux concepts de structure et de dynamique des réseaux,
et de Snijders (2011) aux modèles statistiques des dépendances entre liens
(réciprocité, homophilie, transitivité). Les références vérifiées sont
reproduites dans les versions française et anglaise ; les deux PDF ont été
recompilés en deux passes. La base n'a pas été modifiée.

**Sauvegarde** : sans objet (aucune écriture en base).
**Commit** : publication sous le message `Add Watts and Snijders citations`.

## 2026-12-06 — Clarification de l'approche OSINT récursive

**Objet** : titre et introduction de la section OSINT du data paper.

**Opération** : reformulation en « approche OSINT agentique et récursive » ;
explicitation du rôle humain dans la boucle de mise à jour (correction des
propositions, arbitrage des sources, réorientation des recherches et décision
d'intégration). Le changement est répercuté dans la traduction anglaise et les
deux PDF ont été recompilés en deux passes. La base et l'instantané n'ont pas
été modifiés.

**Sauvegarde** : sans objet (aucune écriture en base).
**Commit** : publication sous le message `Clarify recursive OSINT framing`.

## 2026-12-06 — Révision bilingue du data paper v0.1

**Objet** : version française pilote et version anglaise dérivée.

**Opération** : ajout de l'introduction à la section OSINT, mise en forme
auteur-date APA avec références aux documents du projet séparées, traduction
anglaise complète et génération de figures bilingues. Les deux PDF ont été
compilés en deux passes. La base n'a pas été modifiée ; son empreinte reste
`e8136cd9f4110097460e90e7cc434c728eb6af68525d6aaaf183593d37e32571`.

**Fichiers** : sources LaTeX et PDF français/anglais, figures anglaises,
`document/data_paper_snapshot.json`,
`document/generate_data_paper_figures.py` et le skill
`.github/skills/notebook-analyses/SKILL.md`.

**Sauvegarde** : sans objet (aucune écriture en base).
**Commit** : publication sous le message `Update bilingual data paper v0.1`.

## 2026-12-06 — Triage en lecture seule des références orphelines

**Objet** : clés étrangères de `partnerships` vers `enterprises`.

**Opération** : examen de 615 références manquantes réparties sur 610 lignes de
partenariat et 432 IDs distincts. Six correspondances exactes ou normalisées
avec des fiches actuelles restent des candidates, mais leurs suppressions sont
journalisées comme `unattributed` et les relations ne portent pas de source
suffisante pour justifier une réaffectation. Les neuf lignes orphelines avec
description ou source ont également été examinées ; aucune ne permet une
correction univoque et fiable. Aucune écriture n'a été effectuée ; les
violations préexistantes sont conservées.

**Sauvegarde** : sans objet (audit en lecture seule).
**Commit** : publication de cette entrée sous le message
`Record v0.1 audit sample preparation`.

## 2026-12-06 — Tirage préparatoire de l'audit factuel v0.1

**Objet** : échantillon de 100 fiches entreprises pour l'audit factuel.

**Opération** : tirage sans remise, stratifié par `is_validated`, graine
`20261206` et allocation 24/2/19/55 pour les strates 0/1/2/3. Le périmètre
retenu couvre le pays renseigné et une relation aléatoire de la table
`partnerships` ; les listes relationnelles textuelles sont exclues. L'échantillon
contient 90 pays renseignés, 52 relations admissibles et 4 relations à
extrémité orpheline. La vérification factuelle reste à faire ; aucun taux de
précision n'est rapporté. La base n'a pas été modifiée.

**Snapshot** : tag `data-paper-v0.1`, empreinte SHA-256
`e8136cd9f4110097460e90e7cc434c728eb6af68525d6aaaf183593d37e32571`.
**Fichiers locaux non versionnés** :
`exports/audit_100_fiches_v0.1_20261206.csv` et
`exports/audit_100_fiches_v0.1_manifest_20261206.json`.
**Commit** : publication de cette entrée sous le message
`Record v0.1 audit sample preparation`.

## 2026-12-06 — Empreinte et gel Git du data paper 0.1

**Objet** : `database.db`, `document/data_paper_ai_networks.tex` et livrables.

**Opération** : ajout au snapshot de la version du papier, du nom de la base et de
son empreinte SHA-256 ; extraction en lecture seule à 18:09 UTC. L'état est
identifié dans Git par le tag `data-paper-v0.1`. Volumes inchangés : 3 969
entreprises, 646 investisseurs et 3 923 partenariats. L'intégrité SQLite est
valide ; les 615 violations de clés étrangères préexistantes demeurent.

**Empreinte** : `e8136cd9f4110097460e90e7cc434c728eb6af68525d6aaaf183593d37e32571`.
**Sauvegarde** : sans objet (aucune écriture dans la base).
**Fichiers** : script de génération, source et PDF du papier, snapshot JSON et
deux figures.
**Commit** : `320333b`, identifié par le tag `data-paper-v0.1`.

## 2026-12-06 — Data paper, version 0.1

**Objet** : `document/data_paper_ai_networks.tex` et ses livrables.

**Opération** : date et numéro de version ajoutés ; textes, tableaux et figures
actualisés depuis l'extraction en lecture seule de
`document/generate_data_paper_figures.py` à 17:49 UTC. L'instantané comprend
3 969 entreprises, 646 investisseurs, 3 923 partenariats et 17 386 événements
de journal. Le contrôle compte 615 violations de clés étrangères touchant
610 lignes distinctes. Une transition de deux phrases a ensuite été ajoutée
après la section 3 ; la version reste 0.1. PDF compilé deux fois avec
`pdflatex` (10 pages, sans erreur ni référence non résolue).

**Fichiers générés** : `document/data_paper_ai_networks.pdf`,
`document/data_paper_snapshot.json`, `document/data_paper_couverture.png` et
`document/data_paper_journal.png`.
**Sauvegarde** : sans objet (document et figures).
**Commits** : `76d565f` (publication initiale) et `f6745f2` (transition après
la section 3).

## 2026-12-06 — Import complémentaire des entreprises allemandes

**Objet** : base (`enterprises`), lot de compléments allemands.

**Opération** : `scripts/import_af_complements.js --apply` sur 975 lignes, en
remplissage des champs vides uniquement : 793 fiches complétées, aucune création,
176 lignes ignorées et 6 correspondances ambiguës laissées intactes. Les 636 valeurs
de `company_status` « Unverified / Early-stage » ou « Early-stage (unverified) »
qui auraient été importées ont été exclues ; seules 55 valeurs `Active` ont été ajoutées.
Les 920 changements de champs ont été attribués dans `change_log`. Le backfill des
domaines sectoriels a été exécuté après aperçu et n'a requis aucune mise à jour.

**Contrôles** : intégrité SQLite valide ; volumes inchangés (3 969 entreprises,
646 investisseurs, 3 923 partenariats) ; 615 violations de clés étrangères, même
nombre qu'avant l'import. L'aperçu rejoué depuis l'archive donne zéro création et
zéro mise à jour. Les 6 ambiguïtés et les anomalies préexistantes de PolyAI
(plus de cinq secteurs) et de Stäubli Robotics (encodage de deux champs) restent
à traiter séparément.

**Sauvegarde** : `database_backups/database_before_german_enterprises_import_20261206_182651.db`.
**Audit** : `exports/entreprises_allemandes_import_audit_20261206.json`.
**Sources archivées** : `Complement_data/complement_Iren/Archives_Iren/entreprises_allemandes_complete.csv`
et `entreprises_allemandes_migration.csv`.
**Commit** : non committé.

## 2026-12-06 — Import complémentaire des entreprises danoises

**Objet** : base (`enterprises`), lot danois.

**Opération** : import du CSV nettoyé de 16 lignes : 11 créations, une complétion de
`Corti` (`strategic_partnerships`) et 4 lignes ignorées ; aucune ambiguïté. Les
créations et la complétion sont attribuées à `import_af_complements_danish`.
Les domaines sectoriels ont été recalculés après l'import.

**Contrôles** : intégrité SQLite valide ; le rejeu de l'aperçu depuis l'archive
donne zéro création et zéro mise à jour. Les volumes après import sont de
3 969 entreprises, 646 investisseurs et 3 923 partenariats.

**Sauvegarde** : sans objet (import non destructif avec remplissage des champs vides).
**Audit** : `exports/entreprises_danoises_import_audit_20261206.json`.
**Sources archivées** : `Complement_data/complement_Iren/Archives_Iren/entreprises_danoises_complete.csv`
et `entreprises_danoises_complete_cleaned.csv`.
**Commit** : non committé.

## 2026-12-06 — Actualisation du Beamer du réseau investisseurs

**Objet** : `analyses/latex/investor_network_beamer.tex` et son PDF.

**Opération** : chiffres, classements, commentaires et cartes actualisés depuis
`analyses/08_investor_network_map.ipynb` et la base courante ; 3 958 entreprises,
646 investisseurs, 2 601 nœuds, 3 882 arcs. Le Beamer a été compilé deux fois avec
`pdflatex` (12 pages, sans erreur ni débordement).
**Contrôle** : la différence CSV/GEXF liée au couple BlackRock — NIBC Bank est
signalée dans les diapositives et documentée dans l'entrée d'exécution du notebook.
**Sauvegarde** : sans objet. **Commit** : non committé.

## 2026-12-06 — Réexécution de la carte investisseurs

**Objet** : notebook `analyses/08_investor_network_map.ipynb` et ses exports.

**Opération** : réexécution des 17 cellules de code avec `.venv` (Python 3.12.1), sans erreur.
Les sorties et artefacts ont été actualisés : 646 investisseurs, 3 883 lignes dans le
CSV des relations, graphe de 2 601 noeuds. Les fichiers générés sont
`analyses/exports/investor_network_edges.csv`, `analyses/exports/investor_network.gexf`
et les trois images de réseau dans `analyses/images/`.
**Contrôle** : le GEXF contient 3 882 arêtes : le couple orienté Blackstone → NIBC Bank
apparaît deux fois dans le CSV (participation et ownership), mais `DiGraph` n'en conserve
qu'une. Le code n'a pas été modifié ; cette différence reste à arbitrer.
**Sauvegarde** : sans objet. **Commit** : non committé.

## 2026-12-06 — Exécution manuelle de la carte investisseurs

**Objet** : notebook `analyses/08_investor_network_map.ipynb`

**Opération** : exécution manuelle des 17 cellules de code, sans erreur. Aucun code ni
résultat n'a changé ; le nom d'affichage du noyau a été actualisé de `Python 3` vers
`.venv (3.12.1)`.
**Sauvegarde** : sans objet. **Commit** : `4772a54`.

## 2026-12-06 — Réparation de deux relations pendantes

**Objet** : base (`partnerships`)

**Opération** : les relations #2804 (Datadog — Splunk) et #5022 (Zoom — Cisco)
référençaient des fiches supprimées. Les références ont été corrigées vers Splunk
(id 4079) et Cisco (id 1686), après vérification des fiches et validation du propriétaire.
Deux relations mises à jour ; les volumes des tables sont inchangés.

**Sauvegarde** : `database_backups/database_before_orphan_partnership_repair_20261206.db`.
**Audit local** : `exports/partnership_orphan_repair_20261206.json`.
**Contrôles** : `PRAGMA integrity_check` valide ; violations de clés étrangères ramenées
de 617 à 615, soit le niveau de la base avant ces changements locaux.
**Commit** : `7f11730`.

## 2026-12-05 — Journal des modifications des entreprises

**Objet** : notebook `analyses/09_journal_modifications_entreprises.ipynb`

**Opération** : analyse des modifications de champs, fiches distinctes, suppressions
et fusions identifiables par jour UTC ; graphique dans `analyses/images/` et tableaux
agrégés dans `analyses/exports/`, avec panneau interactif de sélection des indicateurs.
Les fusions identifiées sont un sous-ensemble incomplet des suppressions.
Le serveur marque les nouvelles écritures entreprises par API `api_enterprises` ;
les anciennes écritures non attribuées restent d'origine inconnue. Notebook exécuté
avec le noyau `reseaux-acteurs-venv`.
**Sauvegarde** : sans objet (nouveau notebook). **Commit** : `7f11730`.

## 2026-12-05 — Fusion Cisco et Cisco Systems

**Objet** : base (`enterprises`, `investors`, `partnerships`)

**Opération** : `archives/manual_ops/merge_cisco_20261205.js --apply` conserve
Cisco #1686, fusionne Cisco Systems #4900, conserve ses acquisitions et complète les
champs compatibles ; 13 références dans d'autres entreprises et 3 références dans
`investors` sont normalisées, et 1 relation est transférée. Les valeurs financières
contradictoires de la fiche conservée restent inchangées faute d'arbitrage sourcé ;
les valeurs alternatives sont conservées dans l'audit.

**Sauvegarde** : `database_backups/database_before_cisco_merge_20261205.db`.
**Audit local** : `exports/cisco_merge_20261205.json`. **Contrôles** : intégrité
SQLite valide, 1 entreprise supprimée, volumes d'investisseurs et relations inchangés,
aperçu rejoué sans modification ; aucune nouvelle violation de clé étrangère.
**Commit** : `7f11730`.

## 2026-12-05 — Vérification d'acquisitions du top 400

**Objet** : base (`enterprises`, `partnerships`)

**Opération** : après les modifications manuelles du propriétaire sur les acquisitions
d'Apple et Nvidia, `archives/manual_ops/propagate_top_acquisitions_20261205.js --apply`
a corrigé les dates Beats (2014) et SkyBox Labs (2023), retiré Groq de la liste des
acquisitions Nvidia et requalifié la relation en licence technologique. Le type
`Subsidiary` a été renseigné pour **9 fiches** dont le contrôle est documenté : Zoox,
Splunk, Lazada, Ele.me, UCWeb, Cainiao, Marketo, Annapurna Labs et SkyBox Labs.
Les autres cas n'ont pas été modifiés sans vérification suffisante.

**Sources et arbitrages** : audit local `exports/top400_acquisitions_propagation_20261205.json`.
**Sauvegarde** : `database_backups/database_before_top400_acquisitions_20261205.db`.
**Contrôles** : intégrité SQLite valide, volumes inchangés, aperçu rejoué sans
modification ; 615 violations de clés étrangères préexistantes, aucune nouvelle.
**Commit** : `7f11730`.

## 2026-12-05 — Migration des fiches Investor vers la table investors

**Objet** : base (`enterprises` → `investors`)

**Opération** : `scripts/migrate_investors_from_enterprises.js --apply`, après aperçu et
validation du propriétaire : **25 fiches migrées** (17 créations, 8 fusions), **29 relations
de partenariat supprimées** et intégrées aux participations ; les types d'investisseur non
curés restent `NULL`. Le script attribue maintenant les suppressions dans `change_log`.
Contrôles : intégrité SQLite OK, 0 fiche `Investor` restante dans `enterprises`, aucun
doublon de nom dans `investors`.

**Sauvegarde** : `database_backups/database_before_investor_migration_20261205_1612.db`
(`database.db` local, non versionnée). **Audit local** : `exports/investor_migration_audit.json`.
**Commit** : `6e2530e`.

## 2026-12-05 — Beamer mis à jour sur le cœur financier

**Objet** : `analyses/latex/stats_core_beamer.tex` (+ PDF ; remplace `stats_top1000_beamer`)

**Opération** : deck renommé et réécrit sur le périmètre cœur financier (cap > 200 M$ ou
levées > 20 M$ ou CA > 50 M$, 1 284 fiches) : chiffres actualisés (US 49 %/77,8 %, Chine
médiane 4,0 Md$, Europe 28 %/7,5 % médiane 0,39 Md$, carte 1 227 sièges / 323 villes),
images `stats_core_*`, mention des 116 entrants par CA sans score. Compilé en deux passes,
auxiliaires supprimés ; ancien PDF retiré du dépôt.

## 2026-12-05 — Notebook 01 : nouveau périmètre « cœur financier »

**Objet** : `analyses/01_statistiques_entreprises.ipynb` (+ figures/exports renommés)

**Opération** : le périmètre d'analyse passe du top 1000 par score au **cœur financier** —
capitalisation > 200 M$ OU levées > 20 M$ OU CA > 50 M$ — soit **1 284 fiches (32,2 % de
la base)** ; le CA est désormais chargé et 116 fiches entrent par le seul CA (sans score) ;
sorties renommées `stats_top1000_*` → `stats_core_*` (anciennes supprimées) ; analyses
markdown réécrites avec les chiffres du nouveau périmètre (US 49,2 % des fiches / 77,8 %
de la masse ; Europe gonflée à 28,3 % des fiches par le critère élargi mais toujours
7,5 % de la masse, médiane 0,39 Md$ ; carte : 1 227 fiches dans 323 villes — SF 127,
NYC 83, Londres 60, Paris 55) ; correction du log10(0) pour les fiches sans score ;
exécution de bout en bout sans erreur. Le deck Beamer reste sur l'ancien périmètre
(mise à jour à prévoir). Scatters domaines et secteurs : **tous les labels affichés
avec répulsion automatique** (`adjustText`, nouvelle dépendance venv) et lignes de
rappel — les 56 labels sectoriels sont désormais lisibles.

## 2026-12-05 — Notebook 01 réexécuté après l'enrichissement du cœur financier

**Objet** : notebook 01 (figures, exports)

**Opération** : réexécution complète sans erreur après l'intégration des 985 fiches
curées ; la carte des villes passe de **553 à 942 fiches localisées (259 villes,
58 non localisées)** — SF 104, NYC 60, Londres 38, Paris 36, Pékin 31, Shanghai 26,
Tokyo 26 ; le tripôle chinois Pékin–Shanghai–Shenzhen devient lisible ; analyse
markdown actualisée ; figures et exports CSV régénérés.

## 2026-12-05 — Intégration du CSV enrichi du cœur financier (985 fiches)

**Objet** : base

**Opération** : le propriétaire a nettoyé et enrichi l'export des fiches financières
(`exports/enterprises_cap200_funds20_rev50_enriched_v2.csv`, 1 284 lignes) via son script
`exports/clean_enterprises.py` ; intégration en base avec priorité aux valeurs curées,
cellules vides sans effet, correspondance stricte id + nom (0 écart) :
- **985 fiches mises à jour** — organization_type (666), headquarter_city (545),
  main_investors (239), strategic_partnerships (234), main_competitors (144),
  logo_url (94, favicons propres), main_acquisitions (79), website (35, domaines
  officiels au lieu des agrégateurs), founded_year (2 : Amazon 1994, Meta 2004) ;
- 1 valeur écartée : URL invalide `stark.def` (#242) ;
- replay = 0 divergence ; `integrity_check` ok ; 0 mojibake ; attribution `change_log`
  (`import_financial_core_enriched_v2`).

**Sauvegarde** : `database_backups/database_before_enriched_v2_20261205_1107.db` ;
audit local `exports/enriched_v2_import_audit.json` (non versionné).

## 2026-12-05 — Correction d'échelles sur revenue_millions (ARM, Google, Cisco)

**Objet** : base

**Opération** : scan de cohérence déclenché par l'export des fiches financières
(cap > 200 M$ ou levées > 20 M$ ou CA > 50 M$, 1 284 fiches) : trois erreurs d'échelle
(facteur ×1000) corrigées sur `revenue_millions` — ARM Holdings 4 920 000 → 4 920 M$,
Google 402 → 402 000 M$, Cisco 56,6 → 56 600 M$. Aucune autre anomalie détectée
(CA > 800 Md$, CA dérisoire vs cap, levées > 150 Md$, cap < 1 M$ vs CA).
Sauvegarde `database_before_revenue_scale_fix_*.db`, attribution `change_log`,
export local réémis.

## 2026-12-05 — Suppression du dossier exports/ (fichiers temporaires)

**Objet** : arborescence, `.gitignore`

**Opération** (décision du propriétaire) : le dossier racine `exports/` (audits JSON des
imports/fusions et CSV de travail) est considéré comme temporaire — supprimé du disque et
du dépôt, ajouté au `.gitignore` ; les audits futurs y seront toujours écrits mais
resteront locaux. Les anciens audits restent dans l'historique git ; la traçabilité
pérenne demeure assurée par `change_log` et `JOURNAL.md`. `analyses/exports/`
(livrables des notebooks) est conservé.

## 2026-12-05 — Réorganisation : sources d'import désormais locales (non versionnées)

**Objet** : arborescence, `.gitignore`, scripts d'import, skill data-import

**Opération** (décision du propriétaire) :
- les données sources quittent le dépôt : `complementIren/` (31 fichiers archivés) a été
  déplacé manuellement vers **`Complement_data/complement_Iren/`**, désormais **local et
  gitignoré** ; les fichiers restent disponibles dans l'historique git jusqu'à ce jour ;
- nouveau sous-dossier local `Complement_data/complements_MIA_2027/` (5 CSV) : vérifié,
  **déjà intégré en base** (lots AF/Blagomira/healthtech antérieurs au change_log) à
  l'exception de WPP et Adthena, volontairement non créés (« on ne fait rien ») ;
- fallbacks des 7 scripts d'import rejouables et doc (`scripts/README.md`, skill
  data-import) repointés vers le nouvel emplacement ; replay CRM vérifié : 0 création /
  0 mise à jour.

## 2026-12-05 — Présentation Beamer du top 1000

**Objet** : `analyses/latex/stats_top1000_beamer.tex` (+ PDF)

**Opération** : deck Beamer (11 diapositives, Madrid/seahorse, logos Dauphine/ACSS,
même gabarit que `investor_network_beamer`) synthétisant le notebook 01 : méthode du
score, distribution, blocs US/Chine/Europe/RdM, détail pays, dynamique bloc × année,
scatters domaines et secteurs, carte des villes sièges, qualité des données,
conclusions. Compilé en deux passes pdflatex, auxiliaires supprimés.

## 2026-12-05 — Affectation secteurs/domaines + carte par villes + scatter domaines

**Objet** : base (`enterprises.sector`, `sector_domains`), `scripts/enrich_sectors_tiered.py`
(nouveau), `analyses/utils/city_geocode.py` (nouveau), notebook 01

**Opération** :
- **543 fiches sans secteur dotées de 1-2 labels canoniques + domaine** via le nouveau
  script rejouable à trois étages : règles strictes du script JS historique (64),
  héritage des labels majoritaires des concurrents en base (172), appariement assoupli
  description + key_resources (307) ; 877 → **334 fiches sans secteur** ; 0 label hors
  ontologie ; `sector_domains` régénéré (543) ; attribution `change_log` complète ;
  dans le top 1000, le domaine Unknown passe de 355 fiches / 14 T$ à **84 / 2 T$** ;
- **carte mondiale au niveau ville** : géocodage hors-ligne GeoNames
  (`geonamescache`, nouvelle dépendance venv) avec alias (orthographes FR, typos,
  districts, suffixes coréens) ; 553 fiches localisées dans 190 villes (SF 55, NYC 35,
  Londres 29, Paris 29, Tokyo 18) ; garde anti-NaN (bug « Nan, Thaïlande » corrigé) ;
- **scatter fréquence × masse des domaines** (log, quadrants médians, couleurs
  ColorBrewer) en remplacement du double diagramme en barres, décliné ensuite au niveau
  des **56 labels de secteur** (points colorés par domaine parent, axes symlog/log,
  22 labels saillants annotés — AI model 201 fiches / 29,5 T$, Hardware 89 / 16,4 T$,
  SaaS fréquent mais léger 80 / 0,44 T$) ;
- analyses chiffrées actualisées dans les cellules markdown ; exécution de bout en bout
  sans erreur.

**Sauvegarde / audit** : `database_backups/database_before_sector_assignment_20261204_2331.db`,
`exports/sector_assignment_audit.json`.

## 2026-12-04 — Palettes standards + lecture par blocs US/Chine/Europe/RdM + carte mondiale

**Objet** : `analyses/utils/country_palette.py` (refonte), `analyses/utils/domain_palette.py`
(nouveau), `analyses/01_statistiques_entreprises.ipynb`

**Opération** :
- **palette régions/pays refondue sur standards** : régions macro (type M49) colorées en
  **Okabe-Ito** (standard daltonien-sûr), pays = déclinaisons de clarté de la teinte
  régionale (ancres fixes pour les grands pays, répartition uniforme sans collision —
  vérifié sur les 56 pays de la base) ;
- **palette des 12 domaines** : ColorBrewer qualitative « Paired » (12 classes),
  affectation sémantique fixe + gris Unknown ;
- **axe analytique du projet matérialisé** : blocs **US / Chine / Europe / Reste du
  monde** (`country_to_bloc`, `BLOC_COLORS` teintes Okabe-Ito) ; le notebook 01 compare
  les blocs (effectifs, masse de score, médiane), croise bloc × année de création, et la
  section secteurs est remplacée par la **répartition des 12 domaines** (effectifs +
  masse de score) ;
- **nouvelle section finale : carte mondiale** (bulles par pays, taille = effectif,
  couleur = bloc, projection Natural Earth) → PNG + HTML interactif ;
- cellules markdown enrichies d'analyses chiffrées (asymétrie volume/valeur US 51 % des
  fiches vs 77,8 % de la masse ; Chine médiane 6,5 Md$ ; Europe nombreuse mais légère) ;
- exécution de bout en bout sans erreur (57 cellules, 993/1000 localisées sur la carte).

**Sorties** : `analyses/images/stats_top1000_{blocs,domains,world_map,bloc_year_*}.png`,
`analyses/exports/stats_top1000_{summary_by_bloc,domain_counts}.csv`,
`analyses/exports/stats_top1000_world_map.html`.

## 2026-12-04 — Notebook 01 recentré sur le top 1000 par score

**Objet** : `analyses/01_statistiques_entreprises.ipynb`

**Opération** :
- le tableau de bord statistique porte désormais sur les **1 000 premières entreprises
  par score de classement applicatif** (`max(capitalisation, fonds levés)` en M$,
  identique au tri de `server.js`) ; la base complète reste chargée pour comparaison ;
- nouvelle section « Score Profile » (distribution log, origine capi/levées, top 15) ;
- mise aux normes des skills : kernel `reseaux-acteurs-venv`, titres de graphiques en
  anglais, chaque cellule de code documentée par une cellule markdown (49 cellules),
  7 figures écrites dans `analyses/images/stats_top1000_*.png`, 4 exports CSV
  `analyses/exports/stats_top1000_*.csv` (classement complet, synthèse pays, secteurs,
  complétude) ;
- exécution de bout en bout sans erreur (15/15 cellules, nbconvert).

**Lecture clé** : seuil d'entrée 95 M$ ; médiane 2 000 M$ ; US 51 %, Chine 9,3 %,
France 5,9 % ; 355 fiches du top 1000 sans secteur (« Unknown ») = prochaine cible
d'enrichissement ; 27,9 % non validées.

**Incident environnement** : PATH machine (HKLM) découvert amputé des entrées système
Windows — entrées restaurées côté utilisateur (HKCU) ; PowerShell de nouveau accessible
aux nouveaux processus.

## 2026-12-04 — Toilettage (2) : fragments, ontologie sectorielle, quasi-doublons

**Objet** : base + `public/sector_ontology.csv`

**Opération** (trois chantiers) :
1. **Fragments de parsing** : 8 fusions vers les fiches de base (Microsoft(13300),
   Bristol Myers Squibb (80), 5 variantes BlackRock (5/6/8/~8/1.92 %), BMW (autonomous
   driving stack) et 6 renommages propres (NeuroSense, Annapurna Labs, Bit Digital,
   Sistemi Informativi, ClickHouse, Livongo) — audit `exports/fragment_cleanup_audit.json`.
2. **Ontologie sectorielle** : les 30 labels hors vocabulaire (Communication ×31,
   AI Automation, Sport, Search, Meteo…) mappés vers les labels canoniques sur 59 fiches
   (règle Communication → ICT sauf redondance adtech) ; 27 alias ajoutés à
   `sector_ontology.csv` ; plus aucun label hors ontologie —
   audit `exports/ontology_cleanup_audit.json`.
3. **Quasi-doublons** : 52 fusions (suffixes AI/Inc./GmbH/produit : Harvey, Sierra,
   Cognition, Poolside, Helsing, SoundHound AI, Midjourney, DeepMind (Veo), Microsoft 365,
   Lenovo(PC), Zendesk AI…), survivant = fiche validée/la plus riche, noms canoniques,
   liens réaffectés ; 9 faux positifs conservés (Accent/Accenture/Accentize, Botify ≠
   Botify AI, Cohere ≠ Coherent, Darwin ≠ DarwinAI, Eviden ≠ Evidencio, Square/Square
   Enix/SQUAREMIND, Translate. ambigu) — audit `exports/neardup_merge_audit.json`.

`integrity_check` ok ; 0 mojibake ; 0 doublon strict ; `sector_domains` régénéré.

**État de la base** : 3 988 entreprises · 629 investisseurs.
**Sauvegardes** : `database_before_fragment_cleanup_20261204_2245.db`,
`database_before_neardup_merge_20261204_2249.db`.
**Commit** : voir historique du 2026-12-04.

## 2026-12-04 — Toilettage : fusion de 11 paires de doublons (variantes espaces/casse)

**Objet** : base

**Opération** :
- audit anti-doublons (clé nom sans espaces/casse) : 11 paires préexistantes fusionnées,
  survivant = fiche validée/la plus riche, trous comblés par le doublon, listes unionnées,
  liens `partnerships` (15) et historique des métriques réaffectés, doublon supprimé ;
- noms canoniques rétablis : Capgemini (ex « Cap Gemini »), Jina AI (ex « JinaAI »),
  DeepMind (ex « Deep Mind »), DeepMind (Veo), ElevenLabs, Black Forest Labs,
  Kodiak Robotics, PolyAI, Microsoft (Copilot), Microsoft (Teams),
  Nuance Communications (Microsoft) ;
- aucun lien doublonné ni auto-lien après réaffectation ; `sector_domains` régénéré (2) ;
  `integrity_check` ok ; 0 doublon espace/casse restant.

**État de la base** : 4 048 entreprises · 629 investisseurs.
**Sauvegarde / audit** : `database_backups/database_before_variant_dedup_20261204_2242.db`,
`exports/variant_dedup_audit.json`.
**Commit** : voir historique du 2026-12-04.

## 2026-12-04 — Import du lot AI_CRM_Network (35 éditeurs CRM/IA)

**Objet** : base

**Opération** :
- intégration de l'étude « AI CRM Network » (PDF + 3 CSV : 35 fiches très documentées,
  265 relations sourcées — filings SEC, dates de vérification) via le nouveau script
  rejouable `scripts/import_crm_network.py` (aperçu par défaut, `--apply`) ;
- **25 créations** (Freshworks, Zoho, Pipedrive, Klaviyo, Braze, monday.com, Odoo, Sage,
  Pegasystems, Creatio, SugarCRM, Sprinklr, ActiveCampaign, Brevo, Bitrix24, Efficy,
  SuperOffice, Insightly, Close, eGain, Act-On Software, LeadSquared, Vtiger,
  BUSINESSNEXT, Neocrm) avec secteur canonique (Sales/Customer Experience/Marketing/SaaS),
  pays, ville, année, description EN, financier en M$, `is_validated = 3` ;
- **10 compléments fill-only** (Salesforce, Oracle, SAP, Adobe, ServiceNow, Zendesk,
  HubSpot, Genesys, NiCE, Veeva Systems) : unions investisseurs/concurrents/partenariats
  issues des 265 edges, financiers manquants ; descriptions remplacées uniquement sur
  ServiceNow et HubSpot (<70 c, source primaire plus fiable) ;
- 4 points de capitalisation datés ajoutés à `enterprise_metrics_history` ;
- replay = 0 création / 0 mise à jour ; `sector_domains` régénéré (25) ;
  `integrity_check` ok ; 0 mojibake ; aucun doublon introduit.

**État de la base** : 4 059 entreprises · 629 investisseurs.
**Sauvegarde / audit** : `database_backups/database_before_crm_import_20261204_2238.db`,
`exports/crm_network_import_audit.json` ; source archivée
`complementIren/Archives_Iren/AI_CRM_Network.zip`.
**Commit** : voir historique du 2026-12-04.

## 2026-12-04 — Fusion des doublons « *2 » (convention owner) + éditions manuelles

**Objet** : base

**Opération** :
- nouvelle convention du propriétaire : une fiche dont le nom se termine par « 2 » est un
  doublon à fusionner dans l'originale, **les valeurs les plus fraîches étant prioritaires** ;
- **8 fusions appliquées** (Wiz2, Xiaomi 2, Spotify2, Leroy Merlin2, iProov2,
  Incode Technologies2, iniVation2, Shopify2 → fiches originales), champs frais reportés
  (7 à 9 par fiche), liens réaffectés sans doublon, fiches « 2 » supprimées ;
- commit incluant également les éditions manuelles du jour faites dans l'UI
  (source `unattributed` du change_log) ; `sector_domains` régénéré ;
- `integrity_check` ok ; 0 doublon « *2 » restant.

**État de la base** : 4 034 entreprises · 629 investisseurs.
**Sauvegarde / audit** : `database_backups/database_before_dup2_merge_20261204_2232.db`,
`exports/dup2_merge_audit.json`.
**Commit** : voir historique du 2026-12-04.

## 2026-12-04 — Complément « entreprises sans concurrents » (v2)

**Objet** : base

**Opération** :
- intégration du lot `enterprises_without_competitors_completed_v2.csv` (1 998 lignes,
  1 986 matchées, 12 inconnues ignorées) : **1 707 fiches enrichies** sans toucher au
  statut de validation ;
- descriptions : 85 remplies, **1 602 synthèses** en cas de conflit (fusion par phrases,
  texte existant conservé, apports non redondants ajoutés) ;
- listes fusionnées en union sans doublon (282 : concurrents, investisseurs, partenaires,
  acquisitions, participations) ; scalaires remplis si vides (279 : 88 années, 90 pays,
  101 secteurs) ; `sector_domains` régénéré (101) ;
- `integrity_check` ok ; 0 mojibake ; statuts inchangés (796 Validated, 0 partiel) ;
  source archivée dans `Archives_Iren/`.

**Sauvegarde / audit** : `database_backups/database_before_competitors_v2_20261204_0916.db`,
`exports/competitors_complement_v2_audit.json`.
**Commit** : voir historique du 2026-12-04.

## 2026-12-04 — Validation des 547 fiches partiellement validées

**Objet** : base

**Opération** :
- intégration du tableau de revue du propriétaire (`enterprises_completed_final.csv`,
  export des 547 fiches *Partially validated* complété) : **484 fiches mises à jour**
  (organization_type ×376, logo ×213, site web ×204, statut ×188, ville ×153,
  année ×134, pays ×81, secteur ×33, finances…), valeurs du propriétaire prioritaires,
  cases vides sans effet ;
- **547 fiches passées au statut Validated** (`is_validated=2`) — plus aucune fiche
  partiellement validée ;
- `sector_domains` régénéré (33) ; `integrity_check` ok ; 0 mojibake ; écritures tracées
  (`partial_validation_update`) ; source archivée dans `Archives_Iren/`.

**Sauvegarde / audit** : `database_backups/database_before_partial_validation_update_20261204_0857.db`,
`exports/partial_validation_update_audit.json`.
**Commit** : voir historique du 2026-12-04.

## 2026-12-04 — Migration des 131 fiches marquées Investor

**Objet** : base

**Opération** :
- migration des 131 fiches `organization_type='Investor'` : **92 insertions** et
  **39 fusions** (dont 7 forcées par renommage : Coatue→Coatue Management,
  Dragoneer→Dragoneer Investment Group, Meritech→Meritech Capital Partners,
  Plug and Play→Plug and Play Tech Center, T. Rowe Price→T. Rowe Price Associates,
  Temasek→Temasek Holdings, CICC→CICC Capital), 247 relations reprises en
  `participations` ;
- **correction d'un faux positif** : Ridgeline (plateforme fintech opérationnelle)
  restaurée dans `enterprises` et retirée de `investors` ;
- **qualification des 91 nouveaux** : `investor_type` (VC majoritaire, Growth Equity,
  Gestionnaire d'actifs, Family Office, Hedge Fund, Corporate VC — M12→Microsoft,
  Leaps→Bayer, Samsung NEXT, Wayra→Telefónica, Neva→Intesa —, Fondation Omidyar,
  Fonds public EIFO…), pays, descriptions FR, `is_validated=0` ; renommages de
  propreté (The Vanguard Group, Chimera, MedTech Innovator, Wayra) ;
- rejeu : 0 candidat ; `integrity_check` ok ; 0 mojibake ; table 100 % typée.

**État de la base** : 4 079 entreprises · 629 investisseurs.
**Sauvegarde / audit** : `database_backups/database_before_investor_migration_20261204_0825.db`,
`exports/investor_migration_audit.json`, `exports/investors_qualification_audit_2026-12-04.json`.
**Commit** : voir historique du 2026-12-04.

## 2026-12-04 — Détection des investisseurs parmi les fiches Not validated

**Objet** : base

**Opération** :
- détection des investisseurs parmi les 1 269 fiches `is_validated=0` par motifs dans le
  nom ET la description (venture capital, investment firm, family office, accelerator,
  portfolio companies, fonds souverain…) : 141 candidats, 10 exclusions après revue
  (startups opérationnelles aedifion/Birds.ai/Churned…, Custody Bank of Japan, WWF) ;
- **131 fiches marquées `organization_type='Investor'`** (117 nouvelles + 14 déjà marquées),
  tracées dans `change_log` (`flag_not_validated_investors`) ; liste de revue dans
  `exports/not_validated_investor_candidates.csv` ; migration à suivre sur validation.

**Commit** : voir historique du 2026-12-04.

## 2026-12-03 — Migration des fiches requalifiées Investor (salve 2)

**Objet** : base

**Opération** :
- migration des 32 fiches marquées `organization_type='Investor'` : **20 insertions**
  (Bezos Expeditions, Blackstone, BoxGroup, IVP, Jane Street, Janus Henderson, NEA,
  NFX, NFDG, Norges Bank, UPMC Enterprises, yabeo…) et **12 fusions** (Benchmark,
  BlackRock, Deutsche Bank, Felicis, Franklin Templeton, Frst, FundersClub,
  India Quotient, Renaissance Technologies, Xavier Niel, + Fidelity→FMR et
  Norwest→Norwest Venture Partners fusionnés de force), 45 relations reprises ;
- Blackstone (groupe) volontairement créé distinct de son véhicule
  `Blackstone Innovations Investments` ; renommage de propreté `NIBC Bank` ;
- qualification immédiate des 20 nouveaux : type, pays, `ownership` (JLL, UPMC,
  Blackstone pour NIBC), descriptions FR, `is_validated=0` ;
- rejeu : 0 candidat ; `integrity_check` ok ; table 100 % typée.

**État de la base** : 4 257 entreprises · 538 investisseurs.
**Sauvegarde / audit** : `database_backups/database_before_investor_migration_20261203_1505.db`,
`exports/investor_migration_audit.json`, `exports/investors_qualification_audit_2026-12-03c.json`.
**Commit** : voir historique du 2026-12-03.

## 2026-12-03 — Migration des fiches requalifiées Investor (salve manuelle)

**Objet** : base

**Opération** :
- migration des 13 fiches marquées `organization_type='Investor'` par le propriétaire :
  **6 insertions** (Generali France, Greenoaks, SIG China, SVCI, Steve Chen, Stripes) et
  **7 fusions** (Berkshire Hathaway, GIM Marcel Dassault, General Atlantic, Goldman Sachs,
  HongShan, + Greylock et State Street fusionnés de force sur Greylock Partners et
  State Street Corporation via renommage préalable), 30 relations reprises en
  `participations` ;
- qualification immédiate des 6 nouveaux : `investor_type`, pays, `ownership`
  (SIG China → Susquehanna), descriptions FR, `is_validated=0` ;
- rejeu : 0 candidat ; `integrity_check` ok ; 0 mojibake ; table investors 100 % typée.

**État de la base** : 4 310 entreprises · 518 investisseurs.
**Sauvegarde / audit** : `database_backups/database_before_investor_migration_20261203_1124.db`,
`exports/investor_migration_audit.json`, `exports/investors_qualification_audit_2026-12-03b.json`.
**Commit** : voir historique du 2026-12-03.


## 2026-12-03 — Import du lot ISE Final Database (défense & aérospatial)

**Objet** : base

**Opération** :
- import du lot ISE Final Database (`ISE Final Database.csv`, 43 entreprises réelles sur
  999 lignes — le reste étant des lignes vides d'export) via le nouveau script rejouable
  `scripts/import_ise_final_database.py` (parsing `~$472B`→USD M, dates annotées, alias
  forcés `Palantir Technologies`→Palantir et `Saab AB`→Saab) ;
- **29 créations** (GE Aerospace, RTX, Rolls-Royce, General Dynamics, BAE Systems,
  L3Harris, Elbit, Aselsan, HAL, Hanwha Aerospace, Kongsberg, Leidos, Embraer, Hensoldt,
  Naval Group, KNDS…) avec descriptions anglaises, données financières, partenaires,
  `is_validated=3`, secteur laissé vide (à rapprocher de l'ontologie) ;
- **14 fill-updates** (Palantir, Saab, Boeing, Lockheed Martin, Airbus, Thales, Safran,
  Northrop…) : villes, résultats nets, partenariats, caps manquantes ;
- rejeu : 0/0 ; `integrity_check` ok ; 0 mojibake ;
- **qualification sectorielle** des 29 créations dans la foulée : labels canoniques de
  l'ontologie (Defence, Aerospace, Naval, Drone & UAV, IT & Security, Industrial &
  Manufacturing, R&D…), max 5 par fiche, vérifiés contre `sector_ontology.csv` ;
  `sector_domains` régénéré (29 fiches), tracé dans `change_log`
  (`ise_defense_sector_qualification`).

**État de la base** : 4 372 entreprises.
**Audit** : `exports/ise_final_database_import_audit.json`.
**Commit** : voir historique du 2026-12-03.

## 2026-12-03 — Import du lot ISE PharmaTech (30 entreprises)

**Objet** : base

**Opération** :
- import du lot de recherche ISE PharmaTech (`ISE_bdd_PharmaTech_30_entreprises.csv`,
  CSV point-virgule FR, montants en Md$ convertis en M$, note PDF jointe) via le nouveau
  script rejouable `scripts/import_pharmatech_ise.py` ;
- **22 créations** (Veeva, Danaher, QIAGEN, Sartorius, Lonza, Certara, Clarivate, ICON,
  Medpace, Evotec, Eurofins…) avec descriptions anglaises curées, secteurs canoniques,
  cap/CA/résultat, villes, investisseurs/concurrents/partenaires, `is_validated=3` ;
- **8 fill-updates** sur fiches existantes (Thermo Fisher, Illumina, IQVIA, Phreesia,
  Doximity, Dassault Systèmes, Schrödinger, Tempus AI) ;
- `sector_domains` régénéré (22 fiches) ; rejeu : 0/0 ; `integrity_check` ok ;
  sources (CSV + PDF) archivées dans `Archives_Iren/` avec fallback vérifié.

**État de la base** : 4 343 entreprises.
**Audit** : `exports/pharmatech_ise_import_audit.json`.
**Commit** : voir historique du 2026-12-03.

## 2026-12-03 — Import du complément Gemini, lot 3

**Objet** : base

**Opération** :
- import du troisième CSV Gemini (`gemini-code-1796290345679.txt`, 250 lignes) via
  `scripts/import_gemini_complement.py --file` ;
- **242 entreprises enrichies** (239 descriptions, 240 années, 239 pays, 240 listes de
  concurrents, 233 listes d'investisseurs, 192 CA, 117 levées, 117 valorisations) ;
- 7 noms inconnus rapportés sans création (Rubrik, Zoho, Seiko Epson, Woebot…) ;
- rejeu : 0 ; `integrity_check` ok ; 0 mojibake ; source archivée ;
- export de revue régénéré : il reste **361 fiches sans description** (600 → 361).

**Audit** : `exports/gemini_complement_import_audit_1796290345679.json`.
**Commit** : voir historique du 2026-12-03.

## 2026-12-03 — Import du complément Gemini, lot 2

**Objet** : base

**Opération** :
- import du second CSV Gemini (`gemini-code-1796289528747.txt`, 333 lignes) via
  `scripts/import_gemini_complement.py` généralisé (option `--file`, audit nommé par lot) ;
- **321 entreprises enrichies** (318 années, 316 pays, 315 listes de concurrents,
  313 descriptions, 303 listes d'investisseurs, 203 CA, 160 levées, 134 valorisations) ;
- 12 noms inconnus rapportés sans création (HP Inc., Hyundai, Moody's, Lambda…) ;
- rejeu : 0 ; `integrity_check` ok ; 0 mojibake ;
- export de revue régénéré : il reste **600 fiches sans description** (913 → 600).

**Audit** : `exports/gemini_complement_import_audit_1796289528747.json`.
**Commit** : voir historique du 2026-12-03.

## 2026-12-03 — Import du complément Gemini (fiches sans description)

**Objet** : base

**Opération** :
- import du CSV généré par Gemini (`gemini-code-1796288731050.txt`, 377 lignes) documentant
  les fiches de l'export de revue, via le nouveau script rejouable
  `scripts/import_gemini_complement.py` (aperçu → `--apply`, remplissage des champs vides
  uniquement, **aucune création**) ;
- **354 entreprises enrichies** : 351 descriptions, 351 années de création,
  351 listes de concurrents, 348 pays, 327 listes d'investisseurs, 240 chiffres d'affaires,
  199 levées de fonds, 181 valorisations ;
- 1 ligne ignorée (Alchemist Accelerator, déjà dans `investors`), 20 noms inconnus de la
  base rapportés dans l'audit sans création (Cadence, Citigroup, Carl Zeiss, DJI…) ;
- rejeu : 0 fill-update ; `integrity_check` ok ; 0 mojibake ; source archivée dans
  `complementIren/Archives_Iren/` (fallback vérifié) ;
- export de revue régénéré : il reste **913 fiches sans description** (1 264 → 913).

**Sauvegarde / audit** : `database_backups/database_before_gemini_complement_20261203_1009.db`,
`exports/gemini_complement_import_audit.json`.
**Commit** : voir historique du 2026-12-03.

## 2026-12-03 — Qualification des 77 nouveaux investisseurs

**Objet** : base

**Opération** :
- qualification complète des 77 investisseurs issus du tri du matin : `investor_type`
  (taxonomie §2.2), pays lorsqu'il est notoire (70/77 ; 7 laissés NULL par prudence),
  `ownership` pour les bras de groupes (a16z, Blackstone, Burda, OMERS, SoftBank, SEEK,
  Point72, Northwell, University of California), descriptions factuelles en français
  (≥ 70 caractères), `is_validated = 0` ;
- renommages de propreté : `Carma Fund`, `Energy Impact Partners`,
  `Golden Angels Investors`, `Scott Johnston` ;
- **fusion** du doublon `Morgan Stanley Investment` (#489) → `Morgan Stanley Investment
  Management` (#103), participations concaténées ;
- contrôles : 0 investisseur sans type, 0 mojibake, `integrity_check` ok.
- README : ajout d'un encart d'avertissement « base en construction » (admonition ⚠️).

**État de la base** : 4 321 entreprises · 512 investisseurs (100 % typés).
**Audit** : `exports/investors_qualification_audit_2026-12-03.json`.
**Commit** : voir historique du 2026-12-03.

## 2026-12-03 — Tri investisseurs de la liste « sans description »

**Objet** : base

**Opération** :
- export de revue `exports/enterprises_missing_description.csv` (1 366 fiches sans
  description), puis tri de cette liste :
- **migration de 93 fiches vers `investors`** (fonds, VC, angels, holdings
  d'investissement) via `scripts/migrate_investors_from_enterprises.js --ids` :
  77 insertions, 16 fusions avec des investisseurs existants (dont 2 doublons Ark renommés
  pour forcer la fusion), 127 relations reprises en `participations` ;
- **2 fusions de doublons** vers les entreprises canoniques : `Scale AI (10B+ investment)`
  → Scale AI (#86), `Tencent Holdings` → Tencent (#2123) ;
- **7 suppressions de fragments non-entités** (ex. `angel investor`,
  `government guidance funds`, débris de phrases) avec leurs liens ;
- WWF et Meta Marketing Partners examinés et volontairement laissés dans `enterprises` ;
- rejeu de l'aperçu : 0 candidat restant ; `PRAGMA integrity_check` : ok ;
- les 77 nouveaux investisseurs ont `investor_type` NULL → **à qualifier** (prochain lot).

**État de la base** : 4 321 entreprises · 513 investisseurs.
**Sauvegarde / audit** : `database_backups/database_before_investor_sort_20261203_0942.db`,
`exports/investor_migration_audit.json`.
**Commit** : voir historique du 2026-12-03.


Compléments de traçabilité :
- table `change_log` en base : journal automatique champ par champ des écritures sur `enterprises` ;
- audits détaillés par lot sous `exports/` ;
- journal historique des imports complementIren (nov.–déc. 2026) :
  [`complementIren/Archives_Iren/JOURNAL_IMPORT_2026-12-01.md`](complementIren/Archives_Iren/JOURNAL_IMPORT_2026-12-01.md).

Format d'une entrée :

```markdown
## AAAA-MM-JJ — Titre court
**Objet** : base | notebook | les deux
**Opération** : description concise (script utilisé, volumes, décisions notables)
**Sauvegarde / audit** : fichier(s)
**Commit** : hash
```

---

## 2026-12-02 — Relance de l'analyse concurrentielle et actualisation de la carte

**Objet** : notebook (`analyses/competition_analysis.ipynb`)

**Opération** :
- réexécution complète du notebook sur la base actualisée (4 423 entreprises) : matrice
  dirigée 521 entreprises × 1 589 compétiteurs, 84 communautés Louvain ;
- deux corrections de robustesse apportées au notebook (cellule d'étiquetage des
  communautés) : les labels de secours dupliqués sont rendus uniques par suffixe en
  chiffres romains, et la palette de couleurs boucle si le nombre de communautés dépasse
  le nombre de couleurs discrètes ; cellule markdown explicative mise à jour ;
- **fusion douce des micro-communautés** : les communautés de moins de 5 acteurs sont
  absorbées itérativement par la communauté au centroïde 2D le plus proche
  (84 → 59 communautés, toutes ≥ 5 acteurs), méthode tracée dans `community_method`
  (`+soft_merge(min_size=5)`) ;
- exports régénérés (`competition_map_2d_voronoi.png/html`, cartes k-means, CSV d'audit) ;
- image d'en-tête du `README.md` actualisée (cache-buster `?v=20261202`).

**Environnement** : plotly 6.9.0, kaleido 1.3.0 et statsmodels installés dans le venv ;
exécution via nbclient sur le kernel `reseaux-acteurs-venv`.

**Commit** : voir historique du 2026-12-02.

## 2026-12-02 — Skills spécialisés, notebooks numérotés, modules auxiliaires rangés

**Objet** : organisation du dépôt, gouvernance

**Opération** :
- le skill monolithique `database-completion` est divisé en **7 skills spécialisés** par
  opération (`data-import`, `source-arbitration`, `sector-ontology`, `investor-management`,
  `traceability`, `validation-publication`, `notebook-analyses`) ; `database-completion`
  devient un hub court : invariants transverses + table de routage ;
- notebooks renommés avec un préfixe d'ordre d'exécution recommandé (`01_statistiques…` →
  `08_investor_network_map`), références croisées et READMEs mis à jour ;
- codes Python auxiliaires déplacés : `country_palette.py` → `analyses/utils/` (import
  ajusté dans le notebook 01), `deduplicate_enterprises.py` et `sync_wikipedia_companies.py`
  → `scripts/` (documentés dans `scripts/README.md`).

**Commit** : voir historique du 2026-12-02.

## 2026-12-02 — Lisibilité de la carte Voronoi et dossier images/

**Objet** : notebook (`competition_analysis.ipynb`), organisation du dépôt

**Opération** :
- carte Voronoi : seuls les 3 premiers acteurs de chaque communauté (ranking score) sont
  étiquetés (177/521), les autres deviennent des points discrets colorés par zone ;
  labels de communautés renforcés (Arial Black, 14-21 pt, teinte foncée assortie) ;
  palette de fond éclaircie et saturée dérivée de la palette terrain existante ; police des labels de communautés ramenée en graisse normale (Inter) pour une lecture plus légère ;
- réorganisation : toutes les images générées déménagent de `analyses/exports/images/`
  vers **`analyses/images/`** ; chemins mis à jour dans les 6 notebooks concernés,
  `\\graphicspath` du Beamer (recompilé, OK), README racine (image d'en-tête) et
  `analyses/README.md`. Le README général reste à la racine.

**Commit** : voir historique du 2026-12-02.

## 2026-12-02 — Re-curation des labels de communautés et dossier latex/

**Objet** : notebook (`competition_analysis.ipynb`), organisation du dépôt

**Opération** :
- re-curation complète des 59 communautés de la carte concurrentielle : nouvelles signatures
  d'appartenance exactes et labels analytiques anglais uniques (Hyperscalers, AI Hardware
  Ecosystem, Humanoid and Embodied Robotics, Brain-Computer Interfaces, Japanese/Korean/
  European Gaming Publishers, Autonomous Driving…) — 59/59 en `curated_exact_membership`,
  cartes et exports régénérés ;
- réorganisation : les livrables LaTeX/PDF sont isolés dans `analyses/latex/`
  (`investor_network_beamer.tex/.pdf` + `assets/`), `\\graphicspath` ajusté vers
  `../exports/images/`, recompilation vérifiée (2 passes pdflatex, 12 pages) ;
  `analyses/README.md` mis à jour.

**Commit** : voir historique du 2026-12-02.

## 2026-12-02 — Consolidation du projet

**Objet** : base, notebooks, documentation

**Opération** :
- mise à jour de la documentation : skill `database-completion` (règles `change_log`,
  venture/capital → investors, archivage `Archives_Iren`, exception descriptions FR des
  investisseurs), `README.md` (traçabilité, mises à jour déc. 2026), `analyses/README.md`
  (notebook réseau investisseurs + Beamer, règle de rédaction des notebooks),
  `scripts/README.md` (nouveaux scripts d'import et de complétion) ;
- création du présent journal pérenne ;
- purge des fichiers accessoires (audits obsolètes `google_entity_replacement_audit[_v2].csv`,
  snapshot `entreprises_sans_description.csv`), archivage de `investor_complete.csv` dans
  `complementIren/Archives_Iren/`, `.gitignore` enrichi (auxiliaires LaTeX, fichiers temporaires) ;
- vérification de cohérence scripts ↔ base ↔ notebooks :
  - 6 scripts Python et 15 scripts Node compilent sans erreur ;
  - `PRAGMA integrity_check` : ok ; aucun mojibake ; aucun doublon investisseur ;
  - rejeu des aperçus : `import_complement_iren` 0 création (2 fill résiduels = champs vidés
    manuellement, non réappliqués), `import_europe_ai_infographic` 0/0,
    `migrate_investors_from_enterprises` 0 candidat, `backfill_sector_domains` 0 à mettre à jour ;
  - requêtes SQL des notebooks conformes au schéma (seuls faux positifs : CTE `base`) ;
- **fusion du doublon `meta` (id 19, stub) → `Meta` (id 1668)** : champ `participation`
  (Scale AI) reporté, 2 partnerships réaffectés, stub supprimé — tracé dans `change_log`
  (source `consolidation_meta_merge`), sauvegarde `database_before_meta_merge_2026-12-02.db`.

**Point ouvert** : 27 labels sectoriels hors ontologie (ex. `Communication` ×28, `Sport` ×4,
`AI Automation` ×7) hérités d'imports antérieurs — à rapprocher de `public/sector_ontology.csv`
lors d'un prochain chantier éditorial (liste affichée par `backfill_sector_domains.js`).

**État de la base** : 4 423 entreprises · 436 investisseurs · `change_log` ~2 060 lignes.

**Commit** : voir historique du 2026-12-02.

## 2026-12-01 → 2026-12-02 — Rappel des opérations antérieures

Sept lots d'imports (aviation IA, jeux vidéo, BI, neurosciences, GEO, photonique, robotique,
data annotation, infographie Europe IA, ~+380 entreprises), installation du `change_log`
(triggers SQLite), migrations des investisseurs vers la table `investors` (443 → 436 après
fusions), complétion intégrale des investisseurs (types, pays, descriptions, AUM), notebook
`investor_network_map.ipynb` et présentation Beamer. Détail complet :
[`complementIren/Archives_Iren/JOURNAL_IMPORT_2026-12-01.md`](complementIren/Archives_Iren/JOURNAL_IMPORT_2026-12-01.md).
