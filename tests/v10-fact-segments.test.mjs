import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {factSegments,factSegmentsHTML,bindFactSegmentPreview} from '../web/js/fact-segments.js';
import {JsonViewer,valueAtPointer,pointerContains,factFocusPointer} from '../web/js/json-viewer.js';

const quantity={id:'f-66',kind:'quantity',dimension:'percentage',subject:{id:'cereals_share',label:'Getreideanteil'},modality:'obligation',operator:'lte',value:66,unit:'percent'};
const descriptor={file:'data/requirements.json',pointer:'/0/structured/facts/0',measureId:'m1',fieldId:'f-66',label:'Getreideanteil: höchstens 66 %',refs:['a1']};
const requirements=()=>[{id:'r0',structured:{facts:[structuredClone(quantity)]}},{id:'r1',text:'anderer Auflagentext'}];
const deferred=()=>{let resolve;const promise=new Promise(r=>resolve=r);return {promise,resolve};};

class Element {
 constructor(tag='div'){
  this.tagName=tag.toUpperCase();this.className='';this.dataset={};this.children=[];this.attributes=new Map();this.events=new Map();this.scrollTop=0;this.clientHeight=200;this.rect={top:0,bottom:30};this.open=false;
  this.classList={contains:name=>this.className.split(' ').includes(name),add:(...names)=>{this.className=[...new Set([...this.className.split(' ').filter(Boolean),...names])].join(' ');},remove:(...names)=>{this.className=this.className.split(' ').filter(name=>!names.includes(name)).join(' ');}};
 }
 append(...children){for(const child of children){child.parentElement=this;this.children.push(child);}}
 replaceChildren(...children){for(const child of this.children)child.parentElement=null;this.children=[];this.append(...children);}
 remove(){if(this.parentElement){const parent=this.parentElement;parent.children=parent.children.filter(child=>child!==this);this.parentElement=null;}}
 setAttribute(key,value){this.attributes.set(key,String(value));}
 removeAttribute(key){this.attributes.delete(key);}
 getAttribute(key){return this.attributes.get(key);}
 addEventListener(name,callback){this.events.set(name,callback);}
 removeEventListener(name,callback){if(this.events.get(name)===callback)this.events.delete(name);}
 getBoundingClientRect(){return this.rect;}
 focus(options){this.focusOptions=options;}
 contains(other){return other===this||this.children.some(child=>child.contains(other));}
 querySelector(selector){for(const child of this.children){if(selector.startsWith('.')&&child.classList.contains(selector.slice(1)))return child;const found=child.querySelector(selector);if(found)return found;}return null;}
}

function viewerHarness(t,{raw=requirements(),fetchImpl}={}){
 const oldDocument=globalThis.document,oldRaf=globalThis.requestAnimationFrame;
 const frames=[];let created=0,fetches=0;
 globalThis.document={baseURI:'https://local.example/',createElement:tag=>{created++;return new Element(tag);}};
 globalThis.requestAnimationFrame=callback=>{frames.push(callback);return frames.length;};
 t.after(()=>{globalThis.document=oldDocument;globalThis.requestAnimationFrame=oldRaf;});
 const slots=new Map(['[data-json-file-link]','[data-json="parent"]','[data-json="detail"]','.json-breadcrumbs','.json-tree-scroll','[data-json-focus-location]','[data-json-focus-line]'].map(key=>[key,new Element()]));
 slots.get('.json-tree-scroll').rect={top:0,bottom:200};
 const host=new Element();host.querySelector=selector=>slots.get(selector)||null;
 class Viewer extends JsonViewer {
  renderShell(){this.shells=(this.shells||0)+1;}
  renderTree(){this.trees=(this.trees||0)+1;super.renderTree();}
 }
 const j=new Viewer(host,{canonicalFiles:['data/requirements.json'],fetchImpl:async(...args)=>{fetches++;return fetchImpl?fetchImpl(...args):{ok:true,json:async()=>raw};}});
 return {j,slots,frames,flush(){while(frames.length)frames.shift()();},get created(){return created;},get fetches(){return fetches;}};
}

test('Getreideanteil ist exakt in subject.label, operator, value und unit segmentiert',()=>{
 const parts=factSegments(quantity);
 assert.deepEqual(parts.map(part=>[part.text,part.pointer]),[['Getreideanteil:','/subject/label'],['höchstens','/operator'],['66','/value'],['%','/unit']]);
 assert.deepEqual(parts.map(part=>valueAtPointer(quantity,part.pointer)),['Getreideanteil','lte',66,'percent']);
 const html=factSegmentsHTML(quantity,{descriptor});
 assert.equal((html.match(/<button /g)||[]).length,4);
 assert.match(html,/role="group"/);assert.match(html,/data-fact-focus="\/0\/structured\/facts\/0\/unit"/);
 assert.doesNotMatch(html,/data-sources=/,'Das Teilsegment öffnet JSON; der getrennte Quellenknopf bleibt für PDF zuständig.');
});

