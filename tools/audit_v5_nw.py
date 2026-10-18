#!/usr/bin/env python3
"""NW V5 assignment audit: author a staged patch; never modifies canonical files by default.

All textual additions below are explicit page/line selections inspected against the
supplied PDFs. Existing facts survive source-context repairs. Use --apply only on a
reviewed staging patch; the root integration applies regional patches sequentially.
PDFs remain unchanged. PyMuPDF is needed for authoring, not for the shipped dashboard.
"""
from __future__ import annotations
import argparse, collections, copy, hashlib, json, re, unicodedata
from pathlib import Path
import fitz
from refine_sources import ink_trim
ROOT=Path(__file__).resolve().parents[1]
METHOD='pdf_assignment_audit_v5'
DAY='2026-10-08'
ORIGIN='nw-pdf-assignment-v5'

def read(p): return json.loads(p.read_text(encoding='utf-8'))
def write(p,v): p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(v): return hashlib.sha256((v if isinstance(v,str) else json.dumps(v,ensure_ascii=False,sort_keys=True)).encode()).hexdigest()
def uniq(v): return list(dict.fromkeys(v))
def slug(s):return re.sub(r'[^a-z0-9]+','_',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).strip('_')
def ref(f):return {'op':'fact','fact_id':f['id']}
def allof(*fs):return {'op':'all','args':[ref(f) for f in fs]}
def anyof(*fs):return {'op':'any','args':[ref(f) for f in fs]}
def join_lines(lines):
    result=''
    for line in lines:
        s=unicodedata.normalize('NFC',line['text']).replace('\u00a0',' ').strip()
        if not result: result=s;continue
        first=s.split()[0].lower().strip('.,;:()') if s.split() else ''
        if re.search(r'\w-$',result) and re.match('[a-zäöüß]',s) and first not in ['und','oder','bzw','sowie','bis']:
            result=result[:-1]+s
        else:result+=' '+s
    return result

