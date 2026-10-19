/** Illustrative assets, deliberately separate from definitions and assertions. */
const exactIllustrations=Object.freeze({
 'eurostat:animals:A4100':{asset:'sheep',file:'Sheep.glb',caption:{de:'Beispielhafte Schafdarstellung',en:'Illustrative sheep'}},
 'eurostat:animals:A4200':{asset:'goat',file:'Goat.glb',caption:{de:'Beispielhafte Ziegendarstellung',en:'Illustrative goat'}},
 'eurostat:animals:A3100':{asset:'pig',file:'Pig.glb',caption:{de:'Beispielhafte Schweinedarstellung',en:'Illustrative pig'}},
 'eurostat:animals:A6710':{asset:'bee',file:'Bee.glb',caption:{de:'Beispielhafte Bienendarstellung',en:'Illustrative bee'}},
});
export function animalIllustration(id){return exactIllustrations[id]||null;}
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
