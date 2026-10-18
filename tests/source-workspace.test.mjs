import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import {JsonViewer,pointerTokens,jsonPointer,valueAtPointer,detailContextPointer,canonicalFileURL,visibleChildKeys} from '../web/js/json-viewer.js';

const source=readFileSync(new URL('../web/js/source-workspace.js',import.meta.url),'utf8').replace(/^import .*;\s*$/gm,'').replace('export class SourceWorkspace','class SourceWorkspace');
const defer=()=>{let resolve;const promise=new Promise(a=>{resolve=a;});return {promise,resolve};};
function node(extra={}){
 const classes=new Set(),properties=new Map(),captures=new Set();
 return {innerHTML:'',textContent:'',hidden:false,dataset:{},attributes:new Map(),children:[],clientHeight:700,offsetHeight:10,scrollTop:0,
  classList:{add(...keys){keys.forEach(k=>classes.add(k));},remove(...keys){keys.forEach(k=>classes.delete(k));},toggle(k,on){if(on??!classes.has(k))classes.add(k);else classes.delete(k);},contains:k=>classes.has(k)},
  style:{setProperty(k,v){properties.set(k,v);},getPropertyValue:k=>properties.get(k)},
  setAttribute(k,v){this.attributes.set(k,v);},getAttribute(k){return this.attributes.get(k);},focus(){this.focused=true;},addEventListener(){},
  append(...children){this.children.push(...children);},replaceChildren(...children){this.children=children;},
  querySelector(selector){const cls=selector.startsWith('.')?selector.slice(1):null;for(const child of this.children){if(cls&&child.className?.split(' ').includes(cls))return child;const found=child.querySelector?.(selector);if(found)return found;}return null;},
  setPointerCapture:id=>captures.add(id),hasPointerCapture:id=>captures.has(id),releasePointerCapture:id=>captures.delete(id),
  getBoundingClientRect:()=>({top:50,bottom:750,height:700}),...extra};
}
function workspace(){
 const elements=new Map(['#source-pdf-slot','#source-json-slot','.source-stages','.source-splitter','.source-empty-all','.source-dashboard-divider','[data-source-ui="wide"]','.source-view-toggle[data-source-ui="pdf"]','.source-view-toggle[data-source-ui="json"]'].map(k=>[k,node()]));
 const host=node({querySelector:selector=>elements.get(selector)||null}),dashboard=node(),body=node(),scrollCalls=[];
 class Pdf {constructor(data,onNavigate,options){this.onNavigate=onNavigate;this.options=options;this.opened=false;this.loads=0;}async open(args){this.opened=true;this.measureId=args.measureId;this.lastArgs=args;this.loads++;}close(){this.opened=false;}setMeasureContext(id){this.measureId=id;}scheduleReflow(){this.reflows=(this.reflows||0)+1;}}
 class Json {constructor(host,options){this.options=options;this.loads=0;}async open(descriptor){this.opened=true;this.descriptor=descriptor;this.loads++;return true;}close(){this.opened=false;}}
 const document={body,activeElement:null,addEventListener(){},getElementById:id=>id==='app'?dashboard:host};
 const context=vm.createContext({SourceViewer:Pdf,JsonViewer:Json,document,window:{innerWidth:1440,scrollY:240,scrollTo:(...args)=>scrollCalls.push(args)},ResizeObserver:class{observe(){}}});
 vm.runInContext(source+'\nglobalThis.Workspace=SourceWorkspace;',context);
 const descriptor={file:'data/requirements.json',pointer:'/12',measureId:'m1',fieldId:'req-12',label:'Mindestbesatz',refs:['a12']};
 const w=new context.Workspace({canonicalFiles:['data/requirements.json']},()=>{}, {resolveJson:()=>descriptor});
 return {w,elements,host,body,dashboard,descriptor,scrollCalls};
}

