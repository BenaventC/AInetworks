#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Import the Gemini-generated complement into enterprises (fill-only).

Source: complementIren/gemini-code-1796288731050.txt (CSV, 9 columns), generated
from exports/enterprises_missing_description.csv to document records lacking a
description. Matching is strict on normalized name against EXISTING enterprises
only: this import never creates records. Rows whose name matches an investor or
nothing are reported and skipped.

Column mapping (fill-only, never overwrites):
  value_proposition  -> description
  founded_year       -> founded_year
  country            -> country
  revenue_musd       -> revenue_millions
  valuation_musd     -> capitalization
  total_funding_musd -> funds_raised
  main_investors     -> main_investors
  main_competitors   -> main_competitors

Usage:
  python scripts/import_gemini_complement.py           # preview
  python scripts/import_gemini_complement.py --apply   # write in one transaction

The source file may be archived in complementIren/Archives_Iren/ (read fallback).
"""
import csv
import json
import os
import re
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'database.db')
# Target file: --file <name> (searched in complementIren/ then Archives_Iren/),
# default = the first batch.
FILENAME = 'gemini-code-1796288731050.txt'
if '--file' in sys.argv:
    FILENAME = sys.argv[sys.argv.index('--file') + 1]
SRC = os.path.join(ROOT, 'Complement_data', 'complement_Iren', FILENAME)
if not os.path.exists(SRC):
    SRC = os.path.join(ROOT, 'Complement_data', 'complement_Iren', 'Archives_Iren', FILENAME)
AUDIT = os.path.join(ROOT, 'exports',
                     f"gemini_complement_import_audit_{os.path.splitext(FILENAME)[0].split('-')[-1]}.json")

sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from setup_change_log import set_context, reset_context  # noqa: E402

FIELD_MAP = [
    ('value_proposition', 'description'),
    ('founded_year', 'founded_year'),
    ('country', 'country'),
    ('revenue_musd', 'revenue_millions'),
    ('valuation_musd', 'capitalization'),
    ('total_funding_musd', 'funds_raised'),
    ('main_investors', 'main_investors'),
    ('main_competitors', 'main_competitors'),
]
NUMERIC = {'founded_year', 'revenue_millions', 'capitalization', 'funds_raised'}


def nkey(s: str) -> str:
    s = re.sub(r'\([^)]*\)', '', s)
    return re.sub(r'[^a-z0-9]', '', s.casefold())


def clean(col: str, val: str):
    val = (val or '').strip()
    if val in ('', 'NA', 'N/A', 'null', 'None'):
        return None
    if col in NUMERIC:
        try:
            num = float(val.replace(',', ''))
        except ValueError:
            return None
        return int(num) if col == 'founded_year' else num
    return val


def main() -> None:
    apply_mode = '--apply' in sys.argv
    with open(SRC, encoding='utf-8-sig', newline='') as fh:
        rows = list(csv.DictReader(fh))

    con = sqlite3.connect(DB)
    cur = con.cursor()
    ent = {nkey(n): (i, n) for i, n in cur.execute('SELECT id, name FROM enterprises')}
    inv = {nkey(n): n for (n,) in cur.execute('SELECT name FROM investors')}

    updates, skipped_inv, unknown, empty = [], [], [], 0
    for row in rows:
        name = (row.get('name') or '').strip()
        if not name:
            continue
        key = nkey(name)
        if key in ent:
            eid, canonical = ent[key]
            db = dict(zip([c[1] for c in cur.execute('PRAGMA table_info(enterprises)')],
                          cur.execute('SELECT * FROM enterprises WHERE id=?', (eid,)).fetchone()))
            fills = {}
            for src_col, db_col in FIELD_MAP:
                val = clean(db_col, row.get(src_col))
                if val is not None and db.get(db_col) in (None, '', 'NA'):
                    fills[db_col] = val
            if fills:
                updates.append((eid, canonical, fills))
            else:
                empty += 1
        elif key in inv:
            skipped_inv.append((name, inv[key]))
        else:
            unknown.append(name)

    print(f'source: {len(rows)} lignes | fill-updates: {len(updates)} | '
          f'deja complets: {empty} | investisseurs (ignores): {len(skipped_inv)} | '
          f'inconnus (ignores): {len(unknown)}')
    field_counts = {}
    for _, _, fills in updates:
        for c in fills:
            field_counts[c] = field_counts.get(c, 0) + 1
    print('champs remplis:', dict(sorted(field_counts.items(), key=lambda x: -x[1])))
    if skipped_inv:
        print('investisseurs ignores:', ', '.join(n for n, _ in skipped_inv[:15]),
              '...' if len(skipped_inv) > 15 else '')
    if unknown:
        print('inconnus ignores:', ', '.join(unknown[:15]), '...' if len(unknown) > 15 else '')

    if apply_mode:
        set_context(cur, source='import_gemini_complement',
                    description=f'Gemini complement for no-description records ({FILENAME})')
        for eid, _, fills in updates:
            sets = ', '.join(f'{c}=?' for c in fills)
            cur.execute(f'UPDATE enterprises SET {sets} WHERE id=?', (*fills.values(), eid))
        reset_context(cur)
        con.commit()
        json.dump(
            {'source': FILENAME,
             'updates': [{'id': i, 'name': n, 'fields': sorted(f)} for i, n, f in updates],
             'skipped_investors': [n for n, _ in skipped_inv],
             'unknown': unknown},
            open(AUDIT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'APPLIQUE: {len(updates)} fiches remplies. Audit -> {AUDIT}')
    else:
        print('(apercu seulement; relancer avec --apply pour ecrire)')
    con.close()


if __name__ == '__main__':
    main()
