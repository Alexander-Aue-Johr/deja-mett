import {escapeHTML as h} from './model.js';
import {safeSourceURL} from './taxonomy-model.js';
import {animalIllustrations} from './animal-display.js';
import {animalAssetPath} from './animal-illustrations.js';
import {taxonomyLabel} from './taxonomy-labels.js';

/** Illustrations are explicit presentation assignments, never classification evidence. */
export const ILLUSTRATED_SCHEMES=Object.freeze(['capri','jrc','eurostat_animals']);
export const OVERVIEW_MODEL_SIZE=320;
export const OVERVIEW_MODEL_MARGIN=240;
const indexes=new WeakMap();
const localText=(value,language)=>value?.[language]||value?.de||value?.en||'';
const symbolNames={plot:'Parzelle',water:'Flüssigkeit',tank:'Tank',cross:'Verzichtszeichen (X)',ring:'Ring',arrow:'Richtungspfeil',cycle:'Kreislauf',clock:'Zeitbezug',limit:'Grenzwert',document:'Dokument',chart:'Statistik',coins:'Zahlungsbezug',shield:'Schutz',thermometer:'Temperatur',fence:'Zaun',soil:'Boden',seed:'Saatgut',leaf:'Blatt',sun:'Sonne',snow:'Schnee',droplet:'Tropfen',barn:'Stall',magnifier:'Beobachtung',gear:'Technik',flame:'Verbrennung',wall:'Mauer',rocks:'Steinhaufen',terraces:'Terrassen', 'wind-turbine':'Windkraftanlage','solar-panel':'Solarmodul',beehive:'Bienenstock',check:'Bestätigung',mushroom:'Pilz',granules:'Granulat',bottle:'Behälter',weight:'Gewicht',map:'Karte'};

function illustrationIndex(registry){
 if(!registry||typeof registry!=='object')return null;
 if(indexes.has(registry))return indexes.get(registry);
 const assets=new Map((registry.assets||[]).map(asset=>[asset.id,asset]));
 const recipes=new Map((registry.recipes||[]).map(recipe=>[recipe.id,recipe]));
 const assignments=new Map((registry.assignments||[]).map(assignment=>[assignment.class_id,assignment]));
 const overviews=new Map((registry.overview_assignments||[]).map(assignment=>[assignment.scheme+'::'+assignment.panel_id,assignment]));
 const descriptors=new Map();
 for(const recipe of recipes.values())descriptors.set(recipe.id,Object.freeze({
  asset:'recipe:'+recipe.id,recipe,assets,caption:recipe.label,
  // Count components, not just recipe containers, against the model budget.
  instanceCost:Math.max(1,recipe.components.length),
 }));
 const index={assets,recipes,assignments,overviews,descriptors,resolved:new Map(),resolvedOverviews:new Map()};indexes.set(registry,index);return index;
}

/** A display association with one atlas panel, independent of class evidence. */
export function overviewIllustrations(panelId,index){
 if(!ILLUSTRATED_SCHEMES.includes(index?.scheme))return [];
 const registry=illustrationIndex(index.illustrations);if(!registry)return [];
 const key=index.scheme+'::'+panelId;
 if(registry.resolvedOverviews.has(key))return registry.resolvedOverviews.get(key);
 const assignment=registry.overviews.get(key),descriptor=registry.descriptors.get(assignment?.recipe_id);
 const result=descriptor?[Object.freeze({...descriptor,overviewAssignment:assignment,panelId})]:[];
 registry.resolvedOverviews.set(key,result);return result;
}

/** World-space position: the reserved bay is outside the panel, not on a card. */
export function overviewModelPlacement(entry){
 return {x:entry.origin.x-entry.width/2-OVERVIEW_MODEL_MARGIN,y:entry.origin.y-OVERVIEW_MODEL_SIZE/2,
  z:entry.origin.z+80,size:OVERVIEW_MODEL_SIZE};
}

export function illustrationAssignment(id,index){
 return ILLUSTRATED_SCHEMES.includes(index?.scheme)?illustrationIndex(index.illustrations)?.assignments.get(id)||null:null;
}

