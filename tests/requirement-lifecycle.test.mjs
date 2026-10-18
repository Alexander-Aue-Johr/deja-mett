import test from 'node:test';
import assert from 'node:assert/strict';
import {prepareCatalogue,filterMeasures,matchingRequirements,partitionRequirements} from '../web/js/model.js';
import {createDetailIndex} from '../web/js/detail-locator.js';
import {valueAtPointer} from '../web/js/json-viewer.js';

function fixture(){
 const current={id:'current',text:'Förderkriterium ist, dass die Mindestgröße 0,05 ha beträgt.',source_refs:['line'],constraints:[{dimension:'area',subject:'Maßnahmenfläche',operator:'gte',value:.05,unit:'ha'}]};
 const old={id:'old',text:'Mindestfläche 0,05 ha; Teich-Sonderbestimmungen bleiben maßgeblich.',source_refs:['line'],constraints:[{dimension:'area',subject:'Maßnahmenfläche',operator:'gte',value:.05,unit:'ha'}],lifecycle:{status:'superseded',replaced_by:['current'],reason:'Ältere Zusammenfassung derselben Quelle.',affected_measure_ids:['m']}};
 return {requirements:[old,current],measures:[{id:'m',title:'Beweidung',requirement_ids:['current'],source_documents:[]}],documents:[],annotations:[{id:'line',owners:[{measure_id:'m',field_id:'current'}]}],relations:[],requirement_applicability:{groups:[],assignments:[{requirement_id:'old',measure_ids:['m'],scope:'common',lifecycle:{status:'superseded'}},{requirement_id:'current',measure_ids:['m'],scope:'common',method:'review',source_refs:['line']}]}};
}

test('Ablösung entfernt alte Auflagentexte und Fakten aus Suche und Filtern, behält die Originalarrayposition',()=>{
 const raw=fixture(),data=prepareCatalogue(raw),m=data.byId.get('m');
 assert.equal(data.requirements,raw.requirements);
 assert.equal(data.requirements[0].id,'old');
 assert.deepEqual(data.activeRequirements.map(r=>r.id),['current']);
 assert.deepEqual(m.requirements.map(r=>r.id),['current']);
 assert.equal(filterMeasures(data.measures,{q:'Teich-Sonderbestimmungen'}).length,0);
 assert.equal(matchingRequirements(m,{dimension:'area',value:1,unit:'ha'}).length,1);
 assert.equal(partitionRequirements(m).common.length,1);
});

test('Archivierte Scope-Zeilen werden übersprungen, ohne den JSON-Pointer der aktiven Zuordnung zu verschieben',()=>{
 const raw=fixture(),data=prepareCatalogue(raw),index=createDetailIndex(data);
 const req=index.get('m','current'),scope=index.get('m','scope:current');
 assert.equal(req.pointer,'/1');
 assert.equal(valueAtPointer(raw.requirements,req.pointer).id,'current');
 assert.equal(scope.pointer,'/assignments/1');
 assert.equal(valueAtPointer(raw.requirement_applicability,scope.pointer).requirement_id,'current');
});

test('Datenhistorie ist gesondert im Original-JSON erreichbar und wird nicht als PDF-Detail angeboten',()=>{
 const data=prepareCatalogue(fixture()),index=createDetailIndex(data);
 const history=index.get('m','history:old');
 assert.equal(history.pointer,'/0');assert.equal(history.kind,'requirement_history');
 assert.equal(history.anchorField,'current');assert.deepEqual(history.refs,[]);
 assert.equal(data.byId.get('m').requirementHistory.get('current')[0].id,'old');
 assert.ok(!index.targets({measureId:'m',annotationIds:['line']}).some(t=>t.kind==='requirement_history'||t.fieldId==='old'));
});

test('Alte Auflagenlinks führen zur passenden aktiven Fassung mit ausdrücklicher Ablösungsinformation',()=>{
 const index=createDetailIndex(prepareCatalogue(fixture()));
 const resolved=index.resolve({measureId:'m',fieldId:'old'});
 assert.equal(resolved.fieldId,'current');assert.equal(resolved.requirementTab,'common');
 assert.equal(resolved.redirectedFrom,'old');assert.deepEqual(resolved.replacementIds,['current']);
});

test('Ein alter Sammeltext darf nur auf Nachfolger verweisen, die der konkreten Variante bereits zugeordnet sind',()=>{
 const raw=fixture();
 raw.requirements[0].lifecycle.replaced_by.push('alternative');
 raw.requirements.push({id:'alternative',text:'Andere Tabellenzeile',source_refs:['other-line'],constraints:[]});
 const data=prepareCatalogue(raw),m=data.byId.get('m');
 assert.deepEqual(m.retiredRequirementTargets.get('old'),['current']);
 assert.ok(!m.requirementHistory.has('alternative'));
});

test('Ältere Förderperioden und offene fachliche Prüfstände bleiben ohne redaktionelle Ablösung aktiv',()=>{
 const raw=fixture();raw.requirements[1].review={status:'unreviewed'};
 raw.measures[0].period_id='p2007';
 const data=prepareCatalogue(raw);
 assert.equal(data.byId.get('m').requirements.length,1);
 assert.equal(data.activeRequirements[0].review.status,'unreviewed');
});
