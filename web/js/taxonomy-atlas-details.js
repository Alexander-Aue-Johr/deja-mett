/** Source explanations are independent of scene geometry and camera state. */
import {escapeHTML as h} from './model.js';
import {safeSourceURL} from './taxonomy-model.js';

export const RELATION_GRAMMAR = Object.freeze({
 subclass_of: {symbol:'↳',label:'Unterkategorie',forward:'ist eine Unterkategorie von',reverse:'hat die Unterkategorie'},
 member_of: {symbol:'∈',label:'Mitgliedschaft',forward:'ist Mitglied dieser Gruppe',reverse:'enthält dieses dokumentierte Mitglied'},
 component_of: {symbol:'Σ',label:'Aggregation',forward:'ist Bestandteil dieses Aggregats',reverse:'setzt sich unter anderem aus diesem Bestandteil zusammen'},
 overlaps: {symbol:'∩',label:'Überschneidung',forward:'überschneidet sich mit dieser anders definierten Kategorie',reverse:'überschneidet sich mit dieser anders definierten Kategorie'},
 reporting_unit_of: {symbol:'#',label:'Zählobjekt',forward:'ist ein eigenes Zählobjekt zu dieser Tierklasse',reverse:'hat dieses gesonderte Zählobjekt'},
 mapping: {symbol:'⇢',label:'Zuordnung',forward:'wird im angegebenen Quellenkontext zugeordnet',reverse:'erhält diese dokumentierte Zuordnung'},
 mapped_to: {symbol:'⇢',label:'Zuordnung',forward:'wird dieser Kategorie zugeordnet',reverse:'erhält diese dokumentierte Zuordnung'},
 produces: {symbol:'→',label:'Erzeugnis',forward:'erzeugt im beschriebenen Modellkontext',reverse:'wird im beschriebenen Modellkontext erzeugt durch'},
 uses: {symbol:'↦',label:'Input',forward:'verwendet im beschriebenen Modellkontext',reverse:'wird im beschriebenen Modellkontext verwendet von'},
 same_code: {symbol:'≋',label:'Gleiches Kürzel',forward:'verwendet dasselbe Kürzel; Bedeutung separat prüfen',reverse:'verwendet dasselbe Kürzel; Bedeutung separat prüfen'},
 equivalent: {symbol:'≡',label:'Belegte Gleichwertigkeit',forward:'ist in diesem Quellenkontext gleichwertig mit',reverse:'ist in diesem Quellenkontext gleichwertig mit'},
});

export function relationExplanation(relation,selectedId){
 const grammar=RELATION_GRAMMAR[relation.type]||{symbol:'·',label:relation.type,forward:'hat diese dokumentierte Beziehung zu',reverse:'steht in dieser dokumentierten Beziehung zu'};
 const forward=relation.from===selectedId;
 return {...grammar,text:forward?grammar.forward:grammar.reverse,targetId:forward?relation.to:relation.from,forward};
}

export function sourceRecords(graph,refs=[]){
 return refs.map(ref=>typeof ref==='string'?graph?.sources?.[ref]:ref?.source_id?graph?.sources?.[ref.source_id]||null:ref).filter(Boolean);
}

const CONTEXT_LABELS={
 CAPRI_REGIO_areas_production_herds:'CAPRI ↔ REGIO · Flächen, Produktion und Tierbestände',
 coco_activity_to_landuse:'COCO · Verbindung von Produktionsaktivitäten und Landnutzung',
 cattle_herd_flow:'Rinderbestände · Zu- und Abgänge im Herdenmodell',
 production_activity_output:'Erzeugnisse einer Produktionsaktivität',
 database_item_groups:'Dokumentierte Gruppen der Datenbankpositionen',
 supply_activity_groups:'Dokumentierte Gruppen der Produktionsaktivitäten',
 LandUseARTO_partition:'Sich ausschließende Flächenbestandteile des Aggregats ARTO',
 activity_sets:'Dokumentierte Aktivitätsmengen',
};
const plainContext=value=>typeof value==='string'?(CONTEXT_LABELS[value]||value):value?.label||value?.title||value?.description||'';

