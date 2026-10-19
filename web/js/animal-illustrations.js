/** Illustrative assets, deliberately separate from definitions and assertions. */
const exactIllustrations=Object.freeze({
 'eurostat:animals:A4100':{asset:'sheep',file:'Sheep.glb',caption:{de:'Beispielhafte Schafdarstellung',en:'Illustrative sheep'}},
 'eurostat:animals:A4200':{asset:'goat',file:'Goat.glb',caption:{de:'Beispielhafte Ziegendarstellung',en:'Illustrative goat'}},
 'eurostat:animals:A3100':{asset:'pig',file:'Pig.glb',caption:{de:'Beispielhafte Schweinedarstellung',en:'Illustrative pig'}},
 'eurostat:animals:A6710':{asset:'bee',file:'Bee.glb',caption:{de:'Beispielhafte Bienendarstellung',en:'Illustrative bee'}},
 'eurostat:animals:A2500':{asset:'highlandcow',file:'HighlandCow.glb',caption:{de:'Beispielhafte Hausrinddarstellung',en:'Illustrative domestic cattle'}},
 'eurostat:animals:A2510':{asset:'calf',file:'Calf.glb',caption:{de:'Beispielhafte Kalbdarstellung',en:'Illustrative calf'}},
 'eurostat:animals:A2300F':{asset:'holsteincow',file:'HolsteinCow.glb',caption:{de:'Beispielhafte Milchkuhdarstellung',en:'Illustrative dairy cow'}},
 'eurostat:animals:A5210':{asset:'duck',file:'Duck.glb',caption:{de:'Beispielhafte Entendarstellung',en:'Illustrative duck'}},
 'eurostat:animals:A5220':{asset:'goose',file:'Goose.glb',caption:{de:'Beispielhafte Gänsedarstellung',en:'Illustrative goose'}},
 'eurostat:animals:A5310':{asset:'quail',file:'Quail.glb',caption:{de:'Beispielhafte Wachteldarstellung',en:'Illustrative quail'}},
 'eurostat:animals:A5130':{asset:'chick',file:'Chick.glb',caption:{de:'Beispielhafte Hühnerkükendarstellung',en:'Illustrative chicken chick'}},
 'eurostat:animals:A5120':{asset:'rooster',file:'Rooster.glb',caption:{de:'Beispielhafte Hahnendarstellung',en:'Illustrative rooster'}},
 'eurostat:animals:A6210':{asset:'doe',file:'Doe.glb',caption:{de:'Beispielhafte Hirschdarstellung',en:'Illustrative deer'}},
 'eurostat:animals:A3200':{asset:'boar',file:'Boar.glb',caption:{de:'Beispielhafte Wildschweindarstellung',en:'Illustrative wild boar'}},
 'eurostat:animals:A6122':{asset:'rat',file:'Rat.glb',caption:{de:'Beispielhafte Rattendarstellung',en:'Illustrative rat'}},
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
