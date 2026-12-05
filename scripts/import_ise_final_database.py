#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Import the ISE Final Database batch (~1000 companies, English).

Source: complementIren/Archives_Iren/ISE Final Database.csv (semicolon CSV, BOM,
trailing empty columns). Monetary values like "~$472B", "$500M", "N/A (...)".

- Existing enterprises: fill missing fields only (never overwrites).
- Missing enterprises: created with the English value proposition as
  description, no sector (left for ontology reconciliation), is_validated = 3.

Usage: python scripts/import_ise_final_database.py [--apply]
"""
import csv
import json
import os
import re
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'database.db')
FILENAME = 'ISE Final Database.csv'
SRC = os.path.join(ROOT, 'Complement_data', 'complement_Iren', FILENAME)
if not os.path.exists(SRC):
    SRC = os.path.join(ROOT, 'Complement_data', 'complement_Iren', 'Archives_Iren', FILENAME)
AUDIT = os.path.join(ROOT, 'exports', 'ise_final_database_import_audit.json')

sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from setup_change_log import set_context, reset_context  # noqa: E402

COUNTRY = {
    'usa': 'United States', 'us': 'United States', 'united states': 'United States',
    'uk': 'United Kingdom', 'united kingdom': 'United Kingdom',
    'south korea': 'South Korea', 'the netherlands': 'Netherlands',
}
RATES = {'$': 1.0, '€': 1.13, '£': 1.27}

# Source names that are the same entity as an existing record (forced match).
ALIASES = {'Palantir Technologies': 'Palantir', 'Saab AB': 'Saab'}


def nkey(s: str) -> str:
    s = re.sub(r'\([^)]*\)', '', s)
    return re.sub(r'[^a-z0-9]', '', s.casefold())


def parse_money(val):
    """'~$472B' / '$500M (2024)' / '€1.2B' -> USD millions, else None."""
    val = (val or '').strip()
    if not val or val.upper().startswith('N/A') or val.casefold() in ('unknown', 'undisclosed', '-'):
        return None
    m = re.search(r'([$€£])\s*([\d][\d,]*\.?\d*)\s*([BbMmKk])?', val)
    if not m:
        return None
    num = float(m.group(2).replace(',', ''))
    unit = (m.group(3) or 'M').upper()
    num *= {'B': 1000.0, 'M': 1.0, 'K': 0.001}[unit]
    return round(num * RATES[m.group(1)], 2)


def parse_year(val):
    m = re.search(r'(1[89]\d{2}|20\d{2})', val or '')
    return int(m.group(1)) if m else None


def parse_country(val):
    val = re.sub(r'\(.*?\)', '', val or '').strip()
    return COUNTRY.get(val.casefold(), val or None)


def main() -> None:
    apply_mode = '--apply' in sys.argv
    rows = list(csv.DictReader(open(SRC, encoding='utf-8-sig'), delimiter=';'))

    con = sqlite3.connect(DB)
    cur = con.cursor()
    cols = [c[1] for c in cur.execute('PRAGMA table_info(enterprises)')]
    ent = {nkey(n): i for i, n in cur.execute('SELECT id, name FROM enterprises')}
    inv = {nkey(n) for (n,) in cur.execute('SELECT name FROM investors')}

    plans, skipped_inv, seen = [], [], set()
    for r in rows:
        name = (r.get('Company') or '').strip()
        name = ALIASES.get(name, name)
        if not name or nkey(name) in seen:
            continue
        seen.add(nkey(name))
        desc = (r.get('Value proposition') or '').strip() or None
        data = {
            'founded_year': parse_year(r.get('Founding date')),
            'country': parse_country(r.get('Country')),
            'headquarter_city': ((r.get('Headquarters city') or '').split(',')[0].strip() or None),
            'description': desc,
            'capitalization': parse_money(r.get('Market capitalization')),
            'funds_raised': parse_money(r.get('Funds raised')),
            'revenue_millions': parse_money(r.get('Revenue')),
            'profit_millions': parse_money(r.get('Profit')),
            'main_investors': (r.get('Main investors') or '').strip() or None,
            'main_competitors': (r.get('Main competitors') or '').strip() or None,
            'strategic_partnerships': (r.get('Main partners') or '').strip() or None,
        }
        eid = ent.get(nkey(name))
        if eid:
            db = dict(zip(cols, cur.execute('SELECT * FROM enterprises WHERE id=?', (eid,)).fetchone()))
            fills = {c: v for c, v in data.items() if v is not None and db.get(c) in (None, '', 'NA')}
            if fills:
                plans.append(('update', eid, name, fills))
        elif nkey(name) in inv:
            skipped_inv.append(name)
        else:
            rec = {k: v for k, v in data.items() if v is not None}
            rec.update({'name': name, 'is_validated': 3})
            plans.append(('create', None, name, rec))

    creates = [p for p in plans if p[0] == 'create']
    updates = [p for p in plans if p[0] == 'update']
    print(f'source: {len(rows)} lignes ({len(seen)} noms uniques) | creations: {len(creates)} | '
          f'fill-updates: {len(updates)} | investisseurs ignores: {len(skipped_inv)}')
    fc = {}
    for _, _, _, f in updates:
        for c in f:
            fc[c] = fc.get(c, 0) + 1
    print('champs remplis (updates):', dict(sorted(fc.items(), key=lambda x: -x[1])))
    nodesc = sum(1 for _, _, _, rec in creates if not rec.get('description'))
    print(f'creations sans description: {nodesc}')
    if skipped_inv:
        print('investisseurs ignores:', ', '.join(skipped_inv[:12]), '...' if len(skipped_inv) > 12 else '')
    print('exemples creations:', ', '.join(n for _, _, n, _ in creates[:12]))

    if apply_mode:
        set_context(cur, source='import_ise_final_database',
                    description='ISE Final Database batch (~1000 companies)')
        for kind, eid, name, payload in plans:
            if kind == 'create':
                ks = list(payload)
                cur.execute(f"INSERT INTO enterprises ({', '.join(ks)}) VALUES ({', '.join('?' * len(ks))})",
                            [payload[k] for k in ks])
            else:
                sets = ', '.join(f'{c}=?' for c in payload)
                cur.execute(f'UPDATE enterprises SET {sets} WHERE id=?', (*payload.values(), eid))
        reset_context(cur)
        con.commit()
        json.dump({'source': FILENAME,
                   'created': [n for _, _, n, _ in creates],
                   'updated': [{'id': e, 'name': n, 'fields': sorted(f)} for _, e, n, f in updates],
                   'skipped_investors': skipped_inv},
                  open(AUDIT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'APPLIQUE: {len(creates)} creations, {len(updates)} fill-updates. Audit -> {AUDIT}')
    else:
        print('(apercu seulement; relancer avec --apply pour ecrire)')
    con.close()


if __name__ == '__main__':
    main()
