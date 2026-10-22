/** Excel-friendly export of the complete filtered measure selection. */
import { CLASSIFICATION_SCHEMES, classificationCodes, classificationEvidence, measureRegionIds } from './model.js';
import { classificationContextText, CONTEXT_APPLICABILITY_LABELS, CONTEXT_POSITION_LABELS,
  CONTEXT_EVIDENCE_LABELS, CONTEXT_MAPPING_LABELS, CONTEXT_SOURCE_REVIEW_LABELS,
  CONTEXT_TAXONOMY_REVIEW_LABELS, CONTEXT_HUMAN_REVIEW_LABELS } from './classification-context.js';

export const CSV_COLUMNS = Object.freeze([
  {key:'id',label:'ID'},
  {key:'title',label:'Titel'},
  {key:'region',label:'Bundesland'},
  {key:'period',label:'Förderperiode'},
  {key:'code',label:'Maßnahmencode'},
  {key:'program',label:'Programm'},
  {key:'edition',label:'Dokumentfassung'},
  ...CLASSIFICATION_SCHEMES.map(({id,label})=>({key:id,label})),
  ...CLASSIFICATION_SCHEMES.map(({id,shortLabel})=>({key:id+'_context',label:shortLabel+' – Kontext und Belege'})),
].map(Object.freeze));

/** Quote every cell; neutralize spreadsheet formulas without executing them. */
export function csvCell(value){
  const original=String(value??'');
  let text=original.replace(/[\r\n\u2028\u2029]+/g,' ').replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g,'');
  if(/^[\s\uFEFF]*[=+\-@]/u.test(text)||/^[\t\r\n]/.test(original))text="'"+text;
  return '"'+text.replace(/"/g,'""')+'"';
}

const unique=values=>[...new Set(values.filter(Boolean))];
const compare=(a,b)=>String(a||'').localeCompare(String(b||''),'de',{numeric:true});

/** Keep each meaning bound to its own sources. A class can simultaneously have
 * a permission, a prohibition and a shared reference; a code alone loses that
 * distinction. Display preferences never participate in this export.
 */
function contextParts(measure,scheme,codes,{annotations,documents,measures}){
  const exported=new Set(codes),records=classificationEvidence(measure,scheme).filter(record=>
    record.class_id&&exported.has(record.code)&&record.context?.mapping_status!=='open'&&
    record.context?.applicability!=='not_applicable');
  const covered=new Set(),seen=new Set(),parts=[];
  const sourceLabel=ref=>{
    const annotation=annotations.get(ref);
    if(!annotation)return ref+' (Fundstelle nicht aufgelöst)';
    const document=documents.get(annotation.doc),name=document?.original_filename||document?.short_title||document?.title;
    return [annotation.doc,name,annotation.page!=null?'PDF-Seite '+annotation.page:'PDF-Seite unbekannt','Annotation '+ref].filter(Boolean).join(' · ');
  };
  const measureLabel=id=>{
    const origin=measures.get(id);
    return origin?[id,origin.code,origin.title].filter(Boolean).join(' · '):id;
  };
  for(const record of [...records].sort((a,b)=>compare(a.code,b.code)||compare(a.id,b.id))){
    const c=record.context,identity=record.id||record;
    if(seen.has(identity))continue;seen.add(identity);covered.add(record.code);
    const refs=unique(c?.source_refs?.length?c.source_refs:record.source_refs||[]);
    const details=[record.label&&record.label!==record.class_id?record.code+' · '+record.label:record.code,
      record.id?'Aussage '+record.id:null,c?classificationContextText(c):'Kontext nicht verfügbar',
      CONTEXT_APPLICABILITY_LABELS[c?.applicability],
      c?.position?'Regelposition: '+unique([c.position,...(c.positions||[])]).map(value=>CONTEXT_POSITION_LABELS[value]).filter(Boolean).join(', '):null,
      c?.origin_measure_id?'Ursprungsmaßnahme: '+measureLabel(c.origin_measure_id):null,
      c?.inheritance_path?.length?'Vererbung: '+c.inheritance_path.join(' → '):null,
      c?.mention?'Quellenbegriff: '+c.mention:null,
      CONTEXT_MAPPING_LABELS[c?.mapping_status],CONTEXT_EVIDENCE_LABELS[c?.evidence_kind],c?.qualification,
      CONTEXT_SOURCE_REVIEW_LABELS[c?.review?.source],CONTEXT_TAXONOMY_REVIEW_LABELS[c?.review?.taxonomy],CONTEXT_HUMAN_REVIEW_LABELS[c?.review?.human],
      refs.length?'Belege: '+refs.map(sourceLabel).join(' / '):'Beleg nicht verfügbar'];
    parts.push(unique(details).join(' | '));
  }
  // Older standalone imports can still supply the original code columns. Do
  // not invent contexts or evidence for those uncontextualized assignments.
  for(const code of codes)if(!covered.has(code))parts.push(code+' | Kontext und Beleg nicht verfügbar');
  return parts;
}

