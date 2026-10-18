import { relationCategory } from './model.js';

/** Immutable catalogue geometry is indexed independently of the PDF canvas/DOM.
 * A document/page is grouped only when it is first visited. Closing the viewer,
 * changing the selected source or zooming does not repeat this work.
 */
export class PdfHighlightIndex {
 constructor(catalogue){
  this.data=catalogue;this.documents=new Map();this.pages=new Map();this.groups=new Map();
  this.ownerNames=new WeakMap();this.contexts=new Map();
  for(const annotation of catalogue.annotations||[]){
   if(annotation.historical_only)continue;
   if(!this.documents.has(annotation.doc))this.documents.set(annotation.doc,[]);
   this.documents.get(annotation.doc).push(annotation);
   if(!this.pages.has(annotation.doc))this.pages.set(annotation.doc,new Map());
   const pages=this.pages.get(annotation.doc);
   if(!pages.has(annotation.page))pages.set(annotation.page,[]);
   pages.get(annotation.page).push(annotation);
  }
 }
 document(id){return this.documents.get(id)||[];}
 page(id,no){return this.pages.get(id)?.get(no)||[];}
 pageGroups(id,no){
  if(!this.groups.has(id))this.groups.set(id,new Map());
  const pages=this.groups.get(id);
  if(!pages.has(no))pages.set(no,groupPageAnnotations(this.page(id,no),this.data,this.ownerNames));
  return pages.get(no);
 }
 context(id){
  if(this.contexts.has(id)){
   const cached=this.contexts.get(id);this.contexts.delete(id);this.contexts.set(id,cached);return cached;
  }
  // Bound retained contexts when a long session visits many measures. Annotation
  // results are lazy and relationCategory is evaluated at most once per owner.
  if(this.contexts.size>=6)this.contexts.delete(this.contexts.keys().next().value);
  const owners=new Map(),annotations=new WeakMap(),data=this.data;
  const context={category(annotation){
   if(!id)return 'other';
   if(annotations.has(annotation))return annotations.get(annotation);
   let best='other';
   for(const owner of annotation.owners||[]){
    if(!owners.has(owner.measure_id))owners.set(owner.measure_id,relationCategory(data,id,owner.measure_id));
    const category=owners.get(owner.measure_id);
    if(HIGHLIGHT_PRIORITY[category]<HIGHLIGHT_PRIORITY[best])best=category;
    if(best==='current')break;
   }
   annotations.set(annotation,best);return best;
  }};
  this.contexts.set(id,context);return context;
 }
}

export const HIGHLIGHT_PRIORITY={selected:0,current:1,extends:2,base:3,compatible:4,other:5};

/** Identical rectangles remain one clickable surface with *all* source owners.
 * This intentionally does not merge merely overlapping/different rectangles.
 */
export function groupPageAnnotations(annotations,catalogue,ownerNames=new WeakMap()){
 const groups=new Map();
 for(const annotation of annotations){
  for(const box of annotation.boxes||[]){
   const key=JSON.stringify([annotation.doc,annotation.page,...box]);
   if(!groups.has(key))groups.set(key,{page:annotation.page,box,annotations:new Map()});
   groups.get(key).annotations.set(annotation.id,annotation);
  }
 }
 return [...groups.values()].map(group=>{
  const members=[...group.annotations.values()],names=new Set();
  for(const annotation of members){
   if(!ownerNames.has(annotation))ownerNames.set(annotation,[...new Set((annotation.owners||[]).map(owner=>{
    const measure=catalogue.byId.get(owner.measure_id);return measure?.code||measure?.title||owner.label||'';
   }).filter(Boolean))]);
   for(const name of ownerNames.get(annotation))names.add(name);
  }
  const labels=[...names];
  return {page:group.page,box:group.box,annotations:members,annotationIds:members.map(a=>a.id).join(' '),names:labels.slice(0,7).join(', ')+(labels.length>7?' …':'')};
 });
}
