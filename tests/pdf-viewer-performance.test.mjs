import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {makePdfFixture,deferred} from './helpers/pdf-fixture.mjs';
import {PdfHighlightIndex} from '../web/js/pdf-highlight-index.js';
import {relationCategory} from '../web/js/model.js';
import {readCatalogue} from './helpers/catalogue.mjs';

const source={measureId:'m1',refs:['prefix','body'],label:'Antragsberechtigt sind: Vollständiger Antragstext'};

test('Drei identische Quellenklicks behalten Shell, Seiten, Canvas, Zoom und jeden Rechteckknoten',async()=>{
 const f=makePdfFixture(),v=f.viewer;
 await v.open(source);await f.flush();v.changeZoom(1.4);await f.flush();
 const shell=f.host.querySelector('.pdf-panel'),pages=[...v.pageHolders.values()],canvas=f.host.querySelector('canvas'),buttons=v.highlightGroups.map(g=>g.button),before={...f.stats};
 await v.open(source);await v.open(source);await f.flush();
 assert.equal(f.host.querySelector('.pdf-panel'),shell);assert.deepEqual([...v.pageHolders.values()],pages);assert.equal(f.host.querySelector('canvas'),canvas);
 assert.deepEqual(v.highlightGroups.map(g=>g.button),buttons);assert.equal(v.zoom,1.4);
 for(const key of ['shellWrites','pageWrites','buttons','canvases','boxWrites','pdfRequests'])assert.equal(f.stats[key],before[key],key+' darf sich nicht ändern');
 assert.equal(f.stats.getPages.length,before.getPages.length);assert.equal(f.stats.renders.length,before.renders.length);
});

test('Während einer laufenden PDF-Anforderung verwenden weitere identische Klicks denselben Ladeauftrag',async()=>{
 const f=makePdfFixture(),v=f.viewer,pending=deferred(),loader=v.pdf;let requests=0;
 v.pdf=async id=>{requests++;await pending.promise;return loader(id);};
 const first=v.open(source),second=v.open(source),third=v.open(source);pending.resolve();
 const results=await Promise.all([first,second,third]);await f.flush();
 assert.deepEqual(results,[false,false,true]);assert.equal(requests,1);assert.equal(f.stats.shellWrites,1);assert.equal(f.stats.pageWrites,2);assert.equal(f.stats.canvases,1);assert.equal(v.pageNo,10);
});

test('Eine andere Auswahl oder Maßnahme aktualisiert Farben und Kopftext ohne Geometrie oder Canvas neu zu bauen',async()=>{
 const f=makePdfFixture(),v=f.viewer;await v.open(source);await f.flush();
 const buttons=v.highlightGroups.map(g=>g.button),before={...f.stats};
 await v.open({measureId:'m1',refs:['other'],label:'Andere Angabe'});await f.flush();
 assert.deepEqual(v.highlightGroups.map(g=>g.button),buttons);assert.equal(buttons[0].dataset.color,'current');assert.equal(buttons.at(-1).dataset.color,'selected');
 assert.equal(f.host.querySelector('.pdf-selected .quote').textContent,'Andere Angabe');
 v.setMeasureContext('m2');assert.equal(buttons[0].dataset.color,'other');assert.equal(buttons.at(-1).dataset.color,'current');assert.equal(v.selectedIds.length,0);assert.equal(f.host.querySelector('.pdf-selected').hidden,true);
 assert.equal(f.host.querySelector('.pdf-head small').textContent,'A2 · Zweite Maßnahme');
 for(const key of ['shellWrites','pageWrites','buttons','canvases','pdfRequests'])assert.equal(f.stats[key],before[key],key);
});

test('Der Dokumentwechsel über den vorhandenen Selektor lädt tatsächlich das andere PDF',async()=>{
 const f=makePdfFixture(),v=f.viewer;await v.open({...source,refs:['prefix','b-ref']});await f.flush();
 const selector=f.host.querySelector('#pdf-document');selector.value='b';
 f.host.onchange({target:selector});await f.flush();
 assert.equal(v.documentId,'b');assert.equal(v.pdfDocument.id,'b');assert.equal(v.pageNo,2);assert.equal(f.host.querySelector('#pdf-heading').textContent,'b');assert.equal(f.stats.shellWrites,1);
});

