import test from 'node:test';
import assert from 'node:assert/strict';
import {makePdfFixture} from './helpers/pdf-fixture.mjs';

test('Ausgewählte Quellen zeigen Labels im Bild und Richtungsmarken für spätere PDF-Seiten',async()=>{
 const f=makePdfFixture(),v=f.viewer;
 await v.open({measureId:'m1',refs:['prefix','body','continuation']});await f.flush();
 const guides=v.layoutTargetGuides();
 assert.ok(guides.some(g=>g.kind==='label'&&g.ids.includes('prefix')));
 assert.ok(guides.some(g=>g.kind==='edge'&&g.ids.includes('continuation')&&g.side==='bottom'));
 assert.ok(f.host.querySelectorAll('.pdf-target-guide-label').length);
 assert.ok(f.host.querySelectorAll('.pdf-target-guide-edge').length);
 assert.equal(v.renderedPages.has(11),false,'Unbesuchte Seiten müssen für Pfeile nicht gerendert werden');
});

test('Pfeile sind klickbar und springen zur bisher unsichtbaren Seite',async()=>{
 const f=makePdfFixture(),v=f.viewer;
 await v.open({measureId:'m1',refs:['prefix','continuation']});await f.flush();
 const arrow=f.host.querySelector('.pdf-target-guide-edge');
 assert.ok(arrow);assert.match(arrow.title,/Zur Fundstelle springen/);
 assert.equal(arrow.dataset.pdf,'guide-jump');
 f.host.onclick({target:arrow});await f.flush();
 assert.equal(v.pageNo,11);
 assert.equal(v.pageHolder(11).querySelector('canvas')?.tagName,'CANVAS');
 assert.ok(v.layoutTargetGuides().some(g=>g.kind==='label'&&g.ids.includes('continuation')));
 assert.ok(v.layoutTargetGuides().some(g=>g.kind==='edge'&&g.ids.includes('prefix')&&g.side==='top'));
});

test('Horizontal unsichtbarer Text erzeugt einen rechten Pfeil; ein Klick scrollt auch horizontal',async()=>{
 const f=makePdfFixture(),v=f.viewer;
 // Reuse the actual fixture geometry, but move its second source to the right.
 f.data.annotationById.get('body').boxes=[[540,110,589,130]];
 await v.open({measureId:'m1',refs:['prefix','body']});v.changeZoom(1.8);await f.flush();
 const guide=v.layoutTargetGuides().find(g=>g.kind==='edge'&&g.ids.includes('body'));
 assert.ok(guide,'Der zweite Beleg sollte rechts außerhalb des Ausschnitts sein');
 assert.equal(guide.side,'right');assert.ok(guide.x>v.scroll.clientWidth-26);
 const arrow=[...v.guideNodes.values()].find(b=>b.dataset.targetIndex===String(guide.targetIndices[0]));
 assert.ok(arrow);f.host.onclick({target:arrow});await f.flush();
 assert.ok(v.scroll.scrollLeft>200,'Die horizontale Scrollposition muss mitgeführt werden');
 assert.ok(v.layoutTargetGuides().some(g=>g.kind==='label'&&g.ids.includes('body')));
 const beforeZoom=v.scroll.scrollLeft;v.changeZoom(2.2);await f.flush();
 assert.ok(v.scroll.scrollLeft>beforeZoom,'Der horizontale Lesepunkt bleibt auch beim erneuten Zoomen erhalten');
});

test('Sichtbare Label-Gruppen öffnen die Detailzuordnung der Fundstellen',async()=>{
 const f=makePdfFixture(),v=f.viewer;
 await v.open({measureId:'m1',refs:['prefix','body']});await f.flush();
 const label=f.host.querySelector('.pdf-target-guide-label');
 assert.ok(label);assert.ok(label.dataset.annotations);
 f.host.onclick({target:label});
 assert.ok(f.host.querySelector('.pdf-popover'));
});

test('Mehrere identische Rechtecke erhalten nur einen Positionsmarker',async()=>{
 const f=makePdfFixture(),v=f.viewer;
 const original=f.data.annotationById.get('prefix');
 f.data.annotationById.set('duplicate',{...original,id:'duplicate'});
 await v.open({measureId:'m1',refs:['prefix','duplicate','continuation']});await f.flush();
 assert.equal(v.selectedTargetRegions().length,2);
 assert.ok(v.layoutTargetGuides().some(g=>g.kind==='label'&&g.ids.includes('prefix')&&g.ids.includes('duplicate')));
});

test('Wechsel der Auswahl, Legendenfilter und Schließen entfernen veraltete Wegweiser',async()=>{
 const f=makePdfFixture(),v=f.viewer;
 await v.open({measureId:'m1',refs:['prefix','continuation']});await f.flush();
 assert.ok(v.guideNodes.size>0);
 await v.open({measureId:'m1',refs:['body']});await f.flush();
 assert.equal(v.selectedTargetRegions().length,1);
 assert.ok(v.layoutTargetGuides().every(g=>!g.ids.includes('prefix')&&!g.ids.includes('continuation')));
 v.enabled.delete('selected');v.applyVisibility();await f.flush();
 assert.equal(v.guideNodes.size,0);
 v.enabled.add('selected');v.applyVisibility();await f.flush();
 assert.ok(v.guideNodes.size>0);
 v.close();assert.equal(v.guideNodes.size,0);
});

test('Der Viewer unterscheidet Quellen im aktuellen PDF von Belegen anderer Dokumente',async()=>{
 const f=makePdfFixture(),v=f.viewer;
 await v.open({measureId:'m1',refs:['prefix','b-ref']});await f.flush();
 assert.equal(v.selectedTargetRegions().map(g=>g.annotation.id).join(','),'prefix');
 const documentSelector=f.host.querySelector('#pdf-document');
 assert.ok(documentSelector);
 documentSelector.value='b';f.host.onchange({target:documentSelector});await f.flush();
 assert.equal(v.selectedTargetRegions().map(g=>g.annotation.id).join(','),'b-ref');
});

test('Neupositionierung beim Scrollen verändert die Führungszeichen ohne neue PDF-Seite zu laden',async()=>{
 const f=makePdfFixture(),v=f.viewer;
 await v.open({measureId:'m1',refs:['prefix','continuation']});await f.flush();
 const initialCount=f.stats.getPages.length;
 v.scroll.scrollTop=v.pageHolder(11).offsetTop;
 v.scroll.onscroll();await f.flush();
 assert.ok(v.layoutTargetGuides().some(g=>g.kind==='label'&&g.ids.includes('continuation')));
 assert.equal(f.stats.getPages.length,initialCount);
});


test('Dicht benachbarte Pfeile werden gruppiert und springen zuerst zum näheren Beleg',async()=>{
 const f=makePdfFixture(),v=f.viewer;
 const farther={...f.data.annotationById.get('continuation'),id:'farther',page:12};
 f.data.annotationById.set(farther.id,farther);
 await v.open({measureId:'m1',refs:['prefix','continuation','farther']});await f.flush();
 const cluster=v.layoutTargetGuides().find(g=>g.kind==='edge'&&g.ids.includes('continuation'));
 assert.ok(cluster);assert.equal(cluster.targetIndices.length,2);
 const arrow=[...v.guideNodes.values()].find(b=>b.dataset.targetIndex===String(cluster.targetIndices[0]));
 assert.match(arrow.title,/2 Fundstellen/);
 assert.ok(arrow.querySelector('.pdf-target-count'));
 f.host.onclick({target:arrow});await f.flush();
 assert.equal(v.pageNo,11);
 assert.equal(v.targetIndex,1);
});
