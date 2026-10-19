/**
 * Geometry and keyboard navigation for the depth explorer. Source node IDs and
 * parent links remain authoritative: layout panels never create new classes.
 */

const structuralKinds=new Set(['root','section','group','unverified_group']);
const schemeOf=index=>String(index?.tree?.root||'').split(':')[0];
const childIds=(index,id)=> (index.children.get(id)||[]).filter(k=>index.nodes.has(k));
const finite=(value,fallback)=>Number.isFinite(value)?value:fallback;

/**
 * JRC's 18 thematic sections form the Z layers. Their complete Tier 1/2/3
 * forests remain together in X/Y beneath each section's heading.
 * CAPRI tables/namespaces remain separate, including the four parts of Table 6.
 * Unknown project codes stay reachable in a separate, explicitly fallback layer.
 */
export function buildDepthLayers(index){
 if(!index||!['jrc','capri'].includes(schemeOf(index)))return [];
 const scheme=schemeOf(index),root=index.tree.root,layers=[],covered=new Set([root]);
 function add(id,kind,sectionId=null){
  if(!index.nodes.has(id)||covered.has(id))return;
  const nodeIds=[],visiting=new Set();
  function visit(current){
   if(visiting.has(current))throw new Error('Zyklische Taxonomie: '+current);
   if(covered.has(current))return;
   visiting.add(current);covered.add(current);nodeIds.push(current);
   for(const child of childIds(index,current))visit(child);
   visiting.delete(current);
  }
  visit(id);
  const node=index.nodes.get(id);
  layers.push({id,rootId:id,kind,scheme,sectionId,nodeIds,
   contextIds:[root,...(sectionId&&sectionId!==id?[sectionId]:[])],index:layers.length,
   namespace:node.namespace||null,table:node.table??null,
   classCount:nodeIds.filter(n=>!structuralKinds.has(index.nodes.get(n).kind)).length});
 }
 for(const id of childIds(index,root)){
  const node=index.nodes.get(id);
  if(scheme==='jrc'&&node.kind==='section')add(id,'jrc-section',id);
  else add(id,scheme==='capri'&&node.kind==='group'&&node.namespace?'capri-table':'fallback');
 }
 // Retain malformed/imported components as well. Walking to their highest
 // unassigned ancestor keeps their children together without guessing a tier.
 for(const node of index.tree.nodes){
  if(covered.has(node.id))continue;
  let id=node.id;const ancestors=new Set();
  while(index.nodes.has(index.nodes.get(id)?.parent_id)&&!covered.has(index.nodes.get(id).parent_id)){
   if(ancestors.has(id))throw new Error('Zyklische Taxonomie: '+id);
   ancestors.add(id);id=index.nodes.get(id).parent_id;
  }
  add(id,'fallback');
 }
 return layers;
}

/** Context nodes resolve to a representative layer; a missing ID resolves to null. */
export function layerForNode(layers,index,id){
 if(!index?.nodes.has(id)||!layers?.length)return null;
 return layers.find(layer=>layer.nodeIds.includes(id))
  ||layers.find(layer=>layer.sectionId===id)
  ||layers.find(layer=>layer.contextIds.includes(id))||null;
}

/** Any positive/negative number of steps can wrap without a dead end. */
export function stepDepthLayer(layers,currentLayerId,delta=1){
 if(!layers?.length)return null;
 const id=typeof currentLayerId==='object'?currentLayerId?.id:currentLayerId;
 const start=Math.max(0,layers.findIndex(layer=>layer.id===id));
 const step=Math.trunc(finite(Number(delta),0));
 return layers[((start+step)%layers.length+layers.length)%layers.length];
}

/** Matching spelling across CAPRI namespaces is a cross-reference, not equivalence. */
export function sameCodePeers(index,id){
 const selected=index?.nodes.get(id);
 if(schemeOf(index)!=='capri'||selected?.kind!=='class'||!selected.code||!selected.namespace)return [];
 return index.tree.nodes.filter(node=>node.id!==id&&node.kind==='class'
  &&node.code===selected.code&&node.namespace&&node.namespace!==selected.namespace);
}

/**
 * Cards have a fixed width and their measured, variable heights. JRC keeps all
 * three tiers in columns, with the section parent in its own column to the left.
 * CAPRI presents source groups as compact card grids.
 * groupColumns can arrange complete CAPRI groups side by side (default: 1).
 */
