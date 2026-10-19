import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {taxonomyIndex} from '../web/js/taxonomy-model.js';
import {taxonomySearchText} from '../web/js/taxonomy-labels.js';
import {buildAtlas,occurrenceForDefinition} from '../web/js/taxonomy-atlas-model.js';
import {ANIMAL_ILLUSTRATIONS,animalIllustration} from '../web/js/animal-illustrations.js';

const read=path=>fs.readFileSync(new URL('../'+path,import.meta.url));
const registry=JSON.parse(read('data/taxonomies.json')),index=taxonomyIndex(registry,'eurostat_animals'),atlas=buildAtlas(index);

test('every official Eurostat class, including unused classes, has a qualified reachable atlas occurrence',()=>{
 const classes=index.tree.nodes.filter(node=>node.kind==='class');assert.equal(classes.length,213);
 assert.equal(atlas.definitionOccurrences.size,213);assert.deepEqual(atlas.diagnostics,[]);
 for(const node of classes){assert.equal(node.id,'eurostat:animals:'+node.code);assert.ok(occurrenceForDefinition(atlas,node.id));assert.ok(taxonomySearchText(node).includes(node.labels.en));assert.ok(taxonomySearchText(node).includes(node.labels.de));}
});

test('all displayed branches refer to a typed source relation with unchanged endpoints',()=>{
 const relations=new Map(index.tree.graph.relations.map(relation=>[relation.id,relation]));
 for(const layout of atlas.layouts.values())for(const edge of layout.edges){
  const relation=relations.get(edge.relationId);assert.ok(relation);assert.equal(edge.type,relation.type);
  assert.equal(atlas.occurrences.get(edge.to).definitionId,relation.from);assert.equal(atlas.occurrences.get(edge.from).definitionId,relation.to);
  assert.ok(relation.evidence_ids.length,'Source evidence is retained for '+relation.id);
 }
 const sheep='eurostat:animals:A4100';const candidates=atlas.definitionOccurrences.get(sheep);assert.ok(candidates.length>1,'One sheep identity is reachable in its own and group views');
 for(const id of candidates)assert.equal(atlas.occurrences.get(id).definitionId,sheep);
});

test('layout does not mutate the canonical registry and is stable across selections and language changes',()=>{
 const before=JSON.stringify(JSON.parse(read('data/taxonomies.json'))),again=buildAtlas(taxonomyIndex(registry,'eurostat_animals'));
 assert.equal(JSON.stringify(registry),before);
 const positions=graph=>[...graph.occurrences].map(([id,value])=>[id,value.x,value.y,value.w,value.h]);
 assert.deepEqual(positions(atlas),positions(again));
});

test('no animal illustration narrows broad cattle, grazing groups, or unrepresented fish to a substitute species',()=>{
 for(const id of ['eurostat:animals:A2000','eurostat:animals:A0011','eurostat:animals:A0000','fish','carp','eurostat:animals:INVENTED'])assert.equal(animalIllustration(id),null);
 assert.equal(animalIllustration('eurostat:animals:A4100').asset,'sheep');assert.equal(animalIllustration('eurostat:animals:A4200').asset,'goat');
});

test('animal subclasses inherit the nearest model without changing their class identity',()=>{
 for(const code of ['A4121','A4120','A4110']){
  assert.equal(animalIllustration('eurostat:animals:'+code,index)?.asset,'sheep');
 }
 for(const id of ['eurostat:animals:A2000','eurostat:animals:A0011','eurostat:animals:A0000']){
  assert.equal(animalIllustration(id,index),null,'A broad group must not borrow a child model');
 }
 const before=JSON.stringify(index.tree);
 for(const relation of index.tree.graph.relations){
  if(relation.type!=='subclass_of'||!relation.hierarchy_eligible)continue;
  const parent=animalIllustration(relation.to,index);
  if(parent)assert.ok(animalIllustration(relation.from,index));
 }
 assert.equal(JSON.stringify(index.tree),before);
});

test('model fallback respects own models, nearest ancestors, relation types and cycles',()=>{
 const sheep='eurostat:animals:A4100',goat='eurostat:animals:A4200';
 const edge=(from,to,type='subclass_of',hierarchy_eligible=true)=>({from,to,type,hierarchy_eligible});
 const fixture={tree:{graph:{relations:[
  edge('lamb','young'),edge('young',sheep),edge('lamb',goat),
  edge(sheep,goat),edge('group',sheep,'member_of'),
  edge('part',sheep,'component_of'),edge('unchecked',sheep,'subclass_of',false),
  edge('cycle-a','cycle-b'),edge('cycle-b','cycle-a'),
 ]}}};
 assert.equal(animalIllustration(sheep,fixture).asset,'sheep');
 assert.equal(animalIllustration('lamb',fixture).asset,'goat','Nearest ancestor wins');
 assert.equal(animalIllustration('young',fixture).asset,'sheep');
 for(const id of ['group','part','unchecked','cycle-a','unknown'])assert.equal(animalIllustration(id,fixture),null);
});

test('bundled illustrations have verified CC0 records, self-contained GLBs, skin rigs and a separate short idle clip',()=>{
 const manifest=JSON.parse(read('web/assets/animals/gobkit/manifest.json'));
 assert.equal(manifest.assets.length,4);
 for(const descriptor of Object.values(ANIMAL_ILLUSTRATIONS)){
  const asset=manifest.assets.find(asset=>asset.id===descriptor.asset);assert.ok(asset);assert.equal(asset.license,'CC0-1.0');assert.equal(asset.animation_clip,'idle');
  const data=read('web/assets/animals/gobkit/'+asset.file);assert.equal(createHash('sha256').update(data).digest('hex'),asset.sha256);
  assert.ok(read('web/assets/animals/gobkit/'+asset.license_file).toString().includes('CC0'));
  assert.equal(data.readUInt32LE(0),0x46546c67);assert.equal(data.readUInt32LE(4),2);
  const json=JSON.parse(data.subarray(20,20+data.readUInt32LE(12)).toString().trim());
  assert.ok(json.skins.length);assert.deepEqual(json.animations.map(clip=>clip.name),['idle','attack','dead','walk']);
  const idle=json.animations.find(clip=>clip.name==='idle');assert.ok(idle.channels.length);
  for(const sampler of idle.samplers){const accessor=json.accessors[sampler.input];assert.ok(accessor.max[0]>0&&accessor.max[0]<2);}
  for(const resource of [...(json.buffers||[]),...(json.images||[])])assert.ok(!resource.uri||resource.uri.startsWith('data:'),'No external runtime asset dependency');
 }
});
