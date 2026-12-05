#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Import the entities extracted from the December 2026 infographic
"L'Europe a tous les atouts pour réussir en matière d'IA !"
(complementIren/ai europe macron HYesKdtWsAArMwy.jpg).

Canonical source: complementIren/europe_ai_atouts_infographie.csv
(name transcription + image category + flag-derived country), produced by
manual transcription of the image. OCR-garbled names were corrected to the
real companies (Tethris->TEHTRIS, deepest->deepset, Aurazeo->Eurazeo,
Sopa Steria->Sopra Steria, Embedi->Embedl).

Behaviour:
  - preview by default, --apply to write (single transaction)
  - entities already present in enterprises or investors are skipped
  - missing "Investisseurs" entities are created in the investors table
    (conventions.md 1.2: capital-deploying entities belong to investors)
  - all other missing entities are created in enterprises with is_validated=3,
    controlled sector labels mapped from the image category, flag country,
    and a factual provenance description
  - enterprises writes are attributed in change_log via change_log_context
"""
import argparse
import csv
import os
import re
import sqlite3
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'database.db')
CSV_PATH = os.path.join(ROOT, 'Complement_data', 'complement_Iren', 'europe_ai_atouts_infographie.csv')
if not os.path.exists(CSV_PATH):  # applied sources may be archived
    CSV_PATH = os.path.join(ROOT, 'Complement_data', 'complement_Iren', 'Archives_Iren', 'europe_ai_atouts_infographie.csv')
SOURCE_TAG = 'scripts/import_europe_ai_infographic.py'
PROVENANCE = ("Listed in the December 2026 infographic \"L'Europe a tous les atouts pour "
              "réussir en matière d'IA !\" (European AI ecosystem mapping) under the "
              "category: {cats}.")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from setup_change_log import ensure_change_log, set_context, reset_context  # noqa: E402


def norm_name(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'\b(inc|corp|corporation|ltd|llc|sa|ag|gmbh|co|group|holdings|holding|international|technologies|technology|plc)\b', '', s)
    return re.sub(r'[^a-z0-9]', '', s)


# Default ontology labels per image category
CATEGORY_SECTORS = {
    'Infrastructures et ressources': ['Energy & ClimateTech', 'Infrastructure'],
    'Semi-conducteurs et matériel': ['Semiconductors', 'Hardware'],
    'Cloud, réseaux et stockage': ['Cloud Provider', 'Infrastructure'],
    'Données': ['Data', 'SaaS'],
    'Entraînement et inférence': ['Infrastructure', 'Inference & Model Serving'],
    'Modèles et fondations': ['AI model'],
    'Outils, développement et agents IA': ['Developer Tools', 'Agentic'],
    'Sécurité et gouvernance': ['IT & Security'],
    'Applications et industrie': ['Industrial & Manufacturing'],
    'Quantique': ['Quantic'],
    'Investisseurs': ['Venture Capital'],  # only used if an investor also appears in another category
    'Institutions et chercheurs': ['R&D', 'Public Sector'],
}

# Per-entity sector overrides (controlled labels only)
SECTOR_OVERRIDES = {
    'Data4': ['Infrastructure'], 'EcoDataCenter': ['Infrastructure'], 'Start Campus': ['Infrastructure'],
    'Eclairion': ['Infrastructure'], '2CRSi': ['Hardware', 'Infrastructure'],
    'Bull': ['Infrastructure', 'Hardware'],
    'Nexans': ['Industrial & Manufacturing', 'Energy & ClimateTech'],
    'Legrand': ['Industrial & Manufacturing', 'Energy & ClimateTech'],
    'Prysmian': ['Industrial & Manufacturing', 'Energy & ClimateTech'],
    'Alfa Laval': ['Industrial & Manufacturing'], 'Exyte': ['Industrial & Manufacturing', 'Infrastructure'],
    'ZEISS': ['Semiconductors', 'Industrial & Manufacturing'],
    'TRUMPF': ['Semiconductors', 'Industrial & Manufacturing'],
    'AIXTRON': ['Semiconductors', 'Industrial & Manufacturing'],
    'Orange': ['ICT', 'Infrastructure', 'IT & Security'],
    'Deutsche Telekom': ['ICT', 'Infrastructure', 'IT & Security'],
    'Telefónica': ['ICT', 'Infrastructure'], 'Nokia': ['ICT', 'Infrastructure', 'Hardware'],
    'Ericsson': ['ICT', 'Infrastructure', 'Hardware'], 'Iliad': ['ICT', 'Infrastructure'],
    'Tietoevry': ['ICT', 'Professional Services'],
    'Ekimetrics': ['Data', 'Professional Services'], 'Artefact': ['Data', 'Professional Services', 'Marketing'],
    'VSORA': ['Semiconductors', 'Inference & Model Serving'],
    'Sesterce': ['Cloud Provider', 'Infrastructure'],
    'Eviden': ['ICT', 'Infrastructure'],
    'Embedl': ['Inference & Model Serving', 'SaaS'],
    'Berget AI': ['Cloud Provider', 'Infrastructure'],
    'GENCI': ['Infrastructure', 'R&D'], 'CINECA': ['Infrastructure', 'R&D'],
    'BSC': ['Infrastructure', 'R&D'], 'CSC': ['Infrastructure', 'R&D'],
    'EuroHPC': ['Infrastructure', 'R&D', 'Public Sector'],
    'CEA': ['R&D', 'Public Sector'],
    'Sopra Steria': ['Professional Services', 'ICT'],
    'Eden AI': ['Developer Tools', 'SaaS'],
    'Sana Labs': ['Workflow & Productivity', 'AI model'],
    'Giskard': ['IT & Security', 'Developer Tools'],
    'Saidot': ['IT & Security', 'LegalTech'],
    'Bureau Veritas': ['Professional Services', 'IT & Security'],
    # Applications et industrie
    'Alstom': ['Mobility & Transport', 'Industrial & Manufacturing'],
    'Danone': ['Agriculture & Forestry', 'Industrial & Manufacturing'],
    'Safran': ['Aerospace', 'Defence'],
    'Michelin': ['Industrial & Manufacturing', 'Mobility & Transport'],
    'Renault': ['Mobility & Transport', 'Industrial & Manufacturing'],
    'Wandercraft': ['Robotics', 'MedTech'],
    'Lely': ['Agriculture & Forestry', 'Robotics'],
    'TomTom': ['Mobility & Transport', 'Data'],
    'Philips': ['HealthTech', 'Hardware'],
    'Allianz': ['Financial Services'],
    'BASF': ['Industrial & Manufacturing'],
    'Helsing': ['Defence', 'AI model'],
    'Rheinmetall': ['Defence', 'Industrial & Manufacturing'],
    'NEURA Robotics': ['Robotics', 'Industrial & Manufacturing'],
    'Klarna': ['Financial Services'],
    'Einride': ['Mobility & Transport', 'Automation'],
    'Zenseact': ['Mobility & Transport', 'AI model'],
    'Neko Health': ['HealthTech'],
    'Volvo': ['Mobility & Transport', 'Industrial & Manufacturing'],
    'Scania': ['Mobility & Transport', 'Industrial & Manufacturing'],
    'Saab': ['Defence', 'Aerospace'],
    'Leonardo': ['Aerospace', 'Defence'],
    'Indra': ['Defence', 'ICT'],
    'Siemens Energy': ['Energy & ClimateTech', 'Industrial & Manufacturing'],
    'Bluefors': ['Quantic', 'Hardware'],
    # Institutions
    'Sciences Po': ['R&D', 'Education'], 'INSEAD': ['R&D', 'Education'],
    'École Polytechnique': ['R&D', 'Education'], 'ENS-PSL': ['R&D', 'Education'],
    'TU Delft': ['R&D', 'Education'], 'KU Leuven': ['R&D', 'Education'],
    'EPFL': ['R&D', 'Education'],
    'Imec': ['R&D', 'Semiconductors'],
    'Fraunhofer': ['R&D'], 'Max Planck Society': ['R&D'], 'DFKI': ['R&D'],
    'CNRS': ['R&D'], 'INRIA': ['R&D'],
    'European Commission': ['Public Sector'],
    'ELLIS': ['R&D'],
}

ACADEMIC = {
    'GENCI', 'INRIA', 'CEA', 'CNRS', 'Sciences Po', 'INSEAD', 'École Polytechnique',
    'ENS-PSL', 'TU Delft', 'Fraunhofer', 'Max Planck Society', 'DFKI', 'KU Leuven',
    'Imec', 'EPFL', 'EuroHPC', 'ELLIS', 'CINECA', 'BSC', 'CSC',
}

# Investors: taxonomy from conventions.md 2.2
INVESTOR_TYPES = {
    'Alven': 'Venture Capital', 'Elaia': 'Venture Capital', 'Partech': 'Venture Capital',
    'Earlybird': 'Venture Capital', 'Speedinvest': 'Venture Capital',
    'Lakestar': 'Venture Capital', 'Wellstreet': 'Venture Capital',
    'Ardabelle Capital': 'Private Equity', 'EQT': 'Private Equity',
    'European Investment Bank': 'Fonds public', 'European Investment Fund': 'Fonds public',
    'EIC Fund': 'Fonds public',
}


def load_entities():
    with open(CSV_PATH, encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    ents = {}
    for r in rows:
        e = ents.setdefault(r['canonical_name'], dict(
            name=r['canonical_name'], country=r['country'] or None, cats=[]))
        if r['sector_image'] not in e['cats']:
            e['cats'].append(r['sector_image'])
    return ents


def sectors_for(entity):
    if entity['name'] in SECTOR_OVERRIDES:
        labels = list(SECTOR_OVERRIDES[entity['name']])
    else:
        labels = []
        for cat in entity['cats']:
            for lab in CATEGORY_SECTORS[cat]:
                if lab not in labels:
                    labels.append(lab)
    return labels[:5]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--apply', action='store_true', help='write changes (default: preview)')
    args = ap.parse_args()

    # validate against the ontology
    onto = set()
    with open(os.path.join(ROOT, 'public', 'sector_ontology.csv'), encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            onto.add(r['canonical_label'])
    ents = load_entities()
    bad = [(e['name'], lab) for e in ents.values() for lab in sectors_for(e) if lab not in onto]
    if bad:
        print('UNCONTROLLED LABELS:', bad)
        sys.exit(1)

    con = sqlite3.connect(DB)
    cur = con.cursor()
    emap, imap = {}, {}
    for i, n in cur.execute('SELECT id,name FROM enterprises'):
        emap.setdefault(norm_name(n), []).append((i, n))
    for i, n in cur.execute('SELECT id,name FROM investors'):
        imap.setdefault(norm_name(n), []).append((i, n))

    create_ent, create_inv, skipped = [], [], []
    for name, e in sorted(ents.items()):
        k = norm_name(name)
        if k in emap or k in imap:
            skipped.append((name, (emap.get(k) or imap.get(k))[0][0]))
            continue
        if e['cats'] == ['Investisseurs']:
            create_inv.append(e)
        else:
            create_ent.append(e)

    print(f'preview: {len(create_ent)} enterprises, {len(create_inv)} investors, {len(skipped)} already present')
    for e in create_ent:
        print(f"  CREATE enterprise {e['name']!r} [{', '.join(sectors_for(e))}] ({e['country']})"
              + (' [Academic]' if e['name'] in ACADEMIC else ''))
    for e in create_inv:
        print(f"  CREATE investor   {e['name']!r} [{INVESTOR_TYPES.get(e['name'])}] ({e['country']})")

    if args.apply:
        ensure_change_log(con)
        try:
            cur.execute('BEGIN')
            set_context(con, f'{SOURCE_TAG} + complementIren/europe_ai_atouts_infographie.csv',
                        "Created from the Dec 2026 'L'Europe a tous les atouts pour réussir en matière d'IA' infographic (is_validated=3)")
            for e in create_ent:
                cur.execute(
                    '''INSERT INTO enterprises (name, sector, organization_type, country,
                       description, company_status, is_validated)
                       VALUES (?,?,?,?,?,'Active',3)''',
                    (e['name'], ', '.join(sectors_for(e)),
                     'Academic' if e['name'] in ACADEMIC else None,
                     e['country'], PROVENANCE.format(cats=', '.join(e['cats']))))
            for e in create_inv:
                cur.execute(
                    '''INSERT INTO investors (name, country, description, investor_type,
                       company_status, is_validated)
                       VALUES (?,?,?,?,'Active',3)''',
                    (e['name'], e['country'],
                     PROVENANCE.format(cats=', '.join(e['cats'])),
                     INVESTOR_TYPES.get(e['name'])))
            reset_context(con)
            con.commit()
            print('APPLIED.')
        except Exception:
            con.rollback()
            raise
    else:
        print('(preview only; run with --apply to write)')
    con.close()


if __name__ == '__main__':
    main()
