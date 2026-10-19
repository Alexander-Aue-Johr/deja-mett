import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {taxonomyIndex} from '../web/js/taxonomy-model.js';
import {
 buildDepthLayers,layerForNode,stepDepthLayer,sameCodePeers,
 layoutDepthLayer,navigateDepthNode,
} from '../web/js/taxonomy-depth-model.js';

const registry=JSON.parse(readFileSync(new URL('../data/taxonomies.json',import.meta.url),'utf8'));
const jrc=taxonomyIndex(registry,'jrc'),capri=taxonomyIndex(registry,'capri');
const jrcLayers=buildDepthLayers(jrc),capriLayers=buildDepthLayers(capri);

function assertNoOverlap(layout){
 const boxes=[...layout.boxes.values()];
 for(let a=0;a<boxes.length;a++){
  const left=boxes[a];
  for(const value of [left.x,left.y,left.w,left.h])assert.ok(Number.isFinite(value),left.id+' has finite geometry');
  assert.ok(left.x>=0&&left.y>=0&&left.x+left.w<=layout.width&&left.y+left.h<=layout.height,left.id+' is within bounds');
  for(let b=a+1;b<boxes.length;b++){
   const right=boxes[b];
   const overlap=left.x<right.x+right.w&&right.x<left.x+left.w&&left.y<right.y+right.h&&right.y<left.y+left.h;
   assert.equal(overlap,false,`${left.id} overlaps ${right.id}`);
  }
 }
}

function assertReachable(index,layer,layout){
 const seen=new Set([layer.rootId]),queue=[layer.rootId];
 for(let start=0;start<queue.length;start++){
  for(const key of ['ArrowUp','ArrowDown','ArrowLeft','ArrowRight']){
   const next=navigateDepthNode(index,layer,layout,queue[start],key);
   assert.ok(layout.boxes.has(next),`${next} must be visible in its layer`);
   if(!seen.has(next)){seen.add(next);queue.push(next);}
  }
 }
 assert.equal(seen.size,layer.nodeIds.length,`${layer.id}: every node is keyboard-reachable`);
}

test('JRC creates 18 section layers with all Tier 1/2/3 classes and the unverified group exactly once',()=>{
 assert.equal(jrcLayers.length,18);
 assert.equal(jrc.tree.nodes.filter(n=>n.kind==='section').length,18);
 const all=jrcLayers.flatMap(layer=>layer.nodeIds);
 assert.equal(all.length,384);
 assert.equal(new Set(all).size,all.length);
 assert.deepEqual(new Set(all),new Set(jrc.tree.nodes.filter(n=>n.kind!=='root').map(n=>n.id)));
 assert.ok(all.includes('jrc:W14X'),'the unverified source group remains present');
 for(const layer of jrcLayers){
  assert.equal(layer.kind,'jrc-section');
  assert.equal(layer.rootId,layer.sectionId);
  assert.equal(layer.id,layer.sectionId);
  assert.equal(jrc.nodes.get(layer.rootId).parent_id,'jrc:root');
  assert.equal(jrc.nodes.get(layer.sectionId).kind,'section');
 }
 const pesticides=jrcLayers.find(layer=>layer.id==='jrc:PX');
 assert.equal(pesticides.sectionId,'jrc:PX');
 assert.ok(pesticides.nodeIds.includes('jrc:P21X'));
 assert.ok(pesticides.nodeIds.includes('jrc:P211'));
 assert.ok(pesticides.nodeIds.includes('jrc:P1X'));
 assert.ok(pesticides.nodeIds.includes('jrc:P2X'));
 assert.ok(pesticides.nodeIds.includes('jrc:P3X'),'all Tier 1 branches share the thematic layer');
 assert.deepEqual(pesticides.contextIds,['jrc:root']);
 const soil=jrcLayers.find(layer=>layer.id==='jrc:SX');
 assert.ok(['jrc:S1X','jrc:S2X','jrc:S3X','jrc:S4'].every(id=>soil.nodeIds.includes(id)));
});

