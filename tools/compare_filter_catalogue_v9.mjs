/** Reproducible comparisons using the application's unmodified filter engine.
 * The independent HTTP/boot/event runner verifies the same UI selections.
 * Broad land probes are unions of UI-valid batches, never one >20-rule query.
 */
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import * as M from '../web/js/model.js';

const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
const write=(p,v)=>fs.writeFileSync(path.join(root,p),JSON.stringify(v,null,2)+'\n');
const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(path.join(root,p))).digest('hex');
const stage=process.argv.includes('--after')?'after':'before';
const catalogue=read('web/data/catalog.json');
for(const table of ['metadata','requirements','vocabularies','classification_assertions']) {
  if(table==='metadata')Object.assign(catalogue,read('data/metadata.json'));
  else catalogue[table]=read(`data/${table}.json`);
}
catalogue.measures=fs.readdirSync(path.join(root,'data/measures')).filter(f=>f.endsWith('.json')).sort().map(f=>read('data/measures/'+f));
const c=M.prepareCatalogue(catalogue),live=c.measures.filter(m=>!['placeholder','external'].includes(m.status));
const animalPairs=[
  ['jrc_csp','SHGT',['goat','sheep']],['capri','SHEP',['sheep']],['capri','GOAT',['goat']],
  ['capri','CATT',['cattle']],['capri','EUQI',['horse','donkey']],['capri','BUFF',['water_buffalo']],
  ['capri','ANIT',['sheep','goat','cattle','horse','donkey','water_buffalo','camel','fish','bee','pig']],
  ['jrc_csp','DCOW',['dairy_cow']],['jrc_csp','OCAT',['suckler_cow','water_buffalo']],
  ['jrc_csp','OANI',['horse','donkey','camel','fish','bee']],['jrc_csp','PIGS',['pig']],
  ['jrc_csp','HENS',['laying_hen']],['jrc_csp','OPOU',['broiler','turkey','goose','duck','ostrich']]
];
const landPairs=[
  ['ARAB','jrc_csp'],['GRAS','jrc_csp'],['ORCH','jrc_csp'],['VINE','jrc_csp'],
  ['HORT','jrc_csp'],['OPRM','jrc_csp'],['OLIV','jrc_csp'],['AGRI','capri'],
  ['ARAB','capri'],['GRAS','capri'],['PERM','capri'],['VINE','capri'],
  ['HOPS','capri'],['CERE','capri'],['INLW','capri']
];
const definitionPath='docs/audit_v9/comparison_definitions.json';
const animalOptions=M.ruleOptions(live,{},c).animals;
const validAnimals=new Set(animalOptions.map(o=>o.value));
const classId=(scheme,code)=>c.vocabularies[scheme].find(v=>v.code===code)?.id;
if(stage==='before') {
  if(fs.existsSync(path.join(root,definitionPath)))throw new Error('Frozen definitions already exist; refusing to overwrite.');
  const land=read('docs/audit_v9/land_ui_queries.json').categories;
  const definitions=animalPairs.map(([scheme,code,requested])=>{
    const available=requested.filter(v=>validAnimals.has(v));
    const rules=available.map((animal,i)=>({animal,connector:i?'or':'and'}));
    return {id:`${scheme}:${code}`,scheme,code,class_id:classId(scheme,code),kind:'animal',
      description:available.map(v=>animalOptions.find(o=>o.value===v)?.label||v).join(' ODER ')||'Keine passende Tierart im vorhandenen Datenbestand auswählbar.',
      requested_animals:requested,available_animals:available,unavailable_animals:requested.filter(v=>!validAnimals.has(v)),
      empty_data_probe:!rules.length,batches:rules.length?[{id:`animal-${code.toLowerCase()}`,filters:{rules}}]:[]};
  });
  for(const [code,scheme] of landPairs) {
    const query=land[code];
    definitions.push({id:`${scheme}:${code}`,scheme,code,class_id:classId(scheme,code),kind:'land',description:query.description,
      empty_data_probe:query.empty_data_probe,batches:query.batches.map(b=>({id:b.id,filters:b.filters,ui_steps:b.ui_steps})),
      model_only_values_omitted_as_empty:query.model_only_values_omitted_as_empty});
  }
  if(definitions.length!==28||definitions.some(d=>!d.class_id))throw new Error('Incomplete code list.');
  write(definitionPath,{version:'1.0.0',live_records:live.length,ui_rule_limit:20,definitions});
}
const definitions=read(definitionPath).definitions;
const requirements=new Map(c.requirements.map(r=>[r.id,r]));
const records=[];
for(const d of definitions) {
  const byId=new Map();
  const batchResults=[];
  for(const batch of d.batches) {
    if(batch.filters.rules.length>20)throw new Error('UI rule limit exceeded: '+batch.id);
    const result=M.filterMeasures(live,batch.filters);
    result.forEach(m=>byId.set(m.id,m));
    batchResults.push({id:batch.id,ids:result.map(m=>m.id).sort()});
  }
  const detail=[...byId.values()],classified=M.filterMeasures(live,{[d.scheme]:d.class_id});
  const a=new Set(detail.map(m=>m.id)),b=new Set(classified.map(m=>m.id));
  const all=live.filter(m=>a.has(m.id)||b.has(m.id));
  const rows=all.map(m=>{
    const matches=new Map();
    if(a.has(m.id))for(const batch of d.batches)for(const rule of batch.filters.rules) {
      for(const r of M.matchingRequirements(m,rule)) {
        if(!matches.has(r.id))matches.set(r.id,{id:r.id,source_refs:r.source_refs||[],rule_matches:[]});
        const entry=matches.get(r.id),shape=JSON.stringify(rule);
        if(!entry.rule_matches.some(v=>JSON.stringify(v)===shape))entry.rule_matches.push(rule);
        if(!requirements.has(r.id))entry.measure_search_attribute=true;
      }
    }
    const classification=m.classifications.find(x=>x.scheme===d.scheme&&x.class_ids.includes(d.class_id));
    const sources=classification?.evidence_by_class?.find(e=>e.class_id===d.class_id)?.source_refs||classification?.source_refs||[];
    return {id:m.id,code:m.code,title:m.title,region:m.region,period_id:m.period_id,edition:m.edition,
      record_scope:m.record_scope||'measure',condition_match:a.has(m.id),classification_match:b.has(m.id),
      side:a.has(m.id)?(b.has(m.id)?'both':'condition_only'):'classification_only',
      matching_requirements:[...matches.values()],classification_source_refs:sources,title_source_refs:m.title_source_refs||[]};
  });
  records.push({id:d.id,scheme:d.scheme,code:d.code,description:d.description,empty_data_probe:d.empty_data_probe,
    counts:{condition:a.size,classification:b.size,intersection:rows.filter(m=>m.side==='both').length,
      condition_only:rows.filter(m=>m.side==='condition_only').length,classification_only:rows.filter(m=>m.side==='classification_only').length},
    condition_ids:[...a].sort(),classification_ids:[...b].sort(),batch_results:batchResults,rows});
}
const out={version:'1.0.0',stage,live_records:live.length,comparisons:records.length,
  method:'Originale Anwendungsfunktionen prepareCatalogue/filterMeasures/matchingRequirements; pro Kategorie Vereinigung zulässiger UI-Teilabfragen; unbesetzte Auswahlwerte ergeben eine leere Bestandsprobe, niemals eine uneingeschränkte Suche.',
  requirements_sha256:sha('data/requirements.json'),model_sha256:sha('web/js/model.js'),filter_model_sha256:sha('web/js/filter-model.js'),
  definitions_sha256:sha(definitionPath),results:records};
const dest=`docs/audit_v9/comparison_${stage}.json`;
if(stage==='before'&&fs.existsSync(path.join(root,dest)))throw new Error('Frozen before report already exists.');
write(dest,out);
console.log(JSON.stringify({stage,records:live.length,comparisons:records.map(x=>({id:x.id,...x.counts}))},null,2));
