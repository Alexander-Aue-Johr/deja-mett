import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {taxonomyIndex} from '../web/js/taxonomy-model.js';
import {
 buildAtlas,atlasCardHeight,atlasRelationParticipants,atlasRelationText,
 occurrenceForDefinition,pathForOccurrence,parentOptionsForOccurrence,navigateAtlas,
 relatedRelations,capriPerspectiveForDefinition,relationOccurrences,
} from '../web/js/taxonomy-atlas-model.js';

const registry=JSON.parse(readFileSync(new URL('../data/taxonomies.json',import.meta.url),'utf8'));

test('all classification chapter surfaces share one unrotated depth plane',()=>{
 for(const scheme of ['jrc','capri','eurostat_animals']){
  const atlas=buildAtlas(taxonomyIndex(registry,scheme));
  assert.ok(atlas.panels.length>1);
  for(const panel of atlas.panels){assert.equal(panel.origin.z,0,panel.id);assert.equal(panel.rotationY,0,panel.id);}
 }
});

function serialGeometry(atlas){
 return atlas.panels.map(panel=>({id:panel.id,origin:panel.origin,rotationY:panel.rotationY,
  boxes:[...atlas.layouts.get(panel.id).boxes.values()].map(box=>({id:box.id,definitionId:box.definitionId,
   x:box.x,y:box.y,w:box.w,h:box.h,column:box.column,parentOccurrenceId:box.parentOccurrenceId})),
  edges:atlas.layouts.get(panel.id).edges}));
}

function assertNoOverlap(atlas){
 for(const [panelId,layout] of atlas.layouts){
  const boxes=[...layout.boxes.values()];
  for(let i=0;i<boxes.length;i++){
   const a=boxes[i];
   for(const value of [a.x,a.y,a.w,a.h])assert.ok(Number.isFinite(value),a.id);
   assert.ok(a.x>=0&&a.y>=0&&a.x+a.w<=layout.width&&a.y+a.h<=layout.height,`${a.id} within ${panelId}`);
   for(let j=i+1;j<boxes.length;j++){
    const b=boxes[j];
    assert.ok(!(a.x<b.x+b.w&&b.x<a.x+a.w&&a.y<b.y+b.h&&b.y<a.y+a.h),`${a.id} overlaps ${b.id}`);
   }
  }
 }
}

