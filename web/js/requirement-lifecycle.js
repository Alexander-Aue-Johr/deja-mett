/** An editorial replacement is independent of programme period and review status. */
export const isActiveRequirement = requirement => requirement?.lifecycle?.status !== 'superseded';
export const isActiveAssignment = assignment => assignment?.lifecycle?.status !== 'superseded';

/** Keep canonical array positions intact: JSON pointers always address the source. */
export function prepareRequirementHistory(requirements, measures) {
 const byId=new Map(requirements.map(r=>[r.id,r]));
 const superseded=requirements.filter(r=>!isActiveRequirement(r));
 const replacementsFor=(id,seen=new Set())=>{
  if(seen.has(id))return [];
  const r=byId.get(id);if(!r)return [];
  if(isActiveRequirement(r))return [id];
  const next=new Set(seen);next.add(id);
  return [...new Set((r.lifecycle.replaced_by||[]).flatMap(rid=>replacementsFor(rid,next)))];
 };
 const activeReplacementIds=new Map(superseded.map(r=>[r.id,replacementsFor(r.id)]));
 for(const m of measures){
  const linked=new Set(m.requirements.map(r=>r.id));
  m.requirementHistory=new Map();m.retiredRequirementTargets=new Map();
  for(const old of superseded){
   if(!old.lifecycle.affected_measure_ids?.includes(m.id))continue;
   const targets=activeReplacementIds.get(old.id).filter(id=>linked.has(id));
   if(!targets.length)continue;
   m.retiredRequirementTargets.set(old.id,targets);
   for(const id of targets){
    if(!m.requirementHistory.has(id))m.requirementHistory.set(id,[]);
    m.requirementHistory.get(id).push(old);
   }
  }
 }
 return {byId,superseded,activeReplacementIds};
}
