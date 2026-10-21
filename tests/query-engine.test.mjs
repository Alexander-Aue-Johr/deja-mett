import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {createRequire} from 'node:module';
import {validateReadQuery, validQueryMetadata, buildQueryDatabase, restoreQueryDatabase, executeReadQuery} from '../web/js/query-engine.js';
import {createQueryClient} from '../web/js/query-client.js';

test('Read queries recognize quoted semicolons, comments, CTEs and query plans', () => {
  for (const sql of ["SELECT '; DROP TABLE t;' AS text; -- kept as text", '/* note; */ WITH x AS (SELECT 1) SELECT * FROM x;', 'EXPLAIN QUERY PLAN SELECT * FROM measures', "SELECT replace('a','a','b')", 'SELECT "UPDATE" FROM measures']) assert.equal(validateReadQuery(sql), sql);
  for (const sql of ['DELETE FROM measures', 'WITH x AS (SELECT 1) DELETE FROM measures', 'SELECT 1; SELECT 2', 'SELECT 1; PRAGMA query_only=OFF', 'EXPLAIN QUERY PLAN DELETE FROM measures', 'PRAGMA table_info(measures)', 'ATTACH DATABASE :x AS other', 'SELECT load_extension(:file)', 'SELECT 1; /*x*/ ;']) assert.throws(() => validateReadQuery(sql));
  assert.throws(() => validateReadQuery("SELECT 'open"), /geschlossen/);
  assert.throws(() => validateReadQuery('SELECT 1 /*'), /geschlossen/);
});

let SQL;
const vendor = new URL('../web/vendor/sql.js/1.14.2/sql-wasm.js', import.meta.url);
if (fs.existsSync(vendor)) {
  const module = {exports:{}};
  vm.runInNewContext(fs.readFileSync(vendor, 'utf8'), {module, exports:module.exports, require:createRequire(import.meta.url), __dirname:new URL('.',vendor).pathname, process, console, WebAssembly, TextDecoder, TextEncoder, Buffer, URL, fetch, setTimeout, clearTimeout}, {filename:vendor.pathname});
  SQL = await module.exports({wasmBinary:fs.readFileSync(new URL('sql-wasm.wasm',vendor))});
}
const runtime = {skip:!SQL && 'Pinned sql.js runtime missing; apply the SCE downloads before integration tests.'};
const fixture = () => ({version:'1',fingerprint:'a'.repeat(64),ddl:['CREATE TABLE measures (id TEXT PRIMARY KEY, title TEXT NOT NULL)','CREATE TABLE facts (id TEXT PRIMARY KEY, measure_id TEXT REFERENCES measures(id), value REAL)'],tables:[{name:'measures',columns:['id','title'],rows:[['one',"Düngung; 'quoted'"],['two','Keine Aussage']]},{name:'facts',columns:['id','measure_id','value'],rows:[['f1','one',5],['f2','one',null]]}]});

test('Incomplete cached editor metadata is rejected even when its fingerprint matches', () => {
  const stats={tables:2,rows:4,measures:2,requirements:0,facts:2,indexableFacts:2,excludedFacts:0,concepts:0,assertions:0,documents:0};
  const metadata={version:'1',fingerprint:'a'.repeat(64),stats,facets:Object.fromEntries('classifications concepts dimensions documents landUseCodes mappingStatuses meanings modalities origins paymentBases paymentKinds paymentPeriods paymentUnits periods programs regions relationStatuses relationTypes roles rulePositions units'.split(' ').map(key=>[key,[]])),dictionary:fixture().tables.map(table=>({name:table.name,columns:table.columns.map(name=>({name,label:name}))}))};
  const manifest={fingerprint:metadata.fingerprint,stats};
  assert.equal(validQueryMetadata(metadata,manifest),true);
  for(const change of [m=>delete m.facets,m=>delete m.dictionary,m=>delete m.stats,m=>m.facets.concepts=[null],m=>m.dictionary[0].columns=null,m=>m.stats.rows++,m=>m.fingerprint='b'.repeat(64)]){
    const broken=structuredClone(metadata);change(broken);assert.equal(validQueryMetadata(broken,manifest),false);
  }
  assert.equal(validQueryMetadata(null,manifest),false);
});