function capriFixture(){
 const nodes=[
  {id:'capri:root',kind:'root',parent_id:null,labels:{de:'CAPRI',en:'CAPRI'}},
  {id:'capri:table:supply_activity',kind:'group',namespace:'supply_activity',parent_id:'capri:root'},
  {id:'capri:table:supply_activity:oilseeds',kind:'group',parent_id:'capri:table:supply_activity',labels:{de:'Ölsaaten',en:'Oilseeds'}},
  {id:'capri:table:activity_group',kind:'group',namespace:'activity_group',parent_id:'capri:root'},
  {id:'capri:activity_group:OILS',code:'OILS',kind:'class',namespace:'activity_group',parent_id:'capri:table:activity_group',labels:{de:'Aktivitätsgruppe OILS',en:'Activity group OILS'}},
  {id:'capri:supply_activity:OLIV',code:'OLIV',kind:'class',namespace:'supply_activity',parent_id:'capri:table:supply_activity:oilseeds',labels:{de:'Oliven zur Ölgewinnung',en:'Olives for oil'}},
  {id:'capri:supply_activity:RAPE',code:'RAPE',kind:'class',namespace:'supply_activity',parent_id:'capri:table:supply_activity:oilseeds',labels:{de:'Rapssaat',en:'Rape seed'}},
  {id:'capri:landuse:OLIVGR',code:'OLIVGR',kind:'class',namespace:'landuse',parent_id:'capri:root',labels:{de:'Olivenhaine',en:'Olive groves'}},
  {id:'capri:landuse_aggregate:FRUN',code:'FRUN',kind:'class',namespace:'landuse_aggregate',parent_id:'capri:root',labels:{de:'Dauerkulturen',en:'Permanent crops'}},
  {id:'capri:regio_row:OLIV',code:'OLIV',kind:'class',namespace:'regio_row',parent_id:'capri:root',labels:{de:'Olivenplantagen',en:'Olive plantations'}},
  {id:'capri:regio_row:PERM',code:'PERM',kind:'class',namespace:'regio_row',parent_id:'capri:root',labels:{de:'Dauerkulturen',en:'Permanent crops'}},
  {id:'capri:spel_activity:OLIV',code:'OLIV',kind:'class',namespace:'spel_activity',parent_id:'capri:root',labels:{de:'Oliven zur Ölgewinnung',en:'Olives for oil'}},
 ];
 nodes.forEach((node,i)=>{node.order=i;node.edge_kind='organisation';});
 const sources={annex:{title:'Annex, Tables 4 and 6',url:'https://www.capri-model.org/dokuwiki_help/doku.php?id=annex:code_lists',locator:'Tables 4 and 6'},database:{title:'The CAPRI data base',url:'https://www.capri-model.org/dokuwiki_help/doku.php?id=the_capri_data_base',locator:'Land-use mapping'}};
 const relation=(id,type,from,to,source='annex')=>({id,type,from,to,context:id,source_refs:[source],direction:type==='same_code'?'none':'forward'});
 const relations=[
  relation('oilseeds-oliv','member_of','capri:supply_activity:OLIV','capri:table:supply_activity:oilseeds'),
  relation('oils-oliv','member_of','capri:supply_activity:OLIV','capri:activity_group:OILS'),
  relation('oilseeds-rape','member_of','capri:supply_activity:RAPE','capri:table:supply_activity:oilseeds'),
  relation('frun-olivgr','component_of','capri:landuse:OLIVGR','capri:landuse_aggregate:FRUN','database'),
  relation('activity-area-oliv','mapped_to','capri:supply_activity:OLIV','capri:landuse:OLIVGR','database'),
  relation('oliv-same-code','same_code','capri:supply_activity:OLIV','capri:regio_row:OLIV'),
 ];
 const mappings=[{id:'crosswalk-row-oliv',type:'mapping',source_refs:['annex'],context:'Table 3, complete original row',
  participants:[{definition_id:'capri:spel_activity:OLIV',role:'CAPRI activity',column:'CAPRI'},
   {definition_id:'capri:regio_row:OLIV',role:'REGIO land-use category',column:'REGIO 1'},
   {definition_id:'capri:regio_row:PERM',role:'REGIO higher category',column:'REGIO 2'}],
  row:{CAPRI:'OLIV','REGIO 1':'OLIV','REGIO 2':'PERM'}}];
 const tree={root:'capri:root',source:'annex',nodes,graph:{version:'1.0',sources,relations,mappings}};
 return {schemes:{capri:tree},sources};
}

test('JRC chapters use actual sections, original tiers, and original edge semantics',()=>{
 const index=taxonomyIndex(registry,'jrc'),atlas=buildAtlas(index);
 assert.equal(atlas.panels.length,index.tree.nodes.filter(node=>node.kind==='section').length);
 assert.equal(atlas.layers,atlas.panels);
 for(const node of index.tree.nodes.filter(node=>node.kind!=='root')){
  const occurrence=occurrenceForDefinition(atlas,node.id);
  assert.ok(occurrence,node.id);
  assert.equal(atlas.definitionOccurrences.get(node.id).length,1);
  if(node.kind==='section')assert.equal(occurrence.structuralHeader,true);
  else{
   assert.equal(atlas.occurrences.get(occurrence.parentOccurrenceId).definitionId,node.parent_id);
   const path=pathForOccurrence(atlas,occurrence.id);
   assert.equal(path[0].definitionId,atlas.panelsById.get(occurrence.panelId).sectionId);
   assert.equal(occurrence.tier,path.length-1);
  }
 }
 const unverified=occurrenceForDefinition(atlas,'jrc:W14X');
 assert.equal(index.nodes.get(unverified.definitionId).kind,'unverified_group');
 const source=relatedRelations(atlas,unverified.definitionId).find(relation=>relation.from===unverified.definitionId);
 assert.equal(source.type,'editorial_group');
});

test('both complete registries fit every bilingual card without overlap',()=>{
 for(const scheme of ['jrc','capri']){
  const index=taxonomyIndex(registry,scheme),atlas=buildAtlas(index);
  assertNoOverlap(atlas);
  for(const node of index.tree.nodes.filter(node=>node.kind==='class')){
   assert.ok(atlas.definitionOccurrences.get(node.id)?.length,`${scheme}: ${node.id} retained`);
   for(const id of atlas.definitionOccurrences.get(node.id))assert.equal(atlas.occurrences.get(id).h,atlasCardHeight(node));
  }
 }
});