test('PDF und JSON sind unabhängig ausblendbar; beide erhalten den geöffneten Datensatz',async()=>{
 const {w,elements,body,descriptor}=workspace();
 await w.open({measureId:'m1',refs:['a12'],fieldId:'req-12'});
 assert.equal(w.opened,true);assert.equal(body.classList.contains('source-open'),true);assert.equal(w.stages.dataset.layout,'pdf');assert.equal(w.json.loads,0);
 await w.openJson(descriptor);assert.equal(w.stages.dataset.layout,'both');
 w.setVisible('pdf',false);assert.equal(w.stages.dataset.layout,'json');assert.equal(w.pdf.opened,true);
 w.setVisible('json',false);assert.equal(w.stages.dataset.layout,'empty');assert.equal(elements.get('.source-empty-all').hidden,false);assert.equal(w.opened,true);
 w.setVisible('pdf',true);w.setVisible('json',true);assert.equal(w.stages.dataset.layout,'both');assert.equal(w.pdf.loads,1);assert.equal(w.json.loads,1);assert.equal(w.json.descriptor,descriptor);
 assert.equal(elements.get('.source-view-toggle[data-source-ui="pdf"]').getAttribute('aria-pressed'),'true');
});

test('Ein erster JSON-Aufruf bleibt JSON-only und kann seine PDF-Belege anschließend einschalten',async()=>{
 const {w,descriptor}=workspace();await w.openJson(descriptor);
 assert.equal(w.stages.dataset.layout,'json');assert.equal(w.pdf.loads,0);
 w.setVisible('pdf',true);assert.equal(w.stages.dataset.layout,'both');assert.deepEqual(w.pdf.lastArgs.refs,['a12']);assert.equal(w.pdf.lastArgs.detail,descriptor);
});

test('Ein neuer PDF-Detailaufruf aktualisiert ein bereits eingeblendetes JSON',async()=>{
 const {w,descriptor}=workspace();await w.openJson(descriptor);
 await w.open({measureId:'m1',refs:['a12'],detail:descriptor});
 assert.equal(w.json.loads,2);assert.equal(w.stages.dataset.layout,'both');assert.equal(w.pdf.lastArgs.detail.pointer,'/12');
});

test('Horizontaler Quellenteiler und vertikaler Dashboardteiler verändern getrennte Größen',()=>{
 const {w,elements}=workspace();w.ensureOpen();w.setPaneFraction(.6);w.setSplitFraction(.58);
 w.splitter.onkeydown({key:'ArrowUp',preventDefault(){}});assert.ok(Math.abs(w.splitFraction-.54)<1e-9);assert.equal(w.paneFraction,.6);
 const horizontal=w.splitter;horizontal.onpointerdown({button:0,pointerId:5,preventDefault(){}});horizontal.onpointermove({pointerId:5,clientY:290});horizontal.onpointerup({pointerId:5});
 assert.ok(Math.abs(w.splitFraction-240/690)<1e-9);assert.equal(w.paneFraction,.6);
 elements.get('.source-dashboard-divider').onkeydown({key:'ArrowLeft',preventDefault(){}});assert.ok(w.paneFraction>.6);assert.ok(w.splitFraction<.4);
 horizontal.ondblclick();assert.equal(w.splitFraction,.5);assert.equal(horizontal.getAttribute('aria-valuenow'),'50');
});

test('Schließen restauriert Dashboard und Fokus; Maximieren bleibt eine eigene Ansicht',async()=>{
 const {w,body,dashboard,scrollCalls}=workspace();await w.open({measureId:'m1'});dashboard.scrollTop=380;
 w.toggleWide();assert.equal(body.classList.contains('source-wide'),true);w.close();
 assert.equal(w.opened,false);assert.equal(body.classList.contains('source-open'),false);assert.equal(body.classList.contains('source-wide'),false);assert.deepEqual(scrollCalls.at(-1),[0,380]);
});

test('JSON Pointer adressiert echte Schlüssel einschließlich /, ~ und eigener __proto__-Felder',()=>{
 const raw=JSON.parse('{"a/b":{"~name":[{"value":10}]},"__proto__":{"safe":7}}'),pointer='/a~1b/~0name/0/value';
 assert.deepEqual(pointerTokens(pointer),['a/b','~name','0','value']);assert.equal(jsonPointer(pointerTokens(pointer)),pointer);assert.equal(valueAtPointer(raw,pointer),10);
 assert.equal(valueAtPointer(raw,'/__proto__/safe'),7);assert.throws(()=>valueAtPointer(raw,'/constructor'));assert.throws(()=>valueAtPointer(raw,'/a~1b/~0name/01'));assert.throws(()=>valueAtPointer(raw,'/a~1b/~0name/-'));
 assert.throws(()=>pointerTokens('/broken~2'));assert.throws(()=>pointerTokens('#/a'));assert.equal(valueAtPointer(raw,''),raw);
 assert.equal(detailContextPointer(raw,pointer),'/a~1b/~0name/0');assert.equal(detailContextPointer(raw,'/a~1b/~0name/0'),'/a~1b/~0name/0');
});