export function taxonomyIllustrations(id,index){
 if(!ILLUSTRATED_SCHEMES.includes(index?.scheme))return [];
 const registry=illustrationIndex(index.illustrations);
 if(!registry)return index.scheme==='eurostat_animals'?animalIllustrations(id,index):[];
 if(registry.resolved.has(id))return registry.resolved.get(id);
 const assignment=registry.assignments.get(id),descriptor=registry.descriptors.get(assignment?.recipe_id),node=index.nodes.get(id);
 // A shared recipe is only a drawing. Its authoring label must never replace
 // the selected class (for example, the same clock can mean 6 h or 24 h).
 const caption={de:'Illustration: '+taxonomyLabel(node,'de'),en:'Illustration: '+taxonomyLabel(node,'en')};
 let result=descriptor?[Object.freeze({...descriptor,caption,assignment,representedClassId:id})]:[];
 if(descriptor&&index.scheme==='eurostat_animals'){
  const legacy=animalIllustrations(id,index),components=descriptor.recipe.components;
  const paths=components.map(component=>component.asset_id&&!component.material&&!component.motion&&!component.placement&&!component.position&&!component.rotation&&component.scale==null?registry.assets.get(component.asset_id)?.entry_path:null).filter(Boolean).sort();
  const oldPaths=legacy.map(model=>animalAssetPath(model)).sort();
  // Keep the established rigs, idle actions and grouped animal bays when the
  // explicit recipe uses exactly the same models. Credits still use the new
  // registry. New species and mixed-symbol compositions use the common loader.
  if(legacy.length&&components.length===paths.length&&paths.length===oldPaths.length&&paths.every((path,i)=>path===oldPaths[i])){
   result=legacy.map(model=>Object.freeze({...model,caption,assignment,creditRecipe:descriptor.recipe,assets:registry.assets}));
  }
 }
 registry.resolved.set(id,result);return result;
}

export function modelAvailabilityMessage(error,descriptor,language='de'){
 const en=language==='en',legacy=error?.assetLegacy===true||!!(descriptor?.asset&&!descriptor.recipe);
 const name=error?.assetTitle||descriptor?.file||'';
 if(legacy)return en?`The original animal model${name?' “'+name+'”':''} is unavailable locally. Restore this asset from the original project; the standard download script does not replace existing animal assets. Classes, filters and sources remain available.`:`Das ursprüngliche Tiermodell${name?' „'+name+'“':''} ist lokal nicht verfügbar. Dieses Asset aus dem Originalprojekt wiederherstellen; das normale Downloadskript ersetzt bestehende Tierassets nicht. Klassen, Filter und Quellen bleiben verfügbar.`;
 return en?'A 3D model is unavailable locally. Run python download_taxonomy_models.py in the project folder and reload the page. Classes, filters and sources remain available.':'Ein 3D-Modell ist lokal nicht verfügbar. Im Projektordner python download_taxonomy_models.py ausführen und die Seite neu laden. Klassen, Filter und Quellen bleiben verfügbar.';
}

export function illustrationCredits(id,index){
 return descriptorCredits(taxonomyIllustrations(id,index));
}

function descriptorCredits(descriptors){
 const credits=new Map();
 for(const descriptor of descriptors){
  for(const component of (descriptor.recipe||descriptor.creditRecipe)?.components||[]){
   if(component.primitive)continue;
   const asset=descriptor.assets.get(component.asset_id);if(!asset)continue;
   if(!credits.has(asset.id))credits.set(asset.id,{asset,components:[]});
   if(!credits.get(asset.id).components.includes(component))credits.get(asset.id).components.push(component);
  }
 }
 return [...credits.values()];
}

function alterations(components,language){
 const en=language==='en',changes=new Set();
 for(const component of components){
  if(component.rotation?.some(value=>Math.abs(value)>.00001))changes.add((en?'Orientation rotated (x / y / z): ':'Ausrichtung gedreht (x / y / z): ')+component.rotation.map(value=>Math.round(value*180/Math.PI*10)/10+'°').join(' / '));
  if(component.motion==='rise')changes.add(en?'Rising motion composed in the dashboard':'Aufsteigende Bewegung im Dashboard ergänzt');
  if(component.placement==='ground')changes.add(en?'Source ground replaces the display disc':'Originalgrundfläche ersetzt die Präsentationsscheibe');
  if(component.placement==='surface')changes.add(en?'Placed on the shared display surface':'Auf die gemeinsame Darstellungsoberfläche gestellt');
  if(component.material){
   const material=component.material;
   if(material.color)changes.add((en?'Colour changed to ':'Farbe geändert auf ')+material.color);
   if(material.roughness!=null)changes.add((en?'Roughness ':'Rauheit ')+material.roughness);
   if(material.metalness!=null)changes.add((en?'Metalness ':'Metallanteil ')+material.metalness);
   if(material.opacity!=null)changes.add((en?'Opacity ':'Deckkraft ')+material.opacity);
  }
 }
 changes.add(en?'Normalised size and placement in the illustration':'Größe normalisiert und im Motiv angeordnet');
 return [...changes].join(' · ');
}