test('Ein inzwischen abgelöster Dokumentaufruf darf die neueste PDF-Auswahl nicht überschreiben',async()=>{
 const f=makePdfFixture(),v=f.viewer,first=deferred(),second=deferred(),loader=v.pdf;
 v.pdf=async id=>{await(id==='a'?first.promise:second.promise);return loader(id);};
 const stale=v.open(source),latest=v.open({measureId:'m2',refs:['b-ref'],label:'B'});second.resolve();await latest;first.resolve();await stale;await f.flush();
 assert.equal(v.documentId,'b');assert.equal(v.pdfDocument.id,'b');assert.equal(v.pageNo,2);assert.equal(f.stats.canvases,1);assert.equal(f.host.querySelector('.pdf-selected .quote').textContent,'B');
});

test('Seite 10 wird direkt geöffnet; Overlays entstehen nur für das Ziel und später nahe Seiten',async()=>{
 const f=makePdfFixture(),v=f.viewer;await v.open({...source,refs:['prefix','body','continuation']});await f.flush();
 assert.deepEqual([...v.pageHighlights.keys()],[10]);assert.deepEqual(f.stats.getPages,[['a',10]]);assert.equal(v.highlightIndex.groups.get('a').size,1);
 f.intersect([9,10,11]);await f.flush();assert.deepEqual([...v.pageHighlights.keys()].sort((a,b)=>a-b),[9,10,11]);assert.equal(v.highlightGroups.length,5);
 const targetCanvas=v.pageHolder(10).querySelector('canvas'),geometry=v.highlightIndex.pageGroups('a',10);
 v.goPage(15);f.intersect([15]);await f.flush();assert.deepEqual([...v.pageHighlights.keys()],[15]);assert.equal(v.highlightGroups.length,0);
 v.goPage(10);f.intersect([10]);await f.flush();assert.equal(v.pageHolder(10).querySelector('canvas'),targetCanvas);assert.equal(v.highlightIndex.pageGroups('a',10),geometry);assert.equal(v.highlightGroups.length,4);
});

test('Alle Zeilen, der wiederholte Vorspann und ein zweiter Quellabschnitt pulsieren; ein neuer Klick ersetzt die Animation',async()=>{
 const f=makePdfFixture(),v=f.viewer,args={...source,refs:['prefix','body','continuation']};await v.open(args);await f.flush();
 assert.equal(f.stats.pulses.length,3);assert.equal(new Set(f.stats.pulses.map(p=>p.node)).size,3);
 f.intersect([10,11]);await f.flush();assert.equal(f.stats.pulses.length,4);assert.equal(f.stats.pulses.at(-1).node.dataset.annotations,'continuation');
 const before=f.stats.pulses.length;await v.open(args);
 assert.equal(f.stats.pulses.length-before,4);assert.equal(f.stats.pulseCancels,4);assert.equal(new Set(f.stats.pulses.slice(before).map(p=>p.node)).size,4);
 assert.ok(f.stats.pulses.every(p=>p.options.duration>0&&p.options.duration<=1300));
});

test('Deckungsgleiche ausgewählte Belege pulsieren einmal und behalten beide Quell-IDs',async()=>{
 const f=makePdfFixture(),v=f.viewer,duplicate={...f.data.annotations[0],id:'duplicate'};
 f.data.annotations.push(duplicate);f.data.annotationById.set(duplicate.id,duplicate);v.highlightIndex=new PdfHighlightIndex(f.data);
 await v.open({...source,refs:['prefix','duplicate']});await f.flush();
 assert.equal(f.stats.pulses.length,1);assert.equal(f.stats.pulses[0].node.dataset.annotations,'prefix duplicate');
});

