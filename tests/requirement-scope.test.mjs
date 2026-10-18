import test from 'node:test';
import assert from 'node:assert/strict';
import {prepareCatalogue,partitionRequirements,requirementScope,activateRequirementTab} from '../web/js/model.js';
import {createDetailIndex,revealDashboardDetail} from '../web/js/detail-locator.js';

function fixture(){
 const requirements=[
  {id:'own',kind:'management',text:'Schnitt ab 15. Juni',source_refs:['a']},
  {id:'base',kind:'management',text:'Jährlich eine Nutzung',source_refs:['b']},
  {id:'shared',kind:'eligibility',text:'Für alle Anträge gilt die Mitteilungspflicht',source_refs:['c'],structured:{facts:[{id:'shared-fact',kind:'action',operator:'required',subject:{label:'Änderungen mitteilen'},evidence:{source_refs:['c']}}],rules:[]}},
 ];
 const measures=[{id:'child',title:'Zusatzoption',requirement_ids:['own','base','shared']},{id:'parent',title:'Grundleistung',requirement_ids:['base','shared']},{id:'sibling',title:'Weitere Variante',requirement_ids:['own','shared']}];
 const groups=[{id:'base-group',kind:'measure_parent',label:'Grundleistung',parent_measure_id:'parent',source_refs:['b']},{id:'all',kind:'program',label:'Gemeinsame Programmregeln',source_refs:['c']}];
 const a=(requirement_id,measure_ids,scope,group_id)=>({requirement_id,measure_ids,scope,group_id,reason:'Am Quellenabschnitt zugeordnet.',source_refs:[{own:'a',base:'b',shared:'c'}[requirement_id]]});
 return prepareCatalogue({measures,requirements,documents:[],vocabularies:{},annotations:['a','b','c'].map(id=>({id,owners:[]})),relations:[],requirement_applicability:{groups,assignments:[a('own',['child','sibling'],'direct'),a('base',['child'],'parent','base-group'),a('base',['parent'],'direct'),a('shared',['child','parent','sibling'],'common','all')]}});
}

test('Breit geltende Eignungsauflagen werden trotz kind=eligibility separat angezeigt',()=>{
 const data=fixture(),m=data.byId.get('child'),groups=partitionRequirements(m);
 assert.deepEqual(groups.direct.map(e=>e.requirement.id),['own']);
 assert.deepEqual(groups.parent.map(e=>e.requirement.id),['base']);
 assert.deepEqual(groups.common.map(e=>e.requirement.id),['shared']);
 assert.equal(groups.unresolved.length,0);
 assert.equal(Object.values(groups).flat().length,m.requirements.length);
});

test('Die gleiche Auflage kann für eine Basismaßnahme direkt und für deren Kind geerbt sein',()=>{
 const data=fixture(),r=data.requirements.find(r=>r.id==='base');
 assert.equal(requirementScope(data.byId.get('parent'),r).scope,'direct');
 const inherited=requirementScope(data.byId.get('child'),r);
 assert.equal(inherited.scope,'parent');assert.equal(inherited.group.parent_measure_id,'parent');
});

test('Wiederholte spezifische Variantenauflagen werden nicht allein wegen mehrerer Besitzer zu Parents',()=>{
 const data=fixture(),r=data.requirements.find(r=>r.id==='own');
 assert.equal(requirementScope(data.byId.get('child'),r).scope,'direct');
 assert.equal(requirementScope(data.byId.get('sibling'),r).scope,'direct');
});

test('Eine fehlende Zuordnung wird sichtbar offen gehalten und nicht als eigene Auflage behauptet',()=>{
 const m={requirements:[{id:'unmapped',kind:'management',text:'Unklarer Bezug'}]};
 assert.equal(partitionRequirements(m).unresolved.length,1);
 assert.equal(partitionRequirements(m).direct.length,0);
});

test('Scope-JSON und konkrete Fakten haben korrekte Dateizeiger und denselben Zielreiter',()=>{
 const data=fixture(),index=createDetailIndex(data);
 const scope=index.get('child','scope:shared');
 assert.equal(scope.file,'data/requirement_applicability.json');
 assert.equal(scope.pointer,'/assignments/3');
 assert.equal(scope.requirementTab,'common');
 const fact=index.get('child','shared-fact');
 assert.equal(fact.file,'data/requirements.json');
 assert.equal(fact.pointer,'/2/structured/facts/0');
 assert.equal(fact.requirementTab,'common');
});

function element(tag,dataset={},parent=null){
 const attributes=new Map(),classes=new Set();
 return {tagName:tag,dataset,parentElement:parent,hidden:false,open:false,offsetWidth:1,
  classList:{add:x=>classes.add(x),remove:x=>classes.delete(x)},
  setAttribute:(k,v)=>attributes.set(k,v),getAttribute:k=>attributes.get(k),hasAttribute:k=>attributes.has(k),
  focus(){this.focused=true;},scrollIntoView(){this.scrolled=true;}};
}
function dom(){
 const root=element('MAIN');
 const panels=['direct','parent','common'].map(scope=>element('DIV',{requirementPanel:scope},root));
 const buttons=['direct','parent','common'].map(scope=>element('BUTTON',{requirementTab:scope},root));
 const req=element('DIV',{detailAnchor:'shared'},panels[2]),details=element('DETAILS',{},req),fact=element('DIV',{detailAnchor:'shared-fact'},details);
 panels[2].hidden=true;
 root.querySelectorAll=selector=>selector==='[data-requirement-panel]'?panels:selector==='[data-requirement-tab]'?buttons:[req,fact];
 root.querySelector=()=>null;
 return {root,panels,buttons,req,details,fact};
}

test('Tabwechsel zeigt exakt eine Liste und aktualisiert Tastatur- und ARIA-Zustand',()=>{
 const d=dom();assert.equal(activateRequirementTab(d.root,'parent',{focus:true}),true);
 assert.deepEqual(d.panels.map(p=>p.hidden),[true,false,true]);
 assert.deepEqual(d.buttons.map(b=>b.getAttribute('aria-selected')),['false','true','false']);
 assert.deepEqual(d.buttons.map(b=>b.getAttribute('tabindex')),['-1','0','-1']);
 assert.equal(d.buttons[1].focused,true);
});

test('Ein PDF-Rücksprung in gemeinsame Fakten öffnet automatisch deren Reiter und Unterdetails',()=>{
 const d=dom(),target=revealDashboardDetail(d.root,{fieldId:'shared-fact',requirementId:'shared'},{reducedMotion:true});
 clearTimeout(target._detailHighlightTimer);
 assert.equal(target,d.fact);assert.equal(d.details.open,true);
 assert.deepEqual(d.panels.map(p=>p.hidden),[true,true,false]);
 assert.equal(d.buttons[2].getAttribute('aria-selected'),'true');
 assert.equal(d.fact.scrolled,true);assert.equal(d.fact.focused,true);
});
