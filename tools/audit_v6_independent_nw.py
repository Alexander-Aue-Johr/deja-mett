#!/usr/bin/env python3
"""Read-only V5 source-faithfulness audit; emits a reviewed NW patch proposal.

No canonical file is mutated. --baseline must point to the immutable V5 project;
--output is an audit directory in the V6 project. The original PDFs are read only.
Table fragments were visually checked before this patch was authored. Shared
coordinates are NOT evidence that different package rows or editions are equal.
"""
from __future__ import annotations
import argparse, collections, copy, hashlib, json, pathlib, re, sys

def read(p): return json.loads(p.read_text(encoding='utf-8'))
def write(p,x): p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(x): return hashlib.sha256((x if isinstance(x,str) else json.dumps(x,sort_keys=True,ensure_ascii=False)).encode()).hexdigest()
def unique(x): return list(dict.fromkeys(x))

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--baseline',type=pathlib.Path,required=True);ap.add_argument('--output',type=pathlib.Path,required=True);args=ap.parse_args()
 sys.path.insert(0,str(args.baseline/'tools'))
 from audit_v5_nw import Audit, join_lines
 v=Audit(args.baseline)
 oldr=v.oldreqs;newanns={};patches=[];semantic_notes=[];page_checks=set()
 ownerindex=collections.defaultdict(set)
 for m in v.measures.values():
  for rid in m['requirement_ids']:ownerindex[rid].add(m['id'])
 current=None
 def fragment(did,pn,indices,*,key=None,clips=None):
  lines=[copy.deepcopy(v.pages[did,pn][i]) for i in indices]
  if clips:
   import fitz
   raw=v.pdfs[did][pn-1].get_text('rawdict',sort=True)
   native=[line for block in raw['blocks'] for line in block.get('lines',[])]
   for line in lines:
    if line['i'] not in clips:continue
    wanted=clips[line['i']]
    target=next(ll for ll in native if list(ll['bbox'])==line['box'])
    chars=[ch for sp in target['spans'] for ch in sp['chars']]
    rawtext=''.join(ch['c'] for ch in chars);start=rawtext.index(wanted);end=start+len(wanted)
    box=fitz.Rect(chars[start]['bbox'])
    for ch in chars[start+1:end]:box|=fitz.Rect(ch['bbox'])
    line['text']=wanted;line['box']=list(box)
  assert lines
  text=join_lines(lines)
  stable=key or f"{did}:{pn}:"+','.join(map(str,indices))+((':'+sha(clips)[:8]) if clips else '')
  aid='a-v6-nw-'+sha(stable)[:16]
  owners=[{'measure_id':m,'field_id':current['id'],'kind':'requirement','label':text[:180]} for m in sorted(ownerindex[current['id']])]
  if aid not in newanns:
   # Reuse the proven V5 raster ink trimming routine, but generate V6 provenance.
   generated=v.annotation('v6-source-transcription:'+stable,did,pn,lines,[],current['id'],text)
   a=copy.deepcopy(v.anns[generated]);a['id']=aid;a['owners']=[]
   a['locator_status']='verified_pdf_lines_v6'
   a['geometry_refinement']['version']='source-reconciliation-v6'
   a['geometry_refinement']['method']=['original_pdf_text_lines','original_pdf_raster_ink','individual_source_transcription_review']
   newanns[aid]=a
  for o in owners:
   if o not in newanns[aid]['owners']:newanns[aid]['owners'].append(o)
  refs=[aid]
  if did=='doc-16':
   mirror=[v.pages['doc-18',pn+12][i] for i in indices]
   assert [l['text'] for l in mirror]==[v.pages[did,pn][i]['text'] for i in indices]
   bid='a-v6-nw-'+sha('doc-18:'+str(pn+12)+':'+','.join(map(str,indices)))[:16]
   if bid not in newanns:
    b=copy.deepcopy(newanns[aid]);b.update({'id':bid,'doc':'doc-18','page':pn+12,'owners':[]})
    b['geometry_refinement']['duplicate_of']=aid;newanns[bid]=b
   for o in owners:
    if o not in newanns[bid]['owners']:newanns[bid]['owners'].append(o)
   refs.append(bid)
  page_checks.add((did,pn))
  return {'text':text,'source_refs':refs}
 def fromref(refs):
  refs=unique(refs);ann=v.oldanns[refs[0]]
  assert all(v.oldanns[z]['quote']==ann['quote'] for z in refs)
  text=re.sub(r'(\w)-\s+(?=[a-zäöüß])',r'\1',ann['quote'])
  text=re.sub(r'\s+',' ',text).strip()
  for z in refs:page_checks.add((v.oldanns[z]['doc'],v.oldanns[z]['page']))
  return {'text':text,'source_refs':refs}
 def groups_by_quote(refs):
  d=collections.OrderedDict()
  for ref in refs:d.setdefault(v.oldanns[ref]['quote'],[]).append(ref)
  return [fromref(z) for z in d.values()]
 def begin(idx):
  nonlocal current
  current=copy.deepcopy(v.rlist[idx]);return current
 def finish(parts,status,reason,fact_parts=None,fact_context=None):
  r=current;old=oldr[r['id']];text='';segments=[]
  for part in parts:
   if text:text+=part.get('join_before',' ' if text.endswith(':') else '; ')
   start=len(text);text+=part['text'];segments.append({'start':start,'end':len(text),'source_refs':part['source_refs']})
  refs=unique([z for p in parts for z in p['source_refs']]);assert text!=old['text'],r['id']
  r['text']=text;r['source_refs']=refs;r['source_segments']=segments
  r.setdefault('source_revisions',[]).append({'version':'6.0.0','method':'source_reconciliation_v6','reviewed_at':'2026-10-08','reason':reason,'original_text':old['text'],'original_sha256':sha(old['text']),'original_source_refs':old['source_refs'],'source_refs':copy.deepcopy(old['source_refs']),'source_segments':copy.deepcopy(old.get('source_segments',[])),'previous_review':copy.deepcopy(old.get('review')),'previous_structured':copy.deepcopy(old.get('structured')),'previous_constraints':copy.deepcopy(old.get('constraints',[]))})
  r['source_fidelity']={'status':status,'method':'source_reconciliation_v6','reviewed_at':'2026-10-08','reason':reason,'text_operation':'Originalfragmente in Lesereihenfolge mit Satzzeichen getrennt; Klammern und Schrägstriche machen verbundene Tabellenzellen kenntlich. Keine Ergänzung einer materiellen Regel.'}
  r['source_assignment_review']={'method':'source_reconciliation_v6','reviewer':'ChatGPT','reviewed_at':'2026-10-08','reason':reason,'scope':'Quellenwortlaut, ausgewählte Tabellenzellen, Eigentümer und Belegspannen geprüft; bestehender semantischer Prüfstatus und offene Quellenunsicherheiten bleiben bestehen.'}
  def evidence(pidx):
   indices=list(range(len(parts))) if pidx is None else list(pidx)
   start=min(segments[i]['start'] for i in indices);end=max(segments[i]['end'] for i in indices)
   er=unique([z for i in indices for z in parts[i]['source_refs']])
   return {'quote':text[start:end],'source_span':{'start':start,'end':end},'source_refs':er,'parent_source_refs':er,'locator_status':'requirement_source_pending_fact_reanchor'}
  for f in r.get('structured',{}).get('facts',[]):
   f['evidence']=evidence((fact_parts or {}).get(f['id']))
   if fact_context and f['id'] in fact_context:f['evidence']['context_source_refs']=fact_context[f['id']]
  for rule in r.get('structured',{}).get('rules',[]):rule['evidence']=evidence(None)
  if r.get('structured',{}).get('residual_spans'):
   r['structured']['residual_spans']=[{'start':0,'end':len(text),'reason':'Vorhandene Modellierungsgrenze nach Wortlautkorrektur: '+ ' '.join(unique(x.get('reason','') for x in old['structured']['residual_spans']))}]
  fm={f['id']:f for f in r.get('structured',{}).get('facts',[])}
  for c in r.get('constraints',[]):
   c['source_refs']=fm.get(c.get('fact_id'),{}).get('evidence',{}).get('source_refs',refs)
  patches.append({'requirement_id':r['id'],'baseline_index':v.rlist.index(old),'before_sha256':sha(old),'after':r,'owners_before':sorted(ownerindex[r['id']]),'reason':reason})
  return r

 # Thirty separate altitude rows: shared labels do not make their package meanings interchangeable.
 pasture=[1829,1831,1833,1834,1835,1836,1837,1838,1839,1840,1841,1842]
 for idx in pasture:
  r=begin(idx);g=groups_by_quote(r['source_refs']);assert len(g)==3
  elevation=next(p for p in g if re.search(r'(?:bis|über|400)\s',p['text']) and not '€' in p['text'])
  density=next(p for p in g if re.fullmatch(r'[24] GVE',p['text']))
  payment=next(p for p in g if '€' in p['text'])
  code=int(re.search(r'\((\d+)\)',payment['text']).group(1));assert ownerindex[r['id']]=={f'nw-2023-vns-{code}'}
  stage=1 if code%2 else 2
  parts=[fragment('doc-16',7,[0]),fragment('doc-16',7,[stage]),fragment('doc-16',7,[3,4,5,6,7]),elevation,density,payment]
  parts[3]['join_before']=': '
  fm={};fc={}
  for f in r['structured']['facts']:
   label=f['subject']['label'];fm[f['id']]=[2,3] if 'Höhenlage' in label or 'Zeitraum' in label else [4] if 'Besatzobergrenze' in label else [3]
   if 'Besatzobergrenze' in label:fc[f['id']]=['a-dafa8f866789bb32']+ [a['id'] for a in v.oldanns.values() if a['doc']=='doc-18' and a['page']==18 and a.get('quote')==v.oldanns['a-dafa8f866789bb32']['quote'] and not a['id'].startswith('fact-')]
   if 'Abschluss' in label:fc[f['id']]=['a-444c5ee6ec7be15e']+ [a['id'] for a in v.oldanns.values() if a['doc']=='doc-18' and a['page']==18 and a.get('quote')==v.oldanns['a-444c5ee6ec7be15e']['quote'] and not a['id'].startswith('fact-')]
  finish(parts,'table_transcription','Tabelle 1 wörtlich nach Kopf, Extensivierungsstufe, Höhenlage/Zeitraum, Besatzspalte und Paketzelle transkribiert. Der redaktionelle Verweis „sonstige Bedingungen und Kleinstflächenausnahme siehe Auflagen“ entfällt. Kein GVE/ha-Nenner ergänzt; die zwölf unterschiedlichen Pakete bleiben getrennt.',fm,fc)
 meadow=[1851,1852,1853,1855,1856,1857,1858,1859,1860,1861,1862,1863,1864,1865,1866,1867,1868,1869]
 # Package number and date must occupy the same actual x-column, independently of PyMuPDF sort order.
 for idx in meadow:
  r=begin(idx);owner=next(iter(ownerindex[r['id']]));assert len(ownerindex[r['id']])==1
  code=owner.rsplit('-',1)[1];m=v.measures[owner];codeparts=groups_by_quote([z for z in m['code_source_refs'] if v.oldanns[z]['doc'] in ['doc-16','doc-18']])
  codepart=next(p for p in codeparts if re.search(r'\b'+code+r'\b',p['text']))
  oldparts=groups_by_quote(r['source_refs']);elev=next(p for p in oldparts if not p['text'].startswith('ab '));date=next(p for p in oldparts if p['text'].startswith('ab '))
  stage=1 if int(code)%2 else 2
  parts=[fragment('doc-16',8,[1 if stage==1 else 2]),fragment('doc-16',8,[27]),codepart,fragment('doc-16',8,[3,4,5,6,7,8]),elev,date]
  parts[2]['join_before']=' ';parts[4]['join_before']=': '
  fm={};fc={}
  for f in r['structured']['facts']:
   label=f['subject']['label'];fm[f['id']]=[3,4] if 'Höhenlage' in label else [5] if 'Schnitt' in label else [4]
   if 'Schnitt' in label:
    fc[f['id']]=['a-25eb3540f04c577a']+[a['id'] for a in v.oldanns.values() if a['doc']=='doc-18' and a['page']==19 and a.get('quote')==v.oldanns['a-25eb3540f04c577a']['quote'] and not a['id'].startswith('fact-')]
   else:
    fc[f['id']]=[a['id'] for a in v.oldanns.values() if a['doc'] in ['doc-16','doc-18'] and a.get('quote','').startswith('Zulässige Pflege- und Düngemaßnahmen sind grundsätzlich vor den in Klammern') and not a['id'].startswith('fact-')]
  finish(parts,'table_transcription','Tabelle 2 wörtlich nach Stufe, Paketspalte, Höhenlage/Klammertermin und Mähtermin transkribiert. „Reguläres Ende … vor“ ist eine redaktionelle Auslegung und steht nun ausschließlich in den zugehörigen strukturierten Fakten mit Beleg der Grundregel. Alle 18 unterschiedlichen Paketzeilen bleiben erhalten.',fm,fc)
 for idx in [1817,1818,1819,1820]:
  r=begin(idx);p=groups_by_quote(r['source_refs']);assert len(p)==2
  use=next(z for z in p if z['text'].startswith('bei '));alt=next(z for z in p if not z['text'].startswith('bei '))
  finish([use,fragment('doc-16',6,[9]),alt],'table_transcription','Originale Nutzungszeile und Höhenlagenspalte statt eines nachformulierten Fließtexts. Nutzung und Höhenklasse bleiben dem jeweiligen Paket zugeordnet.',{f['id']:[1,2] for f in r['structured']['facts']})

 # Exact original conversion table: explanatory warning belongs to the model notes.
 r=begin(1830)
 parts=[fragment('doc-16',13,[0]),fragment('doc-16',13,[1])]+[fragment('doc-16',13,[i,i+1]) for i in range(2,18,2)]
 parts[1]['join_before']='. '
 r=finish(parts,'table_transcription','Den vollständigen Umrechnungsschlüssel einschließlich Altersgruppen wörtlich transkribiert. Der bisherige redaktionelle Satz über Mindesttierbestände wird aus dem Quellenwortlaut entfernt; die Modellierungsgrenze bleibt in coverage_note dokumentiert.')
 r['structured']['coverage_note']+=' Die Zahlen sind Umrechnungsfaktoren zur Ermittlung des Viehbesatzes und werden nicht als Mindesttierbestände oder Besatzdichten behandelt.'

 # Synthetic prose: exact original footnote or already linked source fragments replace summaries.
 for idx in [1771,1778,1793,1796,1800,1812,1827,1893,1901,1908]:
  r=begin(idx);parts=groups_by_quote(r['source_refs'])
  finish(parts,'contextual_transcription' if len(parts)>1 else 'source_transcription','Die Originalformulierungen der vorhandenen Quellenstellen ersetzen die zusammenfassende Altfassung; Fußnotennummern und ursprüngliche Paketbezeichnungen bleiben sichtbar. Faktenwerte und zugehörige Maßnahmen bleiben erhalten.')

 # Two dates from adjacent, different packages: join source heading with its own exact date cell.
 for idx in [1773,1776]:
  r=begin(idx);owner=next(iter(ownerindex[r['id']]));assert len(ownerindex[r['id']])==1
  m=v.measures[owner];heads=groups_by_quote(m['title_source_refs']);parts=[heads[0],*groups_by_quote(r['source_refs'])]
  fm={f['id']:[len(parts)-1] if f.get('unit')=='date' else list(range(len(parts))) for f in r['structured']['facts']}
  finish(parts,'contextual_transcription','Originaler Pakettitel und die dazugehörige Datumszelle zusammengeführt. Die beiden identisch lautenden Februardaten liegen in unterschiedlichen Paketzeilen und werden nicht zu einer einzigen Auflage vermischt.',fm)

 # The same annotation spans two legally different plot-size sentences. Tighten each separately.
 for idx,sentence in [(1680,'Für die Maßnahmen der Nummer 7, 8, 10, 11, 12 und 13 gilt eine Mindestschlaggröße von 0,1 Hektar.'),(1697,'Für die Maßnahme der Nummer 9 gilt eine Mindestschlaggröße von 0,01 Hektar.')]:
  r=begin(idx)
  p=fragment('doc-15',20,[23,24],clips={24:'Hektar.'}) if idx==1680 else fragment('doc-15',20,[24],clips={24:sentence})
  assert p['text']==sentence,(p['text'],sentence)
  finish([p],'source_transcription','Die ursprüngliche Mindestschlaggrößenregel wird wörtlich und mit eigenen engen Wort-/Zeilenboxen übernommen. 0,1 Hektar für Nummern 7/8/10/11/12/13 und 0,01 Hektar für Nummer 9 sind verschiedene Regeln trotz früher gemeinsamem Quellenrechteck.')

 # Historic seed-mixture headers: do not silently convert rewritten units/date formats into a quote.
 for idx,col in [(1638,'A'),(1639,'B')]:
  r=begin(idx);isA=col=='A'
  parts=[fragment('doc-06',1,[2,3]),fragment('doc-06',1,[4 if isA else 5]),fragment('doc-06',1,[6 if isA else 7]),fragment('doc-06',1,[12]),fragment('doc-06',1,[8 if isA else 9]),fragment('doc-06',1,[13]),fragment('doc-06',1,[10 if isA else 11]),fragment('doc-06',1,[14]),fragment('doc-06',1,[15 if isA else 16])]
  for j in [4,6,8]:parts[j]['join_before']=': '
  fm={f['id']:([5,6] if f.get('unit')=='kg/ha' else [7,8] if f.get('unit')=='count' else [3,4]) for f in r['structured']['facts']}
  finish(parts,'table_transcription','Spaltenkopf '+col+', Dauer, Saatzeit, Saatstärke und Mindestartenzahl am Original transkribiert; die benachbarte A/B-Spalte wird nicht mit übernommen.',fm)
 # B composition: evidence for perennial legume species previously pointed at grass species.
 r=begin(1641)
 parts=[fragment('doc-06',1,[5]),fragment('doc-06',1,[18]),fragment('doc-06',1,[27,28,29]),fragment('doc-06',1,[30]),fragment('doc-06',1,[61,62,64]),fragment('doc-06',1,[70,71]),fragment('doc-06',1,[72]),fragment('doc-06',1,[76,77]),fragment('doc-06',1,[78,79,80])]
 for j in [2,4,6,8]:parts[j]['join_before']=': '
 fm={}
 for f in r['structured']['facts']:
  label=f['subject']['label'];val=f.get('value');mx=f.get('max_value')
  fm[f['id']]=[7,8] if 'Mehrjährige' in label or (val,mx)==(5,25) else [5,6] if 'Einjährige' in label or (val,mx)==(0,20) else [3,4] if 'Zwischenfrucht' in label or (val,mx)==(10,25) else [1,2]
 finish(parts,'table_transcription','Mischung B zeilen- und spaltengenau transkribiert. Der Beleg für die Mindestzahl mehrjähriger Leguminosenarten zeigt jetzt auf die entsprechende Leguminosenzelle statt auf die Gräserzelle. Zahlenwerte bleiben unverändert.',fm)
 semantic_notes.append({'requirement_id':r['id'],'fact_id':'fact-4e5cbe9f87ed3add','issue':'Beleg zeigte vorher Gräser statt mehrjährige Leguminosen','action':'Eigene Belegspanne und Zellen für mehrjährige Leguminosen zugewiesen; Wert >=2 bleibt.'})
 # Current seed-mixture heading has exact original quantities and basis.
 r=begin(1722);parts=[fragment('doc-11',1,[2]),fragment('doc-11',1,[3,4]),fragment('doc-11',1,[5,6]),fragment('doc-11',1,[7,8])]
 fm={f['id']:[2] if f.get('unit')=='kg/ha' else [3] if f.get('unit')=='count' else [0] for f in r['structured']['facts']}
 finish(parts,'table_transcription','Originale Buntbrachen-Tabelle einschließlich ausdrücklich genannter Gewichts-Prozent als Tabellenabschrift. Keine Umformulierung in zusätzliche Regeltexte.',fm)

 # Current seed composition: use original German/botanical names and printed table values.
 # Assemble group label, group bound, and each source row. Symbols x are retained as source text.
 seedgroups={
 1723:([22],[23],[[11,12,13,14],[15,16,17,18],[19,20,21],[24,25,26],[27,28,29],[30,31,32]]),
 1724:([49],[45,50],[[33,34,35],[36,37,38],[39,40,41],[42,43,44],[46,47,48],[51,52,53],[54,55,56],[57,58,59],[60,61,62]]),
 1725:([72],[73],[[63,64,65],[66,67,68],[69,70,71],[74,75,76],[77,78,79],[80,81,82]]),
 1726:([95],[96],[[83,84,85],[86,87,88],[89,90,91],[92,93,94],[97,98,99],[100,101,102],[103,104,105],[106,107,108]]),
 1727:([121],[122,123],[[109,110,111],[112,113,114],[115,116,117],[118,119,120],[124,125,126],[127,128,129],[130,131,132]]),
 1728:([133],[137],[[134,135,136],[138,139,140]])}
 for idx,(label,amount,rows) in seedgroups.items():
  r=begin(idx);parts=[fragment('doc-11',1,label),fragment('doc-11',1,amount)]+[fragment('doc-11',1,row) for row in rows]
  parts[1]['join_before']=': '
  fm={}
  for f in r['structured']['facts']:
   sub=f['subject']['label'];val=f.get('value');mx=f.get('max_value');part=[0,1]
   # Value/subject matching only picks among explicitly hand-reviewed source rows.
   if idx==1723:
    part=[2] if 'Rohrglanzgras' in sub or ('Flächen' in sub and val==1) else [3] if 'Knaulgras' in sub else [1,4,5,6,7]
   if idx==1724:
    part=[5] if 'Buchweizen' in sub or ('Flächen' in sub and val==20) else [10] if 'Phacelia' in sub or ('Flächen' in sub and val==7) else [2] if 'Borretsch' in sub or ('Flächen' in sub and val==5) else [0,1]
   if idx==1725:
    part=[4] if 'Futterkohl' in sub or ('Flächen' in sub and val==3) else [7] if 'Gelbsenf' in sub or ('Flächen' in sub and val==5) else [0,1]
   if idx==1728:part=[3] if 'Waldstauden' in sub or ('Flächen' in sub and val==10) else [0,1,2,3]
   fm[f['id']]=part
  if idx==1723:
   # 0–3 % spans the four trailing species, not the entire grass group. Keep geometry grouping evident.
   parts=[parts[0],*parts[2:4],*parts[4:],parts[1]]
   parts[1]['join_before']=': ';parts[3]['join_before']='; ('
   for j in [4,5,6]:parts[j]['join_before']=' / '
   parts[7]['join_before']='): '
   mapping={0:0,1:7,2:1,3:2,4:3,5:4,6:5,7:6};fm={fid:[mapping[i] for i in pp] for fid,pp in fm.items()}
  finish(parts,'table_transcription','Originale Buntbrachen-Saatmischung nach Gruppenzelle, verbundenem Mengenfeld und Artenzeilen transkribiert. Die Zellgruppierung bleibt in getrennten Belegsegmenten nachvollziehbar; Mengenwerte und Paketzuordnung bleiben erhalten.',fm)

 # Sanity checks stay limited to claims made by this proposal.
 checks=[]
 for p in patches:
  r=p['after'];assert p['before_sha256']==sha(oldr[r['id']]);assert ownerindex[r['id']]
  for s in r['source_segments']:
   assert 0<=s['start']<s['end']<=len(r['text'])
   assert s['source_refs'] and all(z in newanns or z in v.oldanns for z in s['source_refs'])
  for f in r.get('structured',{}).get('facts',[])+r.get('structured',{}).get('rules',[]):
   ev=f['evidence'];s=ev['source_span'];assert ev['quote']==r['text'][s['start']:s['end']]
   assert all(z in newanns or z in v.oldanns for z in ev['source_refs'])
  beforefacts=oldr[r['id']].get('structured',{}).get('facts',[]);afterfacts=r.get('structured',{}).get('facts',[])
  def core(f):return {k:v for k,v in f.items() if k!='evidence'}
  assert list(map(core,beforefacts))==list(map(core,afterfacts)),r['id']
 checks.append({'name':'Every proposed replacement preserves fact IDs, values, operators, modality, scope, units, and extraction metadata; only evidence changes','passed':True,'requirements':len(patches)})
 checks.append({'name':'Every fact/rule quote equals its exact new source_span','passed':True})
 checks.append({'name':'All preserved canonical owners and no requirement ID merges','passed':True})
 needed={z for p in patches for z in p['after']['source_refs']}
 newanns={k:a for k,a in newanns.items() if k in needed}
 out={'schema_version':'1.0','status':'reviewed_patch_proposal','method':'source_reconciliation_v6','reviewed_at':'2026-10-08','baseline':str(args.baseline),'baseline_requirements_sha256':hashlib.sha256((args.baseline/'data/requirements.json').read_bytes()).hexdigest(),'scope':'Gezielte individuelle Quellenprüfung der beschriebenen 60 NW Altfassungen; keine vollständige Neuprüfung aller Fachfakten oder aller PDF-Inhalte. Keine automatische Bereinigung auf Basis ähnlicher Texte oder Bounding Boxen.','replacements':patches,'annotations_add':list(newanns.values()),'checks':checks,'semantic_findings':semantic_notes,'visual_review_pages':[{'doc':d,'page':p} for d,p in [('doc-16',6),('doc-16',7),('doc-16',8),('doc-16',13),('doc-06',1),('doc-11',1),('doc-15',20)]],'source_pages_read':[{'doc':d,'page':p} for d,p in sorted(page_checks)],'not_merged':[{'ids':['req-beddd986a7bf2d1b','req-d9cbc793555850bf'],'reason':'Verschiedene Mindestgrößen und Maßnahmenklassen trotz gemeinsamer alter Box.'},{'ids':[v.rlist[i]['id'] for i in pasture+meadow],'reason':'Verschiedene Paket-/Stufen-/Höhenlagen-/Zeitvarianten. Gemeinsame Kopf- oder Zahlenboxen beweisen keine semantische Duplikation.'}]}
 out['scope']=out['scope'].replace('60 NW',str(len(patches))+' NW')
 # Every reused/new annotation is separately verified against the newly read original native text.
 import unicodedata
 def normalized(t):return re.sub(r'[^a-z0-9äöüß]','',unicodedata.normalize('NFC',t).lower())
 allanns={**v.oldanns,**newanns};checked_pages={};mismatches=[]
 for aid in sorted(needed):
  a=allanns[aid];key=(a['doc'],a['page'])
  if key not in checked_pages:
   page=v.pdfs[a['doc']][a['page']-1]
   checked_pages[key]=[normalized(page.get_text(sort=order)) for order in [False,True]]
  if not any(normalized(a['quote']) in t for t in checked_pages[key]):mismatches.append(aid)
 assert not mismatches,mismatches
 out['source_quote_check']={'annotation_refs_checked':len(needed),'matching_original_pdf_native_text_after_layout_punctuation_normalization':len(needed),'mismatches':0,'method':'Für jede verwendete Quellenannotation wird der Text in mindestens einer nativen PDF-Lesereihenfolge gesucht; Leerraum, Interpunktion und Trennstriche werden nur für diesen Kontrollvergleich normalisiert. Ergänzend gezielte gerenderte Sichtprüfung.'}
 out['overlay_review']=[{'requirement_index':i,'doc':d,'page':pn,'result':'correct_source_fragments_with_tight_ink_bounds'} for i,d,pn in [(1641,'doc-06',1),(1680,'doc-15',20),(1697,'doc-15',20),(1829,'doc-16',7),(1851,'doc-16',8),(1723,'doc-11',1)]]
 write(args.output/'independent_nw_patch.json',out)
 summary={'replacements':len(patches),'new_annotations':len(newanns),'statuses':dict(collections.Counter(p['after']['source_fidelity']['status'] for p in patches)),'facts_preserved':sum(len(p['after'].get('structured',{}).get('facts',[])) for p in patches),'rules_preserved':sum(len(p['after'].get('structured',{}).get('rules',[])) for p in patches),'source_pages_read':len(page_checks),'checks':checks,'semantic_findings':semantic_notes}
 write(args.output/'independent_nw_summary.json',summary)
 print(json.dumps(summary,ensure_ascii=False))
if __name__=='__main__':main()