test('CAPRI preserves 12 distinct namespace layers, including all four Table 6 parts',()=>{
 assert.equal(capriLayers.length,12);
 assert.equal(capriLayers.filter(layer=>layer.table===6).length,4);
 assert.deepEqual(capriLayers.filter(layer=>layer.table===6).map(layer=>layer.namespace),
  ['fadn_input','input_allocation','activity_group','region_group']);
 const all=capriLayers.flatMap(layer=>layer.nodeIds);
 assert.equal(all.length,capri.nodes.size-1);
 assert.equal(new Set(all).size,all.length);
 for(const node of capri.tree.nodes.filter(n=>n.kind==='class')){
  assert.ok(all.includes(node.id),node.id+' is retained');
  assert.equal(layerForNode(capriLayers,capri,node.id).namespace,node.namespace);
 }
 assert.deepEqual(buildDepthLayers(taxonomyIndex(registry,'jrc_csp')),[],'CSP has no 3D mode');
});

test('root, section, leaf and invalid selections have deterministic layer resolution',()=>{
 assert.equal(layerForNode(jrcLayers,jrc,'jrc:root'),jrcLayers[0]);
 assert.equal(layerForNode(jrcLayers,jrc,'jrc:GX').id,'jrc:GX');
 assert.equal(layerForNode(jrcLayers,jrc,'jrc:F112').id,'jrc:FX');
 assert.equal(layerForNode(capriLayers,capri,'capri:root'),capriLayers[0]);
 assert.equal(layerForNode(jrcLayers,jrc,'missing'),null);
 assert.equal(layerForNode([],jrc,'jrc:root'),null);
});

test('unverified and orphan components remain reachable without inventing their tier',()=>{
 const copy=structuredClone(registry);
 copy.schemes.jrc.nodes.push(
  {id:'jrc:unverified',kind:'unverified_group',parent_id:'jrc:root',order:500},
  {id:'jrc:project-code',kind:'class',code:'P999',parent_id:'jrc:unverified',order:501},
  // A child can precede its orphan parent in a imported source list.
  {id:'jrc:orphan-child',kind:'class',parent_id:'jrc:orphan',order:502},
  {id:'jrc:orphan',kind:'group',parent_id:'missing',order:503},
 );
 const index=taxonomyIndex(copy,'jrc'),layers=buildDepthLayers(index);
 const unknown=layerForNode(layers,index,'jrc:project-code');
 assert.equal(unknown.kind,'fallback');assert.equal(unknown.id,'jrc:unverified');
 assert.equal(unknown.sectionId,null);
 const orphan=layerForNode(layers,index,'jrc:orphan-child');
 assert.deepEqual(orphan.nodeIds,['jrc:orphan','jrc:orphan-child']);
 assert.equal(orphan.kind,'fallback');
 assertReachable(index,unknown,layoutDepthLayer(index,unknown));
 assertReachable(index,orphan,layoutDepthLayer(index,orphan));
});

test('layer stepping wraps in both directions, including large positive/negative steps',()=>{
 const first=jrcLayers[0],last=jrcLayers.at(-1);
 assert.equal(stepDepthLayer(jrcLayers,last.id,1),first);
 assert.equal(stepDepthLayer(jrcLayers,first.id,-1),last);
 assert.equal(stepDepthLayer(jrcLayers,first.id,18*100+2),jrcLayers[2]);
 assert.equal(stepDepthLayer(jrcLayers,first.id,-18*100-2),jrcLayers.at(-2));
 assert.equal(stepDepthLayer([first],first.id,-9),first);
 assert.equal(stepDepthLayer([],first.id,1),null);
});

test('same-code cross-references preserve full IDs and exclude same-namespace or non-CAPRI matches',()=>{
 const peers=sameCodePeers(capri,'capri:supply_activity:DCOW');
 assert.ok(peers.some(node=>node.id==='capri:regio_row:DCOW'));
 assert.ok(peers.every(node=>node.code==='DCOW'&&node.namespace!=='supply_activity'));
 assert.ok(peers.every(node=>capri.nodes.get(node.id)===node),'returns original nodes with their own labels');
 assert.deepEqual(sameCodePeers(capri,'capri:root'),[]);
 assert.deepEqual(sameCodePeers(jrc,'jrc:P2X'),[]);
 const copied=structuredClone(registry);
 copied.schemes.capri.nodes.push({id:'capri:supply_activity:DCOW:duplicate',code:'DCOW',namespace:'supply_activity',
  kind:'class',parent_id:'capri:table:supply_activity'});
 assert.equal(sameCodePeers(taxonomyIndex(copied,'capri'),'capri:supply_activity:DCOW')
  .some(node=>node.id==='capri:supply_activity:DCOW:duplicate'),false);
});