test('Mehrteilige Originalquellen animieren alle aktuellen Rechtecke einschließlich Einleitung',async()=>{
 const {requirements,annotations,documents}=readCatalogue();
 const owners=[...new Set(annotations.flatMap(a=>(a.owners||[]).map(o=>o.measure_id)))];
 const data={annotations,documents,annotationById:new Map(annotations.map(a=>[a.id,a])),byDoc:new Map(documents.map(d=>[d.id,d])),byId:new Map(owners.map(id=>[id,{id,title:id}])),related:new Map()};
 for(const requirementId of ['req-7ba7aaaba5c38d8d','req-v5-byh-2015-vnp-pasture-use']){
  const requirement=requirements.find(r=>r.id===requirementId);assert.ok(requirement,requirementId);const f=makePdfFixture(data);
  const expected=new Set(requirement.source_refs.flatMap(id=>{const a=data.annotationById.get(id);return a.boxes.map(box=>JSON.stringify([a.doc,a.page,box]));}));
  const count=expected.size;
  assert.ok(count>=2,'Mehrteilige Quellen behalten alle Textrechtecke');
  await f.viewer.open({measureId:'by-2014-h33-2015',refs:requirement.source_refs,label:requirement.text});await f.flush();
  assert.equal(f.stats.pulses.length,count,requirementId);assert.equal(new Set(f.stats.pulses.map(p=>p.node)).size,count);assert.equal(f.viewer.pageNo,requirementId==='req-7ba7aaaba5c38d8d'?35:39);
 }
});

test('Reduzierte Animationen und eine ausgeblendete Auswahlfarbe unterdrücken sämtliche Pulse',async()=>{
 const f=makePdfFixture(),v=f.viewer;f.window.matchMedia=()=>({matches:true});await v.open(source);assert.equal(f.stats.pulses.length,0);
 f.window.matchMedia=()=>({matches:false});v.enabled.delete('selected');v.applyVisibility();await v.open(source);assert.equal(f.stats.pulses.length,0);assert.equal(v.highlightGroups[0].button.hidden,true);
});

test('Das Abschalten der Auswahlfarbe bricht laufende orange Animationen sofort ab',async()=>{
 const f=makePdfFixture(),v=f.viewer;await v.open(source);assert.equal(v.activePulses.size,3);
 v.enabled.delete('selected');v.applyVisibility();assert.equal(v.activePulses.size,0);assert.equal(f.stats.pulseCancels,3);assert.equal(v.pulseIds,null);
});

test('Eine Seitenwahl während des PDF-Ladens gewinnt gegen die vorherige Quellen-Navigation',async()=>{
 const f=makePdfFixture(),v=f.viewer,pending=deferred(),loader=v.pdf;v.pdf=async id=>{await pending.promise;return loader(id);};
 const opening=v.open(source),input=f.host.querySelector('#pdf-page-input');input.value='17';f.host.onchange({target:input});pending.resolve();
 assert.equal(await opening,false);assert.equal(v.pageNo,17);assert.equal(v.scroll.scrollTop,v.pageHolder(17).offsetTop-18);
 f.intersect([17]);await f.flush();assert.deepEqual(f.stats.getPages,[['a',17]]);assert.equal(v.pageNo,17);
});

test('Der tatsächliche Quellen-Workspace behält die PDF auch bei wiederholtem Öffnen und Aus-/Einblenden',async()=>{
 const f=makePdfFixture(),workspace=f.createWorkspace({resolveJson:target=>({file:'data.json',pointer:'/field',measureId:target.measureId,refs:target.annotationIds||[],label:target.label})});let shellBuilds=0;const render=workspace.pdf.renderShell.bind(workspace.pdf);workspace.pdf.renderShell=()=>{shellBuilds++;return render();};
 await workspace.open(source);await f.flush();workspace.pdf.changeZoom(1.2);await f.flush();const canvas=workspace.pdf.host.querySelector('canvas'),writes=f.stats.pageWrites,renderCount=f.stats.renders.length;
 await workspace.open(source);await workspace.open(source);workspace.setVisible('pdf',false);assert.equal(workspace.pdf.opened,true);workspace.setVisible('json',true);workspace.setVisible('pdf',true);await new Promise(resolve=>setTimeout(resolve,125));await f.flush();
 assert.equal(shellBuilds,1);assert.equal(workspace.pdf.host.querySelector('canvas'),canvas);assert.equal(workspace.pdf.zoom,1.2);assert.equal(f.stats.pageWrites,writes);assert.equal(f.stats.renders.length,renderCount);assert.equal(workspace.pdf.selectedIds.join(' '),'prefix body');assert.equal(workspace.pdfVisible,true);assert.equal(workspace.jsonVisible,true);
});