export function layoutDepthLayer(index,layer,heights=new Map(),{
 width=320,gapX=48,gapY=18,padding=48,focusId=null,maxColumns=4,groupColumns=1,
}={}){
 width=Math.max(1,finite(width,320));gapX=Math.max(0,finite(gapX,48));
 gapY=Math.max(0,finite(gapY,18));padding=Math.max(0,finite(padding,48));
 maxColumns=Math.max(1,Math.trunc(finite(maxColumns,4)));
 groupColumns=Math.max(1,Math.trunc(finite(groupColumns,1)));
 const boxes=new Map(),groups=[],eligible=new Set((layer?.nodeIds||[]).filter(id=>index?.nodes.has(id)));
 const cardHeight=id=>Math.max(60,finite(heights.get(id),80));
 const children=id=>childIds(index,id).filter(child=>eligible.has(child));
 function box(id,x,y,column=0,row=0,extra={}){
  const result={id,x,y,w:width,h:cardHeight(id),parent_id:index.nodes.get(id).parent_id,column,row,...extra};
  boxes.set(id,result);return result;
 }
 const kind=schemeOf(index)==='capri'?'capri-grid':'jrc-tree';
 if(eligible.has(layer?.rootId)){
  if(kind==='capri-grid')grid();else tree();
 }
 const maxX=Math.max(padding,...[...boxes.values()].map(b=>b.x+b.w),...groups.map(g=>g.x+g.w));
 const maxY=Math.max(padding,...[...boxes.values()].map(b=>b.y+b.h),...groups.map(g=>g.y+g.h));
 const edges=[...boxes.values()].filter(b=>boxes.has(b.parent_id)).map(b=>({
  from:b.parent_id,to:b.id,kind:index.nodes.get(b.id).edge_kind||'organisation',
 }));
 const resultWidth=maxX+padding,resultHeight=maxY+padding;
 return {boxes,edges,groups,kind,width:resultWidth,height:resultHeight,
  bounds:{x:0,y:0,w:resultWidth,h:resultHeight}};

 function tree(){
  const sizes=new Map(),visiting=new Set(),rows=new Map(),slots=new Map();
  function measure(id){
   if(visiting.has(id))throw new Error('Zyklische Taxonomie: '+id);
   visiting.add(id);const kids=children(id);
   const span=kids.reduce((sum,child)=>sum+measure(child),0)+Math.max(0,kids.length-1)*gapY;
   const size=Math.max(cardHeight(id),span);sizes.set(id,{size,span});visiting.delete(id);return size;
  }
  function place(id,depth,top){
   const {size,span}=sizes.get(id),row=rows.get(depth)||0;rows.set(depth,row+1);
   const columnOffset=layer.kind==='jrc-section'?1:0;
   box(id,padding+(depth+columnOffset)*(width+gapX),top+(size-cardHeight(id))/2,depth,row,
    {tier:layer.kind==='jrc-section'?depth+1:null});
   slots.set(id,{top,size});let y=top+(size-span)/2;
   for(const child of children(id)){place(child,depth+1,y);y+=sizes.get(child).size+gapY;}
  }
  measure(layer.rootId);
  if(layer.kind==='jrc-section'){
   const heading=box(layer.rootId,padding,padding,-1,-1,{tier:null,structuralHeader:true});
   let y=heading.y+heading.h+gapY*2;
   for(const tier1 of children(layer.rootId)){
    place(tier1,0,y);y+=sizes.get(tier1).size+gapY*2;
   }
  }else place(layer.rootId,0,padding);
  // Opening a section starts with the first complete ancestry spine, rather
  // than empty left columns above parents centred over a large subtree.
  let alignmentId=focusId;
  if(layer.kind==='jrc-section'&&(!focusId||focusId===layer.rootId)){
   alignmentId=layer.rootId;
   while(children(alignmentId).length)alignmentId=children(alignmentId)[0];
  }
  // The selected (or initial) node and its ancestry share a visible spine.
  // Each ancestor stays inside its reserved branch, preventing overlaps.
  const active=boxes.get(alignmentId);
  if(active){
   let id=active.parent_id;
   // A section heading has no branch slot: it stays above the entire forest.
   while(slots.has(id)){
    const current=boxes.get(id),slot=slots.get(id);
    current.y=Math.max(slot.top,Math.min(slot.top+slot.size-current.h,active.y+active.h/2-current.h/2));
    id=current.parent_id;
   }
  }
 }

 function grid(){
  const root=box(layer.rootId,padding,padding,0,0),panels=[];
  const branch=id=>children(id).length>0||structuralKinds.has(index.nodes.get(id).kind);
  let loose=[];
  function flush(){if(loose.length){panels.push({id:null,ids:loose});loose=[];}}
  for(const id of children(layer.rootId)){
   if(branch(id)){flush();panels.push({id,ids:null});}else loose.push(id);
  }
  flush();
  // Build each source group's local coordinates before packing whole groups.
  let gridSerial=0;
  function buildPanel(panel){
   const entries=[],nodeIds=[],visiting=new Set();let right=0;
   function placeLocal(id,x,y,column,row,gridId=null){
    const current={id,x,y,column,row,gridId,gridRow:row,gridColumn:column};
    entries.push(current);nodeIds.push(id);right=Math.max(right,x+width);return cardHeight(id);
   }
   function cards(ids,top){
    if(!ids.length)return top;
    const columns=Math.min(maxColumns,Math.ceil(Math.sqrt(ids.length))),gridId=`${layer.id}:grid:${gridSerial++}`;
    let y=top;
    for(let start=0,row=0;start<ids.length;start+=columns,row++){
     const rowIds=ids.slice(start,start+columns);let rowHeight=0;
     rowIds.forEach((id,column)=>{rowHeight=Math.max(rowHeight,placeLocal(id,column*(width+gapX),y,column,row,gridId));});
     y+=rowHeight+gapY;
    }
    return y-gapY;
   }
   function container(id,top){
    if(visiting.has(id))throw new Error('Zyklische Taxonomie: '+id);
    visiting.add(id);let y=top+placeLocal(id,0,top,0,0)+gapY,batch=[];
    function commit(){if(batch.length){y=cards(batch,y)+gapY;batch=[];}}
    for(const child of children(id)){
     if(branch(child)){commit();y=container(child,y)+gapY;}else batch.push(child);
    }
    commit();visiting.delete(id);return y-gapY;
   }
   const height=panel.id?container(panel.id,0):cards(panel.ids,0);
   return {...panel,entries,nodeIds,w:right,h:height};
  }
  const built=panels.map(buildPanel),columns=Math.min(groupColumns,Math.max(1,built.length));
  const slotWidth=Math.max(width,...built.map(panel=>panel.w)),panelGap=gapX;
  let y=root.y+root.h+gapY*2;
  for(let start=0;start<built.length;start+=columns){
   const row=built.slice(start,start+columns);let rowHeight=0;
   row.forEach((panel,column)=>{
    const x=padding+column*(slotWidth+panelGap);
    for(const current of panel.entries){
     box(current.id,x+current.x,y+current.y,current.column,current.row,
      {gridId:current.gridId,gridRow:current.gridRow,gridColumn:current.gridColumn,groupId:panel.id});
    }
    groups.push({id:panel.id,x,y,w:panel.w,h:panel.h,nodeIds:panel.nodeIds,kind:'organisation'});
    rowHeight=Math.max(rowHeight,panel.h);
   });
   y+=rowHeight+gapY*3;
  }
 }
}

