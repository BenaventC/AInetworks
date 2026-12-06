const fs = require('fs');
const path = require('path');
const { openDb, ROOT } = require('./lib/db');
const { header, writeAudit, main } = require('./lib/report');
const { splitAcquisitions, parseAcquisition, acquisitionKey } = require('./lib/acquisitions');

main(async () => {
  const db = openDb();
  try {
    const enterprises = await db.all('SELECT id, name, organization_type, company_status FROM enterprises ORDER BY id');
    const byName = new Map();
    for (const enterprise of enterprises) {
      const key = acquisitionKey(enterprise.name);
      if (!byName.has(key)) byName.set(key, []);
      byName.get(key).push(enterprise);
    }

    const top = await db.all(`
      SELECT id, name, main_acquisitions,
        MAX(IFNULL(CAST(capitalization AS REAL), 0), IFNULL(CAST(funds_raised AS REAL), 0)) AS score_millions
      FROM enterprises
      WHERE IFNULL(CAST(capitalization AS REAL), 0) > 100
         OR IFNULL(CAST(funds_raised AS REAL), 0) > 10
      ORDER BY score_millions DESC, name
      LIMIT 400
    `);
    const entries = [];
    const placeholders = [];
    for (const [index, owner] of top.entries()) {
      const groups = new Map();
      for (const raw of splitAcquisitions(owner.main_acquisitions)) {
        if (/^(?:n\/?a|none|null|unknown|-)$/i.test(raw)) {
          placeholders.push({ rank: index + 1, owner: owner.name, raw });
          continue;
        }
        const parsed = parseAcquisition(raw);
        const key = acquisitionKey(parsed.name);
        const matches = byName.get(key) || [];
        const entry = {
          rank: index + 1, owner_id: owner.id, owner: owner.name, raw,
          name: parsed.name, date: parsed.date,
          matches,
          match_status: matches.length === 0 ? 'unmatched' : matches.length === 1 ? 'matched' : 'ambiguous',
          duplicate_in_list: false,
          conflicting_dates: false,
          review: matches.length === 1 && matches[0].organization_type !== 'Subsidiary'
            ? 'verify acquisition and current subsidiary status' : 'verify acquisition and current control',
        };
        entries.push(entry);
        if (!groups.has(key)) groups.set(key, []);
        groups.get(key).push(entry);
      }
      for (const group of groups.values()) {
        if (group.length < 2) continue;
        const dates = new Set(group.map((item) => item.date).filter(Boolean));
        group.forEach((item) => {
          item.duplicate_in_list = true;
          item.conflicting_dates = dates.size > 1;
        });
      }
    }
    const counts = {
      top_companies: top.length,
      companies_with_acquisitions: new Set(entries.map((entry) => entry.owner_id)).size,
      entries: entries.length,
      matched: entries.filter((entry) => entry.match_status === 'matched').length,
      ambiguous: entries.filter((entry) => entry.match_status === 'ambiguous').length,
      unmatched: entries.filter((entry) => entry.match_status === 'unmatched').length,
      duplicate_entries: entries.filter((entry) => entry.duplicate_in_list).length,
      conflicting_date_entries: entries.filter((entry) => entry.conflicting_dates).length,
      placeholders: placeholders.length,
    };
    header('Audit des acquisitions du top 400', counts);
    writeAudit('top400_acquisitions_audit.json', {
      ranking: 'max(capitalization, funds_raised), eligible if capitalization > 100 or funds_raised > 10, USD millions',
      counts, companies: top, entries, placeholders,
    });
    const columns = ['rank', 'owner', 'raw', 'name', 'date', 'match_status', 'matched_id',
      'matched_name', 'organization_type', 'company_status', 'review', 'duplicate_in_list', 'conflicting_dates'];
    const csvValue = (value) => `"${String(value ?? '').replace(/"/g, '""')}"`;
    const rows = entries.map((entry) => {
      const match = entry.matches.length === 1 ? entry.matches[0] : {};
      return { ...entry, matched_id: match.id, matched_name: match.name,
        organization_type: match.organization_type, company_status: match.company_status };
    });
    const csv = [columns.join(','), ...rows.map((row) => columns.map((col) => csvValue(row[col])).join(','))].join('\r\n') + '\r\n';
    const csvPath = path.join(ROOT, 'exports', 'top400_acquisitions_audit.csv');
    fs.writeFileSync(csvPath, '\ufeff' + csv, 'utf8');
    console.log(`CSV : ${path.relative(ROOT, csvPath)}`);
  } finally {
    await db.close();
  }
});
