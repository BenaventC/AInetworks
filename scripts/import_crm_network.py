# -*- coding: utf-8 -*-
"""Import du lot AI_CRM_Network (35 editeurs CRM/IA + 265 relations sourcees).

Source : complementIren/AI_CRM_Network.zip (fallback Archives_Iren apres archivage).
Fill-only par defaut, unions pour les listes ; la description n'est remplacee que
si l'existante fait moins de 70 caracteres (source primaire plus fiable/recent).
Apercu par defaut, application avec --apply. Audit exports/crm_network_import_audit.json.
"""
import argparse, csv, io, json, os, re, sqlite3, sys, zipfile
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'database.db')
ZIP_PATHS = [
    os.path.join(ROOT, 'Complement_data', 'complement_Iren', 'AI_CRM_Network.zip'),
    os.path.join(ROOT, 'Complement_data', 'complement_Iren', 'Archives_Iren', 'AI_CRM_Network.zip'),
]
AUDIT = os.path.join(ROOT, 'exports', 'crm_network_import_audit.json')

sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from setup_change_log import set_context, reset_context  # noqa: E402

NAME_MAP = {'Xiaoshouyi / Neocrm': 'Neocrm'}

# champs scalaires fill-only
SCALARS = ['country', 'headquarter_city', 'founded_year', 'capitalization',
           'funds_raised', 'revenue_millions', 'profit_millions', 'company_status']
LISTS = ['main_investors', 'main_competitors', 'strategic_partnerships']

INVESTOR_TYPES = {'investor', 'shareholder_investor', 'owner_investor',
                  'strategic_investor', 'indirect_investor', 'accelerator'}
PARTNER_TYPES = {'strategic_partner', 'partner', 'integration', 'platform_partner',
                 'technology_partner', 'technology_relationship',
                 'implementation_partner', 'integration_partner',
                 'product_ecosystem_partner'}


def nk(s):
    return re.sub(r'[^a-z0-9]', '', (s or '').lower())


def load_zip():
    for p in ZIP_PATHS:
        if os.path.exists(p):
            return zipfile.ZipFile(p), p
    raise SystemExit('AI_CRM_Network.zip introuvable')


def read_csv(z, name):
    txt = z.read('AI_CRM_Network/data/' + name).decode('utf-8-sig')
    return list(csv.DictReader(io.StringIO(txt)))


def parse_usd_m(raw):
    """'838,809,000 USD | Period: FY2025 | ...' -> millions USD (float) ou None."""
    if not raw or raw.startswith('No verified'):
        return None
    m = re.match(r'\s*([\d,]+)\s*USD', raw)
    if not m:
        return None
    return round(int(m.group(1).replace(',', '')) / 1e6, 1)


def parse_year(raw):
    m = re.search(r'Period:\s*(?:FY)?(\d{4})', raw or '')
    return int(m.group(1)) if m else None


def clean_city(city):
    # 'San Mateo, CA' -> 'San Mateo'
    return re.sub(r',\s*[A-Z]{2}$', '', (city or '').strip()) or None


def build_sector(segment, business_model):
    seg = (segment or '').lower()
    labels = []
    if 'crm' in seg or 'sales' in seg:
        labels.append('Sales')
    if any(k in seg for k in ('customer service', 'customer experience', 'engagement',
                              'ccaas', 'knowledge management')):
        labels.append('Customer Experience')
    if 'marketing' in seg:
        labels.append('Marketing')
    if 'workflow' in seg:
        labels.append('Workflow & Productivity')
    if 'saas' in (business_model or '').lower() or 'subscription' in (business_model or '').lower():
        labels.append('SaaS')
    if not labels:
        labels = ['Sales', 'SaaS']
    return ', '.join(labels[:5])


def build_description(name, m):
    seg = (m.get('segment') or '').replace('\ufffd', '-').replace('\u2013', '-').strip().rstrip('.')
    parts = []
    if seg:
        parts.append(f"{name} is a {seg} software company.")
    for key in ('ai_summary', 'business_model', 'maturity_evidence'):
        v = (m.get(key) or '').replace('\ufffd', '-').strip()
        if v:
            parts.append(v if v.endswith('.') else v + '.')
    desc = re.sub(r'\s+', ' ', ' '.join(parts)).strip()
    return desc if len(desc) >= 70 else None


def union_list(existing, additions):
    items, seen = [], set()
    for chunk in ([existing or ''] + additions):
        for it in re.split(r'[;,]', chunk):
            it = it.strip()
            if it and nk(it) not in seen:
                seen.add(nk(it))
                items.append(it)
    return ', '.join(items) if items else None


