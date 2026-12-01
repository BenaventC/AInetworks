#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Install the enterprises change-log infrastructure (idempotent).

Creates:
  - change_log          : one row per creation, per modified business field, per deletion
  - change_log_context  : single-row table scripts fill in before writing so the
                          triggers can attribute the change (source + description)
  - triggers            : AFTER INSERT / AFTER UPDATE / AFTER DELETE on enterprises

Manual edits that do not set the context are still logged, with source 'unattributed'.
Derived or technical columns (logo_url, sector_domains, created_at, updated_at) are
not tracked to keep the log focused on business facts.

Usage:  python scripts/setup_change_log.py
Importable: ensure_change_log(connection)
"""
import os
import sqlite3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'database.db')

TRACKED_FIELDS = [
    'name', 'sector', 'organization_type', 'country', 'headquarter_city',
    'founded_year', 'description', 'website', 'capitalization', 'funds_raised',
    'revenue_millions', 'employees_count', 'main_investors', 'main_competitors',
    'participation', 'main_acquisitions', 'key_resources', 'strategic_partnerships',
    'is_validated', 'end_year', 'end_reason', 'company_status', 'profit_millions',
    'capex_millions', 'rd_expenses_millions', 'community_size', 'community_unit',
]

DDL = [
    '''CREATE TABLE IF NOT EXISTS change_log (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        enterprise_id   INTEGER,
        enterprise_name TEXT,
        operation       TEXT NOT NULL,  -- create | update | delete
        field           TEXT,           -- NULL for create/delete
        old_value       TEXT,
        new_value       TEXT,
        source          TEXT,           -- script/CSV at the origin, or 'unattributed'
        description     TEXT,           -- human-readable justification
        created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
    )''',
    '''CREATE TABLE IF NOT EXISTS change_log_context (
        id          INTEGER PRIMARY KEY CHECK (id = 1),
        source      TEXT,
        description TEXT
    )''',
    "INSERT OR IGNORE INTO change_log_context (id, source, description) VALUES (1, NULL, NULL)",
]

CTX_SOURCE = "COALESCE((SELECT source FROM change_log_context WHERE id = 1), 'unattributed')"
CTX_DESC = "(SELECT description FROM change_log_context WHERE id = 1)"


def _trigger_sql():
    insert_trg = f'''CREATE TRIGGER trg_enterprises_log_insert AFTER INSERT ON enterprises
BEGIN
  INSERT INTO change_log (enterprise_id, enterprise_name, operation, field, old_value, new_value, source, description)
  VALUES (NEW.id, NEW.name, 'create', NULL, NULL, NULL, {CTX_SOURCE}, {CTX_DESC});
END'''
    update_parts = []
    for f in TRACKED_FIELDS:
        update_parts.append(
            f"  INSERT INTO change_log (enterprise_id, enterprise_name, operation, field, old_value, new_value, source, description)\n"
            f"  SELECT NEW.id, NEW.name, 'update', '{f}', OLD.{f}, NEW.{f}, {CTX_SOURCE}, {CTX_DESC}\n"
            f"  WHERE OLD.{f} IS NOT NEW.{f};")
    update_trg = 'CREATE TRIGGER trg_enterprises_log_update AFTER UPDATE ON enterprises\nBEGIN\n' \
        + '\n'.join(update_parts) + '\nEND'
    delete_trg = f'''CREATE TRIGGER trg_enterprises_log_delete AFTER DELETE ON enterprises
BEGIN
  INSERT INTO change_log (enterprise_id, enterprise_name, operation, field, old_value, new_value, source, description)
  VALUES (OLD.id, OLD.name, 'delete', NULL, OLD.name, NULL, {CTX_SOURCE}, {CTX_DESC});
END'''
    return [insert_trg, update_trg, delete_trg]


def ensure_change_log(con):
    cur = con.cursor()
    for stmt in DDL:
        cur.execute(stmt)
    for name in ('trg_enterprises_log_insert', 'trg_enterprises_log_update', 'trg_enterprises_log_delete'):
        cur.execute(f'DROP TRIGGER IF EXISTS {name}')
    for stmt in _trigger_sql():
        cur.execute(stmt)
    con.commit()


def set_context(con, source, description):
    """Attribute subsequent writes; call reset_context() when done."""
    con.execute('UPDATE change_log_context SET source = ?, description = ? WHERE id = 1',
                (source, description))


def reset_context(con):
    con.execute('UPDATE change_log_context SET source = NULL, description = NULL WHERE id = 1')


def main():
    con = sqlite3.connect(DB)
    ensure_change_log(con)
    cur = con.cursor()
    n = cur.execute('SELECT COUNT(*) FROM change_log').fetchone()[0]
    trgs = [r[0] for r in cur.execute(
        "SELECT name FROM sqlite_master WHERE type='trigger' AND name LIKE 'trg_enterprises_log_%'")]
    print(f'change_log rows: {n}; triggers installed: {sorted(trgs)}')
    con.close()


if __name__ == '__main__':
    main()
