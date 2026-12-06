const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const sqlite3 = require('sqlite3').verbose();
const { attributedWrite } = require('../lib/attributed_write');

function run(db, sql, params = []) {
  return new Promise((resolve, reject) => {
    db.run(sql, params, function (error) {
      if (error) reject(error);
      else resolve(this);
    });
  });
}

function all(db, sql) {
  return new Promise((resolve, reject) => db.all(sql, (error, rows) => error ? reject(error) : resolve(rows)));
}

async function fixture(t) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'attributed-write-'));
  const dbPath = path.join(dir, 'test.db');
  const db = new sqlite3.Database(dbPath);
  t.after(async () => {
    await new Promise((resolve, reject) => db.close((error) => error ? reject(error) : resolve()));
    fs.rmSync(dir, { recursive: true });
  });
  await run(db, 'CREATE TABLE change_log_context (id INTEGER PRIMARY KEY, source TEXT, description TEXT)');
  await run(db, 'INSERT INTO change_log_context VALUES (1, NULL, NULL)');
  await run(db, 'CREATE TABLE enterprises (id INTEGER PRIMARY KEY, name TEXT UNIQUE)');
  await run(db, 'CREATE TABLE change_log (enterprise_id INTEGER, source TEXT)');
  await run(db, `CREATE TRIGGER record_insert AFTER INSERT ON enterprises BEGIN
    INSERT INTO change_log VALUES (NEW.id, (SELECT source FROM change_log_context WHERE id = 1));
  END`);
  return { db, dbPath };
}

test('attributes concurrent API writes and resets the shared context', async (t) => {
  const { db, dbPath } = await fixture(t);
  const results = await Promise.all([
    attributedWrite(dbPath, 'INSERT INTO enterprises (name) VALUES (?)', ['Cisco']),
    attributedWrite(dbPath, 'INSERT INTO enterprises (name) VALUES (?)', ['Nvidia']),
  ]);
  assert.equal(results.length, 2);
  assert.deepEqual(await all(db, 'SELECT source FROM change_log ORDER BY enterprise_id'),
    [{ source: 'api_enterprises' }, { source: 'api_enterprises' }]);
  assert.deepEqual(await all(db, 'SELECT source, description FROM change_log_context'),
    [{ source: null, description: null }]);
});

test('rolls back failed writes and does not overwrite another context', async (t) => {
  const { db, dbPath } = await fixture(t);
  await attributedWrite(dbPath, 'INSERT INTO enterprises (name) VALUES (?)', ['Cisco']);
  await assert.rejects(attributedWrite(dbPath, 'INSERT INTO enterprises (name) VALUES (?)', ['Cisco']), /UNIQUE/);
  assert.deepEqual(await all(db, 'SELECT source, description FROM change_log_context'),
    [{ source: null, description: null }]);
  await run(db, "UPDATE change_log_context SET source = 'batch' WHERE id = 1");
  await assert.rejects(attributedWrite(dbPath, 'INSERT INTO enterprises (name) VALUES (?)', ['Nvidia']), /in use/);
  assert.deepEqual(await all(db, 'SELECT source FROM change_log_context'), [{ source: 'batch' }]);
  assert.equal((await all(db, 'SELECT * FROM enterprises')).length, 1);
});