class Audit:
    def __init__(self,root):
        self.root=root
        self.rlist=read(root/'data/requirements.json');self.reqs={r['id']:r for r in self.rlist};self.oldreqs=copy.deepcopy(self.reqs)
        self.alist=read(root/'data/annotations.json');self.anns={a['id']:a for a in self.alist};self.oldanns=copy.deepcopy(self.anns)
        self.measures={p.stem:read(p) for p in sorted((root/'data/measures').glob('nw-*.json'))};self.oldmeasures=copy.deepcopy(self.measures)
        self.rels=read(root/'data/relations.json');self.oldrels=copy.deepcopy(self.rels)
        self.pages={};self.pdfs={};self.pix={};self.current=None;self.reasons={};self.new_keys={};self.groups=[];self.assignments=[];self.inherited={};self.mirror_repairs=[]
        for i in range(5,19):
            doc=f'doc-{i:02d}';d=fitz.open(root/f'web/pdf/{doc}.pdf');self.pdfs[doc]=d
            for pn,p in enumerate(d,1):
                lines=[]
                for b in p.get_text('dict',sort=True)['blocks']:
                    for line in b.get('lines',[]):
                        text=''.join(s['text'] for s in line['spans']).strip()
                        if text:lines.append({'i':len(lines),'doc':doc,'page':pn,'text':text,'box':list(line['bbox'])})
                self.pages[doc,pn]=lines
    def owners(self,rid):return sorted(mid for mid,m in self.measures.items() if rid in m['requirement_ids'])
    def select(self,spans):
        return [line for doc,pn,lo,hi in spans for line in self.pages[doc,pn] if lo<=line['i']<=hi]
    def annotation(self,key,doc,pn,lines,owners,field,label,*,kind='requirement'):
        aid='a-v5-nw-'+sha(key+':'+doc+':'+str(pn))[:16]
        if aid in self.anns:
            a=self.anns[aid]
            for mid in owners:
                o={'measure_id':mid,'field_id':field,'kind':kind,'label':label[:180]}
                if o not in a['owners']:a['owners'].append(o)
            return aid
        p=self.pdfs[doc][pn-1]
        if (doc,pn) not in self.pix:self.pix[doc,pn]=p.get_pixmap(matrix=fitz.Matrix(2,2),colorspace=fitz.csGRAY,alpha=False)
        runs=[{'text':x['text'],'box':[round(v,3) for v in ink_trim(x['box'],self.pix[doc,pn],2,p.rect)]} for x in lines]
        a={'id':aid,'doc':doc,'page':pn,'quote':join_lines(lines),'boxes':[x['box'] for x in runs],'text_runs':runs,'locator_status':'verified_pdf_lines_v5',
           'geometry_refinement':{'version':ORIGIN,'method':['original_pdf_text_lines','original_pdf_raster_ink'],'source_line_indices':[x['i'] for x in lines]},
           'owners':[{'measure_id':mid,'field_id':field,'kind':kind,'label':label[:180]} for mid in owners]}
        assert a['boxes']
        self.anns[aid]=a;return aid
    def source(self,key,spans,owners,rid,label,mirror=False):
        chosen=self.select(spans);groups=collections.OrderedDict()
        for line in chosen:groups.setdefault((line['doc'],line['page']),[]).append(line)
        text='';refs=[];segs=[]
        for (doc,pn),lines in groups.items():
            part=join_lines(lines)
            if text:
                # Only join an actual word split across the physical page boundary.
                first=part.split()[0].lower().strip('.,;:()')
                if re.search(r'\w-$',text) and re.match('[a-zäöüß]',part) and first not in ['und','oder','bzw','sowie','bis']:
                    text=text[:-1]
                    if segs:segs[-1]['end']-=1
                else:text+=' '
            start=len(text);text+=part
            aid=self.annotation(key,doc,pn,lines,owners,rid,label);ar=[aid];refs.append(aid)
            if mirror and doc=='doc-16':
                target_lines=self.pages['doc-18',pn+12]
                # Duplicate pair was verified by text and raster, so line index and coordinates are identical.
                ml=[target_lines[x['i']] for x in lines]
                assert [x['text'] for x in ml]==[x['text'] for x in lines]
                bid=self.annotation(key,'doc-18',pn+12,ml,owners,rid,label);refs.append(bid);ar.append(bid)
            if mirror and doc=='doc-17':
                ml=[self.pages['doc-18',26][x['i']] for x in lines]
                assert [x['text'] for x in ml]==[x['text'] for x in lines]
                bid=self.annotation(key,'doc-18',26,ml,owners,rid,label);refs.append(bid);ar.append(bid)
            segs.append({'start':start,'end':len(text),'source_refs':ar})
        return text,refs,segs
    def snapshot(self,rid,reason):
        r=self.reqs[rid]
        if rid not in self.reasons:
            r.setdefault('source_revisions',[]).append({'version':'5.0.0','method':METHOD,'reviewed_at':DAY,'reason':reason,
                'original_text':r['text'],'original_sha256':sha(r['text']),'original_source_refs':copy.deepcopy(r['source_refs']),
                'source_refs':copy.deepcopy(r['source_refs']),'source_segments':copy.deepcopy(r.get('source_segments',[])),
                'previous_review':copy.deepcopy(r.get('review')),'previous_structured':copy.deepcopy(r.get('structured',{})),
                'previous_constraints':copy.deepcopy(r.get('constraints',[]))})
        self.reasons.setdefault(rid,[]).append(reason)
        return r
    def new(self,key,spans,owners,reason,*,context=False,status=None,mirror=False,kind='general'):
        rid='req-v5-nw-'+sha(key)[:16];assert rid not in self.reqs
        text,refs,segs=self.source(key,spans,owners,rid,reason,mirror=mirror)
        status=status or ('reviewed_context' if context else 'reviewed_no_fact')
        r={'id':rid,'kind':kind,'text':text,'source_refs':refs,'source_segments':segs,'constraints':[],
           'review':{'status':status,'method':METHOD,'reviewer':'ChatGPT','reviewed_at':DAY,'reason':reason,'input_sha256':sha(text)},
           'structured':{'schema_version':'2.0','status':'partial','facts':[],'rules':[],
             'residual_spans':[{'start':0,'end':len(text),'reason':reason}],
             'coverage_note':'Zusammenhängende Originalklausel mit enger zeilenweiser Provenienz. Atomare Fakten bilden nur ausdrücklich modellierte Inhalte ab; Verweise und Verwaltungsermessen bleiben im Quellenkontext.'}}
        if context:r['role']='source_context'
        self.reqs[rid]=r;self.new_keys[key]=rid;self.reasons[rid]=[reason];self.current=r
        for mid in owners:
            self.measures[mid]['requirement_ids'].append(rid)
            self.measures[mid]['source_documents']=sorted(set(self.measures[mid]['source_documents'])|{self.anns[s]['doc'] for s in refs})
        return r
    def replace_source(self,rid,key,spans,reason,*,mirror=False):
        r=self.snapshot(rid,reason);text,refs,segs=self.source(key,spans,self.owners(rid),rid,reason,mirror=mirror)
        r['text']=text;r['source_refs']=refs;r['source_segments']=segs
        r['structured']={'schema_version':'2.0','status':'partial','facts':[],'rules':[],'residual_spans':[{'start':0,'end':len(text),'reason':reason}],'coverage_note':reason}
        r['constraints']=[];r['review']={'status':'reviewed_no_fact','method':METHOD,'reviewer':'ChatGPT','reviewed_at':DAY,'reason':reason,'input_sha256':sha(text)}
        self.current=r;return r
    def evidence(self,quote=None):
        r=self.current;start=0 if quote is None else r['text'].index(quote);end=len(r['text']) if quote is None else start+len(quote)
        return {'source_refs':list(r['source_refs']),'source_span':{'start':start,'end':end},'quote':r['text'][start:end]}
    def fact(self,label,*,kind='action',op='required',value=None,modality=None,quote=None,**extra):
        r=self.current;f={'id':'fact-v5-nw-'+sha(r['id']+':'+str(len(r['structured']['facts']))+':'+label)[:16],
            'kind':kind,'subject':{'id':slug(label),'label':label},'operator':op,
            'modality':modality or {'permitted':'permission','prohibited':'prohibition'}.get(op,'obligation'),
            'context':extra.pop('context',label),'evidence':self.evidence(quote),'extraction':{'method':METHOD,'confidence':'high'},**extra}
        if value is not None:f['value']=value
        r['structured']['facts'].append(f);r['review']['status']='reviewed_structured';return f
    def action(self,label,**kw):return self.fact(label,**kw)
    def category(self,label,value=True,**kw):return self.fact(label,kind='category',op='eq',value=value,modality=kw.pop('modality','condition'),**kw)
    def quantity(self,label,value,unit,op='eq',**kw):
        kind=kw.pop('kind','duration' if unit in ['day','year','month','working_day'] else 'date' if unit=='date' else 'quantity')
        dimension=kw.pop('dimension',{'ha':'area','percent':'percentage','date':'date','year':'duration','month':'duration'}.get(unit,kind))
        return self.fact(label,kind=kind,op=op,value=value,unit=unit,dimension=dimension,**kw)
    def rule(self,kind='if',**nodes):
        r=self.current;rule={'id':'rule-v5-nw-'+sha(r['id']+':'+str(len(r['structured']['rules'])))[:16],'kind':kind,'status':'curated','evidence':self.evidence(),**nodes}
        r['structured']['rules'].append(rule);return rule
    def context_prefix(self,rid,key,spans,reason,mirror=False):
        r=self.snapshot(rid,reason)
        prefix,refs,_=self.source(key,spans,self.owners(rid),rid,reason,mirror=mirror)
        oldtext=r['text'];n=len(prefix)+1;r['text']=prefix+' '+oldtext
        r['source_refs']=uniq(refs+r['source_refs']);r['context_prefixes']=r.get('context_prefixes',[])+[{'text':prefix,'source_refs':refs,'role':'source_introduction','method':METHOD}]
        r['source_segments']=[{'start':0,'end':len(prefix),'source_refs':refs}]+[{**s,'start':s['start']+n,'end':s['end']+n} for s in r.get('source_segments',[])]
        for obj in r.get('structured',{}).get('facts',[])+r.get('structured',{}).get('rules',[]):
            e=obj.get('evidence',{})
            if e.get('source_span'):
                e['source_span']={k:v+n for k,v in e['source_span'].items()}
            e['context_source_refs']=uniq(e.get('context_source_refs',[])+refs)
        for span in r.get('structured',{}).get('residual_spans',[]):span['start']+=n;span['end']+=n
        r['source_assignment_review']={'method':METHOD,'reviewer':'ChatGPT','reviewed_at':DAY,'reason':reason,'scope':'Quellenzusammenhang geprüft; vorheriger semantischer Einzelprüfstatus bleibt unverändert.'}
        return r
    def reanchor_refs(self,r,newrefs):
        r['source_refs']=newrefs
        for s in r.get('source_segments',[]):s['source_refs']=newrefs
        for obj in r.get('structured',{}).get('facts',[])+r.get('structured',{}).get('rules',[]):
            e=obj.setdefault('evidence',{});e['source_refs']=newrefs;e['parent_source_refs']=newrefs;e['locator_status']='requirement_source_pending_fact_reanchor'
            e.pop('alignment_coverage',None)
        for c in r.get('constraints',[]):c['source_refs']=newrefs
    def fix_mirrors(self):
        def mirrored(a):
            destpage=a['page']+12
            found=next((x for x in self.anns.values() if x['doc']=='doc-18' and x['page']==destpage and x['boxes']==a['boxes'] and x['quote']==a['quote'] and not x.get('historical_only')),None)
            if found:return found['id']
            aid='a-v5-nw-mirror-'+sha(a['id'])[:14];b=copy.deepcopy(a);b.update({'id':aid,'doc':'doc-18','page':destpage,'owners':[],'locator_status':'verified_duplicate_pdf_region_v5'})
            b['geometry_refinement']={'version':ORIGIN,'method':['verified_identical_pdf_page_text_and_raster','copied_verified_corresponding_region'],'duplicate_of':a['id']}
            self.anns[aid]=b;return aid
        def refs_fixed(refs,label):
            primary=[self.anns[x] for x in refs if self.anns[x]['doc']=='doc-16']
            secondary=[self.anns[x] for x in refs if self.anns[x]['doc']=='doc-18' and self.anns[x]['page']>=13]
            if not primary or not secondary:return refs
            expected=[mirrored(a) for a in primary]
            if all(x in [a['id'] for a in secondary] for x in expected) and len(expected)==len(secondary):return refs
            others=[x for x in refs if self.anns[x]['doc']!='doc-18' or self.anns[x]['page']<13]
            out=uniq(others+expected)
            self.mirror_repairs.append({'field':label,'before_refs':refs,'after_refs':out,'reason':'Identische Anlagenkopie: wiederholten Wortlaut an die richtige Zeile/Spalte der ursprünglichen Paketvariante gebunden.'})
            return out
        for rid,r in list(self.reqs.items()):
            new=refs_fixed(r['source_refs'],rid)
            if new!=r['source_refs']:
                self.snapshot(rid,'Doc-16/Doc-18: identische Anlagenkopie zeilen- und spaltenrichtig verbunden; gleichlautende Termine, Verbote oder Stufen sind keine austauschbaren Fundstellen.')
                self.reanchor_refs(r,new)
        for mid,m in self.measures.items():
            for field in ['title_source_refs','code_source_refs','summary_source_refs']:
                m[field]=refs_fixed(m.get(field,[]),mid+'.'+field)
            for pay in m['payments']:pay['source_refs']=refs_fixed(pay['source_refs'],mid+'.payments.'+pay['id'])
            # Classification evidence is subject-specific too; align only existing paired references.
            for c in m.get('classifications',[]):
                c['source_refs']=refs_fixed(c.get('source_refs',[]),mid+'.classification.'+c['scheme'])
                for e in c.get('evidence_by_class',[]):e['source_refs']=refs_fixed(e.get('source_refs',[]),mid+'.classification.'+e['class_id'])
    def repair_matrix_symbols(self):
        # Current source refinement discarded arrows on a separate line in combined symbols.
        done=[]
        for a in list(self.anns.values()):
            if a['doc'] not in ['doc-14','doc-17','doc-18'] or (a['doc']=='doc-18' and a['page']!=26):continue
            if not any(o.get('kind')=='relation' for o in a.get('owners',[])):continue
            if a.get('quote') not in ['100%↓','+/↓']:continue
            originals=a.get('original_boxes')
            if not originals:continue
            chosen=[]
            for line in self.pages[a['doc'],a['page']]:
                b=line['box'];x=(b[0]+b[2])/2;y=(b[1]+b[3])/2
                if any(o[0]<=x<=o[2] and o[1]<=y<=o[3]+1 for o in originals) and re.fullmatch(r'[+/%↑↓\d\s]+',line['text']):chosen.append(line)
            if not chosen or not any('↓' in l['text'] for l in chosen):continue
            p=self.pdfs[a['doc']][a['page']-1]
            if (a['doc'],a['page']) not in self.pix:self.pix[a['doc'],a['page']]=p.get_pixmap(matrix=fitz.Matrix(2,2),colorspace=fitz.csGRAY,alpha=False)
            runs=[{'text':l['text'],'box':[round(v,3) for v in ink_trim(l['box'],self.pix[a['doc'],a['page']],2,p.rect)]} for l in chosen]
            if runs==a.get('text_runs'):continue
            a['text_runs']=runs;a['boxes']=[x['box'] for x in runs];a['locator_status']='verified_matrix_symbol_lines_v5'
            a['geometry_refinement']={'version':ORIGIN,'method':['original_matrix_cell','all_symbol_lines','original_pdf_raster_ink']}
            done.append(a['id'])
        self.symbol_repairs=done
    def inherit(self,child,parent,rids,reason):
        for rid in rids:
            if rid not in self.measures[child]['requirement_ids']:self.measures[child]['requirement_ids'].append(rid)
            self.inherited[child,rid]={'parent_measure_id':parent,'reason':reason}
        self.measures[child]['source_documents']=sorted(set(self.measures[child]['source_documents'])|set(self.measures[parent]['source_documents']))
    def ownership(self):
        # Reconcile only NW owners of changed fields; retain non-NW and relation ownership.
        affected=set(self.reasons)|{x[1] for x in self.inherited}
        affected_fields=set(affected)
        for rid in sorted(affected):
            for rr in [self.reqs.get(rid,{}),self.oldreqs.get(rid,{})]:
                affected_fields.update(f['id'] for f in rr.get('structured',{}).get('facts',[]))
                affected_fields.update(f['id'] for f in rr.get('structured',{}).get('rules',[]))
        changedmeasures={mid for mid in self.measures if self.measures[mid]!=self.oldmeasures[mid]}
        for aid,a in self.anns.items():
            a['owners']=[o for o in a.get('owners',[]) if not (o.get('measure_id') in self.measures and
                ((o.get('field_id') in affected_fields) or (o.get('measure_id') in changedmeasures and o.get('kind') in ['title','code','summary','payment','classification'])))]
        def owner(refs,mid,fid,kind,label):
            for aid in refs:
                o={'measure_id':mid,'field_id':fid,'kind':kind,'label':label[:180]}
                if o not in self.anns[aid]['owners']:self.anns[aid]['owners'].append(o)
        for rid in sorted(affected):
            r=self.reqs[rid]
            for mid in self.owners(rid):
                owner(r['source_refs'],mid,rid,'requirement',r['text'])
                for f in r.get('structured',{}).get('facts',[]):
                    owner(f.get('evidence',{}).get('source_refs',[]),mid,f['id'],'structured_fact',f['subject']['label'])
                for rule in r.get('structured',{}).get('rules',[]):owner(rule.get('evidence',{}).get('source_refs',[]),mid,rule['id'],'structured_rule',r['text'])
        for mid in sorted(changedmeasures):
            m=self.measures[mid]
            for field in ['title','code','summary']:owner(m.get(field+'_source_refs',[]),mid,field,field,str(m.get(field) or ''))
            for p in m['payments']:owner(p['source_refs'],mid,p['id'],'payment',p['label'])
            for c in m.get('classifications',[]):
                owner(c.get('source_refs',[]),mid,'classification-'+c['scheme'],'classification',c.get('rationale',''))
                for e in c.get('evidence_by_class',[]):owner(e['source_refs'],mid,'classification-'+e['class_id'],'classification',e['class_id'])
        for a in self.anns.values():
            if a['owners']:a.pop('historical_only',None)
            elif a['id'] in self.oldanns or a['id'].startswith('a-v5-nw-mirror-'):a['historical_only']=True
    def finish_facts(self):
        for rid in self.new_keys.values():self._constraints(self.reqs[rid])
        for rid in ['req-7385495917173585','req-e5cebe522eb7cee5']:
            if rid in self.reasons:self._constraints(self.reqs[rid])
    def _constraints(self,r):
        facts=r.get('structured',{}).get('facts',[]);r['constraints']=[]
        def uses(node,fid):
            if not isinstance(node,dict):return False
            return node.get('fact_id')==fid or any(uses(x,fid) for x in node.get('args',[])) or uses(node.get('arg'),fid)
        for f in facts:
            if f.get('unit') and f['operator'] in ['eq','gte','gt','lte','lt','between']:
                c={'dimension':f.get('dimension',f['kind']),'subject':f['subject']['label'],'operator':f['operator'],'value':f.get('value'),'unit':f['unit'],'context':f['context'],'origin':METHOD,'fact_id':f['id'],'modality':f['modality'],'source_refs':f['evidence']['source_refs']}
                for k in ['max_value','scope','temporal','animal_types','animal_labels']:
                    if k in f:c[k]=copy.deepcopy(f[k])
                cr=[rule['id'] for rule in r['structured']['rules'] if any(uses(rule.get(k),f['id']) for k in ['condition','then','body','exception'])]
                if cr:c['condition_rule_ids']=cr
                r['constraints'].append(c)


