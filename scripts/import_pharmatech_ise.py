#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Import the ISE PharmaTech research batch (30 companies).

Source: complementIren/ISE_bdd_PharmaTech_30_entreprises.csv (semicolon CSV,
French decimals, USD billions), documented by ISE_Note_de_recherche_PharmaTech.pdf.

- Existing enterprises: fill missing fields only.
- Missing enterprises: created with curated English descriptions and canonical
  sector labels (is_validated = 3).
- Monetary columns are billions USD -> stored as USD millions.

Usage: python scripts/import_pharmatech_ise.py [--apply]
"""
import csv
import json
import os
import re
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'database.db')
FILENAME = 'ISE_bdd_PharmaTech_30_entreprises.csv'
SRC = os.path.join(ROOT, 'Complement_data', 'complement_Iren', FILENAME)
if not os.path.exists(SRC):
    SRC = os.path.join(ROOT, 'Complement_data', 'complement_Iren', 'Archives_Iren', FILENAME)
AUDIT = os.path.join(ROOT, 'exports', 'pharmatech_ise_import_audit.json')

sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from setup_change_log import set_context, reset_context  # noqa: E402

COUNTRY = {
    'États-Unis': 'United States', 'USA': 'United States', 'Chine': 'China',
    'Pays-Bas': 'Netherlands', 'Allemagne': 'Germany', 'Suisse': 'Switzerland',
    'France': 'France', 'Irlande': 'Ireland', 'Italie': 'Italy', 'Inde': 'India',
    'Luxembourg': 'Luxembourg', 'Royaume-Uni': 'United Kingdom',
}

# Curated sector + English description for records created by this batch.
CURATED = {
    'Veeva Systems': ('SaaS, HealthTech, Data',
        'Cloud software company providing CRM, regulatory, clinical and quality applications dedicated to the life sciences industry.'),
    'Danaher': ('MedTech, Biotech, Industrial & Manufacturing',
        'Global life sciences and diagnostics group built through acquisitions, supplying instruments, diagnostics and bioprocessing technologies.'),
    'QIAGEN': ('Biotech, MedTech, Data',
        'Provides sample preparation kits, molecular diagnostics instruments and bioinformatics software for laboratories worldwide.'),
    'Tigermed': ('HealthTech, Professional Services, R&D',
        'Chinese contract research organization providing clinical trial management, pharmacovigilance and regulatory services for drug developers.'),
    'Avantor': ('Biotech, Industrial & Manufacturing',
        'Supplies chemicals, consumables and production services for biopharma, healthcare and advanced technology industries.'),
    'Sartorius': ('Biotech, Industrial & Manufacturing, MedTech',
        'German bioprocess specialist providing filtration, cell culture and single-use technologies for biopharmaceutical production.'),
    'Lonza': ('Biotech, Industrial & Manufacturing',
        'Swiss contract development and manufacturing organization producing drugs and biologics under long-term agreements.'),
    'Certara': ('SaaS, Biotech, Data',
        'Develops biosimulation software and regulatory science services that accelerate drug development decisions.'),
    'Clarivate': ('Data, Professional Services',
        'Provides scientific and intellectual-property information, analytics and workflow software, including life sciences research intelligence.'),
    'Indegene': ('HealthTech, Marketing, Professional Services',
        'Indian digital-first commercialization and medical services partner helping life sciences companies market and support their products.'),
    'Cegedim': ('HealthTech, Data, SaaS',
        'French group providing software, data interchange and services for healthcare professionals, insurers and life sciences companies.'),
    'Ennov': ('SaaS, HealthTech',
        'French publisher of regulatory, quality and clinical content management software platforms for life sciences organizations.'),
    'Genedata': ('SaaS, Biotech, Data',
        'Swiss provider of enterprise software platforms that digitalize biopharma R&D workflows, now part of the Danaher group.'),
    'Antares Vision': ('Industrial & Manufacturing, Computer Vision',
        'Italian group providing track-and-trace, serialization and visual inspection systems for pharmaceutical packaging lines.'),
    'Definitive Healthcare': ('Data, HealthTech, SaaS',
        'Provides healthcare commercial intelligence and analytics covering providers, facilities, claims and market dynamics.'),
    'Charles River Laboratories': ('Biotech, R&D, Professional Services',
        'Preclinical contract research organization supplying drug discovery, safety assessment services and research models.'),
    'ICON': ('HealthTech, Professional Services, R&D',
        'Irish clinical research organization running outsourced drug development, trial management and commercialization services.'),
    'Medpace': ('HealthTech, Professional Services, R&D',
        'Full-service clinical contract research organization managing global drug and medical device trials for biotech sponsors.'),
    'Evotec': ('Biotech, R&D',
        'German drug discovery and development partner operating integrated research platforms with pharma and biotech collaborators.'),
    'Fortrea': ('HealthTech, Professional Services, R&D',
        'Contract research organization spun off from Labcorp, providing phase I-IV clinical trial and patient access services.'),
    'OptimizeRx': ('HealthTech, Marketing, SaaS',
        'Digital health messaging platform connecting pharmaceutical brands with clinicians and patients at the point of care.'),
    'Eurofins Scientific': ('Biotech, Professional Services',
        'Global network of laboratories providing bioanalytical testing for food, environment, pharmaceutical and clinical diagnostics.'),
    # English descriptions offered to EXISTING records only if theirs is empty.
    'Illumina': ('Biotech, MedTech',
        'Develops and markets next-generation sequencing systems and consumables for the analysis of genetic variation and function.'),
}


def nkey(s: str) -> str:
    s = re.sub(r'\([^)]*\)', '', s)
    return re.sub(r'[^a-z0-9]', '', s.casefold())


def fnum(val, scale=1000.0):
    """French-decimal number in USD billions -> USD millions (or None)."""
    val = (val or '').strip().replace(',', '.')
    try:
        return round(float(val) * scale, 2)
    except ValueError:
        return None


def main() -> None:
    apply_mode = '--apply' in sys.argv
    rows = list(csv.DictReader(open(SRC, encoding='utf-8-sig'), delimiter=';'))

    con = sqlite3.connect(DB)
    cur = con.cursor()
    cols = [c[1] for c in cur.execute('PRAGMA table_info(enterprises)')]
    ent = {nkey(n): i for i, n in cur.execute('SELECT id, name FROM enterprises')}

    plans = []
    for r in rows:
        name = r['company'].strip()
        country = COUNTRY.get((r.get('country') or '').strip(), (r.get('country') or '').strip() or None)
        city = ((r.get('headquarters_city') or '').split(',')[0].strip() or None)
        data = {
            'country': country,
            'headquarter_city': city,
            'founded_year': int(r['founding_year']) if (r.get('founding_year') or '').strip().isdigit() else None,
            'capitalization': fnum(r.get('market_cap_usd_bn_original')),
            'revenue_millions': fnum(r.get('revenue_2025_usd_bn')),
            'profit_millions': fnum(r.get('net_income_2025_usd_bn')),
            'funds_raised': fnum(r.get('funds_raised_as_reported')),
            'main_investors': (r.get('main_investors') or '').strip() or None,
            'main_competitors': (r.get('main_competitors') or '').strip() or None,
            'strategic_partnerships': (r.get('main_partners') or '').strip() or None,
        }
        sector, desc = CURATED.get(name, (None, None))
        eid = ent.get(nkey(name))
        if eid:
            db = dict(zip(cols, cur.execute('SELECT * FROM enterprises WHERE id=?', (eid,)).fetchone()))
            fills = {c: v for c, v in data.items() if v is not None and db.get(c) in (None, '', 'NA')}
            if desc and db.get('description') in (None, '', 'NA'):
                fills['description'] = desc
            if sector and db.get('sector') in (None, '', 'NA'):
                fills['sector'] = sector
            plans.append(('update', eid, name, fills))
        else:
            rec = {k: v for k, v in data.items() if v is not None}
            rec.update({'name': name, 'description': desc, 'sector': sector, 'is_validated': 3})
            plans.append(('create', None, name, rec))

    creates = [p for p in plans if p[0] == 'create']
    updates = [p for p in plans if p[0] == 'update' and p[3]]
    noops = [p for p in plans if p[0] == 'update' and not p[3]]
    print(f'source: {len(rows)} lignes | creations: {len(creates)} | '
          f'fill-updates: {len(updates)} | deja complets: {len(noops)}')
    for _, _, n, rec in creates:
        print(f'  [create] {n} | {rec.get("sector")} | cap={rec.get("capitalization")}')
    for _, eid, n, fills in updates:
        print(f'  [update] #{eid} {n}: {sorted(fills)}')
    missing = [n for _, _, n, rec in creates if not rec.get('description')]
    if missing:
        raise SystemExit(f'descriptions manquantes pour: {missing}')

    if apply_mode:
        set_context(cur, source='import_pharmatech_ise',
                    description='ISE PharmaTech research batch (30 companies)')
        for kind, eid, name, payload in plans:
            if kind == 'create':
                ks = list(payload)
                cur.execute(f"INSERT INTO enterprises ({', '.join(ks)}) VALUES ({', '.join('?' * len(ks))})",
                            [payload[k] for k in ks])
            elif payload:
                sets = ', '.join(f'{c}=?' for c in payload)
                cur.execute(f'UPDATE enterprises SET {sets} WHERE id=?', (*payload.values(), eid))
        reset_context(cur)
        con.commit()
        json.dump({'source': FILENAME,
                   'created': [n for _, _, n, _ in creates],
                   'updated': [{'id': e, 'name': n, 'fields': sorted(f)} for _, e, n, f in updates]},
                  open(AUDIT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'APPLIQUE: {len(creates)} creations, {len(updates)} fill-updates. Audit -> {AUDIT}')
    else:
        print('(apercu seulement; relancer avec --apply pour ecrire)')
    con.close()


if __name__ == '__main__':
    main()