test('Ein bereits wartendes getPage wird nicht doppelt gestartet und darf nach Zoom kein altes Canvas einsetzen',async()=>{
 const f=makePdfFixture(),v=f.viewer,pending=deferred();let calls=0,oldRenderCalls=0;
 const pdf={getPage(){calls++;if(calls===1)return pending.promise;return Promise.resolve({getViewport:()=>({width:600,height:1000}),render:()=>({promise:Promise.resolve(),cancel(){}})});}};
 v.pdf=async()=>pdf;await v.open(source);const oldRequest=v.pageRequests.get(10),oldHolder=v.pageHolder(10);
 await v.open(source);assert.equal(calls,1);assert.equal(v.pageRequests.get(10),oldRequest);
 v.changeZoom(1.2);await f.flush();assert.equal(calls,2);assert.equal(f.stats.canvases,1);
 pending.resolve({getViewport:()=>({width:600,height:1000}),render(){oldRenderCalls++;return {promise:Promise.resolve(),cancel(){}};}});await oldRequest.promise;
 assert.equal(oldRenderCalls,0);assert.equal(oldHolder.isConnected,false);assert.equal(f.stats.canvases,1);assert.equal(v.renderedPages.has(10),true);
});

test('Schließen während getPage wartet verhindert spätere Canvas- oder Highlight-Einfügungen',async()=>{
 const f=makePdfFixture(),v=f.viewer,pending=deferred();v.pdf=async()=>({getPage:()=>pending.promise});
 await v.open(source);const request=v.pageRequests.get(10);v.close();pending.resolve({getViewport(){throw new Error('Abgebrochene Seite darf nicht mehr verarbeitet werden');}});await request.promise;
 assert.equal(f.stats.canvases,0);assert.equal(v.opened,false);assert.equal(v.highlightGroups.length,0);assert.equal(f.host.children.length,0);
});

test('Unveränderte Breite oder gleicher Zoom lösen keinen Render aus; echte Größenänderung erhält den Lesepunkt',async()=>{
 const f=makePdfFixture(),v=f.viewer;await v.open(source);await f.flush();const pages=f.stats.pageWrites,canvases=f.stats.canvases;
 v.changeZoom(1);v.scheduleReflow();await new Promise(resolve=>setTimeout(resolve,125));assert.equal(f.stats.pageWrites,pages);assert.equal(f.stats.canvases,canvases);
 v.scroll.scrollTop=v.pageHolder(10).offsetTop+350;const before=v.captureView();v.scroll.clientWidth=450;v.scheduleReflow();await new Promise(resolve=>setTimeout(resolve,125));await f.flush();
 assert.equal(f.stats.pageWrites,pages+1);assert.equal(f.stats.canvases,canvases+1);assert.equal(v.captureView().page,before.page);assert.ok(Math.abs(v.captureView().fraction-before.fraction)<1e-9);
});

test('Der Canvas-Cache bleibt bei langem Blättern auf acht fertige Seiten begrenzt',async()=>{
 const f=makePdfFixture(),v=f.viewer;await v.open(source);await f.flush();
 for(let no=1;no<=12;no++){v.goPage(no);f.intersect([no]);await f.flush();}
 assert.ok(v.renderedPages.size<=8);assert.ok(f.host.querySelectorAll('canvas').length<=8);assert.ok(v.pageHolder(12).querySelector('canvas'));assert.equal(v.pageHolder(1).querySelector('canvas'),null);
});

test('Der Kategorien-Cache behält dokumentierte Richtungen und den Vorrang von Ausschlüssen',()=>{
 const f=makePdfFixture(),data=f.data,ownerIds=['m1','m2','m3','m4','m5','m6'];
 data.related.set('m1',[{from:'m2',to:'m1',type:'extends',status:'documented'},{from:'m1',to:'m3',type:'modifies',status:'documented'},{from:'m1',to:'m4',type:'combinable',status:'documented'},{from:'m1',to:'m5',type:'combinable',status:'documented'},{from:'m5',to:'m1',type:'incompatible',status:'documented'},{from:'m6',to:'m1',type:'extends',status:'inferred'}]);
 const index=new PdfHighlightIndex(data),context=index.context('m1');
 for(const ownerId of ownerIds){const annotation={owners:[{measure_id:ownerId}]};assert.equal(context.category(annotation),relationCategory(data,'m1',ownerId));assert.equal(context.category(annotation),relationCategory(data,'m1',ownerId));}
 for(let i=0;i<20;i++)index.context('other-'+i);assert.ok(index.contexts.size<=6);
});