test('all real layers fit measured variable-height cards without overlaps or lost nodes',()=>{
 for(const [index,layers] of [[jrc,jrcLayers],[capri,capriLayers]]){
  const heights=new Map(index.tree.nodes.map((node,i)=>[node.id,60+(i%7)*47]));
  for(const layer of layers){
   const layout=layoutDepthLayer(index,layer,heights,{focusId:layer.nodeIds.at(-1)});
   assert.deepEqual(new Set(layout.boxes.keys()),new Set(layer.nodeIds),layer.id+' retains all nodes');
   assertNoOverlap(layout);
   for(const b of layout.boxes.values())assert.equal(b.h,heights.get(b.id));
   for(const edge of layout.edges){
    assert.equal(index.nodes.get(edge.to).parent_id,edge.from);
    assert.equal(index.nodes.get(edge.to).edge_kind||'organisation',edge.kind);
   }
  }
 }
});

test('CAPRI reduces its 104-item flat list to four columns and preserves group regions',()=>{
 const layer=capriLayers.find(layer=>layer.namespace==='regio_row');
 const layout=layoutDepthLayer(capri,layer);
 const classes=[...layout.boxes.values()].filter(b=>capri.nodes.get(b.id).kind==='class');
 assert.equal(classes.length,104);
 assert.equal(new Set(classes.map(b=>b.x)).size,4);
 assert.equal(Math.max(...classes.map(b=>b.gridRow)),25);
 assert.ok(layout.height<3000,'four columns use far less height than 104 rows');
 const supply=capriLayers.find(layer=>layer.namespace==='supply_activity');
 const grouped=layoutDepthLayer(capri,supply,new Map(),{groupColumns:2});
 assert.equal(grouped.groups.length,8);
 for(const group of grouped.groups){
  assert.equal(capri.nodes.get(group.id).kind,'group');
  for(const id of group.nodeIds){
   const b=grouped.boxes.get(id);
   assert.ok(b.x>=group.x&&b.y>=group.y&&b.x+b.w<=group.x+group.w&&b.y+b.h<=group.y+group.h);
  }
 }
 assertNoOverlap(grouped);
 assert.ok(grouped.edges.every(edge=>edge.kind==='organisation'),'grids do not introduce subclass edges');
});

test('JRC arrows follow tiers and the active ancestry remains aligned',()=>{
 const layer=layerForNode(jrcLayers,jrc,'jrc:P211');
 const layout=layoutDepthLayer(jrc,layer,new Map(),{focusId:'jrc:P211'});
 assert.equal(layout.boxes.get('jrc:P2X').tier,1);
 assert.equal(layout.boxes.get('jrc:P21X').tier,2);
 assert.equal(layout.boxes.get('jrc:P211').tier,3);
 assert.equal(layout.boxes.get('jrc:PX').tier,null);
 const center=id=>{const b=layout.boxes.get(id);return b.y+b.h/2;};
 assert.equal(center('jrc:P2X'),center('jrc:P211'));
 assert.equal(center('jrc:P21X'),center('jrc:P211'));
 assert.equal(navigateDepthNode(jrc,layer,layout,'jrc:P23','ArrowUp'),'jrc:P22');
 assert.equal(navigateDepthNode(jrc,layer,layout,'jrc:P23','ArrowDown'),'jrc:P24');
 assert.equal(navigateDepthNode(jrc,layer,layout,'jrc:P211','ArrowLeft'),'jrc:P21X');
 assert.equal(navigateDepthNode(jrc,layer,layout,'jrc:P21X','ArrowRight'),'jrc:P211');
 assert.equal(navigateDepthNode(jrc,layer,layout,'jrc:P2X','ArrowUp'),'jrc:P1X');
 assert.equal(navigateDepthNode(jrc,layer,layout,'jrc:P2X','ArrowDown'),'jrc:P3X');
 assert.equal(navigateDepthNode(jrc,layer,layout,'jrc:P2X','ArrowLeft'),'jrc:PX');
 assert.equal(navigateDepthNode(jrc,layer,layout,'jrc:PX','ArrowRight'),'jrc:P1X');
 assert.equal(navigateDepthNode(jrc,layer,layout,layer.rootId,'ArrowLeft'),layer.rootId);
});