def build_records(z):
    master = read_csv(z, 'CRM35_REVISED_company_master.csv')
    dataset = {r['company_name'].strip(): r for r in read_csv(z, 'projet_dataset.csv')}
    edges = read_csv(z, 'CRM35_REVISED_network_edges.csv')

    rel = {}  # source_company -> {'inv': [], 'comp': [], 'part': []}
    for e in edges:
        src = e['source_company'].strip()
        tgt = e['target_entity'].strip()
        typ = e['relationship_type'].strip()
        if e['relationship_status'].strip() == 'exited' or not tgt:
            continue
        d = rel.setdefault(src, {'inv': [], 'comp': [], 'part': []})
        if typ == 'competitor':
            d['comp'].append(tgt)
        elif typ in INVESTOR_TYPES:
            d['inv'].append(tgt)
        elif typ in PARTNER_TYPES:
            d['part'].append(tgt)

    records = []
    for m in master:
        raw_name = m['company_name'].strip()
        name = NAME_MAP.get(raw_name, raw_name)
        ds = dataset.get(raw_name, {})
        r = rel.get(raw_name, {'inv': [], 'comp': [], 'part': []})
        rec = {
            'name': name,
            'country': (m.get('country') or '').strip() or None,
            'headquarter_city': clean_city(m.get('headquarters_city')),
            'founded_year': int(m['founded_year']) if (m.get('founded_year') or '').isdigit() else None,
            'description': build_description(name, m),
            'sector': build_sector(m.get('segment'), m.get('business_model')),
            'company_status': 'Active',
            'capitalization': parse_usd_m(ds.get('market_cap')),
            'funds_raised': parse_usd_m(ds.get('funds_raised')),
            'revenue_millions': parse_usd_m(ds.get('revenue')),
            'profit_millions': parse_usd_m(ds.get('profit')),
            'cap_year': parse_year(ds.get('market_cap')),
            'main_investors': [ds.get('main_investors') or ''] + r['inv'],
            'main_competitors': [ds.get('main_competitors') or ''] + r['comp'],
            'strategic_partnerships': [ds.get('main_partners') or ''] + r['part'],
        }
        records.append(rec)
    return records


def run(apply_mode):
    z, zpath = load_zip()
    records = build_records(z)
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    existing = {nk(r['name']): dict(r) for r in con.execute('SELECT * FROM enterprises')}

    audit = {'source': os.path.basename(zpath), 'applied': apply_mode,
             'timestamp': datetime.now().isoformat(timespec='seconds'),
             'created': [], 'updated': [], 'unchanged': [], 'metrics': []}

    plans = []
    for rec in records:
        ex = existing.get(nk(rec['name']))
        if ex is None:
            fields = {k: rec[k] for k in ['name', 'sector', 'country', 'headquarter_city',
                                          'founded_year', 'description', 'company_status'] + SCALARS[3:7]
                      if rec.get(k) is not None}
            fields = {k: v for k, v in fields.items() if k != 'cap_year'}
            for lf in LISTS:
                v = union_list(None, rec[lf])
                if v:
                    fields[lf] = v
            fields['is_validated'] = 3
            plans.append(('create', rec, fields, None))
        else:
            sets = {}
            for f in SCALARS:
                if rec.get(f) is not None and (ex.get(f) in (None, '')):
                    sets[f] = rec[f]
            # description : remplacement si l'existante est indigente (<70c)
            if rec['description'] and len((ex.get('description') or '').strip()) < 70:
                sets['description'] = rec['description']
            for lf in LISTS:
                merged = union_list(ex.get(lf), rec[lf])
                if merged and merged != (ex.get(lf) or ''):
                    sets[lf] = merged
            if sets:
                plans.append(('update', rec, sets, ex['id']))
            else:
                plans.append(('unchanged', rec, {}, ex['id']))

    n_created = sum(1 for p in plans if p[0] == 'create')
    n_updated = sum(1 for p in plans if p[0] == 'update')
    print(f"preview: {n_created} creations | {n_updated} mises a jour | "
          f"{len(plans) - n_created - n_updated} inchangees")
    for action, rec, fields, eid in plans:
        if action == 'create':
            print(f"  + {rec['name']} [{fields.get('sector')}] {fields.get('country')}")
        elif action == 'update':
            print(f"  ~ {rec['name']} (#{eid}): {', '.join(sorted(fields))}")

    if not apply_mode:
        print('\n(apercu seulement, utiliser --apply)')
        return

    set_context(con, 'import_crm_network.py', 'Import lot AI_CRM_Network (35 editeurs CRM/IA)')
    try:
        with con:
            for action, rec, fields, eid in plans:
                if action == 'create':
                    cols = ', '.join(fields)
                    con.execute(f"INSERT INTO enterprises ({cols}) VALUES ({', '.join('?'*len(fields))})",
                                list(fields.values()))
                    audit['created'].append({'name': rec['name'], 'fields': sorted(fields)})
                elif action == 'update':
                    con.execute('UPDATE enterprises SET ' + ', '.join(f'{k}=?' for k in fields) +
                                ' WHERE id=?', list(fields.values()) + [eid])
                    audit['updated'].append({'name': rec['name'], 'id': eid, 'fields': sorted(fields)})
                else:
                    audit['unchanged'].append(rec['name'])
                # historique de capitalisation (valeur datee du zip)
                if rec['capitalization'] is not None and rec['cap_year']:
                    dup = con.execute('SELECT 1 FROM enterprise_metrics_history WHERE '
                                      'enterprise_name=? AND indicator=? AND year=?',
                                      (rec['name'], 'capitalization', rec['cap_year'])).fetchone()
                    if not dup:
                        con.execute('INSERT INTO enterprise_metrics_history '
                                    '(enterprise_name, indicator, year, value, unit) VALUES (?,?,?,?,?)',
                                    (rec['name'], 'capitalization', rec['cap_year'],
                                     rec['capitalization'], 'usd_m'))
                        audit['metrics'].append({'name': rec['name'], 'year': rec['cap_year'],
                                                 'capitalization_usd_m': rec['capitalization']})
    finally:
        reset_context(con)
        con.commit()

    os.makedirs(os.path.dirname(AUDIT), exist_ok=True)
    with open(AUDIT, 'w', encoding='utf-8') as f:
        json.dump(audit, f, ensure_ascii=False, indent=2)
    total = con.execute('SELECT COUNT(*) FROM enterprises').fetchone()[0]
    print(f"\napplique. enterprises={total} | audit -> {os.path.relpath(AUDIT, ROOT)}")


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    run(ap.parse_args().apply)