def additions(v):
    old=[m for m in sorted(v.measures) if m.startswith('nw-2014-aum-')]
    new=[m for m in sorted(v.measures) if m.startswith('nw-2023-aum-')]
    vns=[m for m in sorted(v.measures) if m.startswith('nw-2023-vns-')]
    # Complete missing sections, not page-wide catch-all annotations.
    sections=[
      ('old_legal_basis',[('doc-10',1,19,21),('doc-10',2,0,33)],old,'Rechtsgrundlagen und Förderzweck, Nr. 1.1; als gemeinsamer Quellenkontext erhalten. Externe Rechtsakte werden nicht als mitgelieferter Volltext behauptet.',True),
      ('old_discretion',[('doc-10',2,35,37)],old,'Nr. 1.2: fehlenden Rechtsanspruch, pflichtgemäßes Ermessen und Haushaltsvorbehalt gemeinsam erfasst.',False),
      ('old_programme_scope',[('doc-10',3,0,9)],old,'Nr. 2: ausdrücklich aufgezählte Fördermaßnahmen und Finanzierungskontext; keine einzelne Bewirtschaftungsauflage.',True),
      ('old_grant_type',[('doc-10',5,10,17)],old,'Nr. 6: Projektförderung, Festbetragsfinanzierung und Zuschuss als gemeinsamer Förderkontext.',True),
      ('old_shortfall',[('doc-10',19,22,25)],['nw-2014-aum-d','nw-2014-aum-e'],'Nr. 12.1.7: gemeinsamer Kürzungsverweis ausschließlich für Blühstreifen und Zwischenfrüchte, nicht für alle AUM.',False),
      ('old_rejection',[('doc-10',20,25,26)],old,'Nr. 12.3.2: Ablehnung oder Rücknahme bei fehlenden allgemeinen oder maßnahmenspezifischen Voraussetzungen.',False),
      ('old_area_settlement',[('doc-10',20,28,32)],old,'Nr. 12.3.3: festgestellte statt beantragter Fläche und Rückzahlung zu Unrecht gewährter Mittel; vollständige Verwaltungsklausel.',False),
      ('old_offset',[('doc-10',21,1,2)],old,'Nr. 12.3.4: Verrechnung von Rückforderungsbetrag und Zinsen mit späteren Zahlungen.',False),
      ('old_authority_error',[('doc-10',21,4,8)],old,'Nr. 12.3.5: Behördenirrtum und ausdrücklich genannte Zwölfmonatsausnahme zusammengehalten.',False),
      ('old_area_sanctions',[('doc-10',21,12,15)],old,'Nr. 12.4.1: Kürzungs-/Ausschlussverweis bei Flächenabweichungen; Prozentsätze stehen hier nicht.',False),
      ('old_cross_compliance_sanctions',[('doc-10',21,17,23)],old,'Nr. 12.4.2: betriebsweite Cross-Compliance-Verstöße und Zurechenbarkeit vollständig als gemeinsame Sanktionsregel.',False),
      ('old_commitment_sanctions',[('doc-10',21,25,29),('doc-10',22,0,7)],old,'Nr. 12.4.3: Schwere/Ausmaß/Dauer/Häufigkeit, Einzelfallabweichung, Rückforderung und Ausschluss bis zum Folgejahr als vollständiger Abschnitt.',False),
      ('old_combination_reference',[('doc-10',22,9,11)],old,'Nr. 12.5: Verweis auf mitgelieferte Kombinationsmatrix Anlage 5.',True),
      ('old_authority',[('doc-10',22,27,27)],old,'Nr. 13.2: Bewilligungsbehörde; gemeinsamer Verfahrenskontext.',True),
      ('old_annual_payment',[('doc-10',23,1,2)],old,'Nr. 13.4: jährlicher Auszahlungsantrag mit dem Sammelantrag für das laufende Verpflichtungsjahr.',False),
      ('old_forms',[('doc-10',23,4,8)],old,'Nr. 13.5: vorgeschriebene Formulare und ANBest-P mit ausdrücklich genannten Ausnahmen.',False),
      ('old_proof',[('doc-10',23,10,14)],old,'Nr. 13.6: vollständige Bestandteile des Verwendungsnachweises.',False),
      ('old_control',[('doc-10',23,16,17)],old,'Nr. 13.7: Verwaltungs- und Vor-Ort-Kontrollen; keine zusätzliche Pflichtenliste aus der verwiesenen Verordnung erfunden.',True),
      ('old_parcel_id',[('doc-10',23,19,20)],old,'Nr. 13.8: Identifizierung nach Feldblocksystem.',True),
      ('old_effective_dates',[('doc-10',24,0,3)],old,'Nr. 14: Inkrafttreten/Außerkrafttreten und Änderungsnachweise sind Quellenstand, keine wiederkehrende Antragsfrist.',True),
      ('new_legal_basis',[('doc-15',1,18,18),('doc-15',2,0,17)],new,'Nr. 1.1: vollständiger Rechtsgrundlagenabschnitt; Geltungsfassung unverändert historisch eingeordnet.',True),
      ('new_discretion',[('doc-15',2,19,21)],new,'Nr. 1.2: fehlender Anspruch, Ermessen und Haushaltsvorbehalt.',False),
      ('new_programme_scope',[('doc-15',2,24,32)],new,'Nr. 2: Mehrausgaben und Aufzählung der Fördergegenstände als gemeinsamer Kontext.',True),
      ('new_grant_type',[('doc-15',4,19,22),('doc-15',5,0,3)],new,'Nr. 6: Art der Zuwendung vollständig über den Seitenwechsel erfasst.',True),
      ('new_combination_reference',[('doc-15',19,22,25)],new,'Nr. 14.4: Verweis auf Kombinationen mit AUM, VNS, Ökolandbau und Ökoregelungen in Anlage 4.',True),
      ('new_application_procedure',[('doc-15',20,3,4)],new,'Nr. 15.1: Grundantragsverfahren; der verwiesene Paragraph liegt nicht als eigener Volltext vor.',False),
      ('new_annual_payment',[('doc-15',20,9,11)],new,'Nr. 15.3: jährliche Auszahlung auf fristgerechten Zahlungsantrag im Sammelantrag.',False),
      ('new_conditions',[('doc-15',20,13,16)],new,'Nr. 15.4: ANBest-P einschließlich Ausnahmen; nicht als eigene Bewirtschaftungsauflage aus den nicht mitgelieferten Nebenbestimmungen ausgelegt.',True),
      ('new_proof',[('doc-15',20,18,21)],new,'Nr. 15.5: Verwendungsnachweis mit Grundantrag, Bescheid, Zahlungsantrag, Erklärung und Flächenverzeichnis.',False),
      ('new_effective_dates',[('doc-15',20,27,27),('doc-15',21,0,6)],new,'Nr. 16: Inkrafttreten, Aufhebung der alten Richtlinie und Außerkrafttreten mit Änderungsnachweisen. PDF-Fassung nennt zusätzlich Gültig bis 03.03.2026.',True),
      ('vns_legal_basis',[('doc-18',1,9,35)],vns,'Nr. 1.1: Förderzweck und Rechtsgrundlagen vollständig erfasst. Die im gelieferten PDF vorhandenen Platzhalter […] bleiben sichtbar und werden nicht ergänzt.',True),
      ('vns_discretion',[('doc-18',1,36,38)],vns,'Nr. 1.1 Schlussabsatz: kein Rechtsanspruch, behördliches Ermessen und verfügbare Haushaltsmittel.',False),
      ('vns_programme_scope',[('doc-18',1,42,44),('doc-18',2,0,3)],vns,'Nr. 2.1: vollständige Liste der Fördergegenstände und Verweis auf Anlage 1 als gemeinsamer Kontext.',True),
      ('vns_grant_type',[('doc-18',3,38,43),('doc-18',4,0,1)],vns,'Nr. 6.1–6.3: Projektförderung, Festbetrag und Zuschuss.',True),
      ('vns_grant_basis',[('doc-18',4,3,5)],vns,'Nr. 6.4: Bemessung nach Fläche und vereinbarten Nutzungsbeschränkungen bzw. Leistungen; Einzelbasis der jeweiligen Prämie bleibt maßgeblich.',True),
      ('vns_funding',[('doc-18',4,7,11)],vns,'Nr. 6.5: EU-/Landesfinanzierung und Ausnahme Paket 5560 als Finanzierungs-, nicht Förderprämienprozentsatz.',True),
      ('vns_combination_reference',[('doc-18',4,19,26)],vns,'Nr. 7.1.1: Kombinationen gemäß Anlage 2 sowie jährlicher Abgleich durch EU-Zahlstelle.',True),
      ('vns_rejection',[('doc-18',6,36,37)],vns,'Nr. 7.3.3: kann abgelehnt oder zurückgenommen werden; Behördenentscheidung bleibt als Möglichkeit erhalten.',False),
      ('vns_area_settlement',[('doc-18',6,39,43)],vns,'Nr. 7.3.4: Flächenfeststellung und Rückzahlung zu Unrecht gewährter Zuwendungen.',False),
      ('vns_offset',[('doc-18',7,1,2)],vns,'Nr. 7.3.5: Verrechnung von Rückforderungen samt Zinsen mit künftigen Zahlungen.',False),
      ('vns_authority_error',[('doc-18',7,4,8)],vns,'Nr. 7.3.6: Behördenirrtum mit Zwölfmonatsausnahme; vollständige bedingte Klausel.',False),
      ('vns_conditions',[('doc-18',11,6,8)],vns,'Nr. 9.1.1: ANBest-P mit ausdrücklich genannten Ausnahmen.',True),
      ('vns_authority',[('doc-18',11,10,13)],vns,'Nr. 9.2: untere Naturschutzbehörden und Einbindung in das EU-Zahlstellenverfahren.',True),
      ('vns_annual_payment',[('doc-18',11,15,20)],vns,'Nr. 9.3: Antrag im Verpflichtungsjahr, Auszahlung nach dessen Ende und zuständige EU-Zahlstelle getrennt erhalten.',False),
      ('vns_proof',[('doc-18',11,22,26)],vns,'Nr. 9.4: vollständige Bestandteile des Verwendungsnachweises.',False),
      ('vns_control',[('doc-18',11,31,32)],vns,'Nr. 9.6: Verwaltungs- und Vor-Ort-Kontrollen nach Artikel 72.',True),
      ('vns_parcel_id',[('doc-18',11,41,42)],vns,'Nr. 9.8: Identifizierung der Flächen nach Feldblocksystem.',True),
      ('vns_effective_dates',[('doc-18',12,9,9)],vns,'Nr. 10: feste Geltungsdaten 01.01.2023 und 31.12.2027 als Quellenmetadatum.',True),
    ]
    for key,spans,owners,reason,context in sections:v.new(key,spans,owners,reason,context=context)
    # Meaningful numeric/conditional/administrative facts without fabricating referenced laws.
    for key in ['old_discretion','new_discretion','vns_discretion']:
        v.current=v.reqs[v.new_keys[key]];v.category('Rechtsanspruch auf Zuwendung',False,modality='definition');v.action('Über Förderung nach pflichtgemäßem Ermessen innerhalb verfügbarer Haushaltsmittel entscheiden',modality='definition',action={'actor':'Bewilligungsbehörde'})
    for key in ['old_authority_error','vns_authority_error']:
        v.current=v.reqs[v.new_keys[key]]
        a=v.category('Zahlung beruht auf einem Behördenirrtum');b=v.category('Irrtum war für den Zuwendungsempfänger billigerweise nicht erkennbar');c=v.action('Von Rückzahlungspflicht befreit sein',op='permitted',modality='consequence')
        v.rule(condition=allof(a,b),then=ref(c))
        d=v.category('Behördenirrtum beruht auf fehlerhafter Zahlungsberechnung');e=v.quantity('Übermittlung des Rückforderungsbescheides nach Zahlung',12,'month','lte',modality='condition',temporal={'relative_to':'Zahlung','direction':'after'});f=v.action('Ausnahme von der Befreiung von der Rückzahlungspflicht anwenden',modality='consequence')
        v.rule(condition=allof(d,e),then=ref(f))
    for key in ['old_offset','vns_offset']:
        v.current=v.reqs[v.new_keys[key]];v.action('Rückforderungsbetrag einschließlich Zinsen mit künftigen Beihilfezahlungen verrechnen',op='permitted',action={'actor':'Behörde'})
    for key in ['old_area_settlement','vns_area_settlement']:
        v.current=v.reqs[v.new_keys[key]];a=v.category('Ordnungsgemäß bewirtschaftete Fläche unterschreitet beantragte Fläche');b=v.action('Zuwendung auf Grundlage der bei der Kontrolle ermittelten Fläche festsetzen',modality='consequence');v.rule(condition=ref(a),then=ref(b));v.action('Zu Unrecht gewährte Zuwendungen zurückzahlen')
    for key in ['old_rejection','vns_rejection']:
        v.current=v.reqs[v.new_keys[key]];a=v.category('Allgemeine oder maßnahmenspezifische Zuwendungsvoraussetzungen nicht erfüllt');b=v.action('Zuwendung ablehnen oder zurücknehmen',op='permitted' if key.startswith('vns') else 'required',modality='consequence',action={'actor':'Bewilligungsbehörde'});v.rule(condition=ref(a),then=ref(b))
    for key in ['old_annual_payment','new_annual_payment','vns_annual_payment']:
        v.current=v.reqs[v.new_keys[key]];v.action('Jährlichen Auszahlungs- bzw. Zahlungsantrag stellen',temporal={'recurrence':'annual','anchor':'laufendes Verpflichtungsjahr'},action={'method':'ELAN-Verfahren' if key.startswith('vns') else 'Sammelantrag'})
        if key.startswith('vns'):v.action('Zuwendung nach Beendigung des Verpflichtungsjahres auszahlen',modality='definition',temporal={'relative_to':'Ende des jeweiligen Verpflichtungsjahres','direction':'after'},action={'actor':'Direktor der Landwirtschaftskammer Nordrhein-Westfalen als EU-Zahlstelle'})
    for key in ['old_proof','new_proof','vns_proof']:
        v.current=v.reqs[v.new_keys[key]];v.category('Bestandteile des Verwendungsnachweises',['Angaben im Grund-/Zuwendungsantrag','Zuwendungsbescheid','Auszahlungs-/Zahlungsantrag','Erklärung über Einhaltung der Verpflichtungen','Flächenverzeichnis des Sammelantrags'],modality='definition')
    v.current=v.reqs[v.new_keys['old_forms']];v.action('Bei der Bewilligungsbehörde vorliegende Formulare für Antrag und Auszahlung verwenden')
    for key in ['old_parcel_id','vns_parcel_id']:
        v.current=v.reqs[v.new_keys[key]];v.category('System der Flächenidentifizierung','Feldblocksystem',modality='definition')
    v.current=v.reqs[v.new_keys['new_application_procedure']];v.action('Grundantrag nach § 4 GAP-Förderverordnung NRW Fläche und Tier einreichen')
    for key in ['old_grant_type','new_grant_type','vns_grant_type']:
        v.current=v.reqs[v.new_keys[key]]
        for label,value in [('Zuwendungsart','Projektförderung'),('Finanzierungsart','Festbetragsfinanzierung'),('Form der Zuwendung','Zuschuss')]:v.category(label,value,modality='definition')
    # Restore genuine clipping from the previous author's y>760 footer heuristic.
    v.replace_source('req-7385495917173585','old_additional_area_complete',[('doc-10',18,18,27)],
        'Nr. 12.1.2 und 12.1.3: fehlende letzte Zeile „Auszahlung erfolgen.“ wiederhergestellt. Sie ist Fließtext unterhalb y=760, keine Herausgeber-Fußzeile.')
    a=v.category('Zusätzliche Fläche nach Nummer 12.1.1 wird selbst bewirtschaftet');b=v.action('Für zusätzliche Fläche jährlichen Auszahlungsantrag stellen',modality='condition');c=v.category('Haushaltsmittel verfügbar');d=v.action('Zusätzliche Fläche nach A/B bewilligen und auszahlen',op='permitted',action={'actor':'Bewilligungsbehörde'});v.rule(condition=allof(a,b,c),then=ref(d))
    e=v.category('Zusätzliche Zwischenfrucht-/Untersaatfläche in eigener oder übernommener Herbsterklärung enthalten');f=v.action('Zusätzliche Zwischenfruchtfläche nach E bewilligen und auszahlen',op='permitted',action={'actor':'Bewilligungsbehörde'});v.rule(condition=allof(e,b,c),then=ref(f))
    # Tiny but substantive omitted exception, anchored together with its baseline clause.
    winter=next(r for r in v.reqs.values() if r['text'].startswith('i.d.R. keine Winterbeweidung') and any(v.anns[x]['doc']=='doc-16' for x in r['source_refs']))
    v.replace_source(winter['id'],'vns_winter_exception',[('doc-16',6,7,7),('doc-16',6,44,44)],
          'Pakete 5121–5124: Fußnote 6 zur grundsätzlich ausgeschlossenen Winterbeweidung war noch nicht zugeordnet. Ausnahme bleibt ausdrücklich von Einzelfallentscheidung der unteren Naturschutzbehörde abhängig.',mirror=True)
    v.action('Winterbeweidung',op='prohibited',context='Winterbeweidung; Regelfall')
    a=v.category('Zulässige Ausnahme durch Untere Naturschutzbehörde im Einzelfall entschieden');b=v.action('Winterbeweidung im Rahmen der bewilligten Ausnahme vornehmen',op='permitted',modality='exception');v.rule(condition=ref(a),then=ref(b))
    # Legends explain existing relations. They are shared context, not stand-alone farming obligations.
    legend_specs=[('old_matrix_legend',[('doc-09',1,85,89)],old,False),('new_matrix_legend',[('doc-14',1,3,25)],new+vns,False),('vns_matrix_legend',[('doc-17',1,4,31),('doc-17',1,303,303)],new+vns,True)]
    for key,spans,owners,mirror in legend_specs:
        v.new(key,spans,owners,'Symbollegende der gelieferten Kombinationsmatrix als gemeinsamer Quellenkontext; Fremdprogramm-Paare werden nicht in eigene Bewirtschaftungsauflagen umgedeutet.',context=True,mirror=mirror)
        labels={'+' : 'Kombination möglich; Prämien ohne Verrechnung kumulierbar', '-':'Auf derselben Fläche im gleichen Zeitraum nicht kombinierbar'}
        if key.startswith('old'):labels.update({'0':'Kombinierbar, Prämien nicht kumulierbar','+/0, +/- oder +/0/-':'Kombination nur für einzelne Varianten möglich'})
        else:labels.update({'↑':'Jeweils höhere Prämie wird ausgezahlt','↓':'ÖR-Prämie beziehungsweise nach Matrixstand Erschwernisausgleich teilweise, bei VNS auch vollständig abgezogen','100%↓':'Vollständiger Abzug der bezeichneten Prämie','+/-/↑/↓':'Abhängig vom Vertragsnaturschutzpaket'})
        for symbol,meaning in labels.items():v.category('Bedeutung des Matrixsymbols '+symbol,meaning,modality='definition')