test('JRC section parents stay left of Tier 1 while the three official tiers keep their columns',()=>{
 for(const layer of jrcLayers){
  const heights=new Map(layer.nodeIds.map((id,i)=>[id,80+(i%4)*50]));
  const layout=layoutDepthLayer(jrc,layer,heights,{focusId:layer.nodeIds.at(-1)});
  const heading=layout.boxes.get(layer.rootId);
  assert.equal(heading.structuralHeader,true);
  assert.equal(heading.column,-1);
  assert.equal(heading.tier,null);
  assert.equal(heading.y,48,'selecting a deep leaf never drags the section header down');
  for(const b of layout.boxes.values()){
   if(b.id===layer.rootId)continue;
   let expectedTier=1,parent=jrc.nodes.get(b.id).parent_id;
   while(parent!==layer.rootId){expectedTier++;parent=jrc.nodes.get(parent).parent_id;}
   assert.equal(b.tier,expectedTier,b.id+' keeps its original tier within the section');
   assert.equal(b.column,expectedTier-1);
   assert.ok(heading.x+heading.w<b.x,b.id+' stays right of its section parent');
   const parentBox=layout.boxes.get(b.parent_id);
   if(parentBox)assert.ok(parentBox.x<b.x,b.id+' has its parent in a column to the left');
   assert.ok(b.column>=0&&b.column<=2,'all existing JRC classes use three columns');
   assert.ok(b.y>=heading.y+heading.h+36,b.id+' is below the fixed section header');
  }
  assertNoOverlap(layout);
 }
});

test('opening a JRC section aligns its first ancestry at the first row while preserving the heading',()=>{
 for(const sectionId of ['jrc:SX','jrc:PX','jrc:FX']){
  const layer=layerForNode(jrcLayers,jrc,sectionId),spine=[];let id=sectionId;
  while(jrc.children.get(id)?.length){id=jrc.children.get(id)[0];spine.push(id);}
  for(const focusId of [null,sectionId]){
   const layout=layoutDepthLayer(jrc,layer,new Map(),{focusId});
   assert.equal(layout.boxes.get(sectionId).y,48,'section heading remains fixed');
   for(const nodeId of spine)assert.equal(layout.boxes.get(nodeId).y,164,nodeId+' begins alongside the first leaf');
   assertNoOverlap(layout);
  }
 }
 const soil=layerForNode(jrcLayers,jrc,'jrc:SX');
 const explicit=layoutDepthLayer(jrc,soil,new Map(),{focusId:'jrc:S4'});
 assert.equal(explicit.boxes.get('jrc:S1X').y,311,'an explicit selection in another branch does not realign the first branch');
});

test('CAPRI arrows move through visible grid cards and return to their documented parent',()=>{
 const layer=layerForNode(capriLayers,capri,'capri:regio_row:TOTL');
 const layout=layoutDepthLayer(capri,layer);
 assert.equal(navigateDepthNode(capri,layer,layout,'capri:regio_row:TOTL','ArrowRight'),'capri:regio_row:FORE');
 assert.equal(navigateDepthNode(capri,layer,layout,'capri:regio_row:TOTL','ArrowDown'),'capri:regio_row:GRAS');
 assert.equal(navigateDepthNode(capri,layer,layout,'capri:regio_row:TOTL','ArrowLeft'),layer.rootId);
 assert.equal(navigateDepthNode(capri,layer,layout,layer.rootId,'ArrowRight'),'capri:regio_row:TOTL');
});

test('every real class is reachable using only the four arrow keys within its layer',()=>{
 for(const [index,layers] of [[jrc,jrcLayers],[capri,capriLayers]]){
  for(const layer of layers)assertReachable(index,layer,layoutDepthLayer(index,layer));
 }
 for(const layer of capriLayers)assertReachable(capri,layer,layoutDepthLayer(capri,layer,new Map(),{groupColumns:2}));
});

test('geometry leaves source data and supplied height measurements unchanged',()=>{
 const before=JSON.stringify(registry),heights=new Map([['jrc:P211',240]]),saved=[...heights];
 const layer=layerForNode(jrcLayers,jrc,'jrc:P211');
 layoutDepthLayer(jrc,layer,heights,{focusId:'jrc:P211'});
 assert.deepEqual([...heights],saved);
 assert.equal(JSON.stringify(registry),before);
});