test('Alte Constraints, Datumsgrenzen, Häufigkeiten, Nullwerte und Mehrfachwerte behalten echte Pfade',()=>{
 const legacy={subject:'Schnittzeitpunkt',dimension:'date',operator:'between',value:'05-15',max_value:'06-15',unit:'date'};
 assert.deepEqual(factSegments(legacy).map(part=>[part.text,part.pointer]),[['Schnittzeitpunkt:','/subject'],['vom','/operator'],['15.05.','/value'],['bis 15.06.','/max_value']]);
 const frequency={subject:{label:'Mahd'},kind:'frequency',modality:'condition',operator:'gte',value:2,unit:'cut',temporal:{within:{value:5,unit:'year'}}};
 const parts=factSegments(frequency);
 assert.ok(parts.some(part=>part.pointer==='/temporal/within/value'&&part.text==='innerhalb von 5'));
 assert.ok(parts.some(part=>part.pointer==='/temporal/within/unit'&&part.text==='Jahre'));
 assert.ok(factSegments({...quantity,value:0}).some(part=>part.text==='0'&&part.pointer==='/value'));
 const multivalue={kind:'category',subject:'Tierart',operator:'in',value:[{id:'camelid',label:'Kamelartige'},'horse']};
 assert.deepEqual(factSegments(multivalue).filter(part=>part.kind==='value').map(part=>part.pointer),['/value/0/label','/value/1']);
});

test('Gemeinsame Verbote haben getrennte Subject-Items und adressierbare bedingte Ausnahmen',()=>{
 const fact={kind:'action',modality:'prohibition',operator:'prohibited',subject:{id:'fertiliser_application',label:'Düngemittel ausbringen',items:[{id:'mineral',label:'Mineraldünger ausbringen'},{id:'organic',label:'Organische Düngemittel ausbringen'}]},exceptions:[{id:'solid_manure',label:'Festmist',qualifier:'von Huf- und Klauentieren',applies_to:['organic'],conditional:false},{id:'liming',label:'Kalkung',applies_to:['mineral','organic'],conditional:true}]};
 const parts=factSegments(fact);
 assert.deepEqual(parts.map(part=>[part.text,part.pointer]),[['Verbot:','/modality'],['Mineraldünger ausbringen','/subject/items/0/label'],['Organische Düngemittel ausbringen','/subject/items/1/label'],['Ausnahmen: Festmist','/exceptions/0/label'],['von Huf- und Klauentieren','/exceptions/0/qualifier'],[', Kalkung','/exceptions/1/label']]);
 assert.equal(parts.at(-1).conditional,true);assert.match(parts.at(-1).title,/Bedingung im Auflagentext/);
 assert.equal(parts.find(part=>part.pointer==='/exceptions/0/label').conditional,false);
 assert.ok(factSegments({...fact,exceptions:[],conditional:true}).filter(part=>part.kind==='subject').every(part=>part.conditional));
 const html=factSegmentsHTML(fact,{descriptor});assert.match(html,/fact-segment-conditional/);assert.match(html,/aria-label="[^"<>]*Bedingung im Auflagentext/);
 assert.doesNotMatch(html,/data-fact-focus="[^"]*conditional"/,'Das Hinweissymbol erfindet kein weiteres klickbares Teilfeld.');
});

test('Zeitliche Richtung und Bezugsfläche bleiben beim Segmentieren als getrennte echte Felder erhalten',()=>{
 const fact={...quantity,temporal:{direction:'after',relative_to:'approval_notice_receipt'},scope:{area_basis:'arable_area',distance_max_m:3}};
 const parts=factSegments(fact);
 assert.ok(parts.some(part=>part.pointer==='/temporal/direction'&&part.text==='nach'));
 assert.ok(parts.some(part=>part.pointer==='/temporal/relative_to'&&part.text==='Zugang des Bewilligungsbescheids'));
 assert.ok(parts.some(part=>part.pointer==='/scope/area_basis'&&part.text==='Bezugsfläche: Ackerfläche'));
 assert.ok(parts.some(part=>part.pointer==='/scope/distance_max_m'&&part.text==='Entfernung: höchstens 3 m'));
 assert.ok(parts.every(part=>part.pointer!=='/scope/distance_max_m/unit'),'Eine im Feldnamen enthaltene Einheit erfindet kein zusätzliches JSON-Feld.');
});