test('layout and occurrence identities do not move when language, viewport or focus changes',()=>{
 for(const scheme of ['jrc','capri']){
  const index=taxonomyIndex(registry,scheme),before=JSON.stringify(index.tree);
  const a=buildAtlas(index),b=buildAtlas(index,{language:'en',focusId:index.tree.nodes.at(-1).id,viewport:{w:320,h:280}});
  assert.deepEqual(serialGeometry(a),serialGeometry(b));
  assert.equal(JSON.stringify(index.tree),before,'projection does not mutate source definitions or graph');
  for(const panel of a.panels){
   const xs=a.panels.map(value=>value.origin.x);
   assert.ok(new Set(xs).size<=3,'atlas has at most three horizontal chapter positions');
   assert.equal(panel.origin.z,a.panels[panel.index].origin.z);
  }
 }
});

test('CAPRI perspectives are explicit editorial views independent of source table containers',()=>{
 const index=taxonomyIndex(registry,'capri'),atlas=buildAtlas(index);
 assert.deepEqual(atlas.panels.map(panel=>panel.key),['landuse','activities','animals','products','inputs','statistics']);
 for(const panel of atlas.panels){
  assert.equal(panel.nonOfficial,true);assert.equal(panel.kind,'capri-perspective');
  assert.equal(panel.rootId,null);assert.ok(panel.labels.de&&panel.labels.en);
  assert.equal(index.nodes.has(panel.id),false,'view is not an official class');
 }
 assert.equal(capriPerspectiveForDefinition(index,'capri:database_item:GRAS'),'products');
 assert.equal(capriPerspectiveForDefinition(index,'capri:regio_row:GRAS'),'statistics');
 assert.equal(capriPerspectiveForDefinition(index,'capri:supply_activity:GRAS'),'activities');
 assert.equal(capriPerspectiveForDefinition(index,'capri:landuse_aggregate:GRAS'),'landuse');
 assert.equal(capriPerspectiveForDefinition(index,'capri:supply_activity:DCOW'),'animals');
});

test('only sourced branch relations produce CAPRI hierarchy edges, never parent_id or same code',()=>{
 const fixture=capriFixture(),index=taxonomyIndex(fixture,'capri'),atlas=buildAtlas(index);
 const relationById=new Map(fixture.schemes.capri.graph.relations.map(relation=>[relation.id,relation]));
 let edgeCount=0;
 for(const layout of atlas.layouts.values()){
  for(const edge of layout.edges){
   edgeCount++;const relation=relationById.get(edge.relationId);
   assert.ok(relation);assert.ok(['member_of','component_of','subclass_of'].includes(relation.type));
   assert.equal(atlas.occurrences.get(edge.from).definitionId,relation.to);
   assert.equal(atlas.occurrences.get(edge.to).definitionId,relation.from);
   assert.deepEqual(edge.source_refs,relation.source_refs);
   assert.equal(edge.semanticFrom,relation.from);assert.equal(edge.semanticTo,relation.to);
  }
 }
 assert.equal(edgeCount,4);
 fixture.schemes.capri.graph.relations=[];
 const noRelations=buildAtlas(taxonomyIndex(fixture,'capri'));
 assert.ok([...noRelations.layouts.values()].every(layout=>layout.edges.length===0),'original organisation parent_id never promoted to hierarchy');
 assertNoOverlap(atlas);
});

test('multiple group memberships create separate occurrences of one exact definition',()=>{
 const index=taxonomyIndex(capriFixture(),'capri'),atlas=buildAtlas(index),id='capri:supply_activity:OLIV';
 const occurrences=atlas.definitionOccurrences.get(id).map(oid=>atlas.occurrences.get(oid));
 assert.equal(occurrences.length,2);
 assert.equal(new Set(occurrences.map(occurrence=>occurrence.id)).size,2);
 assert.deepEqual(new Set(occurrences.map(occurrence=>atlas.occurrences.get(occurrence.parentOccurrenceId).definitionId)),
  new Set(['capri:table:supply_activity:oilseeds','capri:activity_group:OILS']));
 for(const occurrence of occurrences){
  const path=pathForOccurrence(atlas,occurrence.id);
  assert.equal(path.at(-1),occurrence);assert.equal(path.length,2);
  assert.equal(occurrenceForDefinition(atlas,id,occurrence.panelId,occurrence.id),occurrence);
 }
 const statistics=occurrenceForDefinition(atlas,'capri:regio_row:OLIV');
 assert.ok(statistics);assert.notEqual(statistics.definitionId,id);
 assert.ok(!atlas.definitionOccurrences.get(id).includes(statistics.id),'same spelling never inherits assignments');
 const peerRelation=relatedRelations(atlas,id).find(relation=>relation.type==='same_code');
 assert.equal(peerRelation.to,statistics.definitionId);assert.equal(peerRelation.direction,'none');
});

