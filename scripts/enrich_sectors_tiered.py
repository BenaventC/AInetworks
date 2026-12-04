# -*- coding: utf-8 -*-
"""Affecte secteur(s) + domaine aux fiches enterprises sans secteur.

Trois etages, du plus sur au plus heuristique :
1. description_strict  : regles du script JS historique (alias fort + >=2 signaux
   distincts + mot-cle specifique) -> jusqu'a 2 labels ;
2. competitors         : heritage des labels majoritaires (>=2 votes) des concurrents
   presents dans la base -> jusqu'a 2 labels ;
3. description_relaxed : alias fort seul ou >=2 signaux (description + key_resources)
   -> 1 label max.

Labels canoniques uniquement (public/sector_ontology.csv). Apercu par defaut,
application avec --apply (attribution change_log via setup_change_log).
Relancer ensuite scripts/backfill_sector_domains.js --apply.
"""
import argparse, csv, json, os, re, sqlite3, sys, unicodedata
from collections import Counter
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'database.db')
ONTOLOGY = os.path.join(ROOT, 'public', 'sector_ontology.csv')
AUDIT = os.path.join(ROOT, 'exports', 'sector_assignment_audit.json')
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from setup_change_log import set_context, reset_context  # noqa: E402


def norm(v):
    t = unicodedata.normalize('NFD', str(v or '')).lower()
    t = ''.join(ch for ch in t if not unicodedata.combining(ch))
    t = re.sub(r'[^a-z0-9&+]+', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()


def nk(s):
    return re.sub(r'[^a-z0-9]', '', str(s or '').lower())


def load_ontology():
    with open(ONTOLOGY, encoding='utf-8') as f:
        return [{'label': r['canonical_label'].strip(),
                 'aliases': [a.strip() for a in (r['alias_terms'] or '').split('|') if a.strip()],
                 'keywords': [k.strip() for k in (r['keyword_terms'] or '').split('|') if k.strip()]}
                for r in csv.DictReader(f)]


def contains(text, term):
    nt = norm(term)
    return bool(nt) and f' {nt} ' in f' {text} '


def match_desc(onto, description, strict=True):
    text = norm(description)
    cands = []
    for e in onto:
        ma = [t for t in e['aliases'] if contains(text, t)]
        mk = [t for t in e['keywords'] if contains(text, t)]
        strong = any(len(norm(t)) >= 6 for t in ma)
        distinct = {norm(t) for t in ma + mk}
        spec = [t for t in mk if len(norm(t)) >= 6]
        score = (3 if strong else 0) + len(spec) + len(ma)
        if strict:
            if score < 3 or len(distinct) < 2 or not spec:
                continue
        elif not (strong or len(distinct) >= 2):
            continue
        cands.append((score, e['label'], sorted(distinct)[:3]))
    cands.sort(key=lambda c: (-c[0], c[1]))
    return cands


def build_plans(con, onto):
    all_sect = {nk(n): s for n, s in con.execute(
        "SELECT name, sector FROM enterprises WHERE sector IS NOT NULL AND TRIM(sector) <> ''")}
    targets = con.execute("""SELECT id, name, description, main_competitors, key_resources
        FROM enterprises WHERE sector IS NULL OR TRIM(sector) = ''""").fetchall()
    plans = {}
    for i, n, d, comp, kr in targets:
        labels, src, evidence = [], None, []
        strict = match_desc(onto, d, True) if d and len(d.strip()) >= 40 else []
        if strict:
            labels, src = [c[1] for c in strict[:2]], 'description_strict'
            evidence = strict[0][2]
        if not labels and comp:
            votes = Counter()
            for c in re.split(r'[;,]', comp):
                s = all_sect.get(nk(c))
                if s:
                    for lab in s.split(','):
                        if lab.strip():
                            votes[lab.strip()] += 1
            top = [l for l, v in votes.most_common(2) if v >= 2]
            if top:
                labels, src = top, 'competitors'
                evidence = [f'{l}:{votes[l]} votes' for l in top]
        if not labels:
            text_all = ' '.join(filter(None, [d, kr]))
            relaxed = match_desc(onto, text_all, False) if text_all.strip() else []
            if relaxed:
                labels, src = [relaxed[0][1]], 'description_relaxed'
                evidence = relaxed[0][2]
        if labels:
            plans[i] = {'name': n, 'labels': labels, 'source': src, 'evidence': evidence}
    return len(targets), plans


def main(apply_mode):
    onto = load_ontology()
    con = sqlite3.connect(DB)
    n_targets, plans = build_plans(con, onto)
    tiers = Counter(p['source'] for p in plans.values())
    print(f'fiches sans secteur: {n_targets} | affectations: {len(plans)} | par etage: {dict(tiers)}')
    if not apply_mode:
        print('(apercu seulement, utiliser --apply)')
        return
    set_context(con, 'enrich_sectors_tiered.py',
                'Affectation secteur/domaine des fiches sans secteur (description, concurrents)')
    try:
        with con:
            for i, p in plans.items():
                con.execute('UPDATE enterprises SET sector = ? WHERE id = ?',
                            (', '.join(p['labels']), i))
    finally:
        reset_context(con)
        con.commit()
    with open(AUDIT, 'w', encoding='utf-8') as f:
        json.dump({'timestamp': datetime.now().isoformat(timespec='seconds'),
                   'targets': n_targets, 'assigned': len(plans), 'tiers': dict(tiers),
                   'assignments': [{'id': i, **p} for i, p in sorted(plans.items())]},
                  f, ensure_ascii=False, indent=2)
    remaining = con.execute(
        "SELECT COUNT(*) FROM enterprises WHERE sector IS NULL OR TRIM(sector) = ''").fetchone()[0]
    print(f'applique. restent sans secteur: {remaining} | audit -> {os.path.relpath(AUDIT, ROOT)}')
    print('penser a: node scripts/backfill_sector_domains.js --apply')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    main(ap.parse_args().apply)