test('JSON lädt ausschließlich kanonische Dateien aus der exakten Freigabeliste',()=>{
 const files=['data/requirements.json','data/measures/by-2023-q05.json','data/../secrets.json','data/%2e%2e/private.json'];
 assert.equal(canonicalFileURL(files[0],files,'https://atlas.example/project/index.html'),'https://atlas.example/project/data/canonical/requirements.json');
 assert.equal(canonicalFileURL(files[1],files,'https://atlas.example/'),'https://atlas.example/data/canonical/measures/by-2023-q05.json');
 for(const path of ['data/unlisted.json','https://other.example/private.json','../private.json',files[2],files[3]])assert.throws(()=>canonicalFileURL(path,files,'https://atlas.example/'));
});

test('JSON zeigt den echten Relationsverweis und erlaubt Hin- und Rücksprung zur gemeinsamen Regel',()=>{
 const host=node({querySelector:()=>node()}),viewer=new JsonViewer(host);
 const edge={file:'data/relations.json',pointer:'/1',fieldId:'r2',measureId:'m',refs:['a'],label:'Beziehung',
  relatedContext:{file:'data/relation_contexts.json',pointer:'/contexts/0',fieldId:'context:c',measureId:'m',refs:['a'],label:'Gemeinsame Regel'}};
 viewer.descriptor=edge;
 viewer.open=descriptor=>{viewer.descriptor=descriptor;viewer.renderShell();};
 viewer.renderShell();
 assert.match(host.innerHTML,/Gemeinsame Regel anzeigen/);
 host.onclick({target:{closest:selector=>selector==='[data-json]'?{dataset:{json:'relation-context'}}:null}});
 assert.equal(viewer.descriptor.file,'data/relation_contexts.json');
 assert.equal(viewer.descriptor.pointer,'/contexts/0');
 assert.match(host.innerHTML,/Zur Beziehung/);
 host.onclick({target:{closest:selector=>selector==='[data-json]'?{dataset:{json:'relation-edge'}}:null}});
 assert.equal(viewer.descriptor,edge);
});

test('Große JSON-Listen materialisieren nur einen Abschnitt und den Pfad zur Auswahl',t=>{
 const before=globalThis.document;t.after(()=>{globalThis.document=before;});let created=0;globalThis.document={createElement:()=>{created++;return node();}};
 const owners=Array.from({length:120},(_,j)=>({field_id:'field-'+j,label:'<script>literal</script>'})),raw=Array.from({length:10000},(_,i)=>({id:'a-'+i,owners}));
 const j=new JsonViewer(node(),{canonicalFiles:[]});j.descriptor={pointer:'/9999/owners/119/label'};
 j.renderNode(raw,null,'',true);
 assert.ok(created<1000,`Nur der geöffnete Pfad darf aufgebaut werden (${created} DOM-Knoten).`);
 assert.ok(j.nodeByPointer.has('/9999/owners/119/label'));assert.equal(j.nodeByPointer.has('/9980'),false);assert.equal(j.nodeByPointer.get('/9999/owners/119/label').children[0].children[1].textContent,'"<script>literal</script>"');
 const result=visibleChildKeys(raw,80,'9999');assert.equal(result.visible.length,81);assert.equal(result.visible.at(-1),'9999');
 const root=j.nodeByPointer.get(''),branch=j.nodeByPointer.get('/9999/owners');root.open=false;branch.open=false;j.root=raw;j.host=node({querySelector:()=>node()});j.locateSelection();assert.equal(root.open,true);assert.equal(branch.open,true);
});