test('keyboard navigation retains current membership and exposes explicit alternate parents',()=>{
 const atlas=buildAtlas(taxonomyIndex(capriFixture(),'capri'));
 const occurrences=atlas.definitionOccurrences.get('capri:supply_activity:OLIV').map(id=>atlas.occurrences.get(id));
 for(const occurrence of occurrences){
  const parents=parentOptionsForOccurrence(atlas,occurrence.id);
  assert.equal(parents.length,2);assert.equal(parents[0].current,true);
  const left=navigateAtlas(atlas,occurrence.id,'ArrowLeft');
  assert.equal(left.occurrenceId,occurrence.parentOccurrenceId);
  assert.equal(left.parentOptions.length,2);
  const other=parents.find(parent=>!parent.current);
  const explicit=navigateAtlas(atlas,occurrence.id,'ArrowLeft',{parentOccurrenceId:other.occurrenceId});
  assert.equal(explicit.occurrenceId,other.occurrenceId);
  assert.equal(explicit.pathOccurrenceId,other.viaOccurrenceId);
  assert.equal(navigateAtlas(atlas,occurrence.id,'Home').occurrenceId,occurrence.parentOccurrenceId);
 }
});

test('whole mapping rows preserve participants, roles, columns and source context',()=>{
 const fixture=capriFixture(),mapping=fixture.schemes.capri.graph.mappings[0];
 const atlas=buildAtlas(taxonomyIndex(fixture,'capri'));
 assert.equal(atlas.mappings.length,1);assert.equal(atlas.mappings[0],mapping);
 assert.deepEqual(atlasRelationParticipants(mapping),['capri:spel_activity:OLIV','capri:regio_row:OLIV','capri:regio_row:PERM']);
 for(const id of atlasRelationParticipants(mapping))assert.ok(relatedRelations(atlas,id).includes(mapping));
 assert.equal(atlas.relations.some(relation=>relation.id===mapping.id),false);
 assert.ok([...atlas.layouts.values()].every(layout=>layout.edges.every(edge=>edge.relationId!==mapping.id)));
 assert.match(atlasRelationText(mapping),/alle Spalten/);
 assert.match(atlasRelationText({type:'same_code'}),/Bedeutung separat/);
 assert.match(atlasRelationText({type:'member_of'},'en'),/member/);
});

test('source context roots remain navigable without becoming CAPRI class cards',()=>{
 const atlas=buildAtlas(taxonomyIndex(registry,'capri'));
 for(const id of ['capri:root','capri:table:database_item','capri:table:supply_activity','capri:table:landuse']){
  assert.ok(occurrenceForDefinition(atlas,id),id+' resolves to a real context occurrence');
 }
 assert.equal(occurrenceForDefinition(atlas,'capri:unknown:OLIV'),null);
 assert.deepEqual(pathForOccurrence(atlas,'missing'),[]);
 assert.deepEqual(navigateAtlas(atlas,'missing','ArrowLeft'),{occurrenceId:null,parentOptions:[]});
 assert.equal(buildAtlas(taxonomyIndex(registry,'jrc_csp')).panels.length,0,'JRC-CSP stays two-dimensional');
 assert.equal(buildAtlas(null).panels.length,0);
});

test('bad imported endpoints and cycles are isolated without hiding definitions or mutating evidence',()=>{
 const fixture=capriFixture(),graph=fixture.schemes.capri.graph;
 graph.relations.push({id:'missing',type:'member_of',from:'capri:does-not-exist',to:'capri:activity_group:OILS',source_refs:['annex']});
 graph.relations.push({id:'cycle',type:'member_of',from:'capri:activity_group:OILS',to:'capri:supply_activity:OLIV',source_refs:['annex']});
 const before=JSON.stringify(fixture),atlas=buildAtlas(taxonomyIndex(fixture,'capri'));
 assert.ok(atlas.diagnostics.some(item=>item.kind==='missing_endpoint'&&item.id==='missing'));
 assert.ok(atlas.diagnostics.some(item=>item.kind==='cyclic_branch'));
 assert.equal(JSON.stringify(fixture),before);
 for(const node of fixture.schemes.capri.nodes.filter(node=>node.kind==='class'))assert.ok(occurrenceForDefinition(atlas,node.id));
 assertNoOverlap(atlas);
});