/**
 * JRC: up/down follows the visible tier column, left parent, right child.
 * CAPRI: arrows move through the card grid; group headings open their children,
 * and Left at the start of a row returns to its documented parent.
 */
export function navigateDepthNode(index,layer,layout,id,key){
 const boxes=layout?.boxes,current=boxes?.get(id);
 if(!current)return boxes?.has(layer?.rootId)?layer.rootId:id;
 const direction={ArrowUp:'up',ArrowDown:'down',ArrowLeft:'left',ArrowRight:'right'}[key]||key;
 if(!['up','down','left','right'].includes(direction))return id;
 const centerY=b=>b.y+b.h/2,centerX=b=>b.x+b.w/2;
 const nearest=(candidates,score)=>candidates.reduce((best,b)=>!best||score(b)<score(best)?b:best,null);
 const kids=childIds(index,id).map(child=>boxes.get(child)).filter(Boolean);
 if(direction==='right'&&kids.length)return nearest(kids,b=>Math.abs(centerY(b)-centerY(current))).id;
 if(layout.kind!=='capri-grid'){
  if(direction==='left')return boxes.has(current.parent_id)?current.parent_id:id;
  if(direction==='right')return id;
 }else if(direction==='left'||direction==='right'){
  const sign=direction==='right'?1:-1;
  const peers=[...boxes.values()].filter(b=>current.gridId&&b.gridId===current.gridId
   &&b.gridRow===current.gridRow&&(b.x-current.x)*sign>0);
  const next=nearest(peers,b=>Math.abs(b.x-current.x));
  if(next)return next.id;
  if(direction==='left'&&boxes.has(current.parent_id))return current.parent_id;
  // A layout with source groups side by side must remain keyboard-reachable.
  // Crossing into a neighbouring panel is purely spatial, never a new edge.
  const currentGroup=layout.groups.find(group=>group.nodeIds.includes(id));
  if(currentGroup){
   const adjacent=new Set(layout.groups.filter(group=>group!==currentGroup
    &&group.y<currentGroup.y+currentGroup.h&&currentGroup.y<group.y+group.h)
    .flatMap(group=>group.nodeIds));
   const across=nearest([...boxes.values()].filter(b=>adjacent.has(b.id)&&(b.x-current.x)*sign>0),
    b=>Math.abs(b.x-current.x)+Math.abs(centerY(b)-centerY(current))*3);
   if(across)return across.id;
  }
  return id;
 }
 const sign=direction==='down'?1:-1;
 const candidates=[...boxes.values()].filter(b=>b.id!==id&&(centerY(b)-centerY(current))*sign>1);
 const sameColumn=candidates.filter(b=>Math.abs(centerX(b)-centerX(current))<1);
 const next=nearest(sameColumn,b=>Math.abs(centerY(b)-centerY(current)));
 if(next)return next.id;
 // At a ragged grid edge, allow the nearest visible column in another group.
 if(layout.kind==='capri-grid')return nearest(candidates,b=>Math.abs(centerX(b)-centerX(current))*3
  +Math.abs(centerY(b)-centerY(current)))?.id||id;
 return id;
}
