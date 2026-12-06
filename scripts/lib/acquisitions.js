const { normalizeKey } = require('./text');

const DATE_SUFFIX = /^(?:(?:early|mid|late|debut|début|fin)\s+)?(?:(?:jan(?:uary|vier)?|feb(?:ruary)?|fev(?:rier)?|fév(?:rier)?|mar(?:ch|s)?|apr(?:il)?|avr(?:il)?|may|mai|jun(?:e)?|juin|jul(?:y)?|juil(?:let)?|aug(?:ust)?|aout|août|sep(?:t(?:ember|embre)?)?|oct(?:ober|obre)?|nov(?:ember|embre)?|dec(?:ember|embre)?|déc(?:embre)?)\s+)?(?:19|20)\d{2}(?:-\d{2}-\d{2})?(?:\s*[-–,]\s*~?\s*[$€]?\s*[\d.,]+\s*[a-z$€]*)?$/i;

function splitAcquisitions(value) {
  const items = [];
  let depth = 0;
  let start = 0;
  const text = String(value ?? '');
  for (let i = 0; i < text.length; i++) {
    if (text[i] === '(') depth++;
    else if (text[i] === ')') depth = Math.max(0, depth - 1);
    else if (text[i] === ',' && depth === 0) {
      const item = text.slice(start, i).trim();
      if (item) items.push(item);
      start = i + 1;
    }
  }
  const item = text.slice(start).trim();
  if (item) items.push(item);
  return items;
}

function parseAcquisition(item) {
  const text = item.trim();
  const match = text.match(/^(.*?)\s*\(([^()]*)\)\s*$/);
  if (!match || !match[1].trim() || !DATE_SUFFIX.test(match[2].trim())) {
    return { name: text, date: null };
  }
  return { name: match[1].trim(), date: match[2].trim() };
}

function acquisitionKey(name) {
  return normalizeKey(name, { parentheses: false });
}

function normalizeAcquisitions(value, canonicalMap) {
  if (!value || typeof value !== 'string') return value;
  const records = [];
  for (const item of splitAcquisitions(value)) {
    const parsed = parseAcquisition(item);
    const key = acquisitionKey(parsed.name);
    const canonical = canonicalMap.get(key);
    const name = canonical || parsed.name;
    const identity = canonical ? `canonical:${key}` : `literal:${parsed.name.toLowerCase()}`;
    const existing = records.filter((record) => record.key === identity);
    if (existing.some((record) => record.date === parsed.date)) continue;
    if (!parsed.date && existing.some((record) => record.date)) continue;
    if (parsed.date) {
      const undated = records.findIndex((record) => record.key === identity && !record.date);
      if (undated !== -1) {
        records[undated] = { key: identity, name, date: parsed.date };
        continue;
      }
    }
    records.push({ key: identity, name, date: parsed.date });
  }
  return records.map(({ name, date }) => date ? `${name} (${date})` : name).join(', ');
}

module.exports = { splitAcquisitions, parseAcquisition, acquisitionKey, normalizeAcquisitions };