test('large sections stay keyboard-reachable with their complete original parents',()=>{
 const atlas=buildAtlas(taxonomyIndex(registry,'jrc'));
 for(const panel of atlas.panels){
  const queue=[panel.rootOccurrenceId],seen=new Set(queue);
  for(let i=0;i<queue.length;i++){
   for(const key of ['ArrowUp','ArrowDown','ArrowLeft','ArrowRight']){
    const next=navigateAtlas(atlas,queue[i],key).occurrenceId;
    assert.equal(atlas.occurrences.get(next).panelId,panel.id);
    if(!seen.has(next)){seen.add(next);queue.push(next);}
   }
  }
  assert.equal(seen.size,panel.occurrenceIds.length,panel.id+' completely reachable');
 }
});

test('published CAPRI evidence projects OLIV, GRAS and SOWS with traceable graph identities',()=>{
 const index=taxonomyIndex(registry,'capri'),atlas=buildAtlas(index),graph=index.tree.graph;
 assert.ok(graph?.relations?.length,'the published registry includes the evidence graph');
 assert.deepEqual(atlas.diagnostics,[]);
 assert.equal(atlas.relations.length,graph.relations.length);
 assert.equal(atlas.mappings.length,graph.mappings.length);
 for(const relation of [...atlas.relations,...atlas.mappings]){
  assert.ok(relation.context,relation.id+' context');
  assert.ok(relation.source_refs.length,relation.id+' evidence');
  for(const ref of relation.source_refs)assert.ok(atlas.sources[ref],relation.id+' source '+ref);
  for(const id of atlasRelationParticipants(relation))assert.ok(index.nodes.has(id),relation.id+' endpoint '+id);
 }
 const oliv='capri:supply_activity:OLIV',olivOccurrences=atlas.definitionOccurrences.get(oliv).map(id=>atlas.occurrences.get(id));
 assert.deepEqual(new Set(olivOccurrences.map(occurrence=>atlas.occurrences.get(occurrence.parentOccurrenceId).definitionId)),
  new Set(['capri:table:supply_activity:oilseeds','capri:activity_group:OILS']));
 const areaRelation=relatedRelations(atlas,oliv).find(relation=>relation.type==='mapped_to'&&relation.to==='capri:landuse:OLIVGR');
 assert.ok(areaRelation,'documented activity-to-area mapping');
 assert.deepEqual(pathForOccurrence(atlas,occurrenceForDefinition(atlas,'capri:landuse:OLIVGR').id).map(occurrence=>occurrence.definitionId),
  ['capri:landuse_aggregate:UAAR','capri:landuse_aggregate:CROP','capri:landuse_aggregate:FRUN','capri:landuse:OLIVGR']);
 const sows=atlas.definitionOccurrences.get('capri:supply_activity:SOWS').map(id=>atlas.occurrences.get(id));
 assert.ok(sows.some(occurrence=>atlas.occurrences.get(occurrence.parentOccurrenceId)?.definitionId==='capri:activity_group:PIG'));
 assert.ok(sows.some(occurrence=>atlas.occurrences.get(occurrence.parentOccurrenceId)?.definitionId==='capri:activity_group:DENNY'));
 for(const id of ['capri:regio_row:GRAS','capri:spel_activity:GRAS','capri:supply_activity:GRAS','capri:database_item:GRAS','capri:landuse_aggregate:GRAS']){
  const occurrence=occurrenceForDefinition(atlas,id);assert.equal(occurrence.definitionId,id);
  assert.ok(relatedRelations(atlas,id).some(relation=>relation.type==='same_code'));
 }
 for(const layout of atlas.layouts.values())for(const edge of layout.edges){
  const evidence=atlas.relationsById.get(edge.relationId);
  assert.ok(evidence);assert.ok(['member_of','component_of','subclass_of'].includes(evidence.type));
  assert.equal(atlas.occurrences.get(edge.to).definitionId,evidence.from);
  assert.equal(atlas.occurrences.get(edge.from).definitionId,evidence.to);
 }
 assertNoOverlap(atlas);
});

