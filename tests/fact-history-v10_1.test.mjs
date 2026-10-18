import test from 'node:test';
import assert from 'node:assert/strict';
import {prepareCatalogue} from '../web/js/model.js';
import {createDetailIndex} from '../web/js/detail-locator.js';
import {valueAtPointer} from '../web/js/json-viewer.js';

test('A merged fact ID resolves to the surviving canonical fact without duplicate PDF choices',()=>{
 const original={id:'old-area',kind:'quantity',subject:{id:'beantragtes_feldstuck',label:'Beantragtes Feldstück'},operator:'gte',value:0.05,unit:'ha',modality:'condition',evidence:{source_refs:['source-old']}};
 const survivor={...original,id:'area',subject:{id:'plot_area',label:'Feldstückgröße'},evidence:{source_refs:['source-old','source-current']}};
 const req={id:'req',text:'Feldstück mindestens 0,05 ha.',source_refs:['source-old','source-current'],structured:{schema_version:'2.0',status:'partial',facts:[survivor],rules:[],fact_history:[{original_fact:original,original_index:1,replacement_fact_id:'area',reason:'Dieselbe Mindestfläche.',version:'0.10',source_release:'10.0.0'}]}};
 const raw={measures:[{id:'m',title:'Teiche',code:'T',requirement_ids:['req'],payments:[],classifications:[],source_documents:[]}],requirements:[req],relations:[],documents:[{id:'doc'}],annotations:['source-old','source-current'].map(id=>({id,doc:'doc',page:1,owners:[]}))};
 const data=prepareCatalogue(raw),index=createDetailIndex(data);
 const target=index.resolve({measureId:'m',fieldId:'old-area'});
 assert.equal(target.fieldId,'area');assert.equal(target.redirectedFrom,'old-area');
 assert.equal(target.pointer,'/0/structured/facts/0');
 assert.equal(valueAtPointer(raw.requirements,target.pointer).id,'area');
 assert.equal(index.get('m','old-area').fieldId,'area');
 const choices=index.targets({measureId:'m',annotationIds:['source-old']});
 assert.equal(choices.filter(x=>x.kind==='structured_fact').length,1);
 assert.equal(choices.some(x=>x.fieldId==='old-area'),false);
 const history=index.get('m','fact-history:old-area');
 assert.equal(history.anchorField,'area');
 assert.deepEqual(valueAtPointer(raw.requirements,history.pointer).original_fact,original);
});
