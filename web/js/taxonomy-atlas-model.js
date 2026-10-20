/**
 * Pure projection of the taxonomy registry into the scientific atlas.
 *
 * Definitions and evidence belong to the registry. An occurrence is only a
 * reference to a definition in a particular view and path. All coordinates
 * are deterministic, bilingual, and independent of selection or viewport.
 * View names, room boundaries and packing never become taxonomy relations.
 */
import {buildDepthLayers,layoutDepthLayer} from './taxonomy-depth-model.js';
import {animalIllustrations,animalModelBay} from './animal-display.js';

const STRUCTURAL_KINDS=new Set(['root','section','group','unverified_group']);
const BRANCH_TYPES=new Set(['subclass_of','subclass','member_of','component_of']);
const PANELS=[
 {key:'landuse',labels:{de:'Landnutzung und Flächenaggregate',en:'Land use and area aggregates'},shortLabels:{de:'Landnutzung',en:'Land use'},symbol:'◈'},
 {key:'activities',labels:{de:'Produktionsaktivitäten und Gruppen',en:'Production activities and groups'},shortLabels:{de:'Aktivitäten',en:'Activities'},symbol:'⌘'},
 {key:'animals',labels:{de:'Tieraktivitäten und Tiergruppen',en:'Animal activities and groups'},shortLabels:{de:'Tiere',en:'Animals'},symbol:'◇'},
 {key:'products',labels:{de:'Erzeugnisse und Produktionsmengen',en:'Products and production quantities'},shortLabels:{de:'Erzeugnisse',en:'Products'},symbol:'⬡'},
 {key:'inputs',labels:{de:'Futter und weitere Vorleistungen',en:'Feed and other inputs'},shortLabels:{de:'Vorleistungen',en:'Inputs'},symbol:'⊞'},
 {key:'statistics',labels:{de:'Statistische Erfassung und Zuordnungen',en:'Statistical recording and mappings'},shortLabels:{de:'Statistik',en:'Statistics'},symbol:'↔'},
];
const PRODUCT_GROUPS=new Set(['marketable_products_from_animal_product','intermediate_products_from_animal_production','other_output_from_eaa','processed_products']);
const ANIMAL_GROUPS=new Set(['cattle','pigs_poultry_and_other_animals']);
const finite=(value,fallback)=>Number.isFinite(value)?value:fallback;
const compare=(a,b)=>String(a)<String(b)?-1:String(a)>String(b)?1:0;
const schemeOf=index=>index?.scheme||index?.tree?.scheme||String(index?.tree?.root||'').split(':')[0];
const labelsOf=node=>({de:node?.labels?.de||node?.label||node?.code||node?.id||'',en:node?.labels?.en||node?.original_label||node?.label||node?.code||node?.id||''});
const definitionSort=index=>(a,b)=>(index.nodes.get(a)?.order||0)-(index.nodes.get(b)?.order||0)||compare(a,b);
const relationSort=(a,b)=>compare(a.id,b.id);
const definitionIdOf=value=>typeof value==='string'?value:value?.definition_id||value?.definitionId||value?.id;

/** All original definition identities participating in a relation or a row. */
export function atlasRelationParticipants(relation){
 if(!relation)return [];
 const participants=Array.isArray(relation.participants)?relation.participants.map(definitionIdOf):[relation.from,relation.to];
 return [...new Set(participants.filter(Boolean))];
}

/**
 * Approximate the widest of the two language labels using fixed font metrics.
 * Reading preferences cannot cause cards, paths or camera anchors to move.
 */