test('Segmentmarkierung escaped Text, Kennungen und RFC-6901-Pfade',()=>{
 const fact={subject:{label:'<button onclick="evil()">'},operator:'lte',value:1,unit:'percent'};
 const html=factSegmentsHTML(fact,{descriptor:{...descriptor,pointer:'/a~1b/~0name',fieldId:'x" onclick="evil()'}});
 assert.match(html,/&lt;button onclick=&quot;evil\(\)&quot;&gt;/);assert.match(html,/data-fact-focus="\/a~1b\/~0name\/subject\/label"/);
 assert.doesNotMatch(html,/<button onclick=/);assert.doesNotMatch(html,/data-fact-json-field="x" onclick=/);
 assert.equal(pointerContains('/a','/ab'),false);assert.equal(pointerContains('/a~1b','/a~1b/label'),true);assert.throws(()=>factFocusPointer('/a','/ab'));
});

test('Alle vorhandenen Fakten und Alt-Constraints rendern nur tatsächlich existierende Teilfelder',()=>{
 const rows=JSON.parse(readFileSync(new URL('../data/requirements.json',import.meta.url),'utf8'));let facts=0,parts=0;
 for(const row of rows)for(const fact of [...(row.structured?.facts||[]),...(row.constraints||[])]){
  facts++;for(const part of factSegments(fact)){assert.notEqual(valueAtPointer(fact,part.pointer),undefined,`${row.id}: ${part.pointer}`);parts++;}
 }
 assert.ok(facts>3000);assert.ok(parts>facts);
});

test('JSON bleibt beim ganzen Fakt; Hover öffnet nur den Subject-Zweig und verschiebt nur den JSON-Scrollbereich',async t=>{
 const harness=viewerHarness(t),{j,slots}=harness;
 assert.equal(await j.open({...descriptor,focusPointer:descriptor.pointer+'/unit'}),true);harness.flush();
 const tree=slots.get('.json-tree-scroll').children[0],root=j.nodeByPointer.get(descriptor.pointer),unit=j.nodeByPointer.get(descriptor.pointer+'/unit');
 assert.equal(j.descriptor.pointer,descriptor.pointer);assert.equal(unit.classList.contains('json-field-focused'),true);
 assert.equal(j.nodeByPointer.has(descriptor.pointer+'/subject/label'),false);
 assert.equal(j.focusField({...descriptor,focusPointer:descriptor.pointer+'/subject/label'}),true);
 const label=j.nodeByPointer.get(descriptor.pointer+'/subject/label');
 assert.equal(label.classList.contains('json-field-focused'),true);assert.equal(unit.classList.contains('json-field-focused'),false);
 assert.equal(j.nodeByPointer.get(descriptor.pointer+'/subject').open,true);
 assert.equal(j.nodeByPointer.get(descriptor.pointer),root);assert.equal(slots.get('.json-tree-scroll').children[0],tree);
 label.querySelector('.json-row').rect={top:600,bottom:630};harness.flush();
 assert.ok(slots.get('.json-tree-scroll').scrollTop>0);assert.equal(harness.fetches,1);assert.equal(j.shells,1);assert.equal(j.trees,1);
 assert.equal(slots.get('[data-json-focus-location]').textContent,descriptor.pointer+'/subject/label');
 assert.equal(await j.open({...descriptor,focusPointer:descriptor.pointer+'/value'}),true);harness.flush();
 assert.equal(j.focusPointer,descriptor.pointer+'/value');assert.equal(j.trees,1);assert.equal(harness.fetches,1);
});

test('Fremde, ungültige oder außerhalb des betrachteten Teilbaums liegende Hover-Ziele ändern nichts',async t=>{
 const {j,flush}=viewerHarness(t);await j.open({...descriptor,focusPointer:descriptor.pointer+'/unit'});flush();
 const before=j.focusPointer,trees=j.trees;
 for(const change of [{file:'data/relations.json'},{pointer:'/1'},{measureId:'m2'},{fieldId:'different'},{focusPointer:'/0/structured/facts/00/value'},{focusPointer:descriptor.pointer+'/missing'},{focusPointer:descriptor.pointer+'/subject/constructor'}])assert.equal(j.focusField({...descriptor,focusPointer:descriptor.pointer+'/value',...change}),false);
 assert.equal(j.focusPointer,before);assert.equal(j.trees,trees);
 j.showContext('/1');flush(); // Locate intentionally returns to the selected fact; explicitly set the sibling context for the hover check.
 j.contextPointer='/1';j.renderTree();const siblingTree=j.trees;
 assert.equal(j.focusField({...descriptor,focusPointer:descriptor.pointer+'/value'}),false);
 assert.equal(j.contextPointer,'/1');assert.equal(j.trees,siblingTree);
 j.close();assert.equal(j.focusField({...descriptor,focusPointer:descriptor.pointer+'/value'}),false);
});

