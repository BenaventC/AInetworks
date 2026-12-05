#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Complete the investors table from complementIren/investor_complete.csv.

The CSV is a user-curated enrichment of exports/investors_export.csv (443 rows,
joined on the exact `name`): country, investor_type, French description
(user-approved exception to the English convention), market cap / AUM as text,
main participations and controlled entities, plus duplicate detection.

Decisions (user-validated 2026-12-02):
  - the CSV is authoritative for country and investor_type (types mapped onto
    the conventions.md §2.2 taxonomy)
  - descriptions fill empty fields only, kept in French
  - AUM parsed to USD millions into capital_investi (fill only)
  - market cap parsed into capitalization only when the entity itself is listed
    (parent-company caps are never stored on subsidiaries)
  - flagged duplicates merged; sober renames only (typos, real rebrandings)

Preview by default; --apply writes in one transaction and saves an audit under
exports/investors_completion_audit.json. The investors table has no change_log
triggers: this audit and the journal are the traceability record.
"""
import argparse
import csv
import json
import os
import re
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'database.db')
CSV_PATH = os.path.join(ROOT, 'Complement_data', 'complement_Iren', 'investor_complete.csv')
if not os.path.exists(CSV_PATH):
    CSV_PATH = os.path.join(ROOT, 'Complement_data', 'complement_Iren', 'Archives_Iren', 'investor_complete.csv')
AUDIT = os.path.join(ROOT, 'exports', 'investors_completion_audit.json')
EUR = 1.13

# Flagged duplicates: CSV name -> surviving investors.name (current DB name)
MERGES = {
    'Sequioa Capital': 'Sequoia Capital',
    'JPMorgan Chase': 'JPMorgan',
    'Norwest Venture Partners': 'Norwest',
    'Bosch Ventures': 'Bosch Venture Capital',
    'Robert Bosch Venture Capital': 'Bosch Venture Capital',
    'Baillie Gifford & Co.': 'Baillie Gifford & Co',
    'Japan Trustee Services Bank': 'Custody Bank of Japan',
}

# Sober renames applied after merges (typos, real rebrandings, cleanups)
RENAMES = {
    'Y combinator': 'Y Combinator',
    'Merieux Equity Partners': 'Mérieux Equity Partners',
    'btov Partners': 'b2venture',
    'Tikehau Ace Capital': 'Ace Capital Partners',
    'Wuyuefeng Capital': 'SummitView Capital',
    'Yuanjing Capital': 'Vision Plus Capital',
    'Hillhouse Capital': 'Hillhouse Investment',
    'HongShan Capital': 'HongShan',
    'Saudi Aramco Entrepreneurship Ventures': "Wa'ed Ventures",
    'KHP Ventures (Fonds hospitalier universitaire basé au Royaume-Uni)': 'KHP Ventures',
    'Felicis Ventures': 'Felicis',
    'Benchmark Capital': 'Benchmark',
    'B Capital Group': 'B Capital',
    'Caffeinated Ventures': 'Caffeinated Capital',
    'Sixty Degree Ventures': 'Sixty Degree Capital',
    'Forgepoint Capital International': 'Forgepoint Capital',
    'Alchemist': 'Alchemist Accelerator',
    'Plug and Play Ventures': 'Plug and Play Tech Center',
    'Permanent Capital': 'Permanent Capital Ventures',
    'Meritech Capital': 'Meritech Capital Partners',
    'Norwest': 'Norwest Venture Partners',
    'Morgan Stanley Investment': 'Morgan Stanley Investment Management',
}

# CSV investor_type -> conventions.md §2.2 canonical taxonomy
TYPE_MAP = {
    "Gestionnaire d'actifs / ETF & VC": "Gestionnaire d'actifs",
    'Banque dépositaire / Institutionnel': "Gestionnaire d'actifs",
    'Fonds / Institut de recherche & Incubateur': 'Université / Recherche',
    'Corporate / Infrastructure IA': 'Industriel stratégique',
    'Corporate / Éditeur logiciel': 'Industriel stratégique',
    'Corporate / Éditeur IA': 'Industriel stratégique',
    'Corporate / Plateforme IA': 'Industriel stratégique',
    'Corporate / Santé & IA': 'Industriel stratégique',
    'Corporate / Agence & Tech': 'Industriel stratégique',
    'Corporate / Agence & IA': 'Industriel stratégique',
    'Corporate / Mobilité & IA': 'Industriel stratégique',
    'Corporate / Robotique IA': 'Industriel stratégique',
    'Corporate / Logiciels puces & IA': 'Industriel stratégique',
    'Investisseur / Corporate': 'Industriel stratégique',
    'Banque / Corporate VC': 'Corporate VC',
    'Hedge Fund / Trading & VC': 'Hedge Fund',
    'Association / Écosystème': 'Fondation',
    'Holding universitaire / Transfert tech': 'Université / Recherche',
    'Université / Valorisation': 'Université / Recherche',
    'Incubateur & VC': 'Accélérateur / Incubateur',
    'Venture Studio': 'Accélérateur / Incubateur',
    'Family Office / Holding': 'Family Office',
}
CANONICAL_TYPES = {
    'Venture Capital', 'Private Equity', 'Growth Equity', 'Hedge Fund', 'Fonds de fonds',
    'Fonds de pension', 'Fonds souverain', 'Fonds public', 'Fonds de dotation',
    "Banque d'investissement", "Gestionnaire d'actifs", 'Banque de développement',
    'Holding / Conglomérat', 'Industriel stratégique', 'Corporate VC',
    'Family Office', 'Investisseur individuel', "Club d'investissement",
    'Accélérateur / Incubateur', 'Université / Recherche', 'Fondation',
}

NO_VALUE_RE = re.compile(r'^\s*(non\s|n/a|na\b|aucun)', re.IGNORECASE)
AMOUNT_RE = re.compile(r'([\d]+(?:[ \u202f\u00a0]\d{3})*(?:[.,]\d+)?)\s*(Md|M|milliards?|millions?)?\s*(\$|€|USD|EUR)', re.IGNORECASE)


def parse_usd_m(text):
    """First amount in a French financial text -> USD millions, else None."""
    if not text or NO_VALUE_RE.match(text.strip()):
        return None
    m = AMOUNT_RE.search(text)
    if not m:
        return None
    num = float(m.group(1).replace(' ', '').replace('\u202f', '').replace('\u00a0', '').replace(',', '.'))
    unit = (m.group(2) or 'M').lower()
    if unit.startswith('md') or unit.startswith('milliard'):
        num *= 1000
    cur = m.group(3)
    if cur in ('€',) or (cur and cur.upper() == 'EUR'):
        num *= EUR
    return round(num, 2)


def parse_cap(text):
    """Market cap only when the entity itself is listed (never the parent's)."""
    if not text:
        return None
    low = text.lower()
    if 'maison mère' in low or 'maisons mères' in low or 'liquidation' in low or low.startswith('non'):
        return None
    if 'cot' not in low and 'nasdaq' not in low and 'nyse' not in low:
        return None
    return parse_usd_m(text)


def merge_lists(*values):
    seen, out = set(), []
    for v in values:
        for p in str(v or '').split(','):
            p = p.strip(' .')
            if p and p.lower() not in seen and not NO_VALUE_RE.match(p):
                seen.add(p.lower())
                out.append(p)
    return ', '.join(out) if out else None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()

    with open(CSV_PATH, encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))

    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    db = {r['name']: dict(r) for r in cur.execute('SELECT * FROM investors')}

    audit = {'merges': [], 'renames': [], 'updates': 0, 'skipped': []}
    missing = [r['name'] for r in rows if r['name'] not in db and r['name'] not in MERGES]
    bad_types = sorted({t for t in (TYPE_MAP.get(r['investor_type'], r['investor_type']) for r in rows)
                        if t not in CANONICAL_TYPES})
    if bad_types:
        print('TYPES HORS TAXONOMIE:', bad_types)
        sys.exit(1)

    plan_updates = []
    for r in rows:
        target = MERGES.get(r['name'], r['name'])
        if target not in db and r['name'] in db:
            target = r['name']
        if target not in db:
            audit['skipped'].append(r['name'])
            continue
        t = db[target]
        ctype = TYPE_MAP.get(r['investor_type'], r['investor_type'])
        upd = {}
        if r['country'].strip() and r['country'].strip() != (t['country'] or ''):
            upd['country'] = r['country'].strip()
        if ctype != (t['investor_type'] or ''):
            upd['investor_type'] = ctype
        if not (t['description'] or '').strip() and r['activite_objectif'].strip():
            upd['description'] = r['activite_objectif'].strip()
        cap = parse_cap(r['capitalisation_boursiere'])
        if cap is not None and t['capitalization'] is None:
            upd['capitalization'] = cap
        aum = parse_usd_m(r['montant_actifs_geres_aum'])
        if aum is not None and t['capital_investi'] is None:
            upd['capital_investi'] = aum
        parts = merge_lists(t['participations'], r['principales_participations'])
        if parts and parts != (t['participations'] or None):
            upd['participations'] = parts
        acq = r['entites_controle_total'].strip()
        if acq and not NO_VALUE_RE.match(acq) and not (t['acquisitions'] or '').strip():
            upd['acquisitions'] = acq
        if upd:
            plan_updates.append((target, upd))

    print(f"preview: {len(MERGES)} fusions, {len(RENAMES)} renommages, "
          f"{len(plan_updates)} fiches a completer, {len(audit['skipped'])} introuvables")
    if audit['skipped']:
        print('  introuvables:', audit['skipped'][:10])

    if not args.apply:
        print('(preview only; run with --apply)')
        con.close()
        return

    try:
        cur.execute('BEGIN')
        # 1. merges: union participations, fill fields, repoint nothing (investors has no FK), delete dup
        for dup, keep in MERGES.items():
            d = cur.execute('SELECT * FROM investors WHERE name=?', (dup,)).fetchone()
            k = cur.execute('SELECT * FROM investors WHERE name=?', (keep,)).fetchone()
            if d is None or k is None:
                continue
            parts = merge_lists(k['participations'], d['participations'])
            for col in ('country', 'headquarter_city', 'founded_year', 'description', 'website',
                        'investor_type', 'ownership', 'capitalization', 'capital_investi'):
                if (k[col] is None or str(k[col]).strip() == '') and d[col] is not None:
                    cur.execute(f'UPDATE investors SET {col}=? WHERE id=?', (d[col], k['id']))
            cur.execute('UPDATE investors SET participations=?, updated_at=CURRENT_TIMESTAMP WHERE id=?',
                        (parts, k['id']))
            cur.execute('DELETE FROM investors WHERE id=?', (d['id'],))
            audit['merges'].append({'deleted': dup, 'into': keep, 'kept_id': k['id']})
        # 2. renames (merge instead if the new name already exists)
        for old, new in RENAMES.items():
            o = cur.execute('SELECT id FROM investors WHERE name=?', (old,)).fetchone()
            if o is None:
                continue
            exists = cur.execute('SELECT id FROM investors WHERE name=?', (new,)).fetchone()
            if exists:
                parts = merge_lists(
                    cur.execute('SELECT participations FROM investors WHERE id=?', (exists['id'],)).fetchone()[0],
                    cur.execute('SELECT participations FROM investors WHERE id=?', (o['id'],)).fetchone()[0])
                cur.execute('UPDATE investors SET participations=?, updated_at=CURRENT_TIMESTAMP WHERE id=?',
                            (parts, exists['id']))
                cur.execute('DELETE FROM investors WHERE id=?', (o['id'],))
                audit['merges'].append({'deleted': old, 'into': new, 'kept_id': exists['id']})
            else:
                cur.execute('UPDATE investors SET name=?, updated_at=CURRENT_TIMESTAMP WHERE id=?',
                            (new, o['id']))
                audit['renames'].append({'from': old, 'to': new})
        # 3. field completion (recompute names after merges/renames)
        name_fix = {**{d: k for d, k in MERGES.items()}, **RENAMES}
        for target, upd in plan_updates:
            final = name_fix.get(target, target)
            row = cur.execute('SELECT id FROM investors WHERE name=?', (final,)).fetchone() \
                or cur.execute('SELECT id FROM investors WHERE name=?', (target,)).fetchone()
            if row is None:
                audit['skipped'].append(target)
                continue
            sets = ', '.join(f'{c}=?' for c in upd)
            cur.execute(f'UPDATE investors SET {sets}, updated_at=CURRENT_TIMESTAMP WHERE id=?',
                        list(upd.values()) + [row['id']])
            audit['updates'] += 1
        con.commit()
        print(f"APPLIED: {len(audit['merges'])} fusions, {len(audit['renames'])} renommages, "
              f"{audit['updates']} fiches completees")
    except Exception:
        con.rollback()
        raise
    os.makedirs(os.path.dirname(AUDIT), exist_ok=True)
    with open(AUDIT, 'w', encoding='utf-8') as f:
        json.dump(audit, f, ensure_ascii=False, indent=2)
    print('audit:', AUDIT)
    con.close()


if __name__ == '__main__':
    main()
