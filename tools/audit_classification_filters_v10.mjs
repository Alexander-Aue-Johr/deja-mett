#!/usr/bin/env node
/** Inventory every available code with the actual shared query engine.
 * Read-only for canonical data. Run after the V10 data/assertion generation.
 */
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import * as M from '../web/js/model.js';

const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const read=rel=>JSON.parse(fs.readFileSync(path.join(root,rel),'utf8'));
const sha=rel=>crypto.createHash('sha256').update(fs.readFileSync(path.join(root,rel))).digest('hex');
const input=read('web/data/catalog.json');
for(const key of ['requirements','vocabularies','classification_assertions','classification_filter_policy'])input[key]=read('data/'+key+'.json');
input.measures=fs.readdirSync(path.join(root,'data/measures')).filter(name=>name.endsWith('.json')).sort().map(name=>read('data/measures/'+name));
const catalogue=M.prepareCatalogue(input),live=catalogue.measures.filter(m=>!['placeholder','external'].includes(m.status));
const before=read('docs/audit_v10/classification_filter_inventory_before.json');
const former=new Map(before.map(row=>[row.scheme+'|'+row.id,row]));
const ids=rows=>rows.map(row=>row.id).sort();
const errors=[],categories=[];

for(const {id:scheme,label:schemeLabel}of M.CLASSIFICATION_SCHEMES){
  for(const def of catalogue.vocabularies[scheme]||[]){
    const state={[scheme]:def.id},base=M.filterMeasures(live,state),baseIds=ids(base);
    const direct=M.filterMeasures(live,{...state,classHierarchy:{jrc:'direct'}});
    const policy=input.classification_filter_policy.categories.find(row=>row.scheme===scheme&&row.class_id===def.id);
    if(!policy)errors.push('Missing category policy: '+scheme+' '+def.id);
    const groups=M.classificationFacetOptions(live,state,scheme),covered=new Set(),narrowing=[];
    const facets=groups.map(group=>({...group,options:group.options.map(option=>{
      const selected={...state,classFacets:{[scheme]:{[group.key]:[option.value]}}};
      const selectedRows=M.filterMeasures(live,selected),selectedIds=ids(selectedRows);
      if(option.count!==selectedRows.length)errors.push('Option count mismatch: '+scheme+' '+def.code+' '+group.key+' '+option.value);
      if(!selectedRows.length)errors.push('Empty inactive choice: '+scheme+' '+def.code+' '+group.key+' '+option.value);
      for(const id of selectedIds)covered.add(id);
      if(selectedRows.length>0&&selectedRows.length<=10)narrowing.push({facets:{[group.key]:[option.value]},labels:[group.label+': '+option.label],count:selectedRows.length,measure_ids:selectedIds});
      return {...option,measure_ids:selectedIds};
    })}));
    // A two-field path is useful where no single field reaches a small group.
    // Counts and choices come back from the engine after the first selection.
    if(base.length>10&&!narrowing.length)for(const group of facets){
      for(const option of group.options){
        const current={[group.key]:[option.value]},refined={...state,classFacets:{[scheme]:current}};
        for(const next of M.classificationFacetOptions(live,refined,scheme)){
          if(next.key===group.key||next.retained)continue;
          for(const choice of next.options){
            if(!choice.count||choice.count>10)continue;
            const selection={...current,[next.key]:[choice.value]},rows=M.filterMeasures(live,{...state,classFacets:{[scheme]:selection}});
            if(!rows.length||rows.length>10)continue;
            narrowing.push({facets:selection,labels:[group.label+': '+option.label,next.label+': '+choice.label],count:rows.length,measure_ids:ids(rows)});
          }
        }
      }
    }
    const previous=former.get(scheme+'|'+def.id);
    const uncovered=baseIds.filter(id=>!covered.has(id));
    const outcome=base.length<=10?'small_category':facets.length?'reviewed_facets':'no_suitable_structured_difference';
    categories.push({scheme,scheme_label:schemeLabel,class_id:def.id,code:def.code,label:def.label,
      before_direct_count:previous?.count??null,direct_count:direct.length,count:base.length,measure_ids:baseIds,direct_measure_ids:ids(direct),
      hierarchy:M.classificationHierarchyOptions(live,state,scheme),policy:policy||null,outcome,facets,
      narrowing_examples:narrowing.sort((a,b)=>b.count-a.count||a.labels.join('|').localeCompare(b.labels.join('|'),'de')).slice(0,5),
      facet_coverage:{measure_count:covered.size,uncovered_measure_ids:uncovered,
        note:'Uncovered means no offered structured category facet on its matching evidence; it does not mean the category assignment is wrong. General filters and source details remain available.'},
      explanation:base.length<=10?'Höchstens zehn Treffer; keine neuen Unterfilter. Der Hierarchieschalter und aktive gespeicherte Einschränkungen bleiben bedienbar.':
        facets.length?'Die angebotenen Facetten sind fachlich geprüft und enthalten ausschließlich vorhandene, im passenden Belegzusammenhang auswählbare Werte.':
        'Mehr als zehn Treffer, aber im erfassten Bestand keine zusätzliche geeignete, unterscheidende Kategorieeigenschaft. Eine fehlende Detailerfassung wird nicht als fachlicher Unterschied ausgegeben.',
    });
  }
}
const sources=['data/requirements.json','data/classification_assertions.json','data/classification_filter_policy.json','data/vocabularies.json','web/js/classification-model.js','web/js/filter-model.js','web/js/model.js'];
const output={schema_version:'1.0.0',release:'10.0.0',generated_at:new Date().toISOString(),status:errors.length?'failed':'passed',
  method:'Actual shared filter engine; direct code counts separated from explicit descendant-inclusive counts. Read-only inventory and result-ID verification for every offered unselected facet value.',
  input_sha256:Object.fromEntries(sources.map(rel=>[rel,sha(rel)])),
  measures:live.length,category_count:categories.length,large_categories:categories.filter(row=>row.count>10).length,
  large_with_facets:categories.filter(row=>row.count>10&&row.facets.length).length,
  large_with_small_group_example:categories.filter(row=>row.count>10&&row.narrowing_examples.length).length,
  facet_group_count:categories.reduce((n,row)=>n+row.facets.length,0),verified_options:categories.reduce((n,row)=>n+row.facets.reduce((v,f)=>v+f.options.length,0),0),
  categories,errors};
