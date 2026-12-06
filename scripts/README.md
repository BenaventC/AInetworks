# Scripts

Outils récurrents et maintenus. Toute opération ponctuelle déjà exécutée est archivée dans [`../archives/manual_ops/`](../archives/manual_ops/).

## Module partagé `lib/`

Les scripts et le serveur s'appuient sur des modules communs plutôt que de redupliquer leur socle technique :

| Module | Rôle |
|--------|------|
| `lib/db.js` | Chemin de la base résolu depuis la racine du dépôt, helpers `all` / `get` / `run` promisifiés, `withTransaction`, drapeau `APPLY` |
| `lib/ontology.js` | Lecture unique de `public/sector_ontology.csv` avec parseur CSV gérant les champs entre guillemets, validation de l'en-tête, dérivation des domaines |
| `lib/text.js` | Clés de comparaison de noms, suppression des diacritiques, découpage et recomposition des listes séparées par virgules |
| `lib/report.js` | Affichage uniforme aperçu / application et écriture des audits JSON sous `exports/` |
| `lib/attributed_write.js` | Écritures entreprises de l'API en transaction, attribuées à `api_enterprises` dans le journal ; nécessite `change_log_context` installé par `setup_change_log.py` |

Le marqueur `api_enterprises` inclut les écritures depuis l'interface et celles d'autres
clients de l'API. Les anciens événements `unattributed` ne peuvent pas être attribués
rétroactivement ; les scripts de traitement renseignent leur propre contexte.

## Scripts disponibles

### Secteurs

| Script | Modifie la DB | Rôle |
|--------|:-----:|------|
| `audit_sector_label_variants.js` | non | Inventaire des labels utilisés, détection des variantes morphologiques et des labels hors ontologie. Option `--min N`. |
| `normalize_sector_labels.js` | oui | Normalise `sector`. `--aliases-only` fusionne les seuls alias déclarés (conservateur) ; sans le drapeau, la classification par mots-clés s'ajoute. |
| `backfill_sector_domains.js` | oui | Régénère `sector_domains` depuis `sector` et l'ontologie. |
| `enrich_sectors_from_descriptions.js` | oui | Propose des labels supplémentaires déduits des descriptions. |

### Géographie et entités

