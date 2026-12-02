# Journal des opérations — Import complementIren

**Date :** 2026-12-01
**Opérateur :** import automatisé (`scripts/import_complement_iren.py`), supervision Copilot
**Sauvegarde préalable :** `database_backups/database_2026-12-01_before_complementIren.db`
**Audit détaillé :** `exports/complement_iren_import_audit.json`
**Journal en base :** table `change_log` (143 lignes attribuées à cet import)

---

## 1. Sources

| Fichier | Lignes | Domaine | Langue | Particularités |
|---|---:|---|---|---|
| `ISE_Licia_Shi.csv` | 17 | IA pour l'aéronautique (maintenance prédictive, opérations aériennes, avionique autonome) | EN | Schéma déjà aligné sur `enterprises`, secteurs déjà canoniques, sources primaires citées |
| `Video_Game_Publishers_Key_Players_guerreau.csv` | 36 | Éditeurs de jeux vidéo mondiaux | EN | Séparateur `;`, finances en texte narratif (parsées/curées en USD M) |
| `acteurs_business_intelligence_ (1).csv` | 32 | Acteurs de la Business Intelligence | FR | Contenu intégralement traduit en anglais pour la base, finances converties (€→$ ×1,13) |

Fiabilité estimée : 0,60–0,80 (batches de recherche étudiante citant des sources primaires ; faits datés 2025–2026).

## 2. Résultat global

| Opération | Nombre |
|---|---:|
| Créations (`is_validated = 3`) | **75** |
| Fiches existantes enrichies (champs vides remplis) | **10** |
| Remplacements justifiés (champ par champ) | **14** |
| Ambiguïtés non résolues | 0 |
| `enterprises` avant → après | 4417 → **4492** |

Rejeu de l'aperçu après application : **0 création, 0 mise à jour** (import idempotent vérifié).

## 3. Correspondances avec des fiches existantes

| Source | Fiche existante | Traitement |
|---|---|---|
| Odysight.ai (ISE) | #196 `Odysight.ai` | Remplissage : année, ville, finances, statut, listes |
| Donecle (ISE) | #2086 `DONECLE` | Renommage canonique → `Donecle`, description stub remplacée, secteurs enrichis |
| NetEase (VG) | #3033 `NetEase` | Capitalisation remplie ; CA et résultat FY2025 remplacés (plus récents) |
| Amplitude (BI) | #2212 `Amplitude` | Finances 2025/2026 remplacées (plus récentes) ; `organization_type` corrigé (cotée Nasdaq depuis 2021) |
| Mixpanel (BI) | #2468 `Mixpanel` | Enrichissement complet, description stub remplacée |
| Alteryx (BI) | #2208 `Alterx` | **Correction de typo d'import** → `Alteryx`, enrichissement complet |
| IBM (BI) | #15 `IBM` | Résultat net 2025 rempli uniquement (fiche déjà complète) |
| SAP (BI) | #1739 `SAP` | Enrichissement complet (pays, ville, année, finances, listes) |
| Dataiku (BI) | #16 `Dataiku` | Ville remplie ; `funds_raised` 600 → 833 (cumul série F, plus complet) |
| Celonis (BI) | #223 `Celonis` | Partenariats remplis uniquement (fiche déjà complète) |

## 4. Décisions éditoriales notables