const dir=path.join(root,'docs/audit_v10');fs.mkdirSync(dir,{recursive:true});
fs.writeFileSync(path.join(dir,'classification_filter_review.json'),JSON.stringify(output,null,2)+'\n');
const table=categories.map(row=>`| ${row.scheme==='jrc_csp'?'JRC-CSP':row.scheme.toUpperCase()} ${row.code} | ${row.before_direct_count??'—'} | ${row.direct_count} | ${row.count} | ${row.facets.map(f=>f.label+' ('+f.options.length+')').join('; ')||'—'} | ${row.narrowing_examples[0]?.count??'—'} |`).join('\n');
const details=categories.filter(row=>row.count>10).map(row=>{
  const fields=row.facets.map(f=>`- **${f.label}:** ${f.options.map(o=>`${o.label} (${o.count})`).join('; ')}.`).join('\n');
  const example=row.narrowing_examples[0];
  return `### ${row.scheme==='jrc_csp'?'JRC-CSP':row.scheme.toUpperCase()} ${row.code} – ${row.label}\n\n${row.explanation} ${row.policy?.reason||''}\n\n${fields||'Keine neue Unterfiltergruppe.'}\n\n${example?`Beispiel einer Verfeinerung: ${example.labels.join(' UND ')} → **${example.count} Maßnahmenfassungen**.`:'Es wird keine künstliche Unterteilung erzeugt, um eine Zielzahl zu erzwingen.'}\n\n${row.facet_coverage.uncovered_measure_ids.length} der ${row.count} Maßnahmenfassungen besitzen zu dieser Kategorie noch keinen Wert in den angebotenen Facetten. Ihre belegte Hauptzuordnung bleibt erhalten; ein fehlender Detailwert ist keine dokumentierte Negativaussage.`;
}).join('\n\n');
const md=`# Prüfung der Klassifikationsfilter – V10\n\n${output.category_count} Kategorien und ${output.verified_options} angebotene Filterwerte wurden mit den konkreten Ergebnis-IDs geprüft. ${output.large_categories} Kategorien haben mehr als zehn Treffer, ${output.large_with_facets} davon geeignete zusätzliche Facetten. Für ${output.large_with_small_group_example} gibt es einen belegten Filterpfad zu einer Gruppe mit höchstens zehn Treffern. Dies bedeutet nicht, dass alle Teilmengen so fein erfasst sind.\n\n## Suchregeln\n\nMehrere Werte im selben Feld werden mit ODER verknüpft. Verschiedene Felder verlangen weiterhin einen gemeinsamen Klassifikationsbeleg. Die Schwelle bezieht sich auf den gewählten Code und die übrigen Filter, ohne dessen eigene Facetten. Aktive ältere Einschränkungen bleiben als gespeicherte Einschränkung entfernbar.\n\nJRC-Nachkommen folgen explizit geprüften Elternkanten aus [JRC133862](https://publications.jrc.ec.europa.eu/repository/bitstream/JRC133862/JRC133862_01.pdf). Die direkte F11X-Zuordnung hat eine engere Totalverbotsdefinition als eine Suche über ihren gesamten Zweig. CAPRI-Sammelcodes und CSP-Kategorien werden nicht automatisch hierarchisch erweitert.\n\n„Keine dokumentierten Ausnahmen“ setzt eine ausdrückliche Prüfung voraus. Bei den gezielt verknüpften älteren atomaren Düngeverboten müssen sämtliche betroffenen Verbotsfakten des Bundles als ohne dokumentierte Ausnahme geprüft sein. Sonstige Fakten und unverbundene Auflagen liefern keine Ausnahmen.\n\n## Alle Kategorien\n\n| Kategorie | V9 direkt | V10 direkt | V10 mit Unterkategorien | Zusätzliche Filter (Werte) | Beispiel: Treffer |\n|---|---:|---:|---:|---|---:|\n${table}\n\n## Fachliche Prüfung der großen Kategorien\n\n${details}\n\n## Grenzen der Prüfung\n\nDie Zahlen stammen aus dem tatsächlichen Filtermodell und den aktuellen kanonischen Daten. Eine Facettenabdeckung beschreibt den Erfassungsstand; sie beweist weder vollständige Quellenerschließung noch die Förderfähigkeit eines Betriebs. Die JSON-Datei enthält sämtliche Ergebnis-IDs, zugrunde liegende Dateihashes, Regeln und angebotenen Optionen.\n`;
fs.writeFileSync(path.join(dir,'classification_filter_review.md'),md);
console.log(JSON.stringify({status:output.status,categories:output.category_count,large:output.large_categories,large_with_facets:output.large_with_facets,small_group_examples:output.large_with_small_group_example,verified_options:output.verified_options,errors},null,2));
if(errors.length)process.exitCode=1;
