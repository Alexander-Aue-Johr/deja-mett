import {ANIMAL_ILLUSTRATIONS,animalIllustration} from './animal-illustrations.js';

// These are display examples for broad classes, not new taxonomic mappings.
// They deliberately do not become fallback ancestors for narrower classes:
// a domestic-cattle illustration must not turn a buffalo into a house cow.
const representatives=Object.freeze({
 'eurostat:animals:A1000':'eurostat:animals:A1100',
 'eurostat:animals:A2000':'eurostat:animals:A2500',
 'eurostat:animals:A2000_ORG':'eurostat:animals:A2500',
 'eurostat:animals:A3000':'eurostat:animals:A3100',
 'eurostat:animals:A3000_ORG':'eurostat:animals:A3100',
 'eurostat:animals:A5100':'eurostat:animals:A5120',
});
const displayIndexes=new WeakMap();

function illustrated(descriptor,representedClassId,representative=false){
 const modelClassId=Object.keys(ANIMAL_ILLUSTRATIONS)
  .find(id=>ANIMAL_ILLUSTRATIONS[id]===descriptor)||representedClassId;
 return {...descriptor,representedClassId,modelClassId,representative};
}

/**
 * Resolve illustrative models independently of classification and filtering.
 * Exact and inherited species illustrations win. Broad display examples are
 * explicitly marked; groups use only their documented members/components.
 */
export function animalIllustrations(id,index){
 const tree=index?.tree;
 let lookup=tree&&displayIndexes.get(tree);
 if(!lookup){
  const members=new Map(),parents=new Map();
  for(const relation of tree?.graph?.relations||[]){
   if(relation.type==='subclass_of'&&relation.hierarchy_eligible){
    if(!parents.has(relation.from))parents.set(relation.from,[]);
    parents.get(relation.from).push(relation.to);
   }
   if(!['member_of','component_of'].includes(relation.type))continue;
   if(!members.has(relation.to))members.set(relation.to,[]);
   members.get(relation.to).push(relation.from);
  }
  lookup={members,parents,results:new Map()};
  if(tree)displayIndexes.set(tree,lookup);
 }
 if(lookup.results.has(id))return lookup.results.get(id);
 const {members,parents}=lookup;
 const ancestry=classId=>{
  const seen=new Set(),queue=[classId];
  for(let position=0;position<queue.length;position++){
   const current=queue[position];if(seen.has(current))continue;
   seen.add(current);queue.push(...parents.get(current)||[]);
  }
  return seen;
 };
 const visited=new Set(),assets=new Set(),result=[];
 function add(descriptor,representedClassId,representative){
  if(assets.has(descriptor.asset))return;
  assets.add(descriptor.asset);
  result.push(illustrated(descriptor,representedClassId,representative));
 }
 function visit(classId){
  if(visited.has(classId))return;
  visited.add(classId);
  const own=animalIllustration(classId,index);
  if(own){add(own,classId,false);return;}
  const representativeId=representatives[classId];
  const example=representativeId&&animalIllustration(representativeId,index);
  if(example){add(example,classId,true);return;}
  const ancestors=ancestry(classId);
  if(ancestors.has('eurostat:animals:A2000')&&!ancestors.has('eurostat:animals:A2400')){
   const young=ancestors.has('eurostat:animals:A2010');
   const bovine=animalIllustration(young?'eurostat:animals:A2510':'eurostat:animals:A2500',index);
   if(bovine){add(bovine,classId,true);return;}
  }
  for(const member of members.get(classId)||[])visit(member);
 }
 visit(id);
 lookup.results.set(id,result);
 return result;
}

/** Most frequently represented models among a chapter's actual definitions. */
export function chapterAnimalIllustrations(index,definitionIds,limit=3){
 const counts=new Map();
 for(const id of new Set(definitionIds))for(const descriptor of animalIllustrations(id,index)){
  const record=counts.get(descriptor.asset)||{...descriptor,frequency:0};
  record.frequency++;counts.set(descriptor.asset,record);
 }
 return [...counts.values()].sort((a,b)=>b.frequency-a.frequency||a.asset.localeCompare(b.asset)).slice(0,limit);
}

/** Model origins relative to the right edge and vertical centre of a card. */
export function animalModelBay(count){
 const size=Number.isFinite(count)?Math.max(0,Math.floor(count)):0;
 if(!size)return {width:0,height:0,columns:0,rows:0,modelSize:0,offsets:[]};
 if(size===1)return {
  width:180,height:114,columns:1,rows:1,modelSize:106,
  offsets:[{x:82,y:-48,z:64}],
 };
 const columns=Math.min(3,Math.ceil(Math.sqrt(size))),rows=Math.ceil(size/columns);
 const modelSize=columns===3?54:64,columnPitch=columns===3?60:84;
 const rowPitch=columns===3?72:82,firstX=columns===3?34:52;
 return {
  width:188,height:rows*rowPitch+20,columns,rows,modelSize,
  offsets:Array.from({length:size},(_,position)=>({
   x:firstX+(position%columns)*columnPitch,
   y:-modelSize/2+((rows-1)/2-Math.floor(position/columns))*rowPitch,
   z:64,
  })),
 };
}