function creditEntries(credits,language){
 const en=language==='en';
 return credits.map(({asset,components})=>{
  const source=safeSourceURL(asset.source_url),license=safeSourceURL(asset.license?.url);
  return `<li><strong>${h(asset.title)}</strong><span>${h(en?'Author':'Urheber')}: ${h(asset.author)}</span>${source?`<a href="${h(source)}" target="_blank" rel="noopener noreferrer">${h(en?'Original model':'Originalmodell')} ↗</a>`:''}<span>${h(en?'Licence':'Lizenz')}: ${license?`<a href="${h(license)}" target="_blank" rel="noopener noreferrer">${h(asset.license?.id||'')}</a>`:h(asset.license?.id||'')}</span>${asset.license?.attribution?`<p>${h(asset.license.attribution)}</p>`:''}<p>${h(en?'Changes':'Änderungen')}: ${h(alterations(components,language))}${asset.notes?' · '+h(asset.notes):''}</p></li>`;
 }).join('');
}

export function illustrationLegendHTML(id,index,language='de'){
 const legends=[...new Set(taxonomyIllustrations(id,index).map(d=>localText((d.recipe||d.creditRecipe)?.legend,language)).filter(Boolean))];
 return legends.map(text=>`<p class="taxonomy-model-legend">${h(text)}</p>`).join('');
}

export function overviewCreditsHTML(panelId,index,language='de'){
 const descriptors=overviewIllustrations(panelId,index);if(!descriptors.length)return '';
 const en=language==='en',note=localText(descriptors[0].overviewAssignment.note,language),entries=creditEntries(descriptorCredits(descriptors),language);
 const primitives=[...new Set(descriptors.flatMap(d=>d.recipe.components).filter(c=>c.primitive).map(c=>c.primitive))];
 return `<details class="taxonomy-overview-credits"><summary>${h(en?'Panel motif · models and licences':'Motiv dieser Ebene · Modelle und Lizenzen')}</summary><p>${h(en?'A thematic overview, not a class assignment.':'Thematisches Übersichtsmotiv, keine Klassenzuordnung.')}</p>${note?`<p>${h(note)}</p>`:''}${entries?`<ul>${entries}</ul>`:''}${primitives.length?`<p>${h(en?'Geometric symbols composed in the project: ':'Geometrische Projektsymbole: ')}${h(primitives.map(name=>en?name.replaceAll('-',' '):symbolNames[name]||name).join(', '))}</p>`:''}</details>`;
}

/** Untrusted titles, credits and links use the same escaping as source evidence. */
export function illustrationCreditsHTML(id,index,language='de'){
 const en=language==='en',descriptors=taxonomyIllustrations(id,index),assignment=illustrationAssignment(id,index);
 if(!descriptors.length&&!assignment)return '';
 const note=localText(assignment?.note,language),recipeNotes=[...new Set(descriptors.map(d=>localText((d.recipe||d.creditRecipe)?.note,language)).filter(Boolean))];
 const credits=illustrationCredits(id,index),primitives=[...new Set(descriptors.flatMap(d=>(d.recipe||d.creditRecipe)?.components||[]).filter(c=>c.primitive).map(c=>c.primitive))];
 const qualifier=en?'Illustration only. The model does not establish a class assignment, species, production type or eligibility.':'Nur eine Illustration. Das Modell belegt keine Klassenzuordnung, Tierart, Produktionsform oder Förderfähigkeit.';
 const entries=creditEntries(credits,language);
 const fallback=!credits.length&&descriptors.some(d=>!d.recipe)?`<p>${h(descriptors.map(d=>localText(d.caption,language)).join(' · '))} · CC0 · ${h([...new Set(descriptors.map(d=>d.author||'Gobkit'))].join(', '))}</p>`:'';
 return `<section class="taxonomy-illustration-info"><h3>${h(en?'3D illustration':'3D-Illustration')}</h3><p class="animal-illustration-note">${h(qualifier)}</p>${note?`<p>${h(note)}</p>`:''}${recipeNotes.map(text=>`<p>${h(text)}</p>`).join('')}${entries||primitives.length?`<details class="taxonomy-illustration-credits"><summary>${h(en?'Models, sources and licences':'Modelle, Quellen und Lizenzen')}</summary>${entries?`<ul>${entries}</ul>`:''}${primitives.length?`<p>${h(en?'Geometric symbols: Deja-METT project composition.':'Geometrische Symbole: projektinterne Komposition von Deja-METT.')} <span class="taxonomy-primitive-list">${h(primitives.map(name=>en?name.replaceAll('-',' '):symbolNames[name]||name).join(', '))}</span></p>`:''}</details>`:''}${fallback}</section>`;
}