test('Schnelle Segmentklicks teilen die laufende Anfrage und zeigen nach dem Laden das zuletzt gewählte Feld',async t=>{
 const response=deferred(),harness=viewerHarness(t,{fetchImpl:()=>response.promise}),{j}=harness;
 const first=j.open({...descriptor,focusPointer:descriptor.pointer+'/unit'}),second=j.open({...descriptor,focusPointer:descriptor.pointer+'/value'}),third=j.open({...descriptor,focusPointer:descriptor.pointer+'/subject/label'});
 assert.equal(first,second);assert.equal(second,third);assert.equal(harness.fetches,1);
 assert.equal(j.focusField({...descriptor,focusPointer:descriptor.pointer+'/operator'}),false,'Eine Hover-Anzeige öffnet oder lädt vor dem Eintreffen des JSON keine Daten.');
 response.resolve({ok:true,json:async()=>requirements()});assert.equal(await first,true);harness.flush();
 assert.equal(j.focusPointer,descriptor.pointer+'/subject/label');assert.equal(j.nodeByPointer.get(j.focusPointer).classList.contains('json-field-focused'),true);
 assert.equal(j.trees,1);assert.equal(j.shells,1);assert.equal(harness.fetches,1);
});

test('Ein neu gehoverter später Listeneintrag wird lazy ergänzt; bestehende offene Zweige bleiben bestehen',async t=>{
 const raw=[{...quantity,items:Array.from({length:10000},(_,i)=>({label:'Eintrag '+i}))}];
 const d={...descriptor,pointer:'/0'},harness=viewerHarness(t,{raw}),{j}=harness;
 await j.open({...d,focusPointer:'/0/unit'});harness.flush();
 assert.equal(j.nodeByPointer.has('/0/items/9999'),false);
 assert.equal(j.focusField({...d,focusPointer:'/0/items/9999/label'}),true);harness.flush();
 assert.ok(harness.created<650,`Es dürfen keine 10.000 Einträge materialisiert werden (${harness.created} Knoten).`);
 assert.equal(j.nodeByPointer.has('/0/items/9980'),false);const last=j.nodeByPointer.get('/0/items/9999'),created=harness.created;
 assert.equal(j.focusField({...d,focusPointer:'/0/items/8500/label'}),true);harness.flush();
 assert.equal(j.nodeByPointer.get('/0/items/9999'),last);assert.equal(last.open,true);assert.ok(harness.created-created<20);
 assert.equal(j.trees,1);assert.equal(harness.fetches,1);
});

test('Delegierter Hover und Tastaturfokus geben nur das passende Segment weiter und öffnen selbst keine Ansicht',()=>{
 const host=new Element(),segment=new Element('button'),child=new Element();host.append(segment);segment.append(child);
 segment.dataset={measure:'m1',factJsonField:'f-66',factFocus:descriptor.pointer+'/unit'};
 segment.closest=selector=>selector==='[data-fact-json-field][data-fact-focus]'?segment:null;child.closest=segment.closest;
 const calls=[],cleanup=bindFactSegmentPreview(host,{resolveDetail:(mid,id)=>mid==='m1'&&id==='f-66'?descriptor:null,focusJsonField:target=>calls.push(target)});
 host.events.get('pointerover')({target:segment});host.events.get('pointerover')({target:child,relatedTarget:segment});host.events.get('focusin')({target:segment});
 assert.equal(calls.length,2);assert.ok(calls.every(target=>target.pointer===descriptor.pointer&&target.focusPointer===descriptor.pointer+'/unit'));
 cleanup();assert.equal(host.events.size,0);
});

test('Ausgeblendetes oder geschlossenes Quellen-JSON wird durch Teilfeld-Hover nicht geöffnet',()=>{
 const source=readFileSync(new URL('../web/js/source-workspace.js',import.meta.url),'utf8').replace(/^import .*;\s*$/gm,'').replace('export class SourceWorkspace','class SourceWorkspace');
 const context=vm.createContext({});vm.runInContext(source+'\nglobalThis.Workspace=SourceWorkspace;',context);
 let calls=0;const state={opened:false,jsonVisible:false,json:{focusField:target=>{calls++;return target===descriptor;}}};
 const preview=context.Workspace.prototype.focusJsonField;
 assert.equal(preview.call(state,descriptor),false);state.opened=true;assert.equal(preview.call(state,descriptor),false);
 state.jsonVisible=true;assert.equal(preview.call(state,descriptor),true);assert.equal(calls,1);
});
