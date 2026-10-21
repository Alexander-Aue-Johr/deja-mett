/** SQLite's disposable read model. No path from this module to canonical files. */
export const QUERY_ENGINE_VERSION = 'sql.js-1.14.2/query-1';
export const QUERY_ROW_LIMIT = 1000;

/** Recognize statement boundaries outside strings/comments before preparing SQL.
 * SQLite itself remains responsible for parsing; query_only is a second guard.
 * Do not use a semicolon split: quoted text and comments may contain semicolons.
 */
export function validateReadQuery(value) {
  const sql = String(value ?? '').replace(/^\uFEFF/, '').trim();
  if (!sql) throw new Error('Bitte eine SELECT-Abfrage eingeben.');
  if (sql.length > 100000 || sql.includes('\0')) throw new Error('Die SQL-Abfrage ist zu lang oder enthält ein ungültiges Zeichen.');
  const tokens = [];
  let i = 0, ended = false;
  while (i < sql.length) {
    const c = sql[i], next = sql[i + 1];
    if (/\s/.test(c)) { i++; continue; }
    if (c === '-' && next === '-') { i = sql.indexOf('\n', i + 2); if (i < 0) break; continue; }
    if (c === '/' && next === '*') {
      const end = sql.indexOf('*/', i + 2);
      if (end < 0) throw new Error('Ein SQL-Kommentar ist noch nicht geschlossen.');
      i = end + 2; continue;
    }
    if (ended) throw new Error('Bitte genau eine lesende Abfrage ausführen; mehrere SQL-Anweisungen sind nicht vorgesehen.');
    if (c === ';') { ended = true; i++; continue; }
    if (c === "'" || c === '"' || c === '`' || c === '[') {
      const quote = c === '[' ? ']' : c;
      let closed = false;
      for (i++; i < sql.length; i++) {
        if (sql[i] !== quote) continue;
        if (quote !== ']' && sql[i + 1] === quote) { i++; continue; }
        i++; closed = true; break;
      }
      if (!closed) throw new Error('Ein SQL-Text oder Bezeichner ist noch nicht geschlossen.');
      continue;
    }
    const word = /^[A-Za-z_][A-Za-z_0-9]*/.exec(sql.slice(i));
    if (word) {
      const name = word[0].toUpperCase();
      // REPLACE() is a scalar text function; REPLACE INTO is a write statement.
      tokens.push(name === 'REPLACE' && /^\s*\(/.test(sql.slice(i + word[0].length)) ? 'REPLACE_FUNCTION' : name);
      i += word[0].length;
    }
    else i++;
  }
  const explain = tokens[0] === 'EXPLAIN' && tokens[1] === 'QUERY' && tokens[2] === 'PLAN';
  const start = explain ? tokens[3] : tokens[0];
  if (!['SELECT', 'WITH'].includes(start)) throw new Error('Das Abfragelabor liest Daten: SELECT, WITH und EXPLAIN QUERY PLAN sind möglich.');
  const forbidden = new Set(['INSERT','UPDATE','DELETE','REPLACE','CREATE','ALTER','DROP','ATTACH','DETACH','VACUUM','PRAGMA','REINDEX','ANALYZE','BEGIN','COMMIT','ROLLBACK','SAVEPOINT','RELEASE','LOAD_EXTENSION','WRITEFILE','READFILE','EVAL']);
  const blocked = tokens.find(token => forbidden.has(token));
  if (blocked) throw new Error(`„${blocked}“ ist im lesenden Abfragelabor nicht vorgesehen. Die kanonischen Daten bleiben unverändert.`);
  return sql;
}

const identifier = value => {
  if (!/^[a-z_][a-z_0-9]*$/i.test(value)) throw new Error('Ungültiger Bezeichner in der relationalen Abbildung.');
  return '"' + value + '"';
};

export function makeReadOnly(db) {
  db.run('PRAGMA foreign_keys = ON');
  db.run('PRAGMA query_only = ON');
  return db;
}

/** The cached database and its editor metadata are one disposable unit. A
 * healthy SQLite file alone does not make incomplete facet metadata usable. */
export function validQueryMetadata(metadata, manifest) {
  if (String(metadata?.version) !== '1' || metadata.fingerprint !== manifest?.fingerprint) return false;
  const counts = ['tables', 'rows', 'measures', 'requirements', 'facts', 'indexableFacts', 'excludedFacts', 'concepts', 'assertions', 'documents'];
  if (!counts.every(key => Number.isInteger(metadata.stats?.[key]) && metadata.stats[key] >= 0 && metadata.stats[key] === manifest.stats?.[key])) return false;
  const facets = ['classifications', 'concepts', 'dimensions', 'documents', 'landUseCodes', 'mappingStatuses', 'meanings', 'modalities', 'origins', 'paymentBases', 'paymentKinds', 'paymentPeriods', 'paymentUnits', 'periods', 'programs', 'regions', 'relationStatuses', 'relationTypes', 'roles', 'rulePositions', 'units'];
  if (!facets.every(key => Array.isArray(metadata.facets?.[key]) && metadata.facets[key].every(option => option && typeof option.id === 'string' && typeof option.label === 'string'))) return false;
  if (!metadata.facets.concepts.every(concept => typeof concept.role === 'string' && Array.isArray(concept.aliases) && Array.isArray(concept.hidden_aliases))) return false;
  if (!Array.isArray(metadata.dictionary) || metadata.dictionary.length !== metadata.stats.tables) return false;
  const names = new Set();
  return metadata.dictionary.every(table => {
    if (!table || typeof table.name !== 'string' || names.has(table.name) || !Array.isArray(table.columns) || !table.columns.length) return false;
    names.add(table.name);
    return table.columns.every(column => column && typeof column.name === 'string' && typeof column.label === 'string');
  });
}

export function buildQueryDatabase(SQL, projection, onProgress = () => {}) {
  if (String(projection?.version) !== '1' || !Array.isArray(projection.tables) || !Array.isArray(projection.ddl) || !/^[a-f0-9]{64}$/.test(projection.fingerprint || '')) {
    throw new Error('Die relationale Abbildung fehlt oder hat ein nicht unterstütztes Format. Bitte den Katalog neu bauen.');
  }
  const db = new SQL.Database();
  try {
    db.run('PRAGMA foreign_keys = ON');
    db.run('BEGIN');
    db.run('PRAGMA defer_foreign_keys = ON');
    for (const ddl of projection.ddl) db.run(ddl);
    const total = projection.tables.reduce((sum, table) => sum + table.rows.length, 0);
    let done = 0;
    for (const table of projection.tables) {
      const columns = table.columns.map(identifier);
      const statement = db.prepare(`INSERT INTO ${identifier(table.name)} (${columns.join(',')}) VALUES (${columns.map(() => '?').join(',')})`);
      try {
        for (const row of table.rows) {
          if (!Array.isArray(row) || row.length !== columns.length) throw new Error('Unvollständige Zeile in ' + table.name);
          statement.run(row);
          done++;
        }
      } finally { statement.free(); }
      onProgress({stage:'building', message:'Beziehungen und Fakten werden verbunden …', progress:total ? done / total : 1, table:table.name});
    }
    db.run('CREATE TABLE __query_cache (key TEXT PRIMARY KEY, value TEXT NOT NULL)');
    db.run('INSERT INTO __query_cache VALUES (?, ?), (?, ?)', ['fingerprint', projection.fingerprint, 'engine', QUERY_ENGINE_VERSION]);
    const violations = db.exec('PRAGMA foreign_key_check');
    if (violations.some(result => result.values.length)) throw new Error('Die relationale Abbildung enthält ungültige Verknüpfungen.');
    db.run('COMMIT');
    const integrity = db.exec('PRAGMA quick_check');
    if (integrity[0]?.values[0]?.[0] !== 'ok') throw new Error('SQLite konnte die erzeugte Datenbank nicht bestätigen.');
    return makeReadOnly(db);
  } catch (error) { db.close(); throw error; }
}

export function restoreQueryDatabase(SQL, bytes, fingerprint) {
  const db = new SQL.Database(new Uint8Array(bytes));
  try {
    const meta = Object.fromEntries(db.exec('SELECT key, value FROM __query_cache')[0]?.values || []);
    if (meta.fingerprint !== fingerprint || meta.engine !== QUERY_ENGINE_VERSION) throw new Error('Veraltete SQLite-Abbildung.');
    if (db.exec('PRAGMA quick_check')[0]?.values[0]?.[0] !== 'ok') throw new Error('Beschädigter SQLite-Zwischenspeicher.');
    return makeReadOnly(db);
  } catch (error) { db.close(); throw error; }
}

export function executeReadQuery(db, sql, params = [], options = {}) {
  sql = validateReadQuery(sql);
  const maxRows = Math.min(QUERY_ROW_LIMIT, Math.max(1, Math.trunc(options.maxRows || QUERY_ROW_LIMIT)));
  makeReadOnly(db);
  const started = performance.now();
  const statement = db.prepare(sql);
  try {
    statement.bind(params);
    const columns = statement.getColumnNames(), rows = [];
    let truncated = false, cellTruncated = false, bytes = 0;
    while (statement.step()) {
      if (rows.length >= maxRows || bytes > 4_000_000) { truncated = true; break; }
      const row = statement.get().map(value => {
        if (value instanceof Uint8Array) return `[Binärwert · ${value.byteLength} Bytes]`;
        if (typeof value === 'string') {
          bytes += value.length * 2;
          if (value.length > 100000) { cellTruncated = true; return value.slice(0, 100000) + ' … [gekürzt]'; }
        }
        return value;
      });
      rows.push(row);
    }
    return {columns, rows, truncated, cellTruncated, maxRows, elapsedMs:Math.round((performance.now() - started) * 10) / 10};
  } finally { statement.free(); }
}
