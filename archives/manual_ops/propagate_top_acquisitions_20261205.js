const { openDb, APPLY, withTransaction } = require('../../scripts/lib/db');
const { header, writeAudit, main } = require('../../scripts/lib/report');

const groqSource = 'https://groq.com/newsroom/groq-and-nvidia-enter-non-exclusive-inference-technology-licensing-agreement-to-accelerate-ai-inference-at-global-scale';
const beatsSource = 'https://www.apple.com/newsroom/2014/05/28Apple-to-Acquire-Beats-Music-Beats-Electronics/';
const subsidiaryCases = [
  [93, 'Zoox', 'https://en.wikipedia.org/wiki/Zoox_(company)'],
  [2177, 'Splunk', 'https://en.wikipedia.org/wiki/Splunk'],
  [1589, 'Lazada', 'https://en.wikipedia.org/wiki/Lazada'],
  [1590, 'Ele.me', 'https://en.wikipedia.org/wiki/Ele.me'],
  [1593, 'UCWeb', 'https://en.wikipedia.org/wiki/UCWeb'],
  [1600, 'Cainiao', 'https://en.wikipedia.org/wiki/Cainiao'],
  [1722, 'Marketo', 'https://en.wikipedia.org/wiki/Marketo'],
  [3109, 'Annapurna Labs', 'https://en.wikipedia.org/wiki/Annapurna_Labs'],
  [4798, 'SkyBox Labs', 'https://en.wikipedia.org/wiki/SkyBox_Labs'],
];

