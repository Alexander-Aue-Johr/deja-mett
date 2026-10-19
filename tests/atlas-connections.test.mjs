import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import * as THREE from '../web/vendor/three/three.module.min.js';
import {connectionCurve,connectionRibbon,connectionColors,fartherEndpoint} from '../web/js/atlas-connections.js';
import {taxonomyIndex} from '../web/js/taxonomy-model.js';
import {buildAtlas,occurrenceForDefinition} from '../web/js/taxonomy-atlas-model.js';
import {TaxonomyDepthView} from '../web/js/taxonomy-depth-view.js';

test('direct arcs stay between endpoint depths and take no remote hub detour',()=>{
 const a=new THREE.Vector3(10,20,-100),b=new THREE.Vector3(700,250,-110);
 const points=connectionCurve(a,b).getPoints(80);
 assert.deepEqual(points[0].toArray(),a.toArray());assert.deepEqual(points.at(-1).toArray(),b.toArray());
 for(const p of points){assert.ok(p.z>=-110&&p.z<=-100);assert.ok(p.distanceTo(a)+p.distanceTo(b)<a.distanceTo(b)*1.15);}
});

test('line navigation and visual flow choose the endpoint farther from the pointer',()=>{
 const from={x:0,y:0},to={x:500,y:20};
 assert.equal(fartherEndpoint({x:40,y:8},from,to),'to');
 assert.equal(fartherEndpoint({x:470,y:3},from,to),'from');
 assert.notEqual(connectionColors.same_code,connectionColors.member_of);
});

test('ribbons share geometry and batch independent curves without joining them',()=>{
 const curve=connectionCurve(new THREE.Vector3(),new THREE.Vector3(100,40,0)).getPoints(10);
 const ribbon=connectionRibbon([curve,curve],connectionColors.mapping);
 assert.equal(ribbon.band.geometry,ribbon.inner.geometry);
 assert.equal(ribbon.geometry.index.count,2*10*6);
 assert.ok(ribbon.material.uniforms.width.value>ribbon.innerMaterial.uniforms.width.value);
 assert.equal(ribbon.innerMaterial.uniforms.dashed.value,1);
 ribbon.geometry.dispose();ribbon.material.dispose();ribbon.innerMaterial.dispose();
});

test('real CAPRI views expose direct mapping links and the alternate CITR parent',()=>{
 const registry=JSON.parse(readFileSync(new URL('../data/taxonomies.json',import.meta.url),'utf8'));
 const index=taxonomyIndex(registry,'capri'),atlas=buildAtlas(index);
 for(const selected of ['capri:regio_row:SUNF','capri:supply_activity:CITR']){
  const occurrence=occurrenceForDefinition(atlas,selected);
  const view=Object.assign(Object.create(TaxonomyDepthView.prototype),{index,atlas,selected,selectedOccurrenceId:occurrence.id,
   current:atlas.panelsById.get(occurrence.panelId),mode:'work',callbacks:{}});
  const links=view.bridgeSpecifications();
  assert.ok(links.length);assert.ok(links.every(link=>!link.participants&&link.from&&link.to));
  if(selected.endsWith('SUNF'))assert.ok(links.some(link=>link.to&&atlas.occurrences.get(link.to).definitionId==='capri:regio_row:OILS'));
  if(selected.endsWith('CITR'))assert.ok(links.some(link=>link.id.startsWith('parent-path:')&&link.targetId.endsWith(':FRU')));
 }
});
