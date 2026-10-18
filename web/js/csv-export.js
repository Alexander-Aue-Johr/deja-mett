/** Compact, Excel-friendly export of the complete filtered measure selection. */
import { CLASSIFICATION_SCHEMES, classificationCodes } from './model.js';

export const CSV_COLUMNS = Object.freeze([
  {key:'id',label:'ID'},
  {key:'title',label:'Titel'},
  {key:'region',label:'Bundesland'},
  {key:'period',label:'Förderperiode'},
  {key:'code',label:'Maßnahmencode'},
  {key:'program',label:'Programm'},
  {key:'edition',label:'Dokumentfassung'},
  ...CLASSIFICATION_SCHEMES.map(({id,label})=>({key:id,label})),
].map(Object.freeze));

/** Quote every cell; neutralize spreadsheet formulas without executing them. */
export function csvCell(value){
  const original=String(value??'');
  let text=original.replace(/[\r\n\u2028\u2029]+/g,' ').replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g,'');
  if(/^[\s\uFEFF]*[=+\-@]/u.test(text)||/^[\t\r\n]/.test(original))text="'"+text;
  return '"'+text.replace(/"/g,'""')+'"';
}

/** No pagination, requirement texts, nested objects or classification facets. */
export function measuresToCSV(measures,catalogue={}){
  const regions=new Map((catalogue.regions||[]).map(r=>[r.id,r.name]));
  const periods=new Map((catalogue.periods||[]).map(p=>[p.id,p.label]));
  const lines=[CSV_COLUMNS.map(column=>csvCell(column.label)).join(';')],seen=new Set();
  for(const measure of measures||[]){
    const identity=measure.id||measure;if(seen.has(identity))continue;seen.add(identity);
    const row={id:measure.id,title:measure.title,region:regions.get(measure.region)||measure.region,
      period:periods.get(measure.period_id)||measure.period_id,code:measure.code,program:measure.program,edition:measure.edition};
    for(const {id} of CLASSIFICATION_SCHEMES){
      row[id]=[...new Set(classificationCodes(measure,id))].sort((a,b)=>a.localeCompare(b,'de',{numeric:true})).join(', ');
    }
    lines.push(CSV_COLUMNS.map(column=>csvCell(row[column.key])).join(';'));
  }
  return '\uFEFF'+lines.join('\r\n')+'\r\n';
}
