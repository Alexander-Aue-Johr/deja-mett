import test from 'node:test';
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {measureRegionIds,measureHasRegion,filterMeasures} from '../web/js/model.js';
import {measuresToCSV} from '../web/js/csv-export.js';
import {createQueryState,compileQuery,SQL_EXAMPLES} from '../web/js/query-model.js';

const ROOT=fileURLToPath(new URL('../',import.meta.url));
const PYTHON=process.env.PYTHON||(process.platform==='win32'?'python':'python3');
const measures=[
 {id:'bb-only',code:'B1',region:'BB'},
 {id:'shared',code:'A1',region:'BB',region_ids:['BB','BE'],geographic_scope:'Brandenburg und Berlin'},
 {id:'be-only',code:'BE1',region:'BE'},
].map(m=>({...m,title:m.id,period_id:'p2007',edition:'2007',program:'KULAP',family_id:m.id,status:'recorded',requirements:[],requirement_ids:[],payments:[],classifications:[],source_documents:[]}));
const regions=[{id:'BB',name:'Brandenburg'},{id:'BE',name:'Berlin'}];
const periods=[{id:'p2007',label:'2007–2013',start_year:2007,end_year:2013},{id:'p2023',label:'2023–2027',start_year:2023,end_year:2027}];
const data=()=>({regions,periods,measures:structuredClone(measures),requirements:[],documents:[],annotations:[],relations:[],vocabularies:{subject_model:{}},requirement_applicability:{groups:[],assignments:[]},classification_assertions:{assertions:[]}});
function execute(queries,catalogue=data()){
 const code=`import json,sys\nfrom tools.relational_projection import build_relational_projection,open_projection_database\np=json.loads(sys.stdin.readline())\nc=open_projection_database(build_relational_projection(p['data']))\nc.row_factory=__import__('sqlite3').Row\nprint(json.dumps([[dict(r) for r in c.execute(q['sql'],{k.lstrip(':@$'):v for k,v in q.get('params',{}).items()})] for q in p['queries']],ensure_ascii=False))`;
 const result=spawnSync(PYTHON,['-c',code],{cwd:ROOT,input:JSON.stringify({data:catalogue,queries})+'\n',encoding:'utf8',timeout:30000});
 assert.equal(result.status,0,result.stderr);return JSON.parse(result.stdout);
}

test('Country filters find one shared record in both BB and BE',()=>{
 assert.deepEqual(measureRegionIds(measures[0]),['BB']);
 assert.deepEqual(measureRegionIds(measures[1]),['BB','BE']);
 assert.equal(measureHasRegion(measures[1],'BE'),true);
 assert.equal(filterMeasures(measures,{}).length,3);
 assert.deepEqual(new Set(filterMeasures(measures,{region:'BE'}).map(m=>m.id)),new Set(['shared','be-only']));
 assert.deepEqual(new Set(filterMeasures(measures,{region:'BB'}).map(m=>m.id)),new Set(['shared','bb-only']));
 assert.equal(filterMeasures(measures,{region:'NW'}).length,0);
});

test('CSV preserves both countries in one row for a shared measure',()=>{
 const csv=measuresToCSV([measures[1],measures[1]],{regions,periods});
 assert.equal(csv.trim().split(/\r?\n/).length,2);
 assert.match(csv,/"Brandenburg, Berlin"/);
});

test('SQL country search and overview counts preserve canonical measure identity',()=>{
 const be=compileQuery(createQueryState({region:'BE'}));
 const all=compileQuery(createQueryState());
 const [berlin,total,byCountry]=execute([be,all,SQL_EXAMPLES.find(x=>x.id==='count-period')]);
 assert.deepEqual(new Set(berlin.map(m=>m.measure_id)),new Set(['shared','be-only']));
 assert.equal(total.length,3);
 const shared=berlin.find(m=>m.measure_id==='shared');
 assert.match(shared.region,/Berlin/);assert.match(shared.region,/Brandenburg/);
 assert.equal(shared.geographic_scope,'Brandenburg und Berlin');
 assert.deepEqual(Object.fromEntries(byCountry.map(r=>[r.bundesland,r.massnahmenfassungen])),{Berlin:2,Brandenburg:2});
});

test('Later-period absence respects the selected country of a shared historical record',()=>{
 const catalogue=data();catalogue.measures=[catalogue.measures[1],{...catalogue.measures[0],id:'later-bb',family_id:'shared',period_id:'p2023'}];
 const query=region=>compileQuery(createQueryState({region,groups:[{kind:'later_absence',laterPeriod:'p2023',matchBy:'family'}]}));
 const [be,bb]=execute([query('BE'),query('BB')],catalogue);
 assert.deepEqual(be.map(m=>m.measure_id),['shared']);
 assert.deepEqual(bb,[]);
});