export function sourceEvidenceHTML(graph,record){
 const sources=sourceRecords(graph,record.source_refs),context=plainContext(record.context);
 const evidenceIds=[...new Set([...(record.evidence_ids||[]),...(record.source_refs||[]).filter(ref=>typeof ref==='object'&&ref.evidence_id).map(ref=>ref.evidence_id)])];
 const evidence=evidenceIds.map(id=>Array.isArray(graph?.evidence)?graph.evidence.find(item=>item.id===id):graph?.evidence?.[id]).filter(Boolean);
 const origin=record.origin==='official_diagram_transcription'?'Aus einem offiziellen Diagramm übernommen':record.origin==='local_definition_interpretation'?'Lokal aus der offiziellen Definition abgeleitet':null;
 return `<details class="atlas-source-evidence"><summary>Quellenbeleg${sources.length>1?' · '+sources.length:''}</summary>${origin?`<p class="atlas-relation-origin">${h(origin)}</p>`:''}${context?`<p>${h(context)}</p>`:''}${evidence.map(item=>{
  let url=safeSourceURL(item.url);if(url&&item.pages_physical?.length&&url.includes('.pdf'))url+='#page='+item.pages_physical[0];
  return `<div class="atlas-source-record">${url?`<a href="${h(url)}" target="_blank" rel="noopener noreferrer">${h(item.locator||item.id)} ↗</a>`:`<strong>${h(item.locator||item.id)}</strong>`}${item.excerpt?`<p>${h(item.excerpt)}</p>`:''}${item.qualification?`<p class="tax-warning">${h(item.qualification)}</p>`:''}${item.pages_physical?.length?`<small>Physische PDF-Seiten: ${h(item.pages_physical.join(', '))}</small>`:''}${item.review_status?'<small>Quellenprüfung durch Assistenz · keine menschliche Freigabe</small>':''}</div>`;
 }).join('')}${sources.map(source=>{
  const url=safeSourceURL(source.url),local=source.local_url||source.local_path||source.local_asset||source.local_file;
  const localURL=typeof local==='string'&&/^assets\/taxonomy-sources\/[\w./-]+(?:#[\w:-]+)?$/.test(local)&&!local.includes('..')?local:null;
  return `<div class="atlas-source-record">${url?`<a href="${h(url)}" target="_blank" rel="noopener noreferrer">${h(source.title||source.id||'Originalquelle')} ↗</a>`:`<strong>${h(source.title||source.id||'Originalquelle')}</strong>`}${source.locator?`<span>${h(plainContext(source.locator)||String(source.locator))}</span>`:''}${source.source_last_modified||source.document_version||source.revision?`<small>Dokumentationsstand: ${h(source.source_last_modified||source.document_version||source.revision)}</small>`:''}${source.retrieved?`<small>Geprüft: ${h(source.retrieved)}</small>`:''}${source.excerpt?`<p lang="en">${h(source.excerpt)}</p>`:''}${localURL?`<a href="${h(localURL)}" target="_blank" rel="noopener noreferrer">Lokaler Quellenbeleg ↗</a>`:''}</div>`;
 }).join('')}${record.source_locator?`<p><strong>Konkrete Fundstelle:</strong> ${h(record.source_locator)}</p>`:''}${record.note?`<p class="tax-warning">${h(plainContext(record.note)||String(record.note))}</p>`:''}${record.uncertainty?`<p class="tax-warning">${h(plainContext(record.uncertainty)||String(record.uncertainty))}</p>`:''}</details>`;
}

/** A mapping row remains an n-ary record, including empty original columns. */
export function mappingParticipants(mapping){
 return (mapping.participants||[]).map((participant,index)=>({...participant,position:index,definitionId:participant.definition_id||participant.definitionId}));
}

