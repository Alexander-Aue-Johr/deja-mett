/** Current source work, separate from the searchable measure collection. */
import {escapeHTML as h} from './model.js';
import {CLASSIFICATION_SCHEMES} from './classification-model.js';

const INVENTORY_LABELS = {
 not_imported:'Noch nicht importiert',
 already_present:'Passende Fassung bereits vorhanden',
 uncertain:'Übereinstimmung der Fassung ungeklärt',
};
const ISSUE_LABELS = {
 case_dependent:'Individuelle Entscheidung erforderlich',
 source_missing:'Ergänzende Quelle fehlt',
 edition_scope_open:'Anwendbare Fassung ungeklärt',
 mapping_open:'Klassengrenze ungeklärt',
 applicability_open:'Anwendbarkeit ungeklärt',
 open:'Fachliche Frage offen',
};
const externalLink=(url,label)=>/^https?:\/\//.test(url||'')
 ?`<a class="btn small" href="${h(url)}" target="_blank" rel="noopener">${h(label)}</a>`:'';
const pdfButton=(did,page=1,label='PDF öffnen')=>`<button class="btn small" data-open-doc="${h(did)}" data-doc-page="${page}">${h(label)}</button>`;

export function sourceSupplementCounts(data){
 const rows=data.source_supplements?.sources||[];
 return {sources:rows.length,
  notImported:rows.reduce((sum,row)=>sum+row.inventory.filter(item=>item.status==='not_imported').length,0),
  uncertainEditions:rows.reduce((sum,row)=>sum+row.inventory.filter(item=>item.status==='uncertain').length,0),
  openQuestions:(data.classification_review?.open_contexts||[]).length};
}

export function sourceSupplementsHTML(data,{path,jsonButton,sourceButton}){
 const documents=new Map(data.documents.map(doc=>[doc.id,doc]));
 const measures=new Map(data.measures.map(measure=>[measure.id,measure]));
 const measureLink=id=>{
  const m=measures.get(id);
  return m?`<a href="${h(path('measure',{id}))}"><strong>${h(m.code||m.id)}</strong> · ${h(m.title)}</a> <span class="supplement-edition">${h(m.edition||'')}</span>`:'';
 };
 const measureList=ids=>`<ul class="supplement-measures">${ids.map(id=>`<li>${measureLink(id)}</li>`).join('')}</ul>`;
 const sources=data.source_supplements?.sources||[];
 const questions=data.classification_review?.open_contexts||[];
 const sourceCards=sources.map(row=>{
  const doc=documents.get(row.document_id);
  if(!doc)return '';
  const p=doc.provenance||{};
  const firstPage=data.annotations.find(a=>a.doc===doc.id&&!a.historical_only)?.page||1;
  const inventory=row.inventory||[];
  const inventorySummary=Object.entries(INVENTORY_LABELS).map(([status,label])=>{
   const count=inventory.filter(item=>item.status===status).length;
   return count?`${count} ${label.toLocaleLowerCase('de-DE')}`:'';
  }).filter(Boolean).join(' · ');
  return `<article class="section-card supplement-source" id="source-${h(doc.id)}">
   <div class="supplement-heading"><h3>${h(doc.title)}</h3><p>${h(p.publisher||'')} · ${h(p.edition||'')} · ${doc.page_count} physische PDF-Seiten</p></div>
   <div class="section-body"><p>${h(row.purpose)}</p>
    <div class="supplement-actions">${externalLink(p.original_url,'Offizieller Quellenlink')}${p.download_url!==p.original_url?externalLink(p.download_url,'Verwendete Downloadfassung'):''}${pdfButton(doc.id,firstPage)}${jsonButton('',doc.id)}${jsonButton('','source-supplement:'+doc.id,[],'Ergänzungen aus dieser Quelle')}</div>
    ${row.measure_ids.length?`<h4>Gezielt geprüfte oder ergänzte bestehende Maßnahmen</h4>${measureList(row.measure_ids)}`:''}
    ${inventory.length?`<details class="supplement-inventory-details"><summary>Weitere Maßnahmenfassungen in dieser Quelle <span>${h(inventorySummary)}</span></summary><ul class="supplement-inventory">${inventory.map(item=>`<li><div><strong>${h(item.code)}</strong> · ${h(item.title)} <span class="tag ${item.status==='already_present'?'gray':'note'}">${h(INVENTORY_LABELS[item.status])}</span></div><p class="supplement-edition">${h(item.edition)}</p><div class="supplement-actions">${item.pages.map(page=>pdfButton(doc.id,page,'PDF S. '+page)).join('')}</div>${item.note?`<p class="inline-note">${h(item.note)}</p>`:''}${item.existing_measure_ids?.length?measureList(item.existing_measure_ids):''}</li>`).join('')}</ul></details>`:'<p class="empty-state compact">Keine weiteren Maßnahmenfassungen vorgemerkt.</p>'}
   </div></article>`;
 }).join('');
 const questionCards=questions.map(issue=>{
  const ids=issue.measure_ids||[];
  const field='classification-review-open:'+issue.id;
  const scheme=CLASSIFICATION_SCHEMES.find(item=>item.id===issue.scheme)?.label||issue.scheme||'Klassifikationsbezug';
  return `<article class="section-card supplement-question" id="question-${h(issue.id)}">
   <div class="supplement-heading"><h3>${h(scheme)}</h3><span class="tag note">${h(ISSUE_LABELS[issue.status]||ISSUE_LABELS.open)}</span></div>
   <div class="section-body">${measureList(ids)}
    <dl class="supplement-question-detail"><dt>Offene Teilfrage</dt><dd>${h(issue.reason)}</dd>
     <dt>Bereits gesichert</dt><dd>${h(issue.secured||'Der gesicherte Teil steht in den einzelnen Maßnahmenbelegen.')}</dd>
     <dt>Fehlende Grundlage</dt><dd>${h(issue.dependency||'Die genaue Abhängigkeit ist im Quellenkontext beschrieben.')}</dd>
     <dt>Zur Klärung erforderlich</dt><dd>${h(issue.resolution||issue.reason)}</dd></dl>
    ${sourceButton(issue.source_refs||[],'Vorhandene Belege',ids[0]||'',issue.reason,field)}
   </div></article>`;
 }).join('');
 return `<div class="source-supplements">
  <section aria-labelledby="supplement-sources-heading"><h2 id="supplement-sources-heading">Neu erschlossene Quellen und weitere Maßnahmen</h2>
   <p class="section-intro">Die Quellen ergänzen gezielt bestehende Maßnahmenfassungen. Vorgemerkte Fassungen sind noch keine zusätzlichen Maßnahmen in Suche, Matrix oder CSV.</p>
   ${sourceCards||'<div class="section-card"><div class="section-body"><p>Keine ergänzenden Quellen oder weiteren Maßnahmen vorgemerkt.</p></div></div>'}
  </section>
  <section aria-labelledby="supplement-questions-heading"><h2 id="supplement-questions-heading">Tatsächlich verbleibende offene Fragen</h2>
   ${questions.length?'<p class="section-intro">Die Fragen betreffen jeweils den genannten Teilbezug. Bereits belegte Zuordnungen bleiben gültig; individuelle Betriebseigenschaften werden nicht aus allgemeinen Vorschriften abgeleitet.</p>'+questionCards:'<div class="section-card"><div class="section-body"><p>Keine offenen Prüffelder</p></div></div>'}
  </section>
 </div>`;
}