/** Spreadsheet cells have finite capacity. Large measures gain explicitly
 * named continuation columns instead of silently losing later evidence.
 * Keep complete statements together whenever a statement fits in one cell.
 */
function contextCells(parts){
  const limit=30000,cells=[];let cell='';
  for(const part of parts){
    if(cell&&cell.length+4+part.length>limit){cells.push(cell);cell='';}
    let rest=part;
    while(rest.length>limit){cells.push(rest.slice(0,limit));rest=rest.slice(limit);}
    if(rest)cell+=(cell?' || ':'')+rest;
  }
  if(cell)cells.push(cell);
  return cells.length?cells:[''];
}

/** One row per measure, before pagination; no duplicated requirement texts or
 * nested JSON. The original code columns retain their established meaning.
 */
export function measuresToCSV(measures,catalogue={}){
  const regions=new Map((catalogue.regions||[]).map(r=>[r.id,r.name]));
  const periods=new Map((catalogue.periods||[]).map(p=>[p.id,p.label]));
  const sources={annotations:catalogue.annotationById||new Map((catalogue.annotations||[]).map(a=>[a.id,a])),
    documents:catalogue.byDoc||new Map((catalogue.documents||[]).map(d=>[d.id,d])),
    measures:catalogue.byId||new Map((catalogue.measures||[]).map(m=>[m.id,m]))};
  const rows=[],columns=[...CSV_COLUMNS],continuations=new Map(),seen=new Set();
  for(const measure of measures||[]){
    const identity=measure.id||measure;if(seen.has(identity))continue;seen.add(identity);
    const row={id:measure.id,title:measure.title,region:measureRegionIds(measure).map(id=>regions.get(id)||id).join(', '),
      period:periods.get(measure.period_id)||measure.period_id,code:measure.code,program:measure.program,edition:measure.edition};
    for(const {id} of CLASSIFICATION_SCHEMES){
      const codes=[...new Set(classificationCodes(measure,id))].sort(compare);
      row[id]=codes.join(', ');
      const cells=contextCells(contextParts(measure,id,codes,sources));
      cells.forEach((cell,i)=>{row[id+'_context'+(i?'_'+(i+1):'')]=cell;});
      continuations.set(id,Math.max(continuations.get(id)||1,cells.length));
    }
    rows.push(row);
  }
  for(const {id,shortLabel} of CLASSIFICATION_SCHEMES)for(let i=2;i<=(continuations.get(id)||1);i++)
    columns.push({key:id+'_context_'+i,label:shortLabel+' – Kontext und Belege (Fortsetzung '+i+')'});
  const lines=[columns.map(column=>csvCell(column.label)).join(';'),
    ...rows.map(row=>columns.map(column=>csvCell(row[column.key])).join(';'))];
  return '\uFEFF'+lines.join('\r\n')+'\r\n';
}