export function mappingHTML(mapping,{index,label,selectedId,graph,interactive=true}={}){
 const participants=mappingParticipants(mapping);
 const contents=participants.map(participant=>{
  const node=index.nodes.get(participant.definitionId);
  const caption=node?`${node.code} · ${label(node)}`:participant.code||participant.definitionId||'Nicht aufgelöster Quellcode';
  const role=({source_activity:'SPEL-Aktivität',target_statistic:'REGIO-Zielkategorie'}[participant.role])||participant.role||'Quellspalte';
  return `<li><span class="atlas-mapping-role">${h(role)}${participant.column!=null?' · Originalspalte '+h(Number(participant.column)+1):''}</span>${node&&interactive?`<button type="button" data-tax-follow="${h(node.id)}" data-tax-relation="${h(mapping.id)}" ${node.id===selectedId?'aria-current="true"':''}>${h(caption)}</button>`:`<span>${h(caption)}</span>`}${node?.namespace?`<code>${h(node.namespace)}</code>`:''}</li>`;
 }).join('');
 const targets=participants.filter(p=>p.definitionId!==selectedId&&index.nodes.has(p.definitionId));
 const row=mapping.row?.regio_columns;
 const rowHTML=Array.isArray(row)?`<details class="atlas-original-row"><summary>Originalzeile · alle Spalten</summary><table><thead><tr><th>SPEL</th>${row.map((_,i)=>`<th>REGIO ${i+1}</th>`).join('')}</tr></thead><tbody><tr><td>${h(mapping.row.spel_code)}</td>${row.map(code=>`<td>${code?h(code):'<span aria-label="Leere Quellzelle">—</span>'}</td>`).join('')}</tr></tbody></table>${mapping.row.description?`<p lang="en">${h(mapping.row.description)}</p>`:''}${mapping.unresolved_participants?.length?`<p class="tax-warning">Nicht aufgelöste Quellcodes: ${h(mapping.unresolved_participants.map(p=>p.code||p.original_code||p).join(', '))}. Die Schreibweise bleibt erhalten.</p>`:''}</details>`:'';
 return `<article class="atlas-relation atlas-mapping"><div class="atlas-relation-heading"><span class="atlas-type-symbol">⇢</span><strong>Dokumentierte Zuordnung</strong></div><p>${h(plainContext(mapping.context)||'Gemeinsamer Kontext der Originalzeile')}</p><ol class="atlas-mapping-participants">${contents}</ol><small>Die Spalten gehören zu einer gemeinsamen Zuordnung. Sie bilden keine Eltern-Kind-Kette.</small>${rowHTML}${interactive&&targets.length?`<button type="button" class="atlas-compare-action" data-tax-compare="${h(targets[0].definitionId)}" data-tax-relation="${h(mapping.id)}">Perspektiven vergleichen ↗</button>`:''}${sourceEvidenceHTML(graph,mapping)}</article>`;
}

export function capriRelationsHTML(index,selectedId,{label,interactive=true}={}){
 const storedGraph=index.tree.graph;if(!storedGraph)return '';
 const graph=storedGraph.sources?storedGraph:{...storedGraph,sources:index.sources||{}};
 const relations=(graph.relations||[]).filter(r=>r.type!=='same_code'&&(r.from===selectedId||r.to===selectedId));
 const mappings=(graph.mappings||[]).filter(m=>mappingParticipants(m).some(p=>p.definitionId===selectedId));
 if(!relations.length&&!mappings.length)return '<p class="atlas-empty-relations">Für diese Definition ist im eingebundenen Quellenstand keine zusätzliche fachliche Beziehung belegt.</p>';
 const relationHTML=relations.map(relation=>{
  const explanation=relationExplanation(relation,selectedId),target=index.nodes.get(explanation.targetId);
  if(!target)return '';
  const caption=`${target.code||''} · ${label(target)}`;
  return `<article class="atlas-relation" data-relation-type="${h(relation.type)}"><div class="atlas-relation-heading"><span class="atlas-type-symbol">${h(explanation.symbol)}</span><strong>${h(explanation.label)}</strong></div><p>${h(explanation.text)}</p>${interactive?`<button type="button" class="atlas-relation-target" data-tax-follow="${h(target.id)}" data-tax-relation="${h(relation.id)}">${h(caption)} <span aria-hidden="true">↗</span></button>`:`<strong>${h(caption)}</strong>`}${target.namespace?`<code class="atlas-context-id">${h(target.namespace)}</code>`:''}${interactive?`<button type="button" class="atlas-compare-action" data-tax-compare="${h(target.id)}" data-tax-relation="${h(relation.id)}">Zusammen ansehen</button>`:''}${sourceEvidenceHTML(graph,relation)}</article>`;
 }).join('');
 return `<div class="atlas-relations-list">${relationHTML}${mappings.map(mapping=>mappingHTML(mapping,{index,label,selectedId,graph,interactive})).join('')}</div>`;
}