| Script | Modifie la DB | Rôle |
|--------|:-----:|------|
| `normalize_geo_english.js` | oui | Harmonise `country` et `headquarter_city` en anglais, convertit les placeholders en `NULL`. |
| `infer_country_from_description.js` | oui | Déduit le pays manquant à partir de la description et de la ville. |
| `normalize_all_entity_lists.js` | oui | Aligne les listes d'entités sur les noms canoniques de la table `enterprises`. |
| `audit_top_acquisitions.js` | non | Audite les acquisitions renseignées des 400 premières entreprises selon le score de l'interface ; correspondances et dates contradictoires dans `exports/top400_acquisitions_audit.json` et `.csv`. |
| `normalize_competitor_names.js` | oui | Déduplique et normalise `main_competitors`. |
| `migrate_investors_from_enterprises.js` | oui | Déplace vers `investors` les fiches dont l'activité principale est de déployer du capital, en reportant les citations dans `participations`. Option `--ids` pour les cas hors `organization_type = 'Investor'`. |
| `import_af_complements.js` | oui | Importe un ou plusieurs CSV passés avec `--source`, ignore les sources identiques et écrit un audit sous `exports/`. |
| `import_complement_iren.py` | oui | Importe les CSV/XLSX de `Complement_data/complement_Iren/` (aéronautique, jeux vidéo, BI, neurosciences, GEO, photonique, robotique, data annotation) avec données curées, remplissage des champs vides et remplacements justifiés. Audit sous `exports/`. |
| `import_europe_ai_infographic.py` | oui | Importe les entités de l'infographie « L'Europe a tous les atouts pour réussir en matière d'IA » depuis `Complement_data/complement_Iren/europe_ai_atouts_infographie.csv` (transcription de l'image) : créations uniquement, entreprises → `enterprises`, fonds → `investors`. |
| `complete_investors_from_csv.py` | oui | Complète la table `investors` depuis `Complement_data/complement_Iren/investor_complete.csv` (pays, types mappés sur la taxonomie §2.2, descriptions, AUM→`capital_investi`, participations), fusionne les doublons signalés et applique les renommages sobres. Audit sous `exports/`. |
| `import_gemini_complement.py` | oui | Complète les fiches `enterprises` sans description depuis le CSV généré par Gemini (`Complement_data/complement_Iren/Archives_Iren/gemini-code-*.txt`) : description, année, pays, CA, valorisation, levées, investisseurs, concurrents — remplissage des champs vides uniquement, aucune création. Audit sous `exports/`. |
| `import_ise_final_database.py` | oui | Importe le lot ISE Final Database (`Complement_data/complement_Iren/Archives_Iren/ISE Final Database.csv`, défense & aérospatial) : créations avec descriptions anglaises et données financières (`~$472B` → USD M), remplissage des fiches existantes, alias de doublons connus. Audit sous `exports/`. |
| `import_pharmatech_ise.py` | oui | Importe le lot de recherche ISE PharmaTech (`Complement_data/complement_Iren/Archives_Iren/ISE_bdd_PharmaTech_30_entreprises.csv`, note PDF jointe) : 22 créations avec descriptions anglaises curées et secteurs canoniques, remplissage des fiches existantes (cap/CA/résultat en USD M, villes, partenaires). Audit sous `exports/`. |
| `deduplicate_enterprises.py` | non | Fusionne les doublons d'entreprises détectés par nom normalisé (sauvegarde `database.backup.dedup.*` avant écriture) ; à lancer depuis la racine du dépôt. |
| `sync_wikipedia_companies.py` | non | Synchronise une liste d'entreprises depuis les catégories Wikipédia (outil d'appoint historique). |

### Journalisation des modifications

| Script | Modifie la DB | Rôle |
|--------|:-----:|------|
| `setup_change_log.py` | oui | Installe (idempotent) la table `change_log`, la table de contexte `change_log_context` et les triggers `INSERT/UPDATE/DELETE` sur `enterprises`. Toute modification, y compris manuelle, est journalisée (1 ligne par champ métier modifié) ; les scripts renseignent `change_log_context` (via `set_context`/`reset_context`) pour attribuer leurs écritures, sinon `source = 'unattributed'`. Champs non suivis : `logo_url`, `sector_domains`, `created_at`, `updated_at`. |

### Relations et enrichissement

| Script | Modifie la DB | Rôle |
|--------|:-----:|------|
| `generate_relations_from_enterprises.py` | oui | Génère les relations depuis les champs texte de `enterprises`. |
| `cleanup_generated_relation_targets.py` | oui | Nettoie les cibles générées. `--split-composites` désactivé par défaut. |
| `enrich_relations_from_enterprises.js` | oui | Complète les relations existantes. |
| `normalize_partnership_types_english.js` | oui | Normalise `partnerships.partnership_type`. |
| `enrich_top500_websites_logos.js` | non | Identifie les sites et logos manquants sur le top 500. |

## Conventions d'exécution

- **Aperçu d'abord.** Les scripts d'écriture sont en mode aperçu par défaut ; ajouter `--apply` pour écrire.
- **Sauvegarder** `database.db` dans `database_backups/` avant une application massive, une fusion, une suppression ou le remplacement de valeurs existantes.
- Le chemin de la base est résolu depuis la racine du dépôt : les scripts fonctionnent quel que soit le répertoire courant.
- Encodage UTF-8 en entrée comme en sortie ; valeurs stockées en base en anglais.
- Montants en millions de dollars US pour `capitalization`, `funds_raised` et les champs suffixés `_millions`.

## Ordre recommandé après un import

```bash
node scripts/normalize_geo_english.js --apply
node scripts/normalize_sector_labels.js --aliases-only --apply
node scripts/backfill_sector_domains.js --apply
node scripts/audit_sector_label_variants.js
```