test('Überholte JSON-Ladeantworten können den neu gewählten Datensatz nicht überschreiben',async t=>{
 const before=globalThis.document;t.after(()=>{globalThis.document=before;});globalThis.document={baseURI:'https://atlas.example/'};
 const first=defer(),second=defer(),host=node({querySelector:()=>node()});
 class Probe extends JsonViewer{renderShell(){}renderTree(){this.rendered=this.root;}scheduleLocate(){}}
 const j=new Probe(host,{canonicalFiles:['data/requirements.json','data/relations.json'],fetchImpl:url=>url.includes('requirements')?first.promise:second.promise});
 const old=j.open({file:'data/requirements.json',pointer:'/0'}),latest=j.open({file:'data/relations.json',pointer:'/0'});
 second.resolve({ok:true,json:async()=>[{id:'new'}]});assert.equal(await latest,true);
 first.resolve({ok:true,json:async()=>[{id:'old'}]});assert.equal(await old,false);assert.equal(j.rendered[0].id,'new');assert.equal(j.descriptor.file,'data/relations.json');
});

test('Drei identische JSON-Aufrufe teilen eine laufende Anfrage und behalten danach den aufgeklappten Baum',async t=>{
 const before=globalThis.document;t.after(()=>{globalThis.document=before;});globalThis.document={baseURI:'https://atlas.example/'};
 const response=defer(),host=node({querySelector:()=>node()});let fetches=0,shells=0,trees=0,locates=0;
 class Probe extends JsonViewer{renderShell(){shells++;}renderTree(){trees++;}scheduleLocate(){locates++;}}
 const j=new Probe(host,{canonicalFiles:['data/requirements.json'],fetchImpl:()=>{fetches++;return response.promise;}});
 const descriptor={file:'data/requirements.json',pointer:'/0',measureId:'m',fieldId:'r',label:'Quellentext',refs:['a','prefix']};
 const first=j.open(descriptor),second=j.open({...descriptor,refs:['a','prefix']}),third=j.open(descriptor);
 assert.equal(first,second);assert.equal(second,third);assert.equal(fetches,1);assert.equal(shells,1);
 response.resolve({ok:true,json:async()=>[{id:'r',text:'Quellentext'}]});assert.equal(await first,true);
 j.contextPointer='';j.nodeByPointer.set('/0/custom-expanded-branch',{open:true});
 assert.equal(await j.open(descriptor),true);
 assert.equal(fetches,1);assert.equal(shells,1);assert.equal(trees,1);assert.equal(locates,2);
 assert.equal(j.contextPointer,'');assert.ok(j.nodeByPointer.get('/0/custom-expanded-branch').open);
});

test('JSON der gleichen Datei mit anderem Feld oder Maßnahmekontext aktualisiert seine Auswahl',async t=>{
 const before=globalThis.document;t.after(()=>{globalThis.document=before;});globalThis.document={baseURI:'https://atlas.example/'};
 const host=node({querySelector:()=>node()});let fetches=0,shells=0;
 class Probe extends JsonViewer{renderShell(){shells++;}renderTree(){}scheduleLocate(){}}
 const j=new Probe(host,{canonicalFiles:['data/requirements.json'],fetchImpl:async()=>{fetches++;return {ok:true,json:async()=>[{id:'r0'},{id:'r1'}]};}});
 await j.open({file:'data/requirements.json',pointer:'/0',measureId:'m1',fieldId:'r0'});
 await j.open({file:'data/requirements.json',pointer:'/1',measureId:'m1',fieldId:'r1'});
 await j.open({file:'data/requirements.json',pointer:'/1',measureId:'m2',fieldId:'r1'});
 assert.equal(fetches,1);assert.equal(shells,3);assert.equal(j.descriptor.measureId,'m2');assert.equal(j.descriptor.pointer,'/1');
});

test('Ein unverändertes Quellenlayout schreibt beim erneuten Öffnen weder Pane-Geometrie noch Sichtbarkeit',async()=>{
 const {w}=workspace();let layoutWrites=0;const oldSet=w.setSplitFraction.bind(w);w.setSplitFraction=value=>{layoutWrites++;return oldSet(value);};
 await w.open({measureId:'m1',refs:['a12'],fieldId:'req-12'});
 await w.open({measureId:'m1',refs:['a12'],fieldId:'req-12'});
 assert.equal(layoutWrites,0);
 w.setVisible('json',true);assert.equal(layoutWrites,1);
 w.setVisible('json',true);assert.equal(layoutWrites,1);
});
