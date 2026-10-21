/* Classic worker: the pinned local sql.js distribution provides initSqlJs. */
let database, metadata, initialization;
const enginePromise = import('./query-engine.js');
const runtimeBase = new URL('../vendor/sql.js/1.14.2/', self.location.href);
const manifestURL = new URL('../data/query-manifest.json', self.location.href);
const cacheName = 'deja-mett.query.' + new URL('../', self.location.href).pathname;
const status = value => self.postMessage({type:'status',status:value});

async function cacheOperation(mode, value) {
  if (!self.indexedDB) return null;
  return new Promise(resolve => {
    let settled = false;
    const finish = result => { if (!settled) { settled = true; clearTimeout(timer); resolve(result); } };
    const timer = setTimeout(() => finish(null), 2000);
    let opening;
    try { opening = indexedDB.open(cacheName, 1); } catch { finish(null); return; }
    opening.onupgradeneeded = () => opening.result.createObjectStore('current');
    opening.onerror = () => finish(null);
    opening.onblocked = () => finish(null);
    opening.onsuccess = () => {
      const db = opening.result;
      if (settled) { db.close(); return; }
      let transaction;
      try { transaction = db.transaction('current', mode === 'get' ? 'readonly' : 'readwrite'); }
      catch { db.close(); finish(null); return; }
      const store = transaction.objectStore('current');
      const operation = mode === 'get' ? store.get('database') : store.put(value, 'database');
      let result = null;
      operation.onsuccess = () => { result = mode === 'get' ? operation.result : true; };
      transaction.oncomplete = () => { db.close(); finish(result); };
      transaction.onerror = transaction.onabort = () => { db.close(); finish(null); };
    };
  });
}

async function fetchJSON(url) {
  const response = await fetch(url, {cache:'no-store'});
  if (!response.ok) throw new Error(`Die Abfragebasis ist nicht erreichbar (${response.status}). Bitte den Katalog mit python start.py neu bauen.`);
  return response.json();
}

async function initialize() {
  const engine = await enginePromise;
  status({stage:'loading',message:'Abfragebasis wird geprüft …',progress:0});
  const manifest = await fetchJSON(manifestURL);
  if (String(manifest.version) !== '1' || !/^[a-f0-9]{64}$/.test(manifest.fingerprint || '')) throw new Error('Die Abfragebasis hat ein unbekanntes Format. Bitte den Katalog neu bauen.');
  const runtime = (async () => {
    if (!self.initSqlJs) importScripts(new URL('sql-wasm.js', runtimeBase).href);
    return self.initSqlJs({locateFile: file => new URL(file, runtimeBase).href});
  })();
  const [SQL, cached] = await Promise.all([runtime, cacheOperation('get')]);
  if (cached?.fingerprint === manifest.fingerprint && cached?.engineVersion === engine.QUERY_ENGINE_VERSION && engine.validQueryMetadata(cached.metadata, manifest)) {
    try {
      database = engine.restoreQueryDatabase(SQL, cached.bytes, manifest.fingerprint);
      metadata = {...cached.metadata,cacheStatus:'cached'};
      status({stage:'ready',message:'SQLite bereit · aus lokalem Zwischenspeicher',progress:1,cacheStatus:'cached'});
      return metadata;
    } catch { /* An old or damaged cache is disposable. Rebuild from this manifest. */ }
  }
  status({stage:'loading',message:'Fakten, Begriffe und Quellen werden geladen …',progress:0.05});
  const projectionURL = new URL(manifest.url || 'query-projection.json', manifestURL);
  if (projectionURL.origin !== manifestURL.origin || !projectionURL.pathname.startsWith(new URL('./', manifestURL).pathname)) throw new Error('Die Abfragebasis muss aus dem lokalen Katalog stammen.');
  const projection = await fetchJSON(projectionURL);
  if (projection.fingerprint !== manifest.fingerprint) throw new Error('Der Katalog hat sich während des Ladens geändert. Bitte das Abfragelabor erneut öffnen.');
  metadata = {version:projection.version, fingerprint:projection.fingerprint, facets:projection.facets, dictionary:projection.dictionary, stats:projection.stats, cacheStatus:'built'};
  if (!engine.validQueryMetadata(metadata, manifest)) throw new Error('Die Abfragebasis enthält unvollständige Begriffs- oder Tabellenangaben. Bitte den Katalog neu bauen.');
  database = engine.buildQueryDatabase(SQL, projection, status);
  const bytes = database.export();
  engine.makeReadOnly(database); // sql.js export reopens the connection; restore its guards.
  const stored = await cacheOperation('put', {fingerprint:projection.fingerprint,engineVersion:engine.QUERY_ENGINE_VERSION,bytes,metadata});
  metadata.cacheStatus = stored ? 'built' : 'session';
  status({stage:'ready',message:stored ? 'SQLite aufgebaut · lokal gespeichert' : 'SQLite bereit · für diese Sitzung',progress:1,cacheStatus:metadata.cacheStatus});
  return metadata;
}

self.onmessage = async ({data}) => {
  try {
    if (!initialization) initialization = initialize().catch(error => { initialization = null; throw error; });
    const info = await initialization;
    let result;
    if (data.type === 'init') result = info;
    else if (data.type === 'query') result = (await enginePromise).executeReadQuery(database, data.sql, data.params, data.options);
    else throw new Error('Unbekannte Abfrageoperation.');
    self.postMessage({id:data.id,type:'result',result});
  } catch (error) { self.postMessage({id:data.id,type:'error',message:error.message || String(error)}); }
};
