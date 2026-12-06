const fs = require('fs');
const path = require('path');
const { openDb, APPLY, ROOT, withTransaction } = require('../../scripts/lib/db');
const { header, main } = require('../../scripts/lib/report');
const { loadOntology, domainsForSector } = require('../../scripts/lib/ontology');

const survivorId = 1686;
const duplicateId = 4900;
const auditPath = path.join(ROOT, 'exports', 'cisco_merge_20261205.json');
const backupPath = path.join(ROOT, 'database_backups', 'database_before_cisco_merge_20261205.db');
const listFields = {
  enterprises: ['main_investors', 'main_competitors', 'participation', 'main_acquisitions', 'strategic_partnerships'],
  investors: ['main_competitors', 'participations', 'acquisitions', 'ownership', 'strategic_partnerships'],
};

main(async () => {
  const db = openDb();
  try {
    const survivor = await db.get('SELECT * FROM enterprises WHERE id = ?', [survivorId]);
    const duplicate = await db.get('SELECT * FROM enterprises WHERE id = ?', [duplicateId]);
    if (!survivor || survivor.name !== 'Cisco') throw new Error('Unexpected Cisco survivor');
    if (!duplicate) {
      header('Fusion Cisco', { updates: 0, mode: APPLY ? 'APPLY' : 'PREVIEW' });
      return;
    }
    if (duplicate.name !== 'Cisco Systems') throw new Error('Unexpected duplicate record');
    const expected = {
      sector: 'Hardware, Infrastructure',
      main_competitors: 'Arista Networks, Juniper Networks, Huawei, Nokia, Palo alto Networks, Fortinet, CrowdStrike, Check Point, Microsoft, Zoom',
      strategic_partnerships: 'CACI International, Fabrinet, Leidos, Udemy',
      main_acquisitions: null,
      profit_millions: null,
    };
    for (const [field, value] of Object.entries(expected)) {
      if (survivor[field] !== value) throw new Error(`Unexpected Cisco ${field}`);
    }
    if (duplicate.sector !== 'Semiconductors, Hardware' ||
        duplicate.main_competitors !== 'Arista, Juniper, Broadcom' ||
        duplicate.strategic_partnerships !== 'Nvidia, Fabrinet' ||
        duplicate.profit_millions !== 13267 || !duplicate.main_acquisitions) {
      throw new Error('Unexpected Cisco Systems fields; review the merge');
    }

    const { labelToDomain } = loadOntology();
    const sector = 'Hardware, Infrastructure, Semiconductors';
    const changes = [{
      table: 'enterprises', id: survivorId, name: survivor.name, before: survivor,
      fields: {
        sector,
        sector_domains: domainsForSector(sector, labelToDomain),
        description: `${survivor.description}\nCisco is expanding into AI data centres through embedded photonics.`,
        main_competitors: `${survivor.main_competitors}, Broadcom`,
        strategic_partnerships: `${survivor.strategic_partnerships}, Nvidia`,
        main_acquisitions: duplicate.main_acquisitions,
        profit_millions: duplicate.profit_millions,
      },
    }];
    for (const [table, fields] of Object.entries(listFields)) {
      for (const field of fields) {
        const rows = await db.all(`SELECT id, name, ${field} AS value FROM ${table} WHERE ${field} LIKE ?`, ['%Cisco Systems%']);
        for (const row of rows) {
          if (table === 'enterprises' && row.id === duplicateId) continue;
          const value = row.value.replace(/\bCisco Systems\b/gi, 'Cisco')
            .replace(/\bCisco\s*,\s*Cisco(?=\s*(?:,|$))/gi, 'Cisco');
          if (value !== row.value) changes.push({
            table, id: row.id, name: row.name, field, before: row.value, after: value,
          });
        }
      }
    }
    const relationships = await db.all(
      'SELECT * FROM partnerships WHERE enterprise1_id = ? OR enterprise2_id = ?', [duplicateId, duplicateId]);
    for (const relation of relationships) {
      const first = relation.enterprise1_id === duplicateId ? survivorId : relation.enterprise1_id;
      const second = relation.enterprise2_id === duplicateId ? survivorId : relation.enterprise2_id;
      if (first === second || await db.get(
        'SELECT id FROM partnerships WHERE enterprise1_id = ? AND enterprise2_id = ? AND id <> ?',
        [first, second, relation.id])) throw new Error(`Relation collision for #${relation.id}`);
    }
    const histories = await db.all(
      'SELECT * FROM enterprise_metrics_history WHERE lower(enterprise_name) = lower(?)', [duplicate.name]);
    if (histories.length) throw new Error('Cisco Systems has historical metrics; review conflicts before merging');

    header('Fusion Cisco', {
      fields_and_references: changes.length, relationships: relationships.length,
      duplicate_to_delete: duplicateId, mode: APPLY ? 'APPLY' : 'PREVIEW',
    });
    for (const item of changes) console.log(`${item.table} #${item.id} ${item.name}: ${item.field || Object.keys(item.fields).join(', ')}`);
    if (!APPLY) return;
    if (!fs.existsSync(backupPath)) throw new Error('Required SQLite backup is missing');
    if (fs.existsSync(auditPath)) throw new Error('Audit already exists; refusing to overwrite it');

    const audit = {
      applied: false, backup: path.relative(ROOT, backupPath), survivor_before: survivor,
      duplicate_before: duplicate, changes, relationships_before: relationships,
      arbitration: 'Keep existing Cisco financial figures: the source and observation dates do not justify replacing them. Preserve conflicting Cisco Systems figures in this audit.',
    };
    fs.writeFileSync(auditPath, JSON.stringify(audit, null, 2), { encoding: 'utf8', flag: 'wx' });
    await withTransaction(db, async () => {
      const context = await db.get('SELECT source, description FROM change_log_context WHERE id = 1');
      if (!context || context.source !== null || context.description !== null) throw new Error('Change log context is in use');
      for (const [id, before] of [[survivorId, survivor], [duplicateId, duplicate]]) {
        const current = await db.get('SELECT * FROM enterprises WHERE id = ?', [id]);
        if (JSON.stringify(current) !== JSON.stringify(before)) throw new Error(`Enterprise #${id} changed after preview`);
      }
      await db.run('UPDATE change_log_context SET source = ?, description = ? WHERE id = 1',
        ['merge_cisco_20261205', 'Merge Cisco Systems into Cisco and update references']);
      for (const item of changes) {
        if (item.fields) {
          const fields = Object.keys(item.fields);
          const result = await db.run(`UPDATE enterprises SET ${fields.map((f) => `${f} = ?`).join(', ')}, updated_at = CURRENT_TIMESTAMP WHERE id = ?`,
            [...fields.map((f) => item.fields[f]), item.id]);
          if (result.changes !== 1) throw new Error('Cisco update failed');
        } else {
          const result = await db.run(`UPDATE ${item.table} SET ${item.field} = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ? AND ${item.field} IS ?`,
            [item.after, item.id, item.before]);
          if (result.changes !== 1) throw new Error(`Concurrent modification for ${item.table} #${item.id}`);
        }
      }
      for (const relation of relationships) {
        const result = await db.run(
          'UPDATE partnerships SET enterprise1_id = ?, enterprise2_id = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ? AND enterprise1_id = ? AND enterprise2_id = ?',
          [relation.enterprise1_id === duplicateId ? survivorId : relation.enterprise1_id,
            relation.enterprise2_id === duplicateId ? survivorId : relation.enterprise2_id,
            relation.id, relation.enterprise1_id, relation.enterprise2_id]);
        if (result.changes !== 1) throw new Error(`Concurrent modification for relationship #${relation.id}`);
      }
      const result = await db.run('DELETE FROM enterprises WHERE id = ? AND name = ?', [duplicateId, duplicate.name]);
      if (result.changes !== 1) throw new Error('Cisco Systems deletion failed');
      await db.run('UPDATE change_log_context SET source = NULL, description = NULL WHERE id = 1');
    });
    audit.applied = true;
    fs.writeFileSync(auditPath, JSON.stringify(audit, null, 2), 'utf8');
    console.log(`Audit: ${path.relative(ROOT, auditPath)}`);
  } finally {
    await db.close();
  }
});
