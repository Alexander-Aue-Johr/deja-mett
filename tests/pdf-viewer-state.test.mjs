import {pdfRepresentationLabel,pdfRepresentationNote,pdfResourceURL} from '../web/js/pdf-representation.js';
/** Targeted viewer regressions with controlled PDF promises and page geometry.
 * These tests exercise JavaScript state and scroll mathematics, not browser layout.
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import {escapeHTML,relationCategory} from '../web/js/model.js';
import {PdfHighlightIndex,groupPageAnnotations,HIGHLIGHT_PRIORITY} from '../web/js/pdf-highlight-index.js';

const source=readFileSync(new URL('../web/js/pdf-viewer.js',import.meta.url),'utf8')
 .replace(/^import .*;\s*$/gm,'')
 .replace(/^GlobalWorkerOptions\.workerSrc.*;\s*$/gm,'')
 .replace('export class SourceViewer','class SourceViewer');
const defer=()=>{let resolve,reject;const promise=new Promise((a,b)=>{resolve=a;reject=b;});return {promise,resolve,reject};};
function node(extra={}) {return {innerHTML:'',textContent:'',value:'',hidden:false,isConnected:true,dataset:{},style:{},classList:{add(){},remove(){},toggle(){}},setAttribute(){},focus(){},remove(){},children:[],append(...nodes){this.children.push(...nodes);},...extra};}
function fixture(){
 const elements=new Map(),pages=[];for(const s of ['.pdf-pages','.pdf-head small','.pdf-selected','#pdf-heading','#pdf-original','#pdf-page-count','#pdf-page-input','#pdf-document'])elements.set(s,node());
 const boxes=()=>pages.flatMap(p=>p.children).filter(b=>b.className?.startsWith('pdf-box'));
 const host=node({querySelector:s=>{const token=s.match(/^\[data-annotations~=["']([^"']+)["']\]$/)?.[1];return token?boxes().find(b=>b.dataset.annotations.split(' ').includes(token))||null:elements.get(s)||null;},querySelectorAll:s=>s==='.pdf-page'?pages:s==='.pdf-box'?boxes():[]});
 const dashboard=node({scrollTop:0});
 const document={activeElement:null,createElement:()=>node(),getElementById:id=>id==='source-host'?host:dashboard,addEventListener(){},body:{classList:{add(){},remove(){},toggle(){}},style:{setProperty(){}}}};
 const context=vm.createContext({pdfRepresentationLabel,pdfRepresentationNote,pdfResourceURL,h:escapeHTML,relationCategory,PdfHighlightIndex,groupPageAnnotations,HIGHLIGHT_PRIORITY,document,console,URL,setTimeout,clearTimeout,CSS:{escape:s=>s},window:{innerWidth:1440,scrollY:0,matchMedia:()=>({matches:true}),scrollTo(){}}});
 vm.runInContext(source+'\nglobalThis.Viewer=SourceViewer;',context);
 const documents=['a','b','c'].map(id=>({id,title:id,url:id+'.pdf',page_count:3,pages:[1,2,3].map(number=>({number,width:600,height:1000}))}));
 const annotations=[{id:'aa',doc:'a',page:1,boxes:[[10,100,200,110]],owners:[],quote:'a'}, {id:'bb',doc:'b',page:1,boxes:[[10,200,200,210]],owners:[],quote:'b'}, {id:'cc',doc:'b',page:2,boxes:[[10,300,200,310]],owners:[],quote:'c'}];
 const data={documents,annotations,related:new Map(),byDoc:new Map(documents.map(d=>[d.id,d])),annotationById:new Map(annotations.map(a=>[a.id,a])),byId:new Map([['m1',{id:'m1',code:'A1',title:'Erste Maßnahme'}],['m2',{id:'m2',code:'A2',title:'Zweite Maßnahme'}]])};
 const v=new context.Viewer(data,()=>{});v.opened=true;v.documentId='a';v.measureId='m1';v.scroll=node({scrollTop:0,clientHeight:500});v.pdfDocument={id:'a'};v.panel=node();v.renderedPages=new Set();v.renders=new Map();
 return {v,elements,pages,data,viewWindow:context.window,addPage(number,top,height){const p=node({offsetTop:top,clientHeight:height,dataset:{page:String(number)}});pages.push(p);elements.set('#pdf-page-'+number,p);return p;}};
}

test('Nur die jüngste PDF-Ladeanforderung darf den aktiven Dokumentzustand übernehmen',async()=>{
 const {v}=fixture(),first=defer(),second=defer(),built=[];
 v.pdfDocument=null;v.pdf=id=>id==='a'?first.promise:second.promise;
 v.buildPages=()=>built.push(v.documentId);v.goPage=()=>{};
 const a=v.loadDocument('a',1),b=v.loadDocument('b',2);
 second.resolve({id:'pdf-b'});await b;
 first.resolve({id:'pdf-a'});await a;
 assert.equal(v.pdfDocument.id,'pdf-b');assert.equal(v.documentId,'b');
 assert.deepEqual(built,['b']);
});

test('Historische Quellengeometrie bleibt im JSON, erscheint aber nicht als aktive PDF-Zuordnung',async()=>{
 const {v,data,addPage}=fixture(),page=addPage(1,20,1000);
 const retired={id:'retired',doc:'a',page:1,boxes:[[10,90,210,160]],quote:'Überholter Quellabschnitt',owners:[],historical_only:true};
 data.annotations.push(retired);data.annotationById.set(retired.id,retired);v.pdfDocument=null;
 v.pdf=async()=>({id:'pdf-a'});v.buildPages=()=>v.refreshHighlights();v.goPage=()=>{};
 await v.loadDocument('a',1);
 assert.ok(data.annotationById.has('retired'));
 assert.deepEqual([...v.docAnnotations].map(a=>a.id),['aa']);
 assert.equal(v.highlightGroups.length,1);assert.equal(page.children[0].dataset.annotations,'aa');
});

test('Ein überholter Weiter-zur-Fundstelle-Aufruf scrollt nach Quellenwechsel nicht weiter',async()=>{
 const {v}=fixture(),pending=defer(),visited=[];v.selectedIds=['aa','bb'];v.targetIndex=0;
 v.loadDocument=async id=>{v.documentId=id;await pending.promise;return true;};v.goAnnotation=a=>visited.push(a.id);
 const next=v.nextTarget();v.selectedIds=['cc'];v.documentId='c';pending.resolve();await next;
 assert.deepEqual(visited,[]);
});

test('Zweimal Weiter während dasselbe PDF lädt öffnet die zuletzt gewünschte Fundstelle',async()=>{
 const {v}=fixture(),pending=defer(),requests=[],visited=[];v.selectedIds=['aa','bb','cc'];v.targetIndex=0;
 v.loadDocument=async(id,page)=>{v.documentId=id;v.pdfDocument=null;requests.push([id,page]);await pending.promise;v.pdfDocument={id};return true;};
 v.goAnnotation=a=>visited.push(a.id);
 const first=v.nextTarget(),second=v.nextTarget();pending.resolve();await Promise.all([first,second]);
 assert.deepEqual(requests,[['b',1],['b',2]]);assert.deepEqual(visited,['cc']);
});

test('Seitenanzeige und Zoom behalten den tatsächlichen Lesepunkt innerhalb einer Seite',()=>{
 const {v,addPage}=fixture();const first=addPage(1,20,1000),second=addPage(2,1039,1000);v.scroll.scrollTop=650;v.renderPage=()=>{};
 v.updateCurrentPage();assert.equal(v.pageNo,1);
 const before=v.captureView();assert.equal(before.page,1);assert.ok(Math.abs(before.fraction-.71)<1e-9);
 v.buildPages=()=>{first.clientHeight=1500;second.offsetTop=1539;second.clientHeight=1500;};
 v.changeZoom(1.5);
 assert.equal(v.pageNo,1);assert.equal(v.scroll.scrollTop,1005);
 assert.ok(Math.abs(v.captureView().fraction-.71)<1e-9);
});

test('Ein Reflow erhält den relativen Lesepunkt statt zur Seitenoberkante zu springen',async()=>{
 const {v,addPage}=fixture();const first=addPage(1,20,1000);addPage(2,1039,1000);v.scroll.scrollTop=420;v.renderPage=()=>{};
 const before=v.captureView();v.buildPages=()=>{first.clientHeight=800;};v.scheduleReflow();
 await new Promise(resolve=>setTimeout(resolve,130));
 assert.ok(Math.abs(v.captureView().fraction-before.fraction)<1e-9);
 assert.notEqual(v.scroll.scrollTop,first.offsetTop);
});

test('Ein Fehler eines alten Renderauftrags entfernt keine Renderdaten der neuen Generation',async()=>{
 const {v,addPage}=fixture(),old=defer();const page=addPage(1,20,1000);v.pdfDocument={getPage:()=>old.promise};v.generation=1;
 const rendering=v.renderPage(1);v.generation=2;page.isConnected=false;
 const current={id:'new-render'};v.renders.set(1,current);v.renderedPages.add(1);
 old.reject(new Error('Überholter Auftrag'));await rendering;
 assert.equal(v.renders.get(1),current);assert.equal(v.renderedPages.has(1),true);
});

test('Ein Maßnahmewechsel erneuert Farben und Kopftext und hebt die alte Auswahl auf',()=>{
 const {v,elements}=fixture();v.selectedIds=['aa'];let refreshes=0;v.refreshHighlights=()=>refreshes++;
 v.setMeasureContext('m2');
 assert.equal(v.measureId,'m2');assert.equal(v.selectedIds.length,0);assert.equal(refreshes,1);
 assert.equal(elements.get('.pdf-head small').textContent,'A2 · Zweite Maßnahme');
 assert.equal(elements.get('.pdf-selected').hidden,true);
});

test('Fremde Dokumentanker werden nicht anhand einer zufällig gleichen Seitennummer angesprungen',()=>{
 const {v,addPage,data}=fixture();addPage(1,20,1000);v.scroll.scrollTop=555;v.renderPage=()=>{throw new Error('Falsches Dokument wurde gerendert');};
 v.goAnnotation(data.annotationById.get('bb'));assert.equal(v.scroll.scrollTop,555);
});


test('Identische Fakt- und Elternrechtecke werden einmal gezeichnet und folgen der aktiven Legendenpriorität',()=>{
 const {v,data,addPage,viewWindow}=fixture(),page=addPage(1,20,1000),box=[10,100,200,110];
 const parent={id:'parent',doc:'a',page:1,boxes:[box],quote:'Vollständige Auflage',owners:[{measure_id:'m1'}]};
 const fact={id:'fact-anchor',doc:'a',page:1,boxes:[box],quote:'Mindestens zehn Tiere',origin:'semantic-fact-anchor-v2',owners:[{measure_id:'m1'}]};
 const other={id:'other-owner',doc:'a',page:1,boxes:[box],quote:'Weitere Zuordnung',owners:[{measure_id:'m2'}]};
 for(const a of [parent,fact,other])data.annotationById.set(a.id,a);
 v.docAnnotations=[parent,fact,other];v.selectedIds=['fact-anchor'];v.refreshHighlights();
 assert.equal(page.children.length,1);assert.equal(v.highlightGroups.length,1);
 const button=page.children[0];assert.deepEqual(button.dataset.annotations.split(' '),['parent','fact-anchor','other-owner']);
 assert.equal(button.dataset.color,'selected');assert.equal(button.hidden,false);
 v.enabled.delete('selected');v.applyVisibility();assert.equal(button.dataset.color,'current');
 v.enabled.delete('current');v.applyVisibility();assert.equal(button.dataset.color,'other');
 v.enabled.delete('other');v.applyVisibility();assert.equal(button.hidden,true);
 v.enabled.add('selected');v.applyVisibility();assert.equal(button.dataset.color,'selected');assert.equal(button.hidden,false);
 let pulses=0;button.animate=()=>pulses++;viewWindow.matchMedia=()=>({matches:false});v.renderPage=()=>{};
 v.goAnnotation(fact);assert.equal(pulses,1);assert.equal(v.scroll.scrollTop,10);
 v.showAnnotation(button.dataset.annotations.split(' '));const html=v.panel.children.at(-1).innerHTML;
 assert.match(html,/Vollständige Auflage/);assert.match(html,/Mindestens zehn Tiere/);assert.match(html,/Weitere Zuordnung/);
 assert.match(html,/data-open-measure="m1"/);assert.match(html,/data-open-measure="m2"/);
 assert.match(html,/data-source-annotation-ids="fact-anchor"/);
});

test('Gleiche Koordinaten verschiedener PDF-Seiten bleiben getrennte Markierungen',()=>{
 const {v,addPage}=fixture();const first=addPage(1,20,1000),second=addPage(2,1039,1000),box=[10,100,200,110];
 v.docAnnotations=[{id:'p1',doc:'a',page:1,boxes:[box],quote:'Seite eins',owners:[]},{id:'p2',doc:'a',page:2,boxes:[box],quote:'Seite zwei',owners:[]}];
 v.refreshHighlights();assert.equal(v.highlightGroups.length,2);assert.equal(first.children.length,1);assert.equal(second.children.length,1);
 assert.equal(first.children[0].dataset.annotations,'p1');assert.equal(second.children[0].dataset.annotations,'p2');
});

test('Ein PDF-Popup behält jedes Feld einer Maßnahme und bündelt nur identische Feldzuordnungen',()=>{
 const {v,data}=fixture();v.onOpenJson=()=>{};
 data.annotationById.set('one',{id:'one',doc:'a',page:1,quote:'Erster Beleg',owners:[{measure_id:'m1',field_id:'title',kind:'title',label:'Titel'},{measure_id:'m1',field_id:'req-1',kind:'requirement',label:'Mindestens zehn Tiere'}]});
 data.annotationById.set('two',{id:'two',doc:'a',page:1,quote:'Zusätzlicher Beleg',owners:[{measure_id:'m1',field_id:'req-1',kind:'requirement',label:'Mindestens zehn Tiere'}]});
 v.showAnnotation(['one','two']);
 assert.equal(v.popoverOwners.length,2);assert.deepEqual([...v.popoverOwners.find(o=>o.field_id==='req-1').annotationIds],['one','two']);
 const html=v.panel.children.at(-1).innerHTML;assert.match(html,/data-field-id="title"/);assert.match(html,/data-field-id="req-1"/);assert.equal((html.match(/data-open-json-owner=/g)||[]).length,2);
});

test('Feldnavigation in derselben Maßnahme erhält die PDF-Auswahl und übergibt das genaue Ziel',()=>{
 const {v}=fixture(),selected=['aa'],navigated=[],json=[];v.selectedIds=selected;v.onNavigate=(id,target)=>navigated.push({id,target});v.onOpenJson=target=>json.push(target);
 const owner={measure_id:'m1',field_id:'fact-17',kind:'fact',label:'Besatzdichte',annotationIds:['parent','fact']};
 v.navigateOwner(owner);v.openOwnerJson(owner);
 assert.equal(v.selectedIds,selected);assert.equal(v.opened,true);assert.equal(navigated[0].id,'m1');assert.equal(navigated[0].target.fieldId,'fact-17');assert.deepEqual([...navigated[0].target.annotationIds],['parent','fact']);assert.equal(json[0].fieldId,'fact-17');assert.equal(json[0].kind,'fact');
});

test('Der Dashboard-Resolver ersetzt grobe Quellenfelder durch alle genauen Detailziele',()=>{
 const {v,data}=fixture();
 data.annotationById.set('parent',{id:'parent',doc:'a',page:1,quote:'Elterntext',owners:[{measure_id:'m1',field_id:'coarse',kind:'requirement',label:'Grobe Zuordnung'},{measure_id:'m2',field_id:'other',kind:'requirement',label:'Weitere Maßnahme'}]});
 data.annotationById.set('fact',{id:'fact',doc:'a',page:1,quote:'Einzelangabe',owners:[{measure_id:'m1',field_id:'coarse',kind:'requirement',label:'Grobe Zuordnung'}]});
 v.options.resolveTargets=({measureId,annotationIds})=>measureId==='m1'?[{fieldId:'req-1',kind:'requirement',label:'Auflage',refs:['parent']},{fieldId:'fact-2',kind:'fact',label:'Zehn Tiere',refs:['fact']}]:[];
 v.showAnnotation(['parent','fact']);
 assert.deepEqual(v.popoverOwners.map(o=>o.field_id).join(','),'req-1,fact-2,other');assert.deepEqual([...v.popoverOwners[0].annotationIds],['parent']);assert.deepEqual([...v.popoverOwners[1].annotationIds],['fact']);
 const html=v.panel.children.at(-1).innerHTML;assert.match(html,/data-field-id="fact-2"/);assert.doesNotMatch(html,/data-field-id="coarse"/);assert.match(html,/data-open-measure="m2"/);
});
