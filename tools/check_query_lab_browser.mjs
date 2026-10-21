#!/usr/bin/env node
/** Actual SQLite, keyboard and source navigation checks against the delivered dashboard. */
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import {runBrowserSuite} from '../tests/browser/browser-session.mjs';
import {prepareCatalogue, filterMeasures} from '../web/js/model.js';

const args=process.argv.slice(2), option=(key,fallback)=>args.includes(key)?args[args.indexOf(key)+1]:fallback;
if(args.includes('--help')){
 console.log('Usage: node tools/check_query_lab_browser.mjs [--url http://127.0.0.1:8765] [--output directory]');
 console.log('Requires the built catalogue/query projection, pinned local sql.js, original PDFs, Playwright and Chromium.');process.exit(0);
}
const raw=JSON.parse(await fs.readFile(new URL('../web/data/catalog.json',import.meta.url),'utf8'));
const catalogue=prepareCatalogue(raw),live=catalogue.measures.filter(m=>!['placeholder','external'].includes(m.status));
const expected=filterMeasures(live,{rules:[{action:'fertilise',modality:'prohibition'}]}).map(m=>m.id).sort();

function parseCSV(text){
 const rows=[];let row=[],cell='',quoted=false;
 text=text.replace(/^\uFEFF/,'');
 for(let i=0;i<text.length;i++){
  const c=text[i];
  if(c==='"'){if(quoted&&text[i+1]==='"'){cell+='"';i++;}else quoted=!quoted;}
  else if(!quoted&&c===';'){row.push(cell);cell='';}
  else if(!quoted&&(c==='\n'||c==='\r')){if(c==='\r'&&text[i+1]==='\n')i++;row.push(cell);rows.push(row);row=[];cell='';}
  else cell+=c;
 }
 if(cell||row.length){row.push(cell);rows.push(row);}return rows;
}
const report=await runBrowserSuite({name:'query-lab',url:option('--url','http://127.0.0.1:8765').replace(/\/$/,''),
 output:path.resolve(option('--output','test-results/query-lab')),viewport:{width:1440,height:1000},
 run:async({page,context,url,check,screenshot,report})=>{
  const requests=[];context.on('request',request=>requests.push(request.url()));
  const ready=async()=>{await page.locator('[data-ql-action="run"]').waitFor({timeout:60000});await page.waitForFunction(()=>!document.querySelector('[data-ql-action="run"]')?.disabled,null,{timeout:30000});};
  const count=async()=>Number((await page.locator('#ql-results-heading').innerText()).match(/[\d.]+/)?.[0].replaceAll('.',''));
  const run=async()=>{await page.locator('[data-ql-action="run"]').click();await ready();};
  const csv=async()=>{const wait=page.waitForEvent('download');await page.locator('[data-ql-action="csv"]').click();const download=await wait;return fs.readFile(await download.path(),'utf8');};
  const preset=async(id)=>{const button=page.locator(`[data-ql-preset="${id}"]`);if(!await button.isVisible())await page.locator('.ql-more-examples>summary').click();await button.click();await ready();};
  const sqlMode=async(sql)=>{await page.locator('[data-ql-action="mode-sql"]').first().click();await page.locator('[data-ql-sql]').fill(sql);await page.locator('[data-ql-sql]').press('Escape');};
  const saved=()=>page.evaluate(()=>JSON.parse(localStorage.getItem('deja-mett.query-lab.v1')));

  await check('SQLite is loaded on first Query Lab visit only; results agree with the existing fact filter',async()=>{
   await page.goto(url+'/#measures?region=BY');await page.locator('#catalogue-results .measure-title').first().waitFor();
   assert.equal(requests.some(x=>/query-(?:manifest|projection)\.json|sql-wasm/.test(x)),false);
   await page.locator('a.nav-item[href="#query"]').click();await ready();assert.equal(await count(),expected.length);
   const rows=parseCSV(await csv()),idColumn=rows[0].indexOf('measure_id');
   assert.deepEqual(rows.slice(1).map(row=>row[idColumn]).sort(),expected);
   assert.ok(requests.some(x=>x.includes('query-projection.json')));
   assert.match(await page.locator('[data-ql-status]').innerText(),/gebaut|bereit/);
   await page.locator('.ql-hero').scrollIntoViewIfNeeded();await screenshot('01-query-lab');return {measureCount:expected.length};
  });
  await check('Synonym lookup changes no condition until selection and is keyboard accessible',async()=>{
   const before=(await saved())?.state||null,sqlBefore=await page.locator('.ql-sql-preview').innerText();
   const input=page.locator('[data-ql-concept-search="0"]');await input.fill('Kalkung');
   await page.locator('[data-ql-concept="lime"]').first().waitFor();
   assert.equal(await page.locator('.ql-sql-preview').innerText(),sqlBefore);
   if(before)assert.deepEqual((await saved()).state,before);
   await input.press('Escape');assert.equal(await page.locator('[data-ql-concept="lime"]').count(),0);
   await input.fill('Mahd');await input.press('ArrowDown');await page.keyboard.press('Enter');
   const group=(await saved()).state.groups[0];assert.ok(group.action==='mow'||group.event==='mowing');
   await preset('fertilisation-ban');
  });
  await check('A bound liming exception narrows the same prohibition and opens the actual JSON and PDF',async()=>{
   await preset('liming-exception');
   if(!await page.locator('[data-ql-global="region"]').isVisible())await page.locator('.ql-location>summary').click();
   await page.locator('[data-ql-global="region"]').selectOption('BY');await run();
   assert.equal(await count(),19,'The existing Bavarian liming exception regression remains unchanged.');
   await page.evaluate(async()=>{const {SourceWorkspace}=await import('./js/source-workspace.js');for(const name of ['open','openJson']){const original=SourceWorkspace.prototype[name];SourceWorkspace.prototype[name]=function(...args){window.__querySource=this;return original.apply(this,args);};}});
   await page.locator('[data-ql-action="evidence"]').first().click();await page.locator('.ql-evidence-list article').first().waitFor();
   const article=page.locator('.ql-evidence-list article').first(),json=article.locator('[data-json-field]').first();
   const fid=await json.getAttribute('data-json-field');assert.ok(fid.startsWith('fact-'));
   const sources=(await article.locator('[data-sources]').first().getAttribute('data-sources')).split(',');
   const anchor=raw.annotations.find(x=>x.id===sources[0]);assert.ok(anchor);
   await json.click();await page.waitForFunction(()=>window.__querySource?.json?.root);
   const record=await page.evaluate(()=>{const j=window.__querySource.json;let value=j.root;for(const key of j.descriptor.pointer.slice(1).split('/').filter(Boolean))value=value[key.replaceAll('~1','/').replaceAll('~0','~')];return {file:j.descriptor.file,value};});
   assert.equal(record.file,'data/requirements.json');assert.equal(record.value.id,fid);assert.equal(record.value.modality,'prohibition');
   await page.locator('[data-json="close"]').click();await article.locator('[data-sources]').first().click();
   await page.waitForFunction(expected=>window.__querySource?.pdf?.documentId===expected.doc&&window.__querySource.pdf.pageNo===expected.page,{doc:anchor.doc,page:anchor.page});
   await page.locator('.pdf-page canvas').first().waitFor({state:'visible'});await screenshot('02-query-source');
   await page.locator('[data-source-ui="close"]').click();return {fact:fid,document:anchor.doc,physicalPage:anchor.page};
  });
  await check('Label preferences do not alter query results, SQL or the independent catalogue filter',async()=>{
   const before=await csv(),draft=await page.locator('.ql-sql-preview').innerText(),hash=page.url();
   const settings=page.locator('[data-class-label-settings]');await settings.locator('summary').click();
   for(const scheme of ['capri','jrc','jrc_csp','eurostat_animals'])await settings.locator(`[data-class-label-setting="systems"][value="${scheme}"]`).uncheck();
   await settings.locator('[data-class-label-close]').click();assert.equal(await csv(),before);assert.equal(await page.locator('.ql-sql-preview').innerText(),draft);assert.equal(page.url(),hash);
   await settings.locator('summary').click();await settings.locator('[data-class-label-preset="reset"]').click();await settings.locator('[data-class-label-close]').click();
   await page.goto(url+'/#measures?region=BY');await page.locator('#catalogue-results .measure-title').first().waitFor();assert.equal(await page.locator('[data-filter="region"]').inputValue(),'BY');
   await page.locator('a.nav-item[href="#query"]').click();await ready();assert.equal(await count(),19);
  });
  await check('Bausteine can be added, AND/OR changed and removed without SQL knowledge',async()=>{
   await page.locator('[data-ql-action="reset"]').click();await page.locator('[data-ql-action="palette"]').click();
   await page.locator('[data-ql-action="add-block"][data-ql-kind="fact"]').click();
   await page.locator('[data-ql-group="0"][data-ql-field="action"]').selectOption('fertilise');
   await page.locator('[data-ql-group="0"][data-ql-field="modality"]').selectOption('prohibition');
   await run();assert.equal(await count(),expected.length);
   await page.locator('[data-ql-action="palette"]').click();await page.locator('[data-ql-action="add-block"][data-ql-kind="fact"]').click();
   await page.locator('[data-ql-group="1"][data-ql-field="action"]').selectOption('mow');
   await page.locator('[data-ql-global="combine"]').selectOption('any');
   assert.equal((await saved()).state.combine,'any');await run();assert.ok(await count()>=expected.length);
   await page.locator('[data-ql-action="remove-block"][data-ql-index="1"]').click();await run();assert.equal(await count(),expected.length);
  });
  await check('Period comparisons retain their explicit catalog-absence qualification',async()=>{
   await preset('later-absence');assert.match(await page.locator('[data-ql-warnings]').innerText(),/nicht abgeschafft|kein Nachweis|Nicht im Katalog/);
   assert.ok(await count()>0);assert.equal((await saved()).state.region,'BY');
  });
  await check('Successor directions follow the canonical newer-to-older relation and disclose inferred status',async()=>{
   await preset('successors');
   const direction=page.locator('[data-ql-group="0"][data-ql-field="direction"]');
   assert.equal(await direction.inputValue(),'incoming');assert.match(await direction.locator('option:checked').innerText(),/Nachfolger/);
   let rows=parseCSV(await csv()),column=rows[0].indexOf('measure_id');assert.ok(rows.slice(1).some(row=>row[column]==='by-2007-g31-2012'));
   await direction.selectOption('outgoing');assert.match(await direction.locator('option:checked').innerText(),/Vorgänger/);
   if(!await page.locator('[data-ql-global="period"]').isVisible())await page.locator('.ql-location>summary').click();
   await page.locator('[data-ql-global="period"]').selectOption('p2023');await run();
   rows=parseCSV(await csv());column=rows[0].indexOf('measure_id');assert.ok(rows.slice(1).some(row=>row[column]==='by-2023-g31'));
   await page.locator('[data-ql-action="evidence"]').first().click();await page.locator('.ql-evidence-list article').first().waitFor();
   assert.match(await page.locator('.ql-evidence-list').innerText(),/Inhaltlich abgeleitet/);
   assert.match(await page.locator('.ql-evidence-list').innerText(),/Gespeicherte Begründung/);
   assert.equal(await page.locator('.ql-evidence-list blockquote').count(),0);
  });
  await check('A complete source query covers original and supplement evidence within the worker time limit',async()=>{
   await page.locator('[data-ql-action="reset"]').click();await page.locator('[data-ql-action="palette"]').click();
   await page.locator('[data-ql-action="add-block"][data-ql-kind="source"]').click();
   await page.locator('[data-ql-group="0"][data-ql-field="documentId"]').selectOption('doc-01');await run();
   assert.equal(await count(),197);
   await page.locator('[data-ql-action="evidence"]').first().click();await page.locator('.ql-evidence-list article').first().waitFor();
   const ids=await page.locator('.ql-evidence-list [data-sources]').evaluateAll(elements=>elements.flatMap(element=>element.dataset.sources.split(',')));
   assert.ok(ids.length);assert.ok(ids.every(id=>raw.annotations.find(source=>source.id===id)?.doc==='doc-01'));
  });
  await check('SQL completion offers current table columns after WHERE and Escape closes it',async()=>{
   await sqlMode('SELECT m.code FROM measures m WHERE ');await page.locator('[data-ql-sql]').press('Control+Space');
   await page.locator('[data-ql-suggestions] [role="option"]').first().waitFor();
   assert.match(await page.locator('[data-ql-suggestions]').innerText(),/m\.code|m\.region|m\.title/);
   await page.locator('[data-ql-sql]').press('ArrowDown');await page.locator('[data-ql-sql]').press('Enter');assert.ok((await page.locator('[data-ql-sql]').inputValue()).length>'SELECT m.code FROM measures m WHERE '.length);
   await page.locator('[data-ql-sql]').press('Control+Space');await page.locator('[data-ql-sql]').press('Escape');assert.equal(await page.locator('[data-ql-suggestions]').isVisible(),false);
  });
  await check('Manual SQL keeps duplicate column values and persists separately from the builder',async()=>{
   await page.locator('[data-ql-sql]').fill('SELECT 1 AS x, 2 AS x');await page.locator('[data-ql-sql]').press('Escape');await run();
   assert.deepEqual(await page.locator('.ql-result-table tbody tr').first().locator('td').allTextContents(),['1','2']);
   await page.locator('[data-ql-action="mode-builder"]').click();await page.locator('[data-ql-action="mode-sql"]').first().click();assert.equal(await page.locator('[data-ql-sql]').inputValue(),'SELECT 1 AS x, 2 AS x');
   await page.reload();await ready();assert.equal(await page.locator('[data-ql-sql]').inputValue(),'SELECT 1 AS x, 2 AS x');
   assert.match(await page.locator('[data-ql-status]').innerText(),/Gespeicherte Abbildung|Zwischenspeicher/);
  });
  await check('Writes and multiple statements fail; subsequent reads keep the full canonical count',async()=>{
   for(const sql of ['DELETE FROM measures','SELECT 1; DROP TABLE facts']){
    await page.locator('[data-ql-sql]').fill(sql);await page.locator('[data-ql-sql]').press('Escape');await run();assert.match(await page.locator('[data-ql-results]').innerText(),/nicht ausgeführt|lesend|Anweisungen/);
   }
   await page.locator('[data-ql-sql]').fill('SELECT COUNT(*) AS n FROM measures');await page.locator('[data-ql-sql]').press('Escape');await run();assert.equal(await page.locator('.ql-result-table tbody td').first().innerText(),String(raw.measures.length));
  });
  await check('Cancel and Reset stop a long query; no late result replaces a fresh draft',async()=>{
   const slow='WITH RECURSIVE forever(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM forever) SELECT sum(n) FROM forever';
   await page.locator('[data-ql-sql]').fill(slow);await page.locator('[data-ql-sql]').press('Escape');await page.locator('[data-ql-action="run"]').click();
   await page.locator('[data-ql-action="cancel"]').click();await ready();assert.match(await page.locator('[data-ql-results]').innerText(),/abgebrochen/i);
   await page.locator('[data-ql-sql]').fill('SELECT 7 AS answer');await page.locator('[data-ql-sql]').press('Escape');await run();assert.equal(await page.locator('.ql-result-table tbody td').innerText(),'7');
   await page.locator('[data-ql-sql]').fill(slow);await page.locator('[data-ql-sql]').press('Escape');await page.locator('[data-ql-action="run"]').click();
   await page.locator('[data-ql-action="reset"]').click();assert.equal((await saved()).state.groups.length,0);
   assert.match(await page.locator('#ql-results-heading').innerText(),/Hier erscheinen/);
   await run();assert.equal(await count(),live.length);
  });
  await check('Result limits and CSV describe exactly the returned rows',async()=>{
   await sqlMode('WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM n WHERE x<1200) SELECT x FROM n');await run();
   assert.match(await page.locator('#ql-results-heading').innerText(),/1\.000\+/);assert.match(await page.locator('[data-ql-results]').innerText(),/begrenzt/);
   assert.equal(parseCSV(await csv()).length,1001);
  });
  await check('A stale fingerprint or missing cache metadata triggers a real rebuild',async()=>{
   for(const damage of ['fingerprint','metadata']){
   await page.evaluate(async damage=>{
    const entries=await indexedDB.databases(),entry=entries.find(x=>x.name.startsWith('deja-mett.query.'));if(!entry)throw new Error('Missing SQLite cache');
    await new Promise((resolve,reject)=>{const opening=indexedDB.open(entry.name);opening.onerror=()=>reject(opening.error);opening.onsuccess=()=>{const db=opening.result,tx=db.transaction('current','readwrite'),store=tx.objectStore('current'),read=store.get('database');read.onsuccess=()=>{const value=read.result;if(damage==='fingerprint')value.fingerprint='0'.repeat(64);else delete value.metadata.facets;store.put(value,'database');};tx.oncomplete=()=>{db.close();resolve();};tx.onerror=()=>reject(tx.error);};});
   },damage);
   const before=requests.filter(x=>x.includes('query-projection.json')).length;await page.reload();await ready();
   assert.ok(requests.filter(x=>x.includes('query-projection.json')).length>before);assert.match(await page.locator('[data-ql-status]').innerText(),/gebaut/);
   }
  });
  await check('Narrow layout and keyboard-only reset/palette remain usable',async()=>{
   await page.setViewportSize({width:390,height:844});await page.emulateMedia({reducedMotion:'reduce'});await page.goto(url+'/#query');await ready();
   await page.locator('[data-ql-action="reset"]').focus();await page.keyboard.press('Enter');
   await page.locator('[data-ql-action="palette"]').focus();await page.keyboard.press('Enter');assert.equal(await page.locator('.ql-palette').isVisible(),true);
   await page.keyboard.press('Escape');assert.equal(await page.locator('.ql-palette').isVisible(),false);
   const dimensions=await page.evaluate(()=>({width:innerWidth,document:document.documentElement.scrollWidth,root:document.querySelector('.query-lab').getBoundingClientRect().width}));assert.ok(dimensions.document<=dimensions.width+1);assert.ok(dimensions.root<=dimensions.width);
   await page.locator('.ql-hero').scrollIntoViewIfNeeded();await screenshot('03-query-narrow');return dimensions;
  });
  await check('No application errors or failed local assets were observed',async()=>{
   assert.deepEqual(report.pageErrors,[]);assert.deepEqual(report.failedResponses,[]);
   assert.deepEqual(requests.filter(x=>/^https?:/.test(x)&&new URL(x).origin!==new URL(url).origin),[]);
  });
 }
});
process.exitCode=report.failed?1:0;