def source_context_repairs(v):
    prefix_old=[('doc-10',3,19,19)];prefix_new=[('doc-15',3,8,8)]
    for rid in ['req-4daae6b6a2ec2f94','req-2fabda027622e91f','req-ac09407c99411dd2','req-ab6ae1173f084ae7','req-a70a1f11d5dd5de1']:
        v.context_prefix(rid,'old_eligibility_intro',prefix_old,'Abhängige Aufzählung in Nr. 4.1 mit ihrem gemeinsamen Einleitungssatz verbunden; Einleitung ist keine eigene Auflage.')
    for rid in ['req-6b8fe6d4a1461165','req-bda3f638b683b641','req-2fe1e30aa3241d48','req-28116cd72d984005']:
        v.context_prefix(rid,'new_eligibility_intro',prefix_new,'Abhängige Aufzählung in Nr. 4.1 mit ihrem gemeinsamen Einleitungssatz verbunden; Einleitung ist keine eigene Auflage.')
    for rid in ['req-372668683719b9bf','req-a449657ac37967e3','req-2051905da049b8ac','req-686c5f0d3b87b7aa','req-8d2b0ec84ae4c158']:
        v.context_prefix(rid,'old_obligation_intro',[('doc-10',4,19,19)],'Einleitung „Die Zuwendungsempfänger sind verpflichtet“ gehört zu allen Unterpunkten 5.1–5.5; getrennte PDF-Box gemeinsam verknüpft.')
    for rid in ['req-8484d7cc0b683199','req-71c22e3ab3c0e3fa','req-4216c06c209a8acb']:
        v.context_prefix(rid,'new_obligation_intro_with_scope',[('doc-15',4,2,2),('doc-15',4,4,4)],'Einleitung und „die einschlägigen“ mit Unterpunkt 5.1 verbunden; kein Einsatzgebot für Dünge- oder Pflanzenschutzmittel.')
    for rid in ['req-720825fc81907c9a','req-af0f42bc76b09a33']:
        v.context_prefix(rid,'new_obligation_intro',[('doc-15',4,2,2)],'Einleitung mit Unterpunkten 5.2 und 5.3 verbunden; keine alleinstehende Überschrift.')
    for rid in ['req-6a3bfe256dcaf31c','req-9472a5bd39cb977e','req-1146a0460b8b2151','req-44a1624ac1efa903','req-bbee89e4cb8cd7ff','req-7536798a7b5ddecc']:
        v.context_prefix(rid,'vns_5560_examples_intro',[('doc-16',10,17,17)],'Paket 5560: Beispiele besonderer Auflagen/Erschwernisse mit Einleitung verbunden. Dies sind mögliche zuschlagsfähige Fälle, keine sechs gleichzeitig zwingenden Bewirtschaftungsauflagen.',mirror=True)
    # Explicit actual bases, not simple combinability.
    v.inherit('nw-2023-aum-g-stoppel','nw-2023-aum-g',
              ['req-e82ffab299ac7a87','req-dee6b4ceb71e4704','req-7aced150981dcc5d','req-57e19f8c1abdc999','req-4263a1210ef74032','req-1a746ae30d8d1fb2'],
              'Doc-15 Nr. 13.4.1: Stoppelbrache ist Zusatzoption nach Ernte des mit weiter Reihe angebauten Getreides und flächenmäßig darauf begrenzt; unmittelbare Basispflichten aus Nr. 13.3.')
    v.inherit('nw-2023-vns-5302','nw-2023-vns-5301',
              ['req-bfc378ff4c41bf4e','req-5ee47cf116771433','req-a82e345323cd5e22','req-2eca1b4e0e878741','req-32ebf9df6c74c70f','req-64e432fb6adc97be','req-e94b1b8aef32101c'],
              'Doc-16 S.11 / Doc-18 S.23: Paket 5302 ausdrücklich nur förderfähig in Verbindung mit Paket 5301; dessen eigene Förder- und Pflegevoraussetzungen gesondert als unmittelbare Basis angezeigt.')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--apply',action='store_true');args=p.parse_args()
    if args.apply:
        from audit_v5_nw_apply import apply
        print(json.dumps(apply(args.root),ensure_ascii=False));return
    v=Audit(args.root);additions(v);source_context_repairs(v);v.fix_mirrors();v.repair_matrix_symbols();v.finish_facts();v.ownership()
    from audit_v5_nw_scopes import build_scopes
    groups,assignments=build_scopes(v);v.groups=groups;v.assignments=assignments
    reqdelta=[{'id':rid,'before_sha256':sha(v.oldreqs[rid]) if rid in v.oldreqs else None,'after':r,'reason':v.reasons.get(rid,[])} for rid,r in v.reqs.items() if v.oldreqs.get(rid)!=r]
    anndelta=[{'id':aid,'before_sha256':sha(v.oldanns[aid]) if aid in v.oldanns else None,'after':a} for aid,a in v.anns.items() if v.oldanns.get(aid)!=a]
    ms=[]
    for mid,m in v.measures.items():
        old=v.oldmeasures[mid]
        fields={k:val for k,val in m.items() if k!='requirement_ids' and old.get(k)!=val}
        before={k:sha(old.get(k)) for k in fields}
        adds=[rid for rid in m['requirement_ids'] if rid not in old['requirement_ids']];removes=[rid for rid in old['requirement_ids'] if rid not in m['requirement_ids']]
        if fields or adds or removes:ms.append({'id':mid,'append_requirement_ids':adds,'remove_requirement_ids':removes,'set_fields':fields,'before_field_sha256':before})
    patch={'version':'5.0.0','method':METHOD,'reviewed_at':DAY,'documents':[f'doc-{i:02d}' for i in range(5,19)],'requirements':reqdelta,'annotations':anndelta,'measures':ms,'relations':[],
        'new_requirement_keys':v.new_keys,'applicability':{'groups':groups,'assignments':assignments},'mirror_repairs':v.mirror_repairs,'matrix_symbol_annotation_repairs':v.symbol_repairs}
    write(args.root/'docs/audit_v5/nw_patch.json',patch)
    write(args.root/'docs/audit_v5/nw_requirements_before.json',{d['id']:v.oldreqs[d['id']] for d in reqdelta if d['before_sha256']})
    write(args.root/'docs/audit_v5/nw_annotations_before.json',{d['id']:v.oldanns[d['id']] for d in anndelta if d['before_sha256']})
    write(args.root/'docs/audit_v5/nw_measures_before.json',{d['id']:v.oldmeasures[d['id']] for d in ms})
    write(args.root/'docs/audit_v5/nw_scope_proposals.json',patch['applicability'])
    from audit_v5_nw_ledger import make_ledger
    ledger=make_ledger(v);write(args.root/'docs/audit_v5/nw_page_ledger.json',ledger)
    print(json.dumps({'requirements_added':sum(d['before_sha256'] is None for d in reqdelta),'requirements_updated':sum(d['before_sha256'] is not None for d in reqdelta),'annotations_added':sum(d['before_sha256'] is None for d in anndelta),'annotations_updated':sum(d['before_sha256'] is not None for d in anndelta),'measures_updated':len(ms),'new_parent_links':len(v.inherited),'mirror_fields_repaired':len(v.mirror_repairs),'matrix_symbol_annotations_repaired':len(v.symbol_repairs),'scope_groups':len(groups),'scope_assignments':len(assignments),'pages':len(ledger)},ensure_ascii=False))
if __name__=='__main__':main()
