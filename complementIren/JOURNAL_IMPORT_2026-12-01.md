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
