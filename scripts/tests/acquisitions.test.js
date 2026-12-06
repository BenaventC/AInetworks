const test = require('node:test');
const assert = require('node:assert/strict');
const { splitAcquisitions, parseAcquisition, acquisitionKey, normalizeAcquisitions } = require('../lib/acquisitions');

test('extracts dates without losing non-date parentheses or splitting commas within them', () => {
  assert.deepEqual(splitAcquisitions('Alpha(2025), Beta (2014 - 3,000), Gamma (Europe)'), [
    'Alpha(2025)', 'Beta (2014 - 3,000)', 'Gamma (Europe)'
  ]);
  assert.deepEqual(parseAcquisition('Alpha(2025)'), { name: 'Alpha', date: '2025' });
  assert.deepEqual(parseAcquisition('Beta (Mars 2023)'), { name: 'Beta', date: 'Mars 2023' });
  assert.deepEqual(parseAcquisition('Beta (2021, 19700)'), { name: 'Beta', date: '2021, 19700' });
  assert.deepEqual(parseAcquisition('Gamma (Europe)'), { name: 'Gamma (Europe)', date: null });
});

test('deduplicates undated and identical entries but preserves conflicting dates', () => {
  const names = new Map([[acquisitionKey('Run:ai'), 'Run:ai']]);
  assert.equal(
    normalizeAcquisitions('run:ai, RUN:AI(2024), Run:ai (2024), Run:ai (2025)', names),
    'Run:ai (2024), Run:ai (2025)'
  );
  assert.equal(normalizeAcquisitions('Acme (Europe), Acme (US)', new Map()), 'Acme (Europe), Acme (US)');
});

test('does not replace names when the canonical key is ambiguous', () => {
  assert.equal(normalizeAcquisitions('ACME (2020)', new Map([['acme', null]])), 'ACME (2020)');
  assert.equal(normalizeAcquisitions('A-B (2020), AB (2020)', new Map([['ab', null]])), 'A-B (2020), AB (2020)');
});
