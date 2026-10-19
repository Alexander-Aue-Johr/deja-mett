/** Illustrative assets, deliberately separate from definitions and assertions. */
const exactIllustrations=Object.freeze({
 'eurostat:animals:A4100':{asset:'sheep',file:'Sheep.glb',caption:{de:'Beispielhafte Schafdarstellung',en:'Illustrative sheep'}},
 'eurostat:animals:A4200':{asset:'goat',file:'Goat.glb',caption:{de:'Beispielhafte Ziegendarstellung',en:'Illustrative goat'}},
 'eurostat:animals:A3100':{asset:'pig',file:'Pig.glb',caption:{de:'Beispielhafte Schweinedarstellung',en:'Illustrative pig'}},
 'eurostat:animals:A6710':{asset:'bee',file:'Bee.glb',caption:{de:'Beispielhafte Bienendarstellung',en:'Illustrative bee'}},
});
const inheritanceIndexes = new WeakMap();

/** Illustrations follow subclass edges only, never groups or statistical parts. */
export function animalIllustration(id, index){
 if(exactIllustrations[id])return exactIllustrations[id];
 const tree=index?.tree;
 if(!tree)return null;
 let lookup=inheritanceIndexes.get(tree);
 if(!lookup){
  const parents=new Map();
  for(const relation of tree.graph?.relations||[]){
   if(relation.type!=='subclass_of'||relation.hierarchy_eligible!==true)continue;
   if(!parents.has(relation.from))parents.set(relation.from,[]);
   parents.get(relation.from).push(relation.to);
  }
  lookup={parents,results:new Map()};inheritanceIndexes.set(tree,lookup);
 }
 if(lookup.results.has(id))return lookup.results.get(id);
 const visited=new Set([id]),queue=[id];
 for(let position=0;position<queue.length;position++){
  const current=queue[position];
  if(exactIllustrations[current]){
   const model=exactIllustrations[current];lookup.results.set(id,model);return model;
  }
  for(const parent of lookup.parents.get(current)||[]){
   if(!visited.has(parent)){visited.add(parent);queue.push(parent);}
  }
 }
 lookup.results.set(id,null);return null;
}
export const ANIMAL_ILLUSTRATIONS=exactIllustrations;
export const ANIMAL_MODEL_LIMIT=3;
export const ANIMAL_ASSET_BASE='assets/animals/gobkit/';

export function animalDisplayPreferences(){
 let models=true,animations=true;
 try{models=globalThis.localStorage?.getItem('deja-mett.animals.models')!=='off';animations=globalThis.localStorage?.getItem('deja-mett.animals.animations')!=='off';}catch{/* Session-only works. */}
 return {models,animations};
}
export function saveAnimalDisplayPreference(name,enabled){
 if(!['models','animations'].includes(name))return;
 try{globalThis.localStorage?.setItem(`deja-mett.animals.${name}`,enabled?'on':'off');}catch{/* Session-only works. */}
}