test('A real SQLite projection preserves types, bound values and foreign keys', runtime, () => {
  const db = buildQueryDatabase(SQL,fixture());
  try {
    const result = executeReadQuery(db,'SELECT id, title FROM measures WHERE id = $id',{$id:'one'});
    assert.deepEqual(JSON.parse(JSON.stringify(result.rows)), [['one',"Düngung; 'quoted'"]]);
    assert.equal(executeReadQuery(db,'SELECT value FROM facts WHERE id = ?', ['f2']).rows[0][0],null);
    assert.throws(() => db.run("INSERT INTO measures VALUES ('bad','bad')"), /readonly/);
    assert.equal(executeReadQuery(db,'SELECT COUNT(*) FROM measures').rows[0][0],2);
    assert.equal(executeReadQuery(db,"SELECT replace(title,'Düngung','Mahd') FROM measures WHERE id='one'").rows[0][0],"Mahd; 'quoted'");
  } finally { db.close(); }
  const bad=fixture();bad.tables[1].rows[0][1]='missing';
  assert.throws(() => buildQueryDatabase(SQL,bad), /Verknüpfungen/);
});

test('Cached SQLite is tied to its projection and stays read-only after export/restore', runtime, () => {
  const db=buildQueryDatabase(SQL,fixture()),bytes=db.export();db.close();
  assert.throws(() => restoreQueryDatabase(SQL,bytes,'b'.repeat(64)), /Veraltet/);
  const restored=restoreQueryDatabase(SQL,bytes,'a'.repeat(64));
  try {
    assert.equal(executeReadQuery(restored,'SELECT COUNT(*) FROM facts').rows[0][0],2);
    assert.throws(() => restored.run('DROP TABLE facts'), /readonly/);
  } finally { restored.close(); }
});

test('Query limits report truncation without inventing a total; empty queries keep columns', runtime, () => {
  const db=buildQueryDatabase(SQL,fixture());
  try {
    const capped=executeReadQuery(db,'SELECT * FROM measures ORDER BY id',[],{maxRows:1});
    assert.equal(capped.rows.length,1);assert.equal(capped.truncated,true);
    const full=executeReadQuery(db,'SELECT * FROM measures',[],{maxRows:2});assert.equal(full.truncated,false);
    const empty=executeReadQuery(db,"SELECT id FROM measures WHERE id='absent'");
    assert.equal(empty.columns[0],'id');assert.equal(empty.rows.length,0);
    assert.throws(() => executeReadQuery(db,'SELECT 1; DELETE FROM measures'));
    assert.equal(executeReadQuery(db,'SELECT COUNT(*) FROM measures').rows[0][0],2);
  } finally {db.close();}
});

function fakeWorkerFactory(log) {
  return () => {
    const worker = {onmessage:null, onerror:null, terminated:false, terminate(){this.terminated=true;}, postMessage(message){log.push({worker,message});}};
    return worker;
  };
}
test('The worker starts lazily and initialization is shared; cancel permits a clean restart', async () => {
  const log=[], client=createQueryClient({workerFactory:fakeWorkerFactory(log)});
  assert.equal(log.length,0);
  const first=client.initialize(), second=client.initialize();assert.equal(first,second);assert.equal(log.length,1);
  log[0].worker.onmessage({data:{id:log[0].message.id,type:'result',result:{fingerprint:'test'}}});
  await first;
  const running=client.query('SELECT 1');await Promise.resolve();
  const rejected=assert.rejects(running,{name:'AbortError'});
  client.cancel();await rejected;assert.equal(log[0].worker.terminated,true);
  const again=client.initialize();assert.notEqual(log.at(-1).worker,log[0].worker);
  log.at(-1).worker.onmessage({data:{id:log.at(-1).message.id,type:'result',result:{}}});await again;
  client.dispose();assert.throws(()=>client.initialize(),/geschlossen/);
});

test('A runaway query terminates the worker and rejects without freezing the page', async () => {
  const log=[],client=createQueryClient({workerFactory:fakeWorkerFactory(log),timeoutMs:15});
  const ready=client.initialize();log[0].worker.onmessage({data:{id:log[0].message.id,type:'result',result:{}}});await ready;
  await assert.rejects(client.query('WITH RECURSIVE x AS (SELECT 1 UNION ALL SELECT 1 FROM x) SELECT sum(1) FROM x'),{code:'QUERY_TIMEOUT'});
  assert.equal(log[0].worker.terminated,true);client.dispose();
});