main(async () => {
  const db = openDb();
  try {
    const updates = [];
    for (const [id, name, url] of subsidiaryCases) {
      const row = await db.get('SELECT id, name, organization_type FROM enterprises WHERE id = ?', [id]);
      if (!row || row.name !== name) throw new Error(`Unexpected enterprise #${id}`);
      if (row.organization_type !== 'Subsidiary') {
        const expected = id === 93 ? 'Private company' : null;
        if (row.organization_type !== expected) throw new Error(`Unexpected organization_type for ${name}`);
        updates.push({ table: 'enterprises', id, name, field: 'organization_type', before: expected,
          after: 'Subsidiary', sources: [url], reason: 'Current controlled operating entity documented as subsidiary.',
          reliability: 0.8, source_date: null, recency: null, priority: null });
      }
    }

    const apple = await db.get('SELECT name, main_acquisitions FROM enterprises WHERE id = 158');
    if (!apple || apple.name !== 'Apple') throw new Error('Unexpected Apple record');
    if (apple.main_acquisitions.includes('Beats Electronics (2020)')) {
      updates.push({ table: 'enterprises', id: 158, name: 'Apple', field: 'main_acquisitions',
        before: apple.main_acquisitions,
        after: apple.main_acquisitions.replace('Beats Electronics (2020)', 'Beats Electronics (2014)'),
        sources: [beatsSource, 'https://en.wikipedia.org/wiki/Beats_Electronics'],
        reason: 'Apple announced the transaction in 2014; the 2014 completion year is corroborated by the second source.',
        reliability: 1.0, source_date: '2014-05-28', recency: 0.35, priority: 0.7725 });
    } else if (!apple.main_acquisitions.includes('Beats Electronics (2014)')) {
      throw new Error('Unexpected Beats acquisition entry');
    }

    const netease = await db.get('SELECT name, main_acquisitions FROM enterprises WHERE id = 3033');
    if (!netease || netease.name !== 'NetEase') throw new Error('Unexpected NetEase record');
    if (netease.main_acquisitions.includes('SkyBox Labs (2021)')) {
      updates.push({ table: 'enterprises', id: 3033, name: 'NetEase', field: 'main_acquisitions',
        before: netease.main_acquisitions,
        after: netease.main_acquisitions.replace('SkyBox Labs (2021)', 'SkyBox Labs (2023)'),
        sources: ['https://en.wikipedia.org/wiki/SkyBox_Labs'],
        reason: 'SkyBox Labs was acquired by NetEase in January 2023, not 2021.',
        reliability: 0.8, source_date: null, recency: null, priority: null });
    } else if (!netease.main_acquisitions.includes('SkyBox Labs (2023)')) {
      throw new Error('Unexpected SkyBox Labs acquisition entry');
    }

    const nvidia = await db.get('SELECT name, main_acquisitions FROM enterprises WHERE id = 17');
    if (!nvidia || nvidia.name !== 'Nvidia') throw new Error('Unexpected Nvidia record');
    const groqEntry = /(?:^|,\s*)Groq\s*\(2025\)(?=,|$)/;
    if (groqEntry.test(nvidia.main_acquisitions)) {
      const after = nvidia.main_acquisitions.replace(groqEntry, '').replace(/^,\s*/, '');
      updates.push({ table: 'enterprises', id: 17, name: 'Nvidia', field: 'main_acquisitions',
        before: nvidia.main_acquisitions, after, sources: [groqSource],
        reason: 'Non-exclusive licensing agreement; Groq explicitly remains independent.',
        reliability: 1.0, source_date: '2025-12-24', recency: 0.9, priority: 0.965 });
    }
    const relation = await db.get('SELECT * FROM partnerships WHERE id = 109');
    if (!relation || relation.enterprise1_id !== 17 || relation.enterprise2_id !== 70) throw new Error('Unexpected Nvidia-Groq relation');
    const relationBefore = {
      type_relation: relation.type_relation, partnership_type: relation.partnership_type,
      description: relation.description, start_date: relation.start_date, sources_information: relation.sources_information,
    };
    const relationAfter = {
      type_relation: 'Technology licensing agreement', partnership_type: 'Technology Partnership',
      description: 'Non-exclusive licensing agreement for Groq inference technology; Groq remains independent.',
      start_date: '2025-12-24', sources_information: groqSource,
    };
    if (JSON.stringify(relationBefore) !== JSON.stringify(relationAfter)) {
      if (relation.type_relation !== 'Acquisition' || relation.partnership_type !== 'Acquisition / Integration, Acquisition' ||
          relation.description !== null || relation.start_date !== null || relation.sources_information !== null) {
        throw new Error('Unexpected Nvidia-Groq relation fields');
      }
      updates.push({ table: 'partnerships', id: 109, name: 'Nvidia -> Groq', before: relationBefore,
        after: relationAfter, sources: [groqSource], reason: 'Replace incorrect acquisition with the actual licensing partnership.',
        reliability: 1.0, source_date: '2025-12-24', recency: 0.9, priority: 0.965 });
    }

    header('Propagation des acquisitions verifiees', { updates: updates.length, mode: APPLY ? 'APPLY' : 'PREVIEW' });
    updates.forEach((item) => console.log(`${item.table} #${item.id} ${item.name}: ${item.field || 'relation'}`));
    if (!APPLY || !updates.length) return;

    await withTransaction(db, async () => {
      const context = await db.get('SELECT source, description FROM change_log_context WHERE id = 1');
      if (!context || context.source !== null || context.description !== null) throw new Error('Change log context is in use');
      await db.run('UPDATE change_log_context SET source = ?, description = ? WHERE id = 1',
        ['propagate_top_acquisitions_20261205', 'Source-verified acquisition and subsidiary corrections']);
      for (const item of updates) {
        if (item.table === 'enterprises') {
          const result = await db.run(
            `UPDATE enterprises SET ${item.field} = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ? AND ${item.field} IS ?`,
            [item.after, item.id, item.before]);
          if (result.changes !== 1) throw new Error(`Concurrent modification for ${item.name}`);
        } else {
          const result = await db.run(
            `UPDATE partnerships SET type_relation = ?, partnership_type = ?, description = ?, start_date = ?,
              sources_information = ?, updated_at = CURRENT_TIMESTAMP
             WHERE id = ? AND type_relation IS ? AND partnership_type IS ? AND description IS ?
               AND start_date IS ? AND sources_information IS ?`,
            [...Object.values(item.after), item.id, ...Object.values(item.before)]);
          if (result.changes !== 1) throw new Error('Concurrent modification for Nvidia-Groq relation');
        }
      }
      await db.run('UPDATE change_log_context SET source = NULL, description = NULL WHERE id = 1');
    });
    writeAudit('top400_acquisitions_propagation_20261205.json', {
      backup: 'database_backups/database_before_top400_acquisitions_20261205.db',
      notes: ['Wikipedia current classifications accessed 2026-12-05 have no source publication date; recency and priority remain unknown.',
        'Other audit candidates require source verification and are not changed.'],
      updates,
    });
  } finally {
    await db.close();
  }
});