test('CAPRI keyboard reading order reaches all repeated paths, fans and independent definitions',()=>{
 const atlas=buildAtlas(taxonomyIndex(registry,'capri'));
 for(const panel of atlas.panels){
  let id=panel.rootOccurrenceId;const visited=new Set([id]);
  for(let i=0;i<panel.occurrenceIds.length+1;i++){
   const next=navigateAtlas(atlas,id,'ArrowDown').occurrenceId;
   assert.equal(atlas.occurrences.get(next).panelId,panel.id);
   visited.add(next);if(next===id)break;id=next;
  }
  assert.equal(visited.size,panel.occurrenceIds.length,panel.id+' all occurrences are keyboard reachable');
  while(id!==panel.rootOccurrenceId)id=navigateAtlas(atlas,id,'ArrowUp').occurrenceId;
  assert.equal(id,panel.rootOccurrenceId,'reading order reverses to first root');
 }
});

test('following a group membership selects the member occurrence under that exact group',()=>{
 const atlas=buildAtlas(taxonomyIndex(capriFixture(),'capri'));
 const group=occurrenceForDefinition(atlas,'capri:activity_group:OILS');
 const firstOliv=occurrenceForDefinition(atlas,'capri:supply_activity:OLIV');
 assert.equal(atlas.occurrences.get(firstOliv.parentOccurrenceId).definitionId,'capri:table:supply_activity:oilseeds');
 const endpoints=relationOccurrences(atlas,'oils-oliv',{selectedOccurrenceId:group.id});
 assert.equal(endpoints[0].definitionId,'capri:supply_activity:OLIV');
 assert.equal(endpoints[0].parentOccurrenceId,group.id);
 assert.equal(endpoints[1],group);
 assert.notEqual(endpoints[0].id,firstOliv.id,'same definition, different evidenced occurrence');
 const fromAnotherMembership=relationOccurrences(atlas,'oils-oliv',{selectedOccurrenceId:firstOliv.id});
 assert.deepEqual(fromAnotherMembership.map(value=>value.id),endpoints.map(value=>value.id));
});

test('relation resolution preserves chosen occurrences for cross-view mappings and separate homonyms',()=>{
 const atlas=buildAtlas(taxonomyIndex(capriFixture(),'capri'));
 const oilGroup=occurrenceForDefinition(atlas,'capri:activity_group:OILS');
 const oliv=relationOccurrences(atlas,'oils-oliv',{selectedOccurrenceId:oilGroup.id})[0];
 const mapping=relationOccurrences(atlas,'activity-area-oliv',{selectedOccurrenceId:oliv.id});
 assert.equal(mapping[0],oliv,'cross-view relation retains the explicitly selected origin');
 assert.equal(mapping[1].definitionId,'capri:landuse:OLIVGR');
 const homonyms=relationOccurrences(atlas,'oliv-same-code',{selectedOccurrenceId:oliv.id});
 assert.equal(homonyms[0],oliv);
 assert.equal(homonyms[1].definitionId,'capri:regio_row:OLIV');
 assert.notEqual(homonyms[0].definitionId,homonyms[1].definitionId);
 const row=atlas.mappings[0],rowEndpoints=relationOccurrences(atlas,row,{selectedOccurrenceId:homonyms[1].id});
 assert.deepEqual(rowEndpoints.map(value=>value.definitionId),atlasRelationParticipants(row));
 assert.deepEqual(relationOccurrences(atlas,'missing'),[]);
});

test('every published structural relationship resolves both directions onto its evidenced path',()=>{
 const atlas=buildAtlas(taxonomyIndex(registry,'capri'));
 for(const [relationId,pairs] of atlas.relationOccurrencePairs){
  const relation=atlas.relationsById.get(relationId);
  for(const pair of pairs)for(const selectedOccurrenceId of [pair.from,pair.to]){
   const endpoints=relationOccurrences(atlas,relation,{selectedOccurrenceId});
   assert.equal(endpoints[0].definitionId,relation.from);assert.equal(endpoints[1].definitionId,relation.to);
   assert.equal(endpoints[0].parentOccurrenceId,endpoints[1].id);
   assert.equal(endpoints[0].relationId,relation.id);
  }
 }
});
