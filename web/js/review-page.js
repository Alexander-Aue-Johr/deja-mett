import { escapeHTML as h } from './model.js';
import { hierarchyGlyph } from './taxonomy-dialog.js';
import { REVIEW_FILE, REVIEW_URL, REVIEW_SCOPE, checkAdoptions, currentCSP, snapshotDescriptor, validateReview } from './review-model.js';
import { ReviewFeedback } from './review-feedback.js';
import { methodologyHTML } from './review-methodology.js';
const pdfGlyph='<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8zM14 2v6h6M8 13h8M8 17h6"/></svg>';
const fmt = xs => xs.length?xs.join(', '):'—';
const timeText = stamp => {try{return new Date(stamp).toLocaleString('de-DE',{dateStyle:'short',timeStyle:'short'});}catch{return stamp;}};
export class ReviewPage {
 constructor({root,data,viewer,taxonomy,shell,heading,chip,notify}){
  Object.assign(this,{root,data,viewer,taxonomy,shell,heading,chip,notify});this.review=null;
  this.feedback=new ReviewFeedback({root,notify});
  root.addEventListener('click',e=>this.click(e));
 }
 async load(){
  if(this.review)return this.review;
  if(!this.pending)this.pending=(async()=>{
   const res=await fetch(new URL(REVIEW_URL,document.baseURI));if(!res.ok)throw new Error('Die Abgleichdatei ist nicht erreichbar. Bitte das vollständige Update installieren.');
   this.review=validateReview(await res.json());this.viewer.json.canonicalFiles.add(REVIEW_FILE);
   this.feedback.clusterAliases=Object.fromEntries((this.review.preference_groups||[]).flatMap(p=>p.groups.flatMap(g=>g.codes.flatMap(co=>co.clusters))).filter(c=>c.legacy_id).map(c=>[c.id,c.legacy_id]));return this.review;
  })().catch(err=>{this.pending=null;throw err;});
  return this.pending;
 }
 async render(){
  const generation=(this.generation||0)+1;this.generation=generation;
  this.shell(this.heading('Zuordnungsabgleich','Hand- und KI-Zuordnungen anhand der Quellen vergleichen.')+'<p role="status">Abgleich wird geladen …</p>','Zuordnungsabgleich');
  try{
   const review=await this.load();await this.feedback.load();
   if(generation!==this.generation||location.hash.split('?')[0]!=='#reconciliation')return;
   const audit=checkAdoptions(review,this.data.byId);
   this.shell(this.html(review,audit),'Zuordnungsabgleich');
   for(const [id,s]of this.feedback.editors)if(s.error)this.feedback.showError(id,s.error);
  }catch(error){if(location.hash.startsWith('#reconciliation'))this.shell(this.heading('Zuordnungsabgleich','')+`<div class="error-banner">${h(error.message)}</div>`,'Zuordnungsabgleich');}
 }
 snapshotChip(index,code,field){
  const c=this.review.cases[index],canonical=this.review.classification_codes.some(x=>(typeof x==='string'?x:x.code)===code);
  const attrs=`data-review-case="${index}" data-review-code="${h(code)}" data-review-side="${field}"`;
  const title=(field==='hand_codes'?'Handzuordnung':'Damals in Deja METT')+' · Originalvergleich';
  return `<span class="classification-chip scheme-jrc_csp compact review-snapshot-chip" title="${h(title)}"><span class="review-snapshot-caption">${h(code)}</span><button type="button" data-review-action="taxonomy" ${attrs} ${canonical?'':'disabled'} title="Klasse in der Taxonomie; heutige Zuordnungen blau" aria-label="Taxonomie zu ${h(code)} öffnen">${hierarchyGlyph}</button><button type="button" data-review-action="pdf" ${attrs} ${c.source_refs.length?'':'disabled'} title="PDF-Beleg der KI-Begründung (kein Nachweis jedes hier genannten Codes)" aria-label="Vergleichsbeleg im PDF zu ${h(code)} öffnen">${pdfGlyph}</button><button type="button" data-review-action="json" ${attrs} title="Originalcode im Abgleich-JSON; keine heutige Klassifikationszuordnung" aria-label="${h(title)} für ${h(code)} im JSON"><span class="json-glyph">{ }</span></button></span>`;
 }
 caseHTML(index,cluster){
  const c=this.review.cases[index],m=this.data.byId.get(c.measure_id),now=currentCSP(m);
  const row=(title,body)=>`<div class="review-code-line"><span class="review-line-label">${title}</span><div>${body||'<span class="review-empty">Keine CSP-Codes</span>'}</div></div>`;
  const current=now.map(code=>this.chip('jrc_csp','jrc-csp:'+code,m)).join(' ');
  return `<article class="review-case" id="${cluster}-${c.id}"><header><a class="review-measure-link" href="#measure?id=${encodeURIComponent(c.measure_id)}"><b>${h(c.code||'Ohne Code')}</b> ${h(c.title)}</a><small>${h(c.region+' · '+c.period+' · '+c.edition)}</small><span class="review-source-rows">Excel-Zeilen ${h(c.excel_rows.join(', '))}${c.original_records.length>1?' · '+c.original_records.length+' Originaleinträge':''}</span></header>
   ${row('Hand (Excel)',c.hand_codes.map(code=>this.snapshotChip(index,code,'hand_codes')).join(' '))}
   ${row('Deja METT damals',c.previous_codes.map(code=>this.snapshotChip(index,code,'previous_codes')).join(' '))}
   ${row('Katalog heute',current)}
   ${[...c.missing_hand,...c.missing_deja].filter(code=>!this.review.classification_codes.includes(code)).length?`<small class="review-token-note">Abweichendes Originaltoken: ${h([...new Set([...c.missing_hand,...c.missing_deja].filter(code=>!this.review.classification_codes.includes(code)))].join(', '))}. Nicht stillschweigend mit einer Originalklasse gleichgesetzt; vollständige Zeichenfolge im Abgleich-JSON.</small>`:''}
   <details class="review-rationale"><summary>KI-Bewertung: <strong>${h(c.assessment||'Keine Einzelbewertung')}</strong> · Begründung & Belege</summary>
    <p class="review-original-rationale">${h(c.rationale)}</p>
    <div class="review-evidence-actions"><button type="button" class="source-button" data-review-action="evidence" data-review-case="${index}" ${c.source_refs.length?'':'disabled'}>${pdfGlyph} Markierten PDF-Beleg öffnen</button><button type="button" class="json-button" data-review-action="case-json" data-review-case="${index}">{ } Abgleich-JSON</button></div>
    <div class="review-quotes">${c.evidence.map(e=>`<details><summary>${h(e.doc)} · PDF-S. ${e.page}</summary><p>${h(e.quote)}</p><button type="button" class="source-button" data-review-action="evidence-one" data-review-case="${index}" data-review-ref="${h(e.id)}">${pdfGlyph} Diese Textstelle</button></details>`).join('')}</div>
   </details>
   ${c.review_note?`<aside class="review-source-warning"><strong>${h(c.review_note.kind)}</strong><p>${h(c.review_note.text)}</p><small>${h(c.review_note.source)}</small><button class="source-button" type="button" data-review-action="evidence" data-review-case="${index}">${pdfGlyph} Quelle prüfen</button></aside>`:''}
  </article>`;
 }
 editorHTML(cluster){
  const s=this.feedback.editor(cluster.id),others=(this.feedback.remote[cluster.id]||[]).filter(c=>!c.mine&&c.comment);
  return `<div class="review-feedback" aria-label="Fachliche Rückmeldung zu ${h(cluster.title)}">
   <div class="review-current-comments">${others.map(c=>`<article class="review-comment"><header><b>${h(c.author)}</b> <time datetime="${h(c.updated_at)}">${h(timeText(c.updated_at))}</time></header><p>${h(c.comment)}</p></article>`).join('')}</div>
   <div class="review-editor" data-review-editor="${cluster.id}"><label>Name<input type="text" maxlength="100" data-review-name value="${h(s.author)}" placeholder="Dein Name" autocomplete="name"></label><label>Kommentar<textarea rows="2" maxlength="10000" data-review-comment placeholder="Deine Einschätzung oder Frage zu diesen Fällen …">${h(s.comment)}</textarea></label></div>
   <p class="review-save-error" data-review-error="${cluster.id}" role="alert" ${s.error?'':'hidden'}>${h(s.error)}</p><button type="button" class="btn small" data-review-retry="${cluster.id}" ${s.error?'':'hidden'}>Erneut speichern</button>
  </div>`;
 }
 clusterHTML(cluster){
  return `<section class="review-cluster" id="${cluster.id}"><header class="review-cluster-head"><h5>${h(cluster.title)}</h5><span>${cluster.case_indices.length} Maßnahmenfassungen</span></header>
  <p>${h(cluster.observation)}</p><div class="review-lenses"><span><b>Bezug</b> ${h(cluster.relation)}</span><span><b>Beleg</b> ${h(cluster.evidence)}</span><span><b>Gilt für</b> ${h(cluster.scope)}</span></div>
  <p class="review-question"><strong>Zur Diskussion:</strong> ${h(cluster.question)}</p><div class="review-cases">${cluster.case_indices.map(i=>this.caseHTML(i,cluster.id)).join('')}</div>${this.editorHTML(cluster)}</section>`;
 }
 adoptionHTML(a){
  const status={corrected:'In 10.3 übernommen',already:'Bereits übereinstimmend',missing:'Übernahme fehlt',measure_missing:'Maßnahme nicht vorhanden',extra:'Empfohlene und zusätzliche Codes vorhanden',matching_without_proof:'Übereinstimmung ohne Änderungsnachweis'};
  const tr=e=>`<tr><td><a href="#measure?id=${encodeURIComponent(e.case.measure_id)}"><b>${h(e.case.code)}</b> ${h(e.case.title)}</a><small>${h(e.case.edition)}</small></td><td>${h(fmt(e.expected))}${e.conditional.length?`<small>Bedingter Bezug: ${h(fmt(e.conditional))}</small>`:''}</td><td>${h(fmt(e.actual))}</td><td>${h(status[e.status])}${e.missing.length?`<br><strong>Fehlt: ${h(fmt(e.missing))}</strong>`:''}${e.extra.length?`<br>Zusätzlich: ${h(fmt(e.extra))}`:''}<small>Schon vorher: ${h(fmt(e.already))} · Hinzugefügt: ${h(fmt(e.added))}</small></td></tr>`;
  return `<section id="review-adoptions" class="review-adoptions"><div class="review-section-head"><h2>Übernahme bestätigter Handzuordnungen</h2></div>
   <p class="review-adoption-status ${a.missing.length||a.extra.length?'attention':'complete'}">${a.missing.length?`Bei ${a.missing.length} Maßnahmenfassungen fehlen bestätigte Codes.`:a.extra.length?'Alle bestätigten Codes sind vorhanden; zusätzliche Codes sollten noch geprüft werden.':'Alle bestätigten Handzuordnungen entsprechen der dokumentierten Empfehlung.'}</p>
   <div class="review-summary-stats"><div><strong>${a.rows}</strong><span>bestätigte Excel-Einträge</span></div><div><strong>${a.measures}</strong><span>eindeutige Maßnahmenfassungen</span></div><div><strong>${a.corrected}</strong><span>seit dem Vergleich korrigiert</span></div><div><strong>${a.missing.length}</strong><span>fehlende Übernahmen</span></div></div>
   <p>${a.already} Maßnahmenfassungen stimmten schon vorher vollständig überein; ${a.unproven} weitere Fassungen stimmen heute überein, ohne dass ein früherer Korrektureintrag vorliegt. Auf Codeebene waren <strong>${a.existingCodes} Zuordnungen bereits vorhanden</strong> und <strong>${a.addedCodes} kamen hinzu</strong>. Verglichen werden die im Katalog gespeicherten Zuordnungen. Zusätzliche Treffer aus einzelnen Auflagen zählen hier nicht mit.</p>
   <p>Hier ist zu sehen, welche empfohlenen Handzuordnungen bereits übernommen wurden. Die alte Excel-Liste bleibt daneben erhalten. Bei Schreibweisen wie „GRASo“ wurde GRAS mit einem Hinweis auf den bedingten Bezug gespeichert.</p>
   ${a.missing.length?`<h3>Fehlende Übernahmen</h3><div class="review-table-wrap"><table><thead><tr><th>Maßnahme</th><th>Bestätigt</th><th>Aktuell</th><th>Fehlt / Status</th></tr></thead><tbody>${a.missing.map(tr).join('')}</tbody></table></div>`:''}
   <details><summary>Alle ${a.measures} Maßnahmenfassungen mit Vorher-/Nachher-Status</summary><div class="review-table-wrap"><table><thead><tr><th>Maßnahme / Fassung</th><th>Bestätigte Codes</th><th>Aktueller Katalog</th><th>Übernahmestatus</th></tr></thead><tbody>${a.entries.map(tr).join('')}</tbody></table></div></details>
  </section>`;
 }
 preferenceHTML(p){
  return `<section class="review-preference ${p.id==='open'?'review-preference-open':''}" id="review-preference-${p.id}">
   <header class="review-preference-head"><div><h2>${h(p.title)}</h2><p>${p.row_count} Excel-Einträge · ${p.case_count} Maßnahmenfassungen</p></div></header>
   ${p.groups.map(g=>`<section class="review-group" id="review-group-${p.id}-${g.id}"><header class="review-group-head"><div><h3>${h(g.title)}</h3><p>${g.row_count} Excel-Einträge · ${g.measure_count} Maßnahmenfassungen</p></div></header>
    ${g.codes.length?g.codes.map(co=>`<section class="review-code-group"><h4><span class="review-code-pill">${h(co.code)}</span> ${h(co.label||co.code)}${co.canonical?'':' <small>Schreibweise aus der Originaltabelle</small>'}</h4>${co.clusters.map(c=>this.clusterHTML(c)).join('')}</section>`).join(''):'<p class="review-group-empty">Keine Fälle in dieser Gruppe.</p>'}</section>`).join('')}
   </section>`;
 }
 html(review,audit){
  return `<div class="review-page">${this.heading('Zuordnungsabgleich','Hand- und KI-Zuordnungen anhand der Quellen vergleichen.')}
   <p class="review-scope">${REVIEW_SCOPE}</p>
   <div class="review-summary-stats"><div><strong>${review.stats.mismatch_rows}</strong><span>Abweichungszeilen</span></div><div><strong>${review.stats.measures}</strong><span>Maßnahmenfassungen</span></div><div><strong>${review.stats.display_clusters||review.stats.clusters}</strong><span>kommentierbare Gruppen</span></div></div>
   <p>Zuerst stehen die Fälle, bei denen die bisherige KI-Prüfung die KI-Zuordnung bevorzugt, dann die bevorzugten Handzuordnungen und die beidseitig zu korrigierenden Fälle. Darunter sind die fehlenden Codes und ähnliche Begründungen zusammengefasst. Noch nicht entscheidbare Fälle stehen separat unter „Noch offen“.</p>
   <p>Die Gruppierung bezieht sich auf den <strong>damaligen Excel-Vergleich</strong>. „Katalog heute“ zeigt, was inzwischen gespeichert ist. Derselbe Fall kann mehrere Codes betreffen und deshalb an mehreren Stellen auftauchen. Gleiche Originalzeilen sind bei der jeweiligen Maßnahmenfassung zusammengefasst.</p>
   <nav class="review-section-links" aria-label="Abschnitte des Zuordnungsabgleichs">${(review.preference_groups||[]).map(p=>`<button type="button" data-review-scroll="review-preference-${p.id}">${h(p.title)}</button>`).join('')}<button type="button" data-review-scroll="review-adoptions">Übernahmeprüfung</button><button type="button" data-review-scroll="review-methodology">Methodische Grenzen</button></nav>
   <div class="review-guide">An den Codes öffnen die Symbole die Taxonomie, die zugehörige PDF-Stelle oder den gespeicherten JSON-Eintrag. Bei den alten Listen zeigt die PDF-Schaltfläche die Quelle der KI-Begründung; sie belegt nicht zwangsläufig jeden Code der Liste. Unter „Katalog heute“ sind die aktuellen Zuordnungen verlinkt.</div>
   <p class="review-import-note">Die Seitenzahlen beziehen sich auf die physische PDF-Seite. Die Vergleichsfälle enthalten ihre Bewertungen und Quellenbelege direkt.</p>
   ${this.feedback.loadError?`<div class="review-api-warning" role="alert">${h(this.feedback.loadError)} Dein Kommentarentwurf bleibt in diesem Browser erhalten. <button type="button" class="btn small" data-review-reconnect>Verbindung erneut prüfen</button></div>`:''}
   ${(review.preference_groups||[]).map(p=>this.preferenceHTML(p)).join('')}
   ${this.adoptionHTML(audit)}${methodologyHTML(review)}
  </div>`;
 }
 async click(event){
  if(event.target.closest('[data-review-reconnect]')){await this.render();return;}
  const study=event.target.closest('[data-review-study]');
  if(study&&this.review){
   event.preventDefault();const index=Number(study.dataset.reviewStudyCase),c=this.review.consistency_analysis?.cases[index];if(!c)return;
   const d={file:REVIEW_FILE,pointer:`/consistency_analysis/cases/${index}`,measureId:c.measure_id,fieldId:`review-study-${index}`,label:`Quellenvergleich: ${c.code}`,refs:c.source_refs,kind:'review_snapshot'};
   if(study.dataset.reviewStudyCodeIndex!==undefined)d.focusPointer=d.pointer+'/hand_codes/'+Number(study.dataset.reviewStudyCodeIndex);
   if(study.dataset.reviewStudy==='taxonomy')this.taxonomy.open({scheme:'jrc_csp',id:'jrc-csp:'+study.dataset.reviewStudyCode,measureId:c.measure_id,trigger:study});
   else if(study.dataset.reviewStudy==='json')await this.viewer.openJson(d);
   else if(c.source_refs.length)await this.viewer.open({measureId:c.measure_id,refs:c.source_refs,label:d.label,fieldId:d.fieldId,detail:d});
   return;
  }
  const jump=event.target.closest('[data-review-scroll]');if(jump){this.root.querySelector('#'+jump.dataset.reviewScroll)?.scrollIntoView({behavior:'smooth',block:'start'});return;}
  const b=event.target.closest('[data-review-action]');if(!b||!this.review)return;
  event.preventDefault();const index=Number(b.dataset.reviewCase),c=this.review.cases[index];if(!c)return;
  const action=b.dataset.reviewAction,code=b.dataset.reviewCode,field=b.dataset.reviewSide;
  const d=snapshotDescriptor(this.review,index,field,code)||{file:REVIEW_FILE,pointer:`/cases/${index}`,measureId:c.measure_id,fieldId:'review-'+c.id,label:'KI-Abgleich: '+c.code,refs:c.source_refs};
  if(action==='taxonomy'){this.taxonomy.open({scheme:'jrc_csp',id:'jrc-csp:'+code,measureId:c.measure_id,trigger:b});return;}
  if(action==='json'||action==='case-json'){await this.viewer.openJson(d);return;}
  let refs=c.source_refs;
  if(action==='evidence-one'){const ref=b.dataset.reviewRef;refs=c.source_refs.includes(ref)?[ref]:[];}
  if(refs.length)await this.viewer.open({measureId:c.measure_id,refs,label:d.label,fieldId:d.fieldId,detail:{...d,refs}});
 }
}
