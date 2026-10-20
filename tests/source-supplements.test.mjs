import test from 'node:test';
import assert from 'node:assert/strict';
import {prepareCatalogue,filterMeasures} from '../web/js/model.js';
import {createDetailIndex} from '../web/js/detail-locator.js';
import {sourceSupplementsHTML,sourceSupplementCounts} from '../web/js/source-supplements.js';
import {valueAtPointer} from '../web/js/json-viewer.js';

function fixture(){return {
 measures:[{id:'known',code:'A1',title:'Bestehende Fassung',edition:'2015',payments:[],requirement_ids:[],status:'recorded'}],
 documents:[{id:'doc-supp-test',title:'Ergänzung',page_count:4,provenance:{publisher:'Amt',edition:'2024',original_url:'https://example.org/doc.pdf',download_url:'https://example.org/doc.pdf'}}],
 requirements:[],relations:[],annotations:[{id:'source',doc:'doc-supp-test',page:2,owners:[]}],
 source_supplements:{schema_version:'1.0.0',sources:[{document_id:'doc-supp-test',purpose:'Konkrete Detailfrage',measure_ids:['known'],inventory:[
  {code:'A2',title:'Weitere Fassung',edition:'2024',pages:[3,4],status:'not_imported'},
  {code:'A1',title:'Bestehende Fassung',edition:'2015',pages:[1],status:'already_present',existing_measure_ids:['known']},
 ]}]},
 classification_review:{open_contexts:[{id:'individual',scheme:'jrc_csp',status:'case_dependent',measure_ids:['known'],source_refs:['source'],
  reason:'Welche Tierart ist im individuellen Bescheid vorgeschrieben?',secured:'Beweidung ist verpflichtend.',dependency:'Individueller UNB-Bescheid.',resolution:'Nur den tatsächlich festgelegten Tierbezug übernehmen.'}]},
};}
const actions={path:(name,{id})=>`#${name}?id=${id}`,jsonButton:(_mid,field)=>`<button data-json-field="${field}">JSON</button>`,sourceButton:(refs,_label,mid,_claim,field)=>`<button data-sources="${refs.join(',')}" data-measure="${mid}" data-field="${field}">PDF</button>`};

test('An unimported edition cannot change measure IDs or search results',()=>{
 const raw=fixture(),data=prepareCatalogue(raw);
 const before=filterMeasures(data.measures,{}).map(m=>m.id);
 const html=sourceSupplementsHTML(data,actions);
 assert.deepEqual(filterMeasures(data.measures,{}).map(m=>m.id),before);
 assert.deepEqual(before,['known']);
 assert.match(html,/Noch nicht importiert/);
 assert.match(html,/Passende Fassung bereits vorhanden/);
 assert.match(html,/data-doc-page="4"/);
 assert.deepEqual(sourceSupplementCounts(data),{sources:1,notImported:1,uncertainEditions:0,openQuestions:1});
});

test('Source and question actions address their own stored canonical records',()=>{
 const raw=fixture(),data=prepareCatalogue(raw),index=createDetailIndex(data);
 const source=index.get('','source-supplement:doc-supp-test');
 assert.equal(source.file,'data/source_supplements.json');
 assert.equal(valueAtPointer(raw.source_supplements,source.pointer).document_id,'doc-supp-test');
 const issue=index.get('known','classification-review-open:individual');
 assert.equal(issue.file,'data/classification_review.json');
 assert.equal(valueAtPointer(raw.classification_review,issue.pointer).id,'individual');
 assert.deepEqual(issue.refs,['source']);
 const html=sourceSupplementsHTML(data,actions);
 assert.match(html,/data-field="classification-review-open:individual"/);
 assert.match(html,/Beweidung ist verpflichtend/);
 assert.match(html,/Individueller UNB-Bescheid/);
});

test('A solved review has an honest empty state and escapes source titles',()=>{
 const raw=fixture();raw.classification_review.open_contexts=[];
 raw.documents[0].title='<script>invented</script>';
 const html=sourceSupplementsHTML(prepareCatalogue(raw),actions);
 assert.match(html,/Keine offenen Prüffelder/);
 assert.ok(!html.includes('<script>'));
 assert.match(html,/&lt;script&gt;/);
});
