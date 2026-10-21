/** Read the build's fact-bound search decisions without re-evaluating them.
 * Values, sources and rules remain in their canonical records. This small
 * lookup is shared by the general fact filters and classification facets.
 */
export const factSearchKey=(requirementId,factId)=>String(requirementId)+'\0'+String(factId);
const lookups=new WeakMap();

export function createFactSearchLookup(index){
  const active=index?.version==='1'&&Array.isArray(index.facts);
  if(active&&lookups.has(index))return lookups.get(index);
  const facts=new Map(),exceptions=new Map(),links=new Map();
  if(active){
    for(const entry of index.facts)facts.set(factSearchKey(entry.requirement_id,entry.fact_id),entry);
    for(const entry of index.exceptions||[]){
      const key=factSearchKey(entry.requirement_id,entry.fact_id);
      if(!exceptions.has(key))exceptions.set(key,[]);
      exceptions.get(key).push(entry);
    }
    for(const entry of index.links||[]){
      const key=factSearchKey(entry.requirement_id,entry.source_fact_id);
      if(!links.has(key))links.set(key,[]);
      links.get(key).push(entry);
    }
  }
  const lookup={
    active,coverage:active?index.coverage||null:null,
    fact:(requirementId,factId)=>facts.get(factSearchKey(requirementId,factId)),
    exceptions:(requirementId,factId)=>exceptions.get(factSearchKey(requirementId,factId))||[],
    links:(requirementId,factId)=>links.get(factSearchKey(requirementId,factId))||[],
    indexable:(requirementId,factId)=>!active||facts.get(factSearchKey(requirementId,factId))?.indexable===true,
  };
  if(active)lookups.set(index,lookup);
  return lookup;
}