export function atlasCardHeight(node,width=320){
 // DOM labels retain their native 15px type size. Reserve enough face height
 // for the 240px readable work scale of a 320-unit card, not merely for a
 // mathematically scaled font. This also covers long German compound words.
 const available=Math.max(100,width*.75-32);
 function lines(text){
  let count=1,used=0;
  for(const word of String(text||'').split(/\s+/)){
   const wordWidth=[...word].reduce((sum,c)=>sum+(/[MW@%]/.test(c)?11.8:/[il.,:;!'|]/.test(c)?4.2:/[A-ZÄÖÜ]/.test(c)?8.8:7.4),0);
   if(used&&used+4+wordWidth>available){count++;used=0;}
   if(wordWidth>available){count+=Math.floor(wordWidth/available);used=wordWidth%available;}
   else used+=(used?4:0)+wordWidth;
  }
  return count;
 }
 const labels=labelsOf(node);
 return Math.max(144,90+Math.max(lines(labels.de),lines(labels.en))*27);
}

/**
 * These are editorial viewing directions, not inferred CAPRI categories.
 * Routing uses explicit source namespaces and named source sections only.
 * It never asserts a relationship between their definitions.
 */
export function capriPerspectiveForDefinition(index,id){
 const node=index?.nodes.get(id);if(!node)return null;
 let context=node,seen=new Set();
 while(context&&!context.namespace){
  if(seen.has(context.id))break;
  seen.add(context.id);context=index.nodes.get(context.parent_id);
 }
 const namespace=node.namespace||context?.namespace||'';
 const parts=String(node.parent_id||node.id).split(':');
 const group=node.kind==='group'&&!node.namespace?String(node.id).split(':').at(-1):parts.at(-1);
 // Optional authored routing remains presentation metadata, never a class.
 const authored=node.atlas_perspective;
 if(PANELS.some(panel=>panel.key===authored))return authored;
 if(['landuse','landuse_aggregate','landuse_arto'].includes(namespace))return 'landuse';
 if(namespace==='supply_activity')return ANIMAL_GROUPS.has(group)?'animals':'activities';
 if(['spel_activity','activity_group'].includes(namespace))return 'activities';
 if(namespace==='database_item'){
  if(group.startsWith('outputs_')||PRODUCT_GROUPS.has(group))return 'products';
  if(group.startsWith('inputs_')||group==='general_inputs')return 'inputs';
  return 'statistics';
 }
 if(['fadn_input','input_allocation'].includes(namespace))return 'inputs';
 return 'statistics';
}

function occurrenceId(panelId,definitionId,path){
 // The full qualified definition and full evidence path avoid identity hashes
 // or collisions. IDs are data attributes, not CSS selector fragments.
 return `${panelId}::${definitionId}::${path.length?path.map(encodeURIComponent).join('/'):'root'}`;
}

function createAtlas(index,scheme){
 return {scheme,index,panels:[],layers:[],panelsById:new Map(),layouts:new Map(),
  occurrences:new Map(),definitionOccurrences:new Map(),relations:[],mappings:[],
  relationsByDefinition:new Map(),relationsById:new Map(),relationOccurrencePairs:new Map(),sources:{},diagnostics:[],
  contextPanels:new Map(),version:'1.0'};
}

function registerOccurrence(atlas,occurrence){
 if(atlas.occurrences.has(occurrence.id))return atlas.occurrences.get(occurrence.id);
 atlas.occurrences.set(occurrence.id,occurrence);
 if(!atlas.definitionOccurrences.has(occurrence.definitionId))atlas.definitionOccurrences.set(occurrence.definitionId,[]);
 atlas.definitionOccurrences.get(occurrence.definitionId).push(occurrence.id);
 return occurrence;
}

function registerPanel(atlas,panel,layout){
 panel.index=atlas.panels.length;panel.width=layout.width;panel.height=layout.height;
 panel.occurrenceIds=[...layout.boxes.keys()];
 panel.nodeIds=[...new Set(panel.occurrenceIds.map(id=>atlas.occurrences.get(id).definitionId))];
 panel.classCount=panel.nodeIds.filter(id=>!STRUCTURAL_KINDS.has(atlas.index.nodes.get(id)?.kind)).length;
 panel.occurrenceCount=panel.occurrenceIds.length;
 atlas.panels.push(panel);atlas.panelsById.set(panel.id,panel);atlas.layouts.set(panel.id,layout);
 for(const edge of layout.edges||[]){
  const relation=atlas.relationsById.get(edge.relationId);if(!relation)continue;
  const a=atlas.occurrences.get(edge.from),b=atlas.occurrences.get(edge.to);
  if(!a||!b)continue;
  const from=a.definitionId===relation.from?a:b,to=a.definitionId===relation.to?a:b;
  if(from.definitionId!==relation.from||to.definitionId!==relation.to)continue;
  if(!atlas.relationOccurrencePairs.has(relation.id))atlas.relationOccurrencePairs.set(relation.id,[]);
  atlas.relationOccurrencePairs.get(relation.id).push({from:from.id,to:to.id,panelId:panel.id});
 }
 for(const id of panel.contextIds||[]){
  if(!atlas.contextPanels.has(id))atlas.contextPanels.set(id,[]);
  atlas.contextPanels.get(id).push(panel.id);
 }
}

function indexRelations(atlas,relations,mappings){
 for(const [kind,records] of [['relation',relations],['mapping',mappings]]){
  for(const record of records){
   const participants=atlasRelationParticipants(record);
   if(!record.id||atlas.relationsById.has(record.id)){
    atlas.diagnostics.push({kind:'duplicate_relation',id:record.id||null});continue;
   }
   const missing=participants.filter(id=>!atlas.index.nodes.has(id));
   if(!participants.length||missing.length){
    atlas.diagnostics.push({kind:'missing_endpoint',id:record.id,missing});continue;
   }
   // The original evidence object is retained, including uncertainty, row
   // context, named columns and document dates. No binary replacement of rows.
   atlas.relationsById.set(record.id,record);
   (kind==='mapping'?atlas.mappings:atlas.relations).push(record);
   for(const id of participants){
    if(!atlas.relationsByDefinition.has(id))atlas.relationsByDefinition.set(id,[]);
    atlas.relationsByDefinition.get(id).push(record);
   }
  }
 }
}

/** Build the complete data projection and all layouts once per registry. */
export function buildAtlas(index,{width=320,gapX=88,gapY=26,padding=48}={}){
 const scheme=schemeOf(index),atlas=createAtlas(index,scheme);
 atlas.layers=atlas.panels;
 if(!index||!['jrc','capri','eurostat_animals'].includes(scheme))return atlas;
 const metrics={width:Math.max(180,finite(width,320)),gapX:Math.max(40,finite(gapX,88)),gapY:Math.max(16,finite(gapY,26)),padding:Math.max(24,finite(padding,48))};
 // Reserve the illustration bay even while models are hidden, so display
 // preferences cannot move class cards or let models overlap the next column.
 if(index.illustrations&&scheme!=='eurostat_animals'){metrics.gapX=Math.max(metrics.gapX,210);metrics.padding=Math.max(metrics.padding,200);}
 if(scheme==='jrc')buildJRC(atlas,metrics);else if(scheme==='eurostat_animals')buildEurostatAnimals(atlas,{...metrics,gapX:210,padding:140});else buildCAPRI(atlas,metrics);
 // Origins describe panel centres in a right-handed X-right/Y-up/Z-front
 // world. The renderer may derive a fixed scene scale from panel dimensions.
 const columns=Math.min(3,Math.max(1,atlas.panels.length));
 const widths=Array.from({length:columns},(_,column)=>Math.max(0,...atlas.panels.filter((_,i)=>i%columns===column).map(panel=>panel.width)));
 const rows=Math.ceil(atlas.panels.length/columns);
 const heights=Array.from({length:rows},(_,row)=>Math.max(0,...atlas.panels.slice(row*columns,(row+1)*columns).map(panel=>panel.height)));
 const xs=[];let x=0;for(const w of widths){xs.push(x+w/2);x+=w+460;}
 const ys=[];let y=0;for(const h of heights){ys.push(y+h/2);y+=h+480;}
 atlas.panels.forEach((panel,i)=>{
  const column=i%columns,row=Math.floor(i/columns);
  panel.origin={x:xs[column]-(x-460)/2,y:(y-480)/2-ys[row],z:0};
  panel.rotationY=0;
 });
 return atlas;
}

function buildJRC(atlas,metrics){
 const {index}=atlas;
 atlas.sources=index.source?{[index.tree.source]:index.source}:{};
 for(const layer of buildDepthLayers(index)){
  const heights=new Map(layer.nodeIds.map(id=>[id,atlasCardHeight(index.nodes.get(id),metrics.width)]));
  // No focusId: the first ancestry alignment is fixed for this source section.
  const sourceLayout=layoutDepthLayer(index,layer,heights,{...metrics,focusId:null});
  const occurrenceIds=new Map(layer.nodeIds.map(id=>[id,occurrenceId(layer.id,id,[])]));
  const boxes=new Map();
  for(const [id,box] of sourceLayout.boxes){
   const node=index.nodes.get(id),oid=occurrenceIds.get(id),parentOccurrenceId=occurrenceIds.get(node.parent_id)||null;
   const occurrence=registerOccurrence(atlas,{...box,id:oid,definitionId:id,panelId:layer.id,
    parentOccurrenceId,parentOccurrenceIds:parentOccurrenceId?[parentOccurrenceId]:[],
    childOccurrenceIds:[],relationId:parentOccurrenceId?`jrc:edge:${id}`:null,
    pathContext:layer.id,contextIds:[...layer.contextIds],structuralHeader:box.structuralHeader||false});
   boxes.set(oid,occurrence);
  }
  const edges=[];
  for(const [id,box] of boxes){
   if(!box.parentOccurrenceId)continue;
   boxes.get(box.parentOccurrenceId).childOccurrenceIds.push(id);
   const node=index.nodes.get(box.definitionId),type=node.edge_kind==='subclass'?'subclass_of':node.edge_kind||'organisation';
   const relation={id:box.relationId,type,from:box.definitionId,to:index.nodes.get(box.definitionId).parent_id,
    direction:type==='subclass_of'?'forward':'none',context:layer.id,
    source_refs:node.source?[node.source]:[],pages:node.pages||[]};
   indexRelations(atlas,[relation],[]);
   edges.push({id:relation.id,from:box.parentOccurrenceId,to:id,type,kind:node.edge_kind||'organisation',
    relationId:relation.id,source_refs:relation.source_refs,semanticFrom:relation.from,semanticTo:relation.to,
    direction:relation.direction});
  }
  const panel={...layer,labels:labelsOf(index.nodes.get(layer.rootId)),shortLabels:labelsOf(index.nodes.get(layer.rootId)),
   nonOfficial:false,symbol:'§',rootOccurrenceId:occurrenceIds.get(layer.rootId)};
  registerPanel(atlas,panel,{...sourceLayout,boxes,edges,groups:[],kind:'jrc-tree'});
 }
}

function isTableContainer(index,node){
 return node.kind==='group'&&node.parent_id===index.tree.root&&Boolean(node.namespace);
}

/** Viewing rooms are explicitly local, never additional Eurostat classes. */
export const ANIMAL_ATLAS_PANELS=Object.freeze([
 {key:'grazing',families:['aggregate'],labels:{de:'Sammelgruppen & Statistik',en:'Groups & statistics'},shortLabels:{de:'Sammelgruppen',en:'Groups'},symbol:'∈'},
 {key:'bovine',families:['bovine'],labels:{de:'Rinder & Büffel',en:'Bovine animals'},shortLabels:{de:'Rinder',en:'Bovines'},symbol:'◇'},
 {key:'sheep_goat',families:['sheep','goat'],labels:{de:'Schafe & Ziegen',en:'Sheep & goats'},shortLabels:{de:'Schafe & Ziegen',en:'Sheep & goats'},symbol:'◇'},
 {key:'equidae',families:['equidae'],labels:{de:'Einhufer',en:'Equidae'},shortLabels:{de:'Einhufer',en:'Equidae'},symbol:'◇'},
 {key:'swine',families:['swine'],labels:{de:'Schweine',en:'Pigs'},shortLabels:{de:'Schweine',en:'Pigs'},symbol:'◇'},
 {key:'poultry',families:['poultry','birds'],labels:{de:'Geflügel & Vogelkategorien',en:'Poultry & bird categories'},shortLabels:{de:'Geflügel',en:'Poultry'},symbol:'◇'},
 {key:'other',families:['insects','other'],labels:{de:'Weitere Tierkategorien',en:'Other animal categories'},shortLabels:{de:'Weitere Tiere',en:'Other animals'},symbol:'◇'},
]);

export function animalPerspectiveForDefinition(index,id){
 const node=index?.nodes.get(id);if(!node)return null;
 if(ANIMAL_ATLAS_PANELS.some(panel=>panel.key===node.atlas_perspective))return node.atlas_perspective;
 const families=Array.isArray(node.animal_family)?node.animal_family:[node.animal_family];
 return ANIMAL_ATLAS_PANELS.find(panel=>panel.families.some(family=>families.includes(family)))?.key||'other';
}

function buildEurostatAnimals(atlas,metrics){
 const {index}=atlas,graph=index.tree.graph||{},sort=definitionSort(index);
 atlas.sources={...(index.sources||{}),...(index.source?{[index.tree.source]:index.source}:{}),...(graph.sources||{})};
 indexRelations(atlas,graph.relations||[],graph.mappings||[]);
 const definitions=index.tree.nodes.filter(node=>node.kind==='class');
 // Only the published relation table creates branches. Code spelling, animal
 // illustrations, family rooms and age/sex/production facets create no edges.
 const branches=atlas.relations.filter(relation=>BRANCH_TYPES.has(relation.type)
  &&index.nodes.get(relation.from)?.kind==='class'&&index.nodes.get(relation.to)?.kind==='class');
 const childrenByDefinition=new Map();
 for(const relation of branches){
  if(!childrenByDefinition.has(relation.to))childrenByDefinition.set(relation.to,[]);
  childrenByDefinition.get(relation.to).push(relation);
 }
 for(const records of childrenByDefinition.values())records.sort((a,b)=>sort(a.from,b.from)||relationSort(a,b));
 for(const config of ANIMAL_ATLAS_PANELS){
  const eligible=new Set(definitions.filter(node=>animalPerspectiveForDefinition(index,node.id)===config.key).map(node=>node.id));
  if(!eligible.size)continue;
  // Statistical groups may show the same class under a documented member
  // path and in its species room. The qualified class identity stays intact.
  // Groups show their direct documented members; their complete age/sex/
  // production branches remain available in the species rooms. Recursively
  // expanding the all-animals group would duplicate nearly the entire atlas.
  const rootsForRoom=[...eligible];
  for(const id of rootsForRoom)for(const relation of childrenByDefinition.get(id)||[])eligible.add(relation.from);
  const panelId=`eurostat:animals:view:${config.key}`,allOccurrences=[],edges=[],roots=[],parents=new Set(),children=new Map(),covered=new Set();
  for(const relation of branches){
   if(!eligible.has(relation.from)||!eligible.has(relation.to))continue;
   parents.add(relation.from);if(!children.has(relation.to))children.set(relation.to,[]);children.get(relation.to).push(relation);
  }
  function visit(definitionId,parentOccurrenceId,path,ancestry,relation=null){
   if(ancestry.has(definitionId)){atlas.diagnostics.push({kind:'cyclic_branch',id:relation?.id,definitionId,panelId});return;}
   const node=index.nodes.get(definitionId),id=occurrenceId(panelId,definitionId,path);
   const current=registerOccurrence(atlas,{id,definitionId,panelId,parentOccurrenceId,parentOccurrenceIds:parentOccurrenceId?[parentOccurrenceId]:[],
    childOccurrenceIds:[],relationId:relation?.id||null,pathContext:path.at(-1)||null,contextIds:[],
    primaryView:animalPerspectiveForDefinition(index,definitionId)===config.key,sourceContext:'Eurostat animals',
    w:metrics.width,h:Math.max(atlasCardHeight(node,metrics.width),animalModelBay(animalIllustrations(definitionId,index).length).height+20),x:0,y:0,column:ancestry.size,row:0,structuralHeader:false});
   allOccurrences.push(current);covered.add(definitionId);
   if(parentOccurrenceId){
    atlas.occurrences.get(parentOccurrenceId).childOccurrenceIds.push(id);
    edges.push({id:`${id}:edge`,from:parentOccurrenceId,to:id,type:relation.type,kind:relation.type,relationId:relation.id,
     evidence_ids:relation.evidence_ids||[],source_refs:relation.source_refs||[],semanticFrom:relation.from,semanticTo:relation.to,
     context:relation.context,direction:relation.direction||'forward'});
   }else roots.push(id);
   const next=new Set(ancestry);next.add(definitionId);
   for(const child of children.get(definitionId)||[])visit(child.from,id,[...path,child.id],next,child);
  }
  for(const id of [...eligible].filter(id=>!parents.has(id)).sort(sort))visit(id,null,[],new Set());
  for(const id of [...eligible].sort(sort))if(!covered.has(id))visit(id,null,[],new Set());
  const panel={id:panelId,rootId:null,kind:'animal-perspective',scheme:'eurostat_animals',key:config.key,
   labels:config.labels,shortLabels:config.shortLabels,symbol:config.symbol,nonOfficial:true,
   viewNote:{de:'Lokale Ansicht · keine zusätzliche Eurostat-Klasse',en:'Local view · not an additional Eurostat class'},
   contextIds:[index.tree.root],rootOccurrenceId:roots[0]||null,rootOccurrenceIds:roots};
  registerPanel(atlas,panel,layoutAtlasForest(allOccurrences,edges,roots,metrics,index));
 }
}

function buildCAPRI(atlas,metrics){
 const {index}=atlas,graph=index.tree.graph||{};
 atlas.sources={...(index.source?{[index.tree.source]:index.source}:{}),...(graph.sources||{})};
 indexRelations(atlas,graph.relations||[],graph.mappings||[]);
 const compareDefinition=definitionSort(index),primary=new Map(),eligibleByPanel=new Map();
 for(const config of PANELS)eligibleByPanel.set(config.key,new Set());
 // Source table containers are navigational context, not new fachliche roots.
 const containers=[];
 for(const node of index.tree.nodes){
  if(node.kind==='root')continue;
  if(isTableContainer(index,node)){containers.push(node);continue;}
  const key=capriPerspectiveForDefinition(index,node.id);primary.set(node.id,key);
  eligibleByPanel.get(key).add(node.id);
 }
 const branches=atlas.relations.filter(relation=>BRANCH_TYPES.has(relation.type));
 const childrenByDefinition=new Map();
 for(const relation of branches){
  if(!childrenByDefinition.has(relation.to))childrenByDefinition.set(relation.to,[]);
  childrenByDefinition.get(relation.to).push(relation);
 }
 for(const relations of childrenByDefinition.values())relations.sort((a,b)=>compareDefinition(a.from,b.from)||relationSort(a,b));
 // If a definition is a member in a different view, project the same identity
 // there too. This closure follows documented edges, never spelling or labels.
 for(const eligible of eligibleByPanel.values()){
  const queue=[...eligible];
  for(let i=0;i<queue.length;i++){
   for(const relation of childrenByDefinition.get(queue[i])||[]){
    if(eligible.has(relation.from)||isTableContainer(index,index.nodes.get(relation.from)))continue;
    eligible.add(relation.from);queue.push(relation.from);
   }
  }
 }
 for(const config of PANELS){
  const eligible=eligibleByPanel.get(config.key);if(!eligible.size)continue;
  const panelId=`capri:view:${config.key}`,allOccurrences=[],localEdges=[],roots=[];
  const localRelations=branches.filter(relation=>eligible.has(relation.from)&&eligible.has(relation.to));
  const parents=new Map(),children=new Map();
  for(const relation of localRelations){
   if(!parents.has(relation.from))parents.set(relation.from,[]);parents.get(relation.from).push(relation);
   if(!children.has(relation.to))children.set(relation.to,[]);children.get(relation.to).push(relation);
  }
  for(const relations of children.values())relations.sort((a,b)=>compareDefinition(a.from,b.from)||relationSort(a,b));
  const covered=new Set();
  function visit(definitionId,parentOccurrenceId,path,ancestry,relation=null){
   if(ancestry.has(definitionId)){
    atlas.diagnostics.push({kind:'cyclic_branch',id:relation?.id,definitionId,panelId});return null;
   }
   const node=index.nodes.get(definitionId),id=occurrenceId(panelId,definitionId,path);
   const current=registerOccurrence(atlas,{id,definitionId,panelId,parentOccurrenceId,
    parentOccurrenceIds:parentOccurrenceId?[parentOccurrenceId]:[],childOccurrenceIds:[],relationId:relation?.id||null,
    pathContext:path.at(-1)||null,contextIds:[],primaryView:primary.get(definitionId)===config.key,
    sourceContext:node.namespace||index.nodes.get(node.parent_id)?.namespace||null,
    w:metrics.width,h:atlasCardHeight(node,metrics.width),x:0,y:0,column:ancestry.size,row:0,
    structuralHeader:false});
   allOccurrences.push(current);covered.add(definitionId);
   if(parentOccurrenceId){
    atlas.occurrences.get(parentOccurrenceId).childOccurrenceIds.push(id);
    localEdges.push({id:`${id}:edge`,from:parentOccurrenceId,to:id,type:relation.type,kind:relation.type,
     relationId:relation.id,source_refs:relation.source_refs||[],semanticFrom:relation.from,semanticTo:relation.to,
     context:relation.context,direction:relation.direction||'none'});
   }else roots.push(id);
   const nextAncestry=new Set(ancestry);nextAncestry.add(definitionId);
   // Parallel evidence for the same pair remains available in relations. One
   // occurrence per relation context intentionally retains distinct group paths.
   for(const childRelation of children.get(definitionId)||[]){
    visit(childRelation.from,id,[...path,childRelation.id],nextAncestry,childRelation);
   }
   return current;
  }
  const rootDefinitions=[...eligible].filter(id=>!parents.has(id)).sort(compareDefinition);
  for(const id of rootDefinitions)visit(id,null,[],new Set());
  // Imported cyclic components remain visible, with a diagnostic, without
  // allowing malformed data to recurse indefinitely or hide whole classes.
  for(const id of [...eligible].sort(compareDefinition))if(!covered.has(id))visit(id,null,[],new Set());
  const panel={id:panelId,rootId:null,kind:'capri-perspective',scheme:'capri',key:config.key,
   labels:config.labels,shortLabels:config.shortLabels,symbol:config.symbol,nonOfficial:true,
   viewNote:{de:'Redaktionelle Perspektive · keine zusätzliche CAPRI-Klasse',en:'Editorial view · not an additional CAPRI class'},
   contextIds:[index.tree.root,...containers.filter(node=>capriPerspectiveForDefinition(index,node.id)===config.key).map(node=>node.id)],
   rootOccurrenceId:roots[0]||null,rootOccurrenceIds:roots};
  const layout=layoutAtlasForest(allOccurrences,localEdges,roots,metrics,index);
  registerPanel(atlas,panel,layout);
 }
 // Table headings can cover several semantic views (e.g. Table 5). Resolve
 // them through their real source descendants, without adding visible edges.
 for(const container of containers){
  const panels=new Set();
  for(const node of index.tree.nodes){
   let parent=node.parent_id,seen=new Set();
   while(index.nodes.has(parent)&&!seen.has(parent)){
    if(parent===container.id){
     for(const id of atlas.definitionOccurrences.get(node.id)||[])panels.add(atlas.occurrences.get(id).panelId);
     break;
    }
    seen.add(parent);parent=index.nodes.get(parent).parent_id;
   }
  }
  atlas.contextPanels.set(container.id,[...panels]);
 }
}

/**
 * Pack documented trees as independent branch rooms. Every branch follows a
 * real typed relation. Unrelated definitions stay independent, in staggered
 * source lanes, with no fabricated hub or subclass connector.
 */
export function layoutAtlasForest(occurrences,edges,rootIds,{width=320,gapX=88,gapY=26,padding=48}={},index=null){
 const boxes=new Map(occurrences.map(value=>[value.id,value])),rooms=[],sizes=new Map();
 function measure(id){
  const box=boxes.get(id),children=box.childOccurrenceIds.map(child=>boxes.get(child)).filter(Boolean);
  const span=children.reduce((sum,child)=>sum+measure(child.id).h,0)+Math.max(0,children.length-1)*gapY;
  const subtree={h:Math.max(box.h,span),span,w:box.w+(children.length?gapX+Math.max(...children.map(child=>sizes.get(child.id).w)):0)};
  // A large documented membership star opens into two/three short fans.
  // Every member is still attached to the same real group, never to a new
  // invented parent. Deeper aggregate trees retain their ordinary columns.
  if(children.length>=9&&children.every(child=>!child.childOccurrenceIds.length)){
   const columns=Math.min(3,Math.ceil(Math.sqrt(children.length/6))),laneHeights=Array(columns).fill(0);
   children.forEach((child,i)=>{laneHeights[i%columns]+=child.h+gapY;});
   for(let i=0;i<columns;i++)laneHeights[i]-=gapY;
   Object.assign(subtree,{fanColumns:columns,fanLaneHeights:laneHeights,
    h:Math.max(box.h,...laneHeights),w:box.w+gapX+columns*width+(columns-1)*gapX});
  }
  sizes.set(id,subtree);return subtree;
 }
 function place(id,left,top,depth,roomId){
  const box=boxes.get(id),size=sizes.get(id);
  box.x=left;box.y=top+(size.h-box.h)/2;box.column=depth;box.groupId=roomId;
  if(size.fanColumns){
   const tops=size.fanLaneHeights.map(height=>top+(size.h-height)/2);
   box.fanRoot=true;
   box.childOccurrenceIds.forEach((childId,i)=>{
    const lane=i%size.fanColumns;
    place(childId,left+box.w+gapX+lane*(width+gapX),tops[lane],depth+1,roomId);
    boxes.get(childId).branchLane=lane;tops[lane]+=sizes.get(childId).h+gapY;
   });
   return;
  }
  let y=top+(size.h-size.span)/2;
  for(const childId of box.childOccurrenceIds){place(childId,left+box.w+gapX,y,depth+1,roomId);y+=sizes.get(childId).h+gapY;}
 }
 const trees=[],looseBySource=new Map();
 for(const id of rootIds){
  const box=boxes.get(id),size=measure(id);
  if(box.childOccurrenceIds.length)trees.push({id,size});
  else{
   const node=index?.nodes.get(box.definitionId),source=node?.namespace||box.sourceContext||'definitions';
   if(!looseBySource.has(source))looseBySource.set(source,[]);
   looseBySource.get(source).push(id);
  }
 }
 // Two unequal shelves give the independent semantic roots room to branch.
 // Their packing order uses source order, never labels or active selection.
 const roomGap=gapY*3,treeColumnCount=trees.length>=6?3:trees.length>2?2:1;
 const occupied=Array(treeColumnCount).fill(0);
 for(const tree of trees){
  const column=occupied.indexOf(Math.min(...occupied));tree.packingColumn=column;
  occupied[column]+=tree.size.h+roomGap;
 }
 const columnWidths=Array.from({length:treeColumnCount},(_,column)=>Math.max(width,...trees.filter(tree=>tree.packingColumn===column).map(tree=>tree.size.w)));
 const columnTops=Array(treeColumnCount).fill(padding),columnLefts=[];let left=padding;
 for(const w of columnWidths){columnLefts.push(left);left+=w+gapX*1.5;}
 trees.forEach(tree=>{
  const column=tree.packingColumn,top=columnTops[column],x=columnLefts[column];
  place(tree.id,x,top,0,tree.id);
  const ids=[];function collect(id){ids.push(id);for(const child of boxes.get(id).childOccurrenceIds)collect(child);}collect(tree.id);
  rooms.push({id:tree.id,rootOccurrenceId:tree.id,x:x-14,y:top-14,w:tree.size.w+28,h:tree.size.h+28,
   nodeIds:ids.map(id=>boxes.get(id).definitionId),occurrenceIds:ids,
   kind:'documented-branch',nonOfficial:true});
  columnTops[column]=top+tree.size.h+roomGap;
 });
 // A bare source list has no evidenced inner hierarchy. It is explicitly
 // labelled as such; the three offset reading lanes carry no semantic edges.
 let looseTop=Math.max(padding,...columnTops)+(trees.length?roomGap:0);
 for(const [source,ids] of looseBySource){
  const columns=Math.min(3,Math.max(1,Math.ceil(Math.sqrt(ids.length/2)))),tops=Array(columns).fill(looseTop+42),starts=[];
  for(let column=0;column<columns;column++){starts.push(padding+column*(width+gapX*.7));tops[column]+=column*12;}
  const groupId=`loose:${source}:${rootIds[0]||'empty'}`;
  ids.forEach((id,i)=>{
   const box=boxes.get(id),column=i%columns;
   box.x=starts[column];box.y=tops[column];box.column=column;box.row=Math.floor(i/columns);box.groupId=groupId;
   tops[column]+=box.h+gapY;
  });
  const bottom=Math.max(...tops)-gapY;
  rooms.push({id:groupId,x:padding-14,y:looseTop-8,w:columns*width+(columns-1)*gapX*.7+28,h:bottom-looseTop+22,
   nodeIds:ids.map(id=>boxes.get(id).definitionId),occurrenceIds:ids,kind:'independent-definitions',nonOfficial:true,sourceContext:source,
   labels:{de:'Weitere Definitionen · keine Beziehung aus der Anordnung ableiten',en:'Further definitions · arrangement does not imply a relationship'}});
  looseTop=bottom+roomGap+42;
 }
 const resultWidth=Math.max(padding,...[...boxes.values()].map(box=>box.x+box.w),...rooms.map(room=>room.x+room.w))+padding;
 const resultHeight=Math.max(padding,...[...boxes.values()].map(box=>box.y+box.h),...rooms.map(room=>room.y+room.h))+padding;
 const byColumn=new Map();
 for(const box of boxes.values()){
  if(!byColumn.has(box.column))byColumn.set(box.column,[]);byColumn.get(box.column).push(box);
 }
 for(const values of byColumn.values())values.sort((a,b)=>a.y-b.y||a.x-b.x||compare(a.id,b.id)).forEach((box,row)=>box.row=row);
 return {kind:'capri-forest',boxes,edges,groups:rooms,width:resultWidth,height:resultHeight,
  bounds:{x:0,y:0,w:resultWidth,h:resultHeight}};
}

/** Resolve exact identity first, then a requested occurrence/view. */
export function occurrenceForDefinition(atlas,id,preferredPanel=null,preferredOccurrence=null){
 const panelId=typeof preferredPanel==='object'?preferredPanel?.id:preferredPanel;
 const preferredId=typeof preferredOccurrence==='object'?preferredOccurrence?.id:preferredOccurrence;
 const explicit=atlas?.occurrences.get(preferredId||id);
 if(explicit&&(explicit.definitionId===id||explicit.id===id))return explicit;
 const candidates=(atlas?.definitionOccurrences.get(id)||[]).map(oid=>atlas.occurrences.get(oid));
 if(candidates.length)return candidates.find(value=>value.panelId===panelId)
  ||candidates.find(value=>value.primaryView)||candidates[0];
 if(!atlas?.index?.nodes.has(id))return null;
 // Structural source headings/root resolve to a nearby real occurrence, while
 // the source definition can remain selected in the ordinary detail pane.
 const panels=atlas.contextPanels.get(id)||[];
 const panel=atlas.panelsById.get(panels.includes(panelId)?panelId:panels[0]);
 return panel?atlas.occurrences.get(panel.rootOccurrenceId)||null:null;
}

/**
 * Resolve an evidence record to its actual visible path. A group→member action
 * must select the member occurrence under THAT group, even if its definition
 * also occurs earlier under another group in the same perspective.
 * Returned order follows semantic from/to (or the intact mapping participants).
 */
export function relationOccurrences(atlas,relation,{selectedOccurrenceId=null,preferredPanelId=null}={}){
 if(typeof relation==='string')relation=atlas?.relationsById.get(relation);
 if(!relation)return [];
 const current=atlas?.occurrences.get(selectedOccurrenceId);
 const pairs=atlas?.relationOccurrencePairs.get(relation.id)||[];
 if(pairs.length){
  const pair=pairs.find(value=>value.from===current?.id||value.to===current?.id)
   ||pairs.find(value=>value.panelId===(preferredPanelId||current?.panelId))||pairs[0];
  return [atlas.occurrences.get(pair.from),atlas.occurrences.get(pair.to)].filter(Boolean);
 }
 return atlasRelationParticipants(relation).map(id=>occurrenceForDefinition(atlas,id,
  id===current?.definitionId?current.panelId:preferredPanelId,
  id===current?.definitionId?current.id:null)).filter(Boolean);
}

/** The single path belonging to this occurrence, root to selected class. */
export function pathForOccurrence(atlas,id){
 let current=atlas?.occurrences.get(typeof id==='object'?id.id:id);const result=[],seen=new Set();
 while(current&&!seen.has(current.id)){
  seen.add(current.id);result.push(current);current=atlas.occurrences.get(current.parentOccurrenceId);
 }
 return result.reverse();
}

/** All documented parent choices of this identity, with their view/path. */
export function parentOptionsForOccurrence(atlas,id){
 const current=atlas?.occurrences.get(typeof id==='object'?id.id:id);if(!current)return [];
 const seen=new Set(),options=[];
 for(const oid of atlas.definitionOccurrences.get(current.definitionId)||[]){
  const occurrence=atlas.occurrences.get(oid),parent=atlas.occurrences.get(occurrence.parentOccurrenceId);
  if(!parent||seen.has(parent.id))continue;
  seen.add(parent.id);options.push({occurrenceId:parent.id,definitionId:parent.definitionId,panelId:parent.panelId,
   viaOccurrenceId:occurrence.id,relationId:occurrence.relationId,current:occurrence.id===current.id,
   path:pathForOccurrence(atlas,parent.id).map(value=>value.id)});
 }
 return options.sort((a,b)=>Number(b.current)-Number(a.current));
}

/**
 * Arrow navigation follows the current occurrence path. Parent alternatives
 * are returned explicitly for a labelled UI chooser; no arbitrary reparenting.
 */
export function navigateAtlas(atlas,id,key,{parentOccurrenceId=null}={}){
 const current=atlas?.occurrences.get(id)||occurrenceForDefinition(atlas,id);
 if(!current)return {occurrenceId:null,parentOptions:[]};
 const layout=atlas.layouts.get(current.panelId),boxes=layout.boxes;
 const direction={ArrowUp:'up',ArrowDown:'down',ArrowLeft:'left',ArrowRight:'right'}[key]||key;
 const result={occurrenceId:current.id,parentOptions:[]};
 const centerY=box=>box.y+box.h/2,centerX=box=>box.x+box.w/2;
 const nearest=(values,score)=>values.reduce((best,value)=>!best||score(value)<score(best)?value:best,null);
 if(direction==='Home')return {...result,occurrenceId:pathForOccurrence(atlas,current.id)[0]?.id||current.id};
 if(direction==='left'){
  const parentOptions=parentOptionsForOccurrence(atlas,current.id);
  const requested=parentOptions.find(option=>option.occurrenceId===parentOccurrenceId);
  return {occurrenceId:requested?.occurrenceId||current.parentOccurrenceId||current.id,parentOptions,
   pathOccurrenceId:requested?.viaOccurrenceId||current.id};
 }
 if(direction==='right'){
  const children=current.childOccurrenceIds.map(child=>boxes.get(child)).filter(Boolean);
  return {...result,occurrenceId:nearest(children,box=>Math.abs(centerY(box)-centerY(current)))?.id||current.id};
 }
 if(!['up','down'].includes(direction))return result;
 if(layout.kind==='capri-forest'){
  // A graph can fan siblings across several visual lanes and repeat a class
  // in another membership path. The source/path preorder is the accessible
  // reading order; purely geometric neighbours could strand entire branches.
  const order=atlas.panelsById.get(current.panelId).occurrenceIds,position=order.indexOf(current.id);
  const target=Math.max(0,Math.min(order.length-1,position+(direction==='down'?1:-1)));
  return {...result,occurrenceId:order[target]||current.id};
 }
 const sign=direction==='down'?1:-1;
 const candidates=[...boxes.values()].filter(box=>box.id!==current.id&&(centerY(box)-centerY(current))*sign>1);
 const column=candidates.filter(box=>Math.abs(centerX(box)-centerX(current))<1);
 const next=nearest(column,box=>Math.abs(centerY(box)-centerY(current)))
  ||nearest(candidates,box=>Math.abs(centerY(box)-centerY(current))+Math.abs(centerX(box)-centerX(current))*3);
 return {...result,occurrenceId:next?.id||current.id};
}

/** Evidence involving the exact qualified definition, including whole rows. */
export function relatedRelations(atlas,definitionId){
 return atlas?.relationsByDefinition.get(definitionId)||[];
}

/** Readable grammar shared by relationship labels and accessible controls. */
export function atlasRelationText(relation,language='de'){
 const english=language==='en',type=relation?.type;
 const messages={
  subclass_of:['ist Unterkategorie dieser Klasse','is a subcategory of this class'],
  subclass:['ist Unterkategorie dieser Klasse','is a subcategory of this class'],
  member_of:['ist Mitglied dieser Gruppe','is a member of this group'],
  component_of:['ist Bestandteil dieses Aggregats','is a component of this aggregate'],
  overlaps:['überschneidet sich mit dieser anders definierten Kategorie','overlaps with this differently defined category'],
  reporting_unit_of:['ist ein eigenes Zählobjekt zu dieser Tierklasse','is a separate reporting unit for this animal class'],
  mapped_to:['wird dieser Kategorie zugeordnet','is mapped to this category'],
  mapping:['ist Teil dieser dokumentierten Zuordnungszeile; alle Spalten gehören zum Kontext','participates in this documented mapping row; all columns belong to its context'],
  same_code:['verwendet dasselbe Kürzel; Bedeutung separat prüfen','uses the same code; check the meaning separately'],
  produces:['erzeugt dieses dokumentierte Erzeugnis','produces this documented product'],
  uses:['verwendet diese dokumentierte Vorleistung','uses this documented input'],
  section:['gehört zu diesem Quellabschnitt','belongs to this source section'],
  editorial_group:['ist unter diesem ungeprüften Zwischenknoten eingeordnet','is organised under this unverified intermediate node'],
  organisation:['ist hier als Quellenkontext angeordnet','is arranged here as source context'],
 };
 return (messages[type]||['steht in dieser dokumentierten Beziehung','has this documented relationship'])[english?1:0];
}