- **Sony Interactive Entertainment** créée comme entité opérationnelle distincte de la fiche stub `Sony` (#2135), conformément à `conventions.md` (entités opérationnelles vs corporate).
- **Noms canoniques** : `NCSoft` (renommée NC en 2026, noté en description), `Pullup Entertainment`, `Everplay Group`, `Roblox`, `Kadokawa`, `Konami`, `Bandai Namco`, `Square Enix`, `Sega Sammy`, `Koei Tecmo`, `Merlin Labs` (évite la collision avec Leroy Merlin), `Strategy (ex-MicroStrategy)`, `Zoho Corporation`, `Cloud Software Group`, `Yellowfin`.
- **Capitalisation** : capitalisation boursière pour les cotées ; dernière valorisation connue pour les non-cotées (pratique existante du repo : Dataiku, Celonis). Cas notés : EA (55 000 = valeur du LBO 2026), Supercell (10 200 = valorisation 2016, ancienne), Nacon (9 = cotation d'août 2026, en redressement judiciaire).
- **`funds_raised` laissé NULL pour les éditeurs de jeux vidéo** : la source décrit des IPO/augmentations ponctuelles, pas des cumuls fiables.
- **Valeurs écartées (non fiables)** : profit Qlik « 22,6 k€ », profit GoodData « 19,2 K € », CA Pyramid Analytics et Hex (« fiabilité faible » dans la source), tous laissés NULL.
- **Sites web non fournis par les sources VG/BI** : laissés NULL (pas d'inférence).
- **Statuts** : `Acquired` pour Daedalean (Destinus, 2026), Yellowfin (Idera, 2022), Grow.com (Epicor, 2022), Datapine (RIB Software, année inconnue → `end_year` NULL).
- Fiches avec `is_validated` préexistant conservé (IBM #15 : 2 ; Alteryx #2208 : 1) ; toutes les créations à 3.

## 5. Infrastructure de journalisation ajoutée (`change_log`)

À la demande de l'utilisateur, la base conserve désormais un historique des modifications :

- **`change_log`** : 1 ligne par création, par champ modifié, par suppression — avec `source`, `description` (justification), `created_at`.
- **`change_log_context`** : table de contexte (1 ligne) que les scripts remplissent avant d'écrire pour attribuer leurs modifications.
- **Triggers** `AFTER INSERT / UPDATE / DELETE` sur `enterprises` : **toute modification future, y compris manuelle, est journalisée** (source `unattributed` si le contexte n'est pas renseigné). Champs techniques/dérivés non suivis : `logo_url`, `sector_domains`, `created_at`, `updated_at`.
- Installation/réinstallation idempotente : `python scripts/setup_change_log.py`.

Répartition des 143 lignes de cet import : 75 `create`, 68 `update` (54 remplissages + 14 remplacements justifiés), attribuées fichier par fichier.

## 6. Validations effectuées

- `PRAGMA integrity_check` : **ok**
- Comptage : 4417 → 4492 (+75, conforme à l'aperçu)
- Aucun label sectoriel hors ontologie (`public/sector_ontology.csv`) sur les fiches touchées
- Aucun artefact d'encodage (`Ã`, `â€™`, `�`) sur les fiches créées
- `sector_domains` régénéré via `node scripts/backfill_sector_domains.js --apply` (77 fiches) ; les 2 fiches restantes sans domaine (`ALFA AI`/« Sport », `Datasnipper`/« Audit ») sont **antérieures à cet import**
- Rejeu de l'import : zéro nouvelle opération (idempotence)

## 7. Points en attente / à suivre

- `database.db` comportait des modifications non commitées **avant** cet import (constat `git status` initial) ; elles sont incluses dans le commit.
- ~~Étapes recommandées après import (cf. `scripts/README.md`) non exécutées ici : `normalize_all_entity_lists.js`~~ → **exécuté, voir §8**.
- La description d'Amplitude (#2212) contient du texte français hérité d'un ancien import ; ville en base « Palo Alto » vs « San Francisco » selon la source BI — non modifiée (fiche `is_validated = 1`), à arbitrer.
- Fiche stub `Sony` (#2135) toujours minimale ; fiche `Zoho recruit` (#3634) pourrait être rattachée à `Zoho Corporation`.
- Fiche `Llama` (#2421, stub) : les conventions (§1.4) prévoient un remappage vers `MetaAI` — fusion à arbitrer.

## 8. Addendum (même jour) — Normalisation des listes d'entités

Exécution de `node scripts/normalize_all_entity_lists.js` demandée par l'utilisateur.

**Correctifs préalables** (l'aperçu a révélé que la carte canonique du script était détournée par des fiches parasites) :

- Sauvegarde : `database_backups/database_2026-12-01_before_entity_normalization.db`
- **Suppression** du doublon vide `INtel(88%)` (#3376, aucune donnée, jamais validé) qui, par ordre binaire, prenait la place de `Intel` (#1619) : sans ce correctif, la normalisation aurait réécrit tous les « Intel » corrects en « INtel ». Sa seule référence `partnerships` (#1281, Mobileye–Investor) a été rebranchée sur `Intel` #1619.
- **Renommage** du stub `LLama` (#2421) → `Llama` (correction de casse ; fusion vers `MetaAI` à arbitrer).
- Audit systématique des 107 clés canoniques partagées : seuls 3 conflits de casse existaient (`intel`, `meta`, `deepmind`) ; les deux derniers avaient déjà le bon gagnant.

**Application** : 186 fiches modifiées (casse et espaces des noms dans `main_investors`, `main_competitors`, `strategic_partnerships`, `main_acquisitions`, `participation` : `NVIDIA`→`Nvidia`, `INtel`→`Intel`, `Deepmind`→`DeepMind`, `Z.ai`→`Z.AI`, `H company`→`H Company`, etc.). Rejeu : 0 fiche à modifier (idempotent). `PRAGMA integrity_check` : ok.

**Journalisation** : les 222 changements de champs + la suppression et le renommage sont tracés dans `change_log` (source `scripts/normalize_all_entity_lists.js` via la table de contexte, et `manual curation (Copilot session 2026-12-01)` pour les correctifs) — première validation grandeur nature du mécanisme de triggers, y compris pour un script Node non instrumenté.

## 9. Addendum (même jour) — Lot 2 : IA × neurosciences / psychologie

Nouveau fichier déposé par l'utilisateur : `companies_ai_neuroscience_psychology.csv` (39 lignes, anglais, finances déjà numériques en USD M). Les trois CSV du premier lot ont été archivés dans `Archives_Iren/` (le script gère désormais ce repli, l'import reste rejouable).

| Opération | Nombre |
|---|---:|
| Créations (`is_validated = 3`) | **38** |
| Enrichissement | **1** (`Ellipsis Health` #2928 : capitalisation, CA, statut, listes — `funds_raised` existant 75 conservé face aux 31 de la source) |
| `enterprises` | 4491 → **4529** |

Périmètre : interfaces cerveau-machine (Neuralink, Synchron, Paradromics, NeuroPace…), EEG/neuro-imagerie (Kernel, Emotiv, Bitbrain…), biomarqueurs cognitifs et vocaux (Beacon Biosignals, Kintsugi, Canary Speech…), santé mentale IA (Woebot Health, Wysa, Lyra Health, Spring Health, Headspace…), thérapies numériques (Akili Interactive, Click Therapeutics…).

Décisions : `Science Corp` → nom canonique `Science Corporation` ; cotées en Bourse d'après la source : NeuroPace, Alto Neuroscience, Talkspace ; secteurs curés sur l'ontologie (MedTech, HealthTech, Hardware, Voice & Audio AI, Digital Twins…). Sauvegarde préalable : `database_backups/database_2026-12-01_before_neuro_batch.db`.

Validations : rejeu 0 opération (124 skips), `PRAGMA integrity_check` ok, 0 mojibake, 0 label hors ontologie, `sector_domains` régénéré (38 fiches), listes normalisées (1 fiche). `change_log` : 412 lignes au total, lot attribué à `companies_ai_neuroscience_psychology.csv`.

## 10. Addendum (même jour) — Lots 3 à 6 : GEO, photonique, robotique, données d'annotation

Quatre nouvelles sources déposées par l'utilisateur et importées après son accord (options : fusion des deux fichiers robotique, feuilles d'analyse Excel ignorées, fusion des doublons pré-existants). Les re-dépôts d'`ISE_Licia_Shi.csv`, `Video_Game_Publishers_Key_Players.csv` et `acteurs_business_intelligence_ (1).csv` sont **identiques octet pour octet aux archives** (hash SHA-256) et n'ont pas été retraités.

| Source | Entités | Créations | Enrichies | Particularités |
|---|---:|---:|---:|---|
| `GEO_market VF - Jiahe et Robinson.csv` | 37 | 28 | 9 | Marché GEO/SEO IA ; secteurs dérivés d'`apriori_segment` ; colonnes `notable_customers`/`sources`/`confidence_notes` non importées (pas de champ cible) |
| `Database_Photonics_Interconnect_Beroud_Faroux_Marcilhacy.csv` | 35 | 29 | 6 | Interconnexions photoniques data-center ; tous cotés (cap au 6 oct 2026) |
| `robotics-companies-corrected.csv` (canonique) + `Robotic_Arms_Key_Players.csv` (complément, cp1252) | 43 après dédoublonnage | 37 | 6 | 6 variantes mappées (Yaskawa/Motoman, OMRON, SIASUN, DENSO WAVE, Mitsubishi FA, HD Hyundai) ; cap/CA **groupe** retirés des fiches divisions (ABB Robotics, Kawasaki Robotics, Epson Robots, OMRON Robotics, Yamaha Motor Robotics → `Subsidiary`) ; valeurs incohérentes écartées (profit Universal Robots 554 > CA 293 ; profit DENSO WAVE = net groupe) |
| `ai_data_companies_comparison.xlsx` (feuilles « My DB » + « Main actors ») | 65 | 42 | 23 | Données d'annotation IA ; secteurs dérivés de la feuille « Segments and tiers » ; feuilles d'analyse non importées ; licensors de contenu classés Media & Entertainment + Data |

**Fusions de doublons pré-existants** (sauvegarde `database_2026-12-01_before_lot3_merges.db`) :
- `Marvell` #2450 (stub) → `Marvell Technology` #1644 ; partnerships rebranchées (1) et dédupliquées (1)
- `Huggingface` #2153 (stub) → `Hugging Face` #7 (+ VLLM ajouté aux concurrents) ; partnerships rebranchées (1) et dédupliquées (1)

**Corrections de casse canonique** : `Fanuc`→`FANUC`, `SE ranking`→`SE Ranking`, `similarweb`→`Similarweb`, `Cloudfactory`→`CloudFactory`, `Superannotate`→`SuperAnnotate`, `Telus digital`→`TELUS Digital`, `Tower semiconductor`→`Tower Semiconductor`.

**Assainissement** : bug `'NA (listed)'`→`'NA'` corrigé dans `clean_list` ; purge générale des placeholders `NA`/`N/A`/`N/D` → NULL sur les colonnes texte (112 valeurs, dont 22 `organization_type` antérieurs à ces imports).

Résultat : `enterprises` 4527 → **4663** (+136 créations, 44 enrichissements, 7 renommages). Rejeu : 0 opération sur 304 lignes sources (idempotent). `PRAGMA integrity_check` ok, 0 mojibake, 0 label hors ontologie, `sector_domains` régénéré (143 fiches), listes normalisées (15 fiches). `change_log` : 1003 lignes.

À suivre : fiches division vs groupe (`Mitsubishi Electric` #3277 groupe conservé tel quel, division `Mitsubishi Electric FA` créée) ; les re-dépôts dupliqués à la racine de `complementIren/` peuvent être supprimés ou archivés.

## 11. 2026-12-02 — Infographie « L'Europe a tous les atouts pour réussir en matière d'IA ! »

Source : image `complementIren/ai europe macron HYesKdtWsAArMwy.jpg`, transcrite manuellement en
`complementIren/europe_ai_atouts_infographie.csv` (247 mentions, 216 entités uniques, 12 catégories,
pays déduits des drapeaux). Noms déformés par la compression corrigés : `Tethris`→`TEHTRIS`,
`deepest`→`deepset`, `Aurazeo`→`Eurazeo`, `Sopa Steria`→`Sopra Steria`, `Embedi`→`Embedl` ;
noms anglais canoniques pour `BEI`→`European Investment Bank`, `EIF`→`European Investment Fund`,
`Commission européenne`→`European Commission`, `Max Planck`→`Max Planck Society`.

Import via `scripts/import_europe_ai_infographic.py` (aperçu → `--apply`), sauvegarde
`database_2026-12-02_before_europe_infographic.db` :

| Résultat | Nombre |
|---|---:|
| Déjà en base (non modifiées) | 76 |
| Créations `enterprises` (`is_validated = 3`) | **128** |
| Créations `investors` (conventions §1.2 : les fonds vont dans `investors`, pas `enterprises`) | **12** |
| `enterprises` | 4663 → **4791** ; `investors` 202 → **214** |

Les créations portent : secteurs ontologie mappés depuis la catégorie de l'image (+ surcharges par
entité), pays du drapeau, `organization_type = Academic` pour les 20 institutions de recherche,
description de provenance factuelle. Pas de description métier ni de finances (la source n'en
fournit pas) — fiches stubs à enrichir.

Validations : rejeu 0 création (216 présents), `PRAGMA integrity_check` ok, 0 mojibake,
0 label hors ontologie, `sector_domains` régénéré (128 fiches). `change_log` : 1131 lignes
(créations `enterprises` attribuées ; la table `investors` n'est pas couverte par les triggers,
ses 12 créations sont tracées ici et dans le script).

Note : `Eurazeo` existe à la fois dans `enterprises` et `investors` (#53) — doublon inter-tables
pré-existant à arbitrer (candidat : `migrate_investors_from_enterprises.js`).

## 12. 2026-12-02 (après-midi) — Modifications manuelles et migration des investisseurs

La table `change_log` a enregistré les modifications manuelles de l'utilisateur (source
`unattributed`) : **34 suppressions** de fiches parasites (fragments de listes : `Alphabet(13000)`,
`87 %)`, `Google Cloud(BigQuery)`…) et **135 mises à jour** (validations `is_validated`,
marquages `organization_type = Investor`).

Migration demandée des fiches marquées `Investor` vers la table `investors`, via
`scripts/migrate_investors_from_enterprises.js` (sauvegarde
`database_2026-12-02_before_investor_migration.db`, audit `exports/investor_migration_audit.json`) :

- **8 insertions** : Alumni Ventures, CerraCap Ventures, China Prosperity Capital,
  Crane Venture Partners, Globant Ventures (Corporate VC, ownership Globant), Lumos Capital Group,
  Madrona Venture Group, Menlo Ventures — citations `main_investors`/partnerships reportées en
  `participations`, `investor_type` qualifié ensuite (taxonomie §2.2).
- **5 fusions** vers des investisseurs existants : les **3 doublons Google Ventures**
  (`Google Ventures` #3176, `GV` #4313, `GV (Google Ventures)` #4363) → `GV (Google Ventures)` #63
  (Corporate VC, ownership Alphabet) ; `Fidelity Investments` #2334 → `Fidelity Management &
  Research (FMR)` #169 (Fonds de pension) ; `Mark Zuckerberg (13.68%)` #3748 → `Mark Zuckerberg`
  #96 (Investisseur individuel).
- **26 partnerships** redondantes converties en participations puis supprimées.
- **Exclusion** : `Groupe Kingfisher` #2358 (stub « concurrent de ManoMano », distributeur
  opérationnel) — marquage `Investor` antérieur aux triggers, retiré (conventions §1.2).

Résultat : `enterprises` 4744 (dont −13 migrées, −34 suppressions manuelles), `investors` 214 → **222**,
0 fiche `organization_type = Investor` restante. `PRAGMA integrity_check` ok.

## 13. 2026-12-02 (fin d'après-midi) — Migration des investisseurs, 2e lot

Nouvelles modifications manuelles (126 entrées `change_log` `unattributed`), puis migration des
23 fiches marquées `Investor` via `scripts/migrate_investors_from_enterprises.js` (sauvegarde
`database_2026-12-02_before_investor_migration_2.db`) :

- **17 insertions** qualifiées (taxonomie §2.2) : L'ATTITUDE Ventures, Laude Ventures, Learn Capital,
  Legend Capital, Lenovo Capital (Corporate VC/Lenovo), Lince Capital, MVP Ventures, Merieux Equity
  Partners (PE), Michael Ovitz (Investisseur individuel), Morgan Stanley (Banque d'investissement),
  MultiCare Capital Partners, Mythos Ventures, Wayfinder Ventures, Workday Ventures (Corporate
  VC/Workday), Wuyuefeng Capital, Yuanjing Capital, LG Group (Holding / Conglomérat).
- **6 fusions** vers des investisseurs existants : `Larry Ellison(42%)` → #92, `Lightspeed Venture
  Partners` → #93, `Lux Capital` → #94, `Meritech Capital` → #99, `Millennium Management LLC
  (1.26 %).` → #100, `l'Association Familiale Mulliez` → #159.
- **44 partnerships** converties en participations ; Lightspeed #93 (Venture Capital) et
  Larry Ellison #92 (Investisseur individuel) qualifiés au passage.

Résultat : `enterprises` **4708**, `investors` **239**, 0 fiche `Investor` restante,
`PRAGMA integrity_check` ok, `change_log` 1469 lignes.

## 14. 2026-12-02 (soir) — Migration des investisseurs, 3e lot

47 nouvelles modifications manuelles tracées (`change_log`), puis migration des 17 fiches marquées
`Investor` (sauvegarde `database_2026-12-02_before_investor_migration_3.db`) :

- **8 insertions** qualifiées : IA Ventures, IDG Capital, Index Ventures, Iris Capital,
  JPMorgan (Banque d'investissement), Joachim Hedenius (Investisseur individuel, nom nettoyé de sa
  parenthèse descriptive), Kaiser Permanente Ventures (Corporate VC), Kärcher New Ventures (Corporate VC).
- **9 fusions** : IQ Capital #75, Inovia Capital #182, Intel Capital #79, Invoke Capital #80,
  JOIN Capital #82, Jack Ma #164, Jeff Bezos #84, Jensen Huang #168, Joseph Tsai #85.
- **23 partnerships** converties en participations ; Bezos/Ma/Huang qualifiés `Investisseur
  individuel`, Joseph Tsai `Family Office` (exemple cité par la taxonomie §2.2).

Résultat : `enterprises` **4671**, `investors` **247**, 0 fiche `Investor` restante,
`PRAGMA integrity_check` ok.

## 15. 2026-12-02 (soir) — Migration de masse : règle « venture/capital » (4e lot)

Règle décidée par l'utilisateur : tout nom d'enterprise contenant « venture » ou « capital » est un
investisseur. Application prudente (aperçu validé par l'utilisateur avant écriture, sauvegarde
`database_2026-12-02_before_investor_migration_4.db`) :

- **Nettoyage préalable** : 11 fragments de listes supprimés (`Fika Ventures; Meritech; 30 others`,
  `venture capital`, `and TPG Capital (prior to acquisition)…`) ; 3 doublons internes absorbés
  (`HV Capital (Holtzbrinck)`→`HV Capital`, `NVenture`/`NVentures (NVIDIA)`→`NVentures`) ; 4 noms
  nettoyés (`Felicis Ventures.`, `NewSchools Venture Fund)`, `Golub Capital (Formerly…)`,
  `Meritech Capital Partners`→`Meritech Capital`) ; **1 faux positif exclu** : `Sub Capitals`
  (fintech opérationnelle).
- **Migration** : 233 fiches → **196 insertions** + **37 fusions** vers des investisseurs
  homonymes existants (Sequoia Capital, Khosla Ventures, CapitalG, Salesforce Ventures…),
  **342 partnerships** converties en participations.
- **Qualification** : 43 exceptions (30 Corporate VC avec ownership, 9 Private Equity,
  2 Fonds public, Family Office, Hedge Fund) + 151 `Venture Capital` par défaut.

Résultat : `enterprises` **4424**, `investors` **443**, 0 fiche `Investor` restante,
`PRAGMA integrity_check` ok, `change_log` 2049 lignes. Restent 180 investisseurs plus anciens
sans `investor_type` (hors périmètre de la règle), à qualifier au fil de l'eau.

## 16. 2026-12-02 — Remise à zéro de la validation des investisseurs

À la demande de l'utilisateur, `is_validated = 0` pour les **443** fiches de la table `investors`
(188 modifiées : 6 en statut 1, 8 en statut 2, 174 en statut 3), afin de repartir sur une revue
manuelle complète de cette table. Nota : `investors` n'étant pas couverte par les triggers
`change_log`, l'opération est tracée ici.

## 17. 2026-12-02 (soir) — Complétion de la table investors (investor_complete.csv)

Fichier utilisateur `complementIren/investor_complete.csv` : enrichissement des 443 lignes de
l'export (jointure exacte par `name`). Application via `scripts/complete_investors_from_csv.py`
(sauvegarde `database_2026-12-02_before_investors_completion.db`, audit
`exports/investors_completion_audit.json`). Choix validés : descriptions conservées en français
(dérogation à la convention anglais), AUM parsé en USD M dans `capital_investi`, renommages sobres.

- **7 fusions de doublons** signalés par le fichier : `Sequioa Capital`→`Sequoia Capital`,
  `JPMorgan Chase`→`JPMorgan`, `Norwest Venture Partners`→`Norwest` (renommé ensuite
  `Norwest Venture Partners`), `Bosch Ventures` + `Robert Bosch Venture Capital`→`Bosch Venture
  Capital`, `Baillie Gifford & Co.`→`Baillie Gifford & Co`, `Japan Trustee Services Bank`→
  `Custody Bank of Japan`. `Morgan Stanley Investment` conservée comme filiale (renommée MSIM).
- **22 renommages sobres** : fautes (`Y combinator`→`Y Combinator`), rebrandings réels
  (`btov Partners`→`b2venture`, `Tikehau Ace Capital`→`Ace Capital Partners`,
  `Wuyuefeng`→`SummitView Capital`, `Yuanjing`→`Vision Plus Capital`, `Hillhouse`→`Hillhouse
  Investment`, `Saudi Aramco Entrepreneurship Ventures`→`Wa'ed Ventures`…). Les formes juridiques
  longues proposées (« Alphabet Inc. »…) n'ont pas été adoptées (style de la base + clés de matching).
- **443 fiches complétées** : pays et `investor_type` remplacés par le fichier (types mappés sur la
  taxonomie §2.2 : + `Industriel stratégique`, `Gestionnaire d'actifs`, `Fonds souverain`,
  `Accélérateur / Incubateur`, `Université / Recherche`…), descriptions (fill), capitalisation
  (uniquement si l'entité est elle-même cotée, jamais la maison mère), AUM→`capital_investi`,
  participations fusionnées, entités contrôlées→`acquisitions`.

Résultat : `investors` **436** (443 − 7), **0 sans type, 0 sans pays, 0 sans description**,
`PRAGMA integrity_check` ok. Export `exports/investors_export.csv` régénéré.
