/** Read-only graph of the published registry. No code-prefix inference. */
export function taxonomyIndex(registry,scheme){
 const tree=registry?.schemes?.[scheme];if(!tree)return null;
 const nodes=new Map(tree.nodes.map(n=>[n.id,n])),children=new Map();
 for(const n of tree.nodes){if(!children.has(n.parent_id))children.set(n.parent_id,[]);children.get(n.parent_id).push(n.id);}
 for(const ids of children.values())ids.sort((a,b)=>(nodes.get(a).order||0)-(nodes.get(b).order||0));
 return {tree,scheme,nodes,children,source:registry.sources?.[tree.source],sources:registry.sources||{},illustrations:registry.model_illustrations||null};
}
/** Variable-height tidy tree, linear work. Positioning never runs while panning. */
export function layoutTaxonomy(index,heights=new Map(),{width=330,gapX=88,gapY=20,padding=70,focusId=null}={}){
 const out=new Map(),sizes=new Map(),visiting=new Set();let maxX=0,maxY=0;
 function measure(id){
  if(visiting.has(id))throw new Error('Zyklische Taxonomie: '+id);
  visiting.add(id);const h=Math.max(60,heights.get(id)||80),kids=index.children.get(id)||[];
  const span=kids.reduce((sum,k)=>sum+measure(k),0)+Math.max(0,kids.length-1)*gapY;
  const size=Math.max(h,span);sizes.set(id,{size,h,span});visiting.delete(id);return size;
 }
 function place(id,depth,top){
  const n=index.nodes.get(id),{size,h,span}=sizes.get(id),kids=index.children.get(id)||[];
  const box={id,x:padding+depth*(width+gapX),y:top+(size-h)/2,h,w:width,parent_id:n.parent_id};out.set(id,box);
  maxX=Math.max(maxX,box.x+width);maxY=Math.max(maxY,box.y+h);
  let y=top+(size-span)/2;for(const kid of kids){place(kid,depth+1,y);y+=sizes.get(kid).size+gapY;}
 }
 measure(index.tree.root);place(index.tree.root,0,padding);
 // Align the active ancestry spine. Sibling branches retain their reserved
 // space; even a long flat CAPRI list keeps its parent visible next to a leaf.
 const active=out.get(focusId);
 if(active){let id=active.parent_id;while(id){const box=out.get(id);if(!box)break;const size=sizes.get(id).size,baseTop=box.y-(size-box.h)/2;
  box.y=Math.max(baseTop,Math.min(baseTop+size-box.h,active.y+active.h/2-box.h/2));id=box.parent_id;}}

 return {boxes:out,width:maxX+padding,height:maxY+padding};
}
export function zoomTransform(view,pointer,factor,min=.001,max=3){
 const k=Math.min(max,Math.max(min,view.k*factor)),ratio=k/view.k;
 return {k,x:pointer.x-(pointer.x-view.x)*ratio,y:pointer.y-(pointer.y-view.y)*ratio};
}
export function fitTransform(bounds,viewport,padding=35){
 const k=Math.min(1.1,Math.max(.001,Math.min((viewport.w-2*padding)/bounds.w,(viewport.h-2*padding)/bounds.h)));
 return {k,x:(viewport.w-bounds.w*k)/2-bounds.x*k,y:(viewport.h-bounds.h*k)/2-bounds.y*k};
}
export function safeSourceURL(url){try{const u=new URL(url);return ['https:','http:'].includes(u.protocol)?u.href:'';}catch{return '';}}
