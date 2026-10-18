/** Original model functions + complete canonical registry, not visual mocks. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as M from '../web/js/model.js';
import {taxonomyIndex,layoutTaxonomy,zoomTransform,fitTransform,safeSourceURL} from '../web/js/taxonomy-model.js';
const read=p=>JSON.parse(fs.readFileSync(new URL('../'+p,import.meta.url),'utf8'));
const raw=read('web/data/catalog.json'),data=M.prepareCatalogue(raw),live=data.measures.filter(m=>!['placeholder','external'].includes(m.status));
const ids=xs=>xs.map(m=>m.id).sort();
const registry=read('data/taxonomies.json');

test('Full registry has disjoint qualified namespaces and every old/expanded definition',()=>{
 for(const [scheme,tree] of Object.entries(registry.schemes)){
  const map=new Map(tree.nodes.map(n=>[n.id,n]));assert.equal(map.size,tree.nodes.length);
  for(const d of raw.vocabularies[scheme])assert.equal(map.get(d.id)?.kind,'class',d.id);
  for(const n of tree.nodes){let p=n;const seen=new Set();while(p){assert.ok(!seen.has(p.id),p.id);seen.add(p.id);if(p.parent_id)assert.ok(map.has(p.parent_id));p=map.get(p.parent_id);}}
 }
 assert.equal(raw.vocabularies.jrc.length,365);assert.equal(raw.vocabularies.capri.length,435);assert.equal(raw.vocabularies.jrc_csp.length,14);
 assert.ok(registry.schemes.capri.nodes.some(n=>n.id==='capri:regio_row:GRAS'));
 assert.ok(registry.schemes.capri.nodes.some(n=>n.id==='capri:supply_activity:GRAS'));
});
test('Source anomalies are explicit, not silently renamed or made selectable',()=>{
 const idx=taxonomyIndex(registry,'jrc');assert.equal(idx.nodes.get('jrc:A561').parent_id,'jrc:A65X');
 const unknown=idx.nodes.get('jrc:W14X');assert.equal(unknown.kind,'unverified_group');assert.equal(unknown.description,null);assert.match(unknown.source_note,/nicht enthalten/);
 assert.ok(!raw.vocabularies.jrc.some(d=>d.id===unknown.id));assert.ok(idx.nodes.get('jrc:012').source_note);
});
test('CSP aliases equal supplied institutional JSON and there are no invented definitions',()=>{
 const original=read('docs/sources/jrc_csp_institut_v10_4.json'),idx=taxonomyIndex(registry,'jrc_csp');
 for(const group of Object.values(original.capri_codes))for(const [code,item]of Object.entries(group)){
  const n=idx.nodes.get('jrc-csp:'+code);assert.deepEqual(n.aliases,item.dt_alias||[]);assert.deepEqual(n.action_aliases,item.dt_handlung||[]);assert.equal(n.description,null);
 }
});
test('Variable-height graph reserves distinct bands for siblings in every taxonomy',()=>{
 for(const scheme of ['jrc','capri','jrc_csp']){
  const index=taxonomyIndex(registry,scheme),heights=new Map(index.tree.nodes.map((n,i)=>[n.id,70+(i%7)*40]));
  const layout=layoutTaxonomy(index,heights,{focusId:scheme==='jrc'?'jrc:F112':null});
  assert.equal(layout.boxes.size,index.nodes.size);
  for(const ids of index.children.values()){
   const boxes=ids.map(id=>layout.boxes.get(id)).sort((a,b)=>a.y-b.y);
   for(let i=1;i<boxes.length;i++)assert.ok(boxes[i].y>=boxes[i-1].y+boxes[i-1].h,scheme+' '+boxes[i].id);
  }
 }
});
test('Zoom stays under cursor, can fit the entire large registry, and rejects unsafe source URLs',()=>{
 const a={k:.8,x:300,y:-90},p={x:150,y:120},b=zoomTransform(a,p,1.7);
 assert.ok(Math.abs((p.x-a.x)/a.k-(p.x-b.x)/b.k)<1e-6);assert.ok(Math.abs((p.y-a.y)/a.k-(p.y-b.y)/b.k)<1e-6);
 const fitted=fitTransform({x:0,y:0,w:3000,h:100000},{w:1000,h:600});assert.ok(100000*fitted.k<=600);
 assert.equal(safeSourceURL('javascript:alert(1)'), '');assert.equal(safeSourceURL('file:///etc/passwd'),'');assert.ok(safeSourceURL('https://example.org/a'));
});
test('Code-only search excludes classification codes, title and requirement mentions',()=>{
 const found=M.filterMeasures(live,{q:'K10',searchMode:'code'});assert.ok(found.length);assert.ok(found.every(m=>M.norm(m.code).includes('k10')));
 assert.equal(M.filterMeasures(live,{q:'L132',searchMode:'code'}).length,0);
 assert.ok(M.filterMeasures(live,{q:'L132',searchMode:'all'}).length>0);
 assert.ok(M.filterMeasures(live,{q:'K10',searchMode:'requirements'}).length>found.length);
});
test('Title and requirement search use their own original text only and unknown modes use All',()=>{
 for(const mode of ['title','requirements'])for(const q of ['Hüteschafhaltung','Düngung','Teiche']){
  const key=mode==='title'?'_searchTitle':'_searchRequirements';assert.deepEqual(ids(M.filterMeasures(live,{q,searchMode:mode})),ids(live.filter(m=>m[key].includes(M.norm(q)))));
 }
 assert.deepEqual(ids(M.filterMeasures(live,{q:'K10',searchMode:'unknown'})),ids(M.filterMeasures(live,{q:'K10'})));
});
test('Every dropdown count equals an actual independently filtered result list',()=>{
 for(const state of [{},{region:'NW'},{region:'BY',q:'Teich',searchMode:'requirements'},{classHierarchy:{jrc:'direct'}}]){
  for(const scheme of ['jrc','jrc_csp','capri']){
   const rows=M.classificationCountOptions(live,state,scheme);assert.equal(rows.length,raw.vocabularies[scheme].length);
   // Include populated, zero, parent and namespace variants without 3*800 expensive queries.
   const sample=rows.filter((r,i)=>r.count>0&&i%4===0||i%61===0||['P21X','P211','F11X','GRAS','SHGT'].includes(r.code));
   for(const row of sample){assert.equal(row.count,M.filterMeasures(live,{...state,[scheme]:row.id}).length,JSON.stringify([state,scheme,row.id]));assert.equal(row.disabled,row.count===0);}
  }
 }
});
test('Current category and its own facets do not hide alternative category counts',()=>{
 for(const scheme of ['jrc_csp','jrc','capri']){
  const id=raw.vocabularies[scheme][0].id,a=M.classificationCountOptions(live,{region:'BY'},scheme);
  const b=M.classificationCountOptions(live,{region:'BY',[scheme]:id,classFacets:{[scheme]:{species:['nonexistent']}}},scheme);
  assert.deepEqual(a.map(r=>[r.id,r.count]),b.map(r=>[r.id,r.count]));
 }
});
test('Zero-result region still lists every class and disables every option',()=>{
 for(const scheme of ['capri','jrc','jrc_csp']){const rows=M.classificationCountOptions(live,{region:'SH'},scheme);assert.equal(rows.length,raw.vocabularies[scheme].length);assert.ok(rows.every(r=>r.count===0&&r.disabled));}
});
test('JRC hierarchy uses explicit ancestry; CAPRI table groups never broaden assignment filters',()=>{
 for(const [parent,child]of [['P21X','P211'],['L13X','L132'],['G22X','G221']]){
  const a=new Set(ids(M.filterMeasures(live,{jrc:'jrc:'+parent})));assert.ok(M.filterMeasures(live,{jrc:'jrc:'+child}).every(m=>a.has(m.id)));
 }
 assert.equal(M.filterMeasures(live,{capri:'capri:table:regio_row'}).length,0);
});
