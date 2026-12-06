const sqlite3 = require('sqlite3').verbose();

function openDatabase(dbPath) {
  return new Promise((resolve, reject) => {
    const db = new sqlite3.Database(dbPath, (error) => error ? reject(error) : resolve(db));
  });
}

function run(db, sql, params = []) {
  return new Promise((resolve, reject) => {
    db.run(sql, params, function onRun(error) {
      if (error) reject(error);
      else resolve({ changes: this.changes, lastID: this.lastID });
    });
  });
}

async function attributedWrite(dbPath, sql, params) {
  const db = await openDatabase(dbPath);
  db.configure('busyTimeout', 5000);
  let inTransaction = false;
  try {
    await run(db, 'BEGIN IMMEDIATE');
    inTransaction = true;
    const context = await run(db,
      'UPDATE change_log_context SET source = ?, description = ? WHERE id = 1 AND source IS NULL AND description IS NULL',
      ['api_enterprises', 'Enterprise write through the application API']);
    if (context.changes !== 1) throw new Error('Change log context is missing or already in use');
    const result = await run(db, sql, params);
    await run(db, 'UPDATE change_log_context SET source = NULL, description = NULL WHERE id = 1');
    await run(db, 'COMMIT');
    inTransaction = false;
    return result;
  } catch (error) {
    if (inTransaction) {
      try {
        await run(db, 'ROLLBACK');
      } catch (rollbackError) {
        throw new AggregateError([error, rollbackError], 'Enterprise write and rollback failed');
      }
    }
    throw error;
  } finally {
    await new Promise((resolve, reject) => db.close((error) => error ? reject(error) : resolve()));
  }
}

function runAttributed(dbPath, sql, params, callback) {
  attributedWrite(dbPath, sql, params).then(
    (result) => callback.call(result, null),
    (error) => callback.call(undefined, error),
  );
}

module.exports = { attributedWrite, runAttributed };
