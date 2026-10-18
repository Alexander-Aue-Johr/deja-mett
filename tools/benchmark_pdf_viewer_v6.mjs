#!/usr/bin/env node
/** Structural benchmark of the actual old/new SourceViewer implementations.
 * node tools/benchmark_pdf_viewer_v6.mjs --baseline /path/to/unpacked-v5/deja-mett
 * No browser/GPU timing claim: PDF drawing and DOM layout are controlled doubles.
 */
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {resolve,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {prepareCatalogue} from '../web/js/model.js';
import {makePdfFixture} from '../tests/helpers/pdf-fixture.mjs';

const args=process.argv.slice(2),baselineArg=args[args.indexOf('--baseline')+1];
if(!args.includes('--baseline')||!baselineArg){console.error('Aufruf: node tools/benchmark_pdf_viewer_v6.mjs --baseline /Pfad/zum/entpackten/deja-mett-v5');process.exit(2);}
const root=resolve(dirname(fileURLToPath(import.meta.url)),'..'),baseline=resolve(baselineArg);
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
const oldSource=readFileSync(resolve(baseline,'web/js/pdf-viewer.js'),'utf8'),newSource=readFileSync(resolve(root,'web/js/pdf-viewer.js'),'utf8'),catalogueBytes=readFileSync(resolve(baseline,'web/data/catalog.json'));
const data=prepareCatalogue(JSON.parse(catalogueBytes)),relation=data.relations.find(r=>r.id==='rel-529c29012e2f28ca');assert.ok(relation);
const input={measureId:relation.from,refs:relation.source_refs,label:relation.description},rows=[];
const originalGet=data.related.get;
try{
 for(const [version,viewerSource] of [['v5',oldSource],['v6',newSource]]){
  let relationLookups=0;data.related.get=function(id){relationLookups++;return originalGet.call(this,id);};
  const f=makePdfFixture(data,{viewerSource}),clicks=[];let previous=null;
  for(let click=1;click<=3;click++){
   await f.viewer.open(input);f.intersect([55,56,57]);await f.flush();
   const cumulative={shell_replacements:f.stats.shellWrites,page_container_replacements:f.stats.pageWrites,overlay_buttons_created:f.stats.overlays,canvas_created:f.stats.canvases,pdf_loader_calls:f.stats.pdfRequests,pdf_page_requests:f.stats.getPages.length,pdf_render_calls:f.stats.renders.length,overlay_attribute_changes:f.stats.boxWrites,related_map_lookups:relationLookups};
   const delta=Object.fromEntries(Object.entries(cumulative).map(([key,value])=>[key,value-(previous?.[key]||0)]));
   clicks.push({click,new_work:delta,mounted_overlay_buttons:f.viewer.highlightGroups.length});previous=cumulative;
   if(version==='v6'&&click>1)for(const [key,value] of Object.entries(delta))assert.equal(value,0,`Gleiche Quelle, Klick ${click}: ${key}`);
  }
  rows.push({version,viewer_sha256:sha(viewerSource),clicks,total:previous});f.viewer.close();
 }
}finally{data.related.get=originalGet;}

const report={method:'Run each actual SourceViewer version against exactly the same unmodified V5 catalogue and three identical source clicks. DOM/PDF doubles count work and retain node identities. No elapsed-time result is treated as browser performance.',baseline_catalogue_sha256:sha(catalogueBytes),source_relation_id:relation.id,document_id:'doc-01',physical_page:56,modelled_nearby_pages:[55,56,57],selected_source_refs:relation.source_refs,selection_measure:relation.from,results:rows,limitations:['The nearby page set is explicit; a real IntersectionObserver may include a different set depending on pane size.','PDF.js getDocument is substituted: pdf_loader_calls counts method work, not network downloads. The pre-existing getDocument promise cache already prevented repeated network downloads.','The browser/GPU and CSS layout are not represented. Counts prove removal of redundant work; they do not establish a speedup factor on the user\'s device.','Both versions deliberately use identical V5 input data so data cleanup does not inflate the comparison.']};
const output=resolve(root,'docs/audit_v6/pdf_workload.json');mkdirSync(dirname(output),{recursive:true});writeFileSync(output,JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({output,workload:relation.id,results:rows.map(row=>({version:row.version,first:row.clicks[0].new_work,repeated:row.clicks[1].new_work,total:row.total}))},null,2));
