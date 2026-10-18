#!/usr/bin/env python3
"""Apply individually authored reviews and source-context repairs to V2 data.

No model, regex extractor or network request runs here. Review patches retain
the original SHA-256; contextual edits retain old text and source segments.
Run --reviews first, --contexts next, then --facets and anchor_semantic_facts.py.
Already applied reviews and context edits are left intact on repeated runs.
"""
import argparse
import collections
import copy
import difflib
import hashlib
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DAY='2026-10-07'
METHOD='source_context_review_v3'

def read(path):return json.loads(path.read_text(encoding='utf-8'))
def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix('.tmp');temp.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');temp.replace(path)
def sha(text):return hashlib.sha256(text.encode('utf-8')).hexdigest()
def unique(items):return list(dict.fromkeys(items))

def apply_reviews(root):
    reqs=read(root/'data/requirements.json');byid={r['id']:r for r in reqs}
    patches=[]
    for name in ['a','b']:
        patch=read(root/f'data/review_v3_{name}.json')
        patches.extend(patch if isinstance(patch,list) else patch['reviews'])
    assert len(patches)==1191 and len({p['requirement_id'] for p in patches})==1191,'Incomplete or duplicate V2 review coverage'
    missing=[r['id'] for r in reqs if not r.get('structured',{}).get('facts') and not r.get('review')]
    assert set(missing)<=set(p['requirement_id'] for p in patches),'Unassigned fact-free requirements'
    applied=0
    retired=read(root/'docs/CONTEXT_REPAIRS_V3.json').get('retired',{}) if (root/'docs/CONTEXT_REPAIRS_V3.json').exists() else {}
    for p in patches:
        r=byid.get(p['requirement_id'])
        if not r and p['requirement_id'] in retired:continue
        assert r,p['requirement_id']
        if r.get('review',{}).get('input_sha256')==p['input_sha256']:continue
        assert sha(r['text'])==p['input_sha256'],(r['id'],'Original text changed before review application')
        assert not r.get('structured',{}).get('facts'),(r['id'],'Refuse to overwrite pre-existing facts')
        review=copy.deepcopy(p['review']);review['input_sha256']=p['input_sha256']
        r['review']=review
        r['structured']={'schema_version':'2.0','status':'partial','facts':copy.deepcopy(p['facts']),'rules':copy.deepcopy(p['rules']),
          'residual_spans':[{'start':0,'end':len(r['text']),'reason':review['reason']}],
          'coverage_note':'Einzeln am vorliegenden Text geprüft. Fakten und Regeln bilden die ausdrücklich modellierten Aussagen ab; die Prüfbegründung beschreibt nicht modellierte oder unsichere Anteile. Einzelprüfung bedeutet keine vollständige fachliche Freigabe.'}
        if review['status']=='reviewed_context':r['role']='source_context'
        applied+=1
    write(root/'data/requirements.json',reqs)
    report={'release':'3.0.0','reviewed_at':DAY,'target':'All 1191 unique V2 requirements without structured facts',
      'input_requirement_count':1191,'statuses':dict(collections.Counter(p['review']['status'] for p in patches)),
      'new_facts':sum(len(p['facts']) for p in patches),'new_rules':sum(len(p['rules']) for p in patches),
      'entries':[{'requirement_id':p['requirement_id'],'input_sha256':p['input_sha256'],**p['review'],'facts':len(p['facts']),'rules':len(p['rules'])} for p in patches]}
    write(root/'docs/REVIEW_V3.json',report)
    return {'newly_applied':applied,**{k:v for k,v in report.items() if k!='entries'}}

def facets(reqs):
    added=0
    for r in reqs:
        facts=r.get('structured',{}).get('facts',[])
        byfact=collections.defaultdict(list)
        def visit(node,rid):
            if not isinstance(node,dict):return
            if node.get('op')=='fact':byfact[node['fact_id']].append(rid)
            for child in node.get('args',[]):visit(child,rid)
            if node.get('arg'):visit(node['arg'],rid)
        for rule in r.get('structured',{}).get('rules',[]):
            for k in ['condition','then','body','exception']:visit(rule.get(k),rule['id'])
            for child in rule.get('args',[]):visit(child,rule['id'])
        existing=r.setdefault('constraints',[]);linked={c.get('fact_id') for c in existing}
        for f in facts:
            if f['id'] in linked or f['kind'] not in ['quantity','date','duration','frequency'] or not f.get('unit') or f.get('operator') not in ['gte','gt','lte','lt','eq','between'] or 'value' not in f:continue
            c={'dimension':f.get('dimension',f['kind']),'subject':f['subject']['label'],'operator':f['operator'],
               'value':f['value'],'unit':f['unit'],'context':f.get('context',f['subject']['label']),'origin':'reviewed_v3',
               'fact_id':f['id'],'modality':f['modality'],'source_refs':f['evidence']['source_refs']}
            for k in ['max_value','animal_types','animal_labels','aggregation','logic_group','temporal','scope','applies_to','predicate_role']:
                if k in f:c[k]=copy.deepcopy(f[k])
            existing.append(c);linked.add(f['id']);added+=1
        for c in existing:
            if byfact[c.get('fact_id')]:c['condition_rule_ids']=unique(byfact[c['fact_id']])
    return added

class ContextRepair:
    def __init__(self,root):
        self.root=root;self.reqs=read(root/'data/requirements.json');self.byid={r['id']:r for r in self.reqs}
        self.annotations=read(root/'data/annotations.json');self.ann={a['id']:a for a in self.annotations}
        self.measures=[(p,read(p)) for p in sorted((root/'data/measures').glob('*.json'))]
        self.report={'method':METHOD,'reviewed_at':DAY,'edits':[],'retired':{}}

    def owners(self,rid):return [m['id'] for _,m in self.measures if rid in m.get('requirement_ids',[])]

    def fragment_refs(self,rid,quote,label):
        """Retain existing tightly fitted PDF text lines; no synthetic geometry."""
        from anchor_semantic_facts import collect_runs,alignment
        r=self.byid[rid];assert quote in r['text'],(rid,quote)
        runs=collect_runs(r,self.ann);positions,mapped,coverage=alignment(r,runs)
        start=r['text'].index(quote);end=start+len(quote)
        chosen=sorted({mapped[i] for i,pos in enumerate(positions) if start<=pos<end and i in mapped})
        if not chosen:raise ValueError((rid,'Context has no aligned PDF lines',quote))
        groups=collections.OrderedDict()
        for i in chosen:
            run=runs[i];groups.setdefault((run['doc'],run['page']),[]).append(run)
        refs=[]
        for (doc,page),group in groups.items():
            aid='context-a-'+sha(json.dumps([rid,quote,doc,page],ensure_ascii=False))[:16]
            ann={'id':aid,'doc':doc,'page':page,'boxes':[x['box'] for x in group],'quote':quote,
              'owners':[],'origin':METHOD,'locator_status':'aligned_context_lines',
              'parent_source_refs':unique(x['parent'] for x in group),'text_runs':[{'text':x['text'],'box':x['box']} for x in group]}
            self.ann[aid]=ann;self.annotations.append(ann);refs.append(aid)
        return refs

    def edit(self,rid,text,segments,reason,prefix=None):
        r=self.byid[rid];old=r['text'];assert text and text!=old,(rid,'empty or unchanged edit')
        r.setdefault('source_revisions',[]).append({'version':'3.0.0','original_text':old,'original_sha256':sha(old),
          'source_refs':list(r['source_refs']),'source_segments':copy.deepcopy(r.get('source_segments',[])),'reason':reason})
        # Align surviving characters rather than shifting an arbitrary regex
        # match. Trimming a section heading must not corrupt evidence spans.
        mapping={}
        for block in difflib.SequenceMatcher(None,old,text,autojunk=False).get_matching_blocks():
            for i in range(block.size):mapping[block.a+i]=block.b+i
        def rebase(span):
            indices=[mapping[i] for i in range(span['start'],span['end']) if i in mapping]
            if not indices:raise ValueError((rid,'Evidence removed completely',span))
            return {'start':min(indices),'end':max(indices)+1}
        for item in r.get('structured',{}).get('facts',[])+r.get('structured',{}).get('rules',[]):
            e=item.get('evidence',{});s=e.get('source_span')
            if s:
                e['source_span']=s=rebase(s);e['quote']=text[s['start']:s['end']]
            if prefix:e['context_source_refs']=unique(e.get('context_source_refs',[])+prefix['source_refs'])
        residual=[]
        for span in r.get('structured',{}).get('residual_spans',[]):
            # An extracted heading may itself have been a residual span. It is
            # deliberately moved to a contextual source, not orphaned here.
            if any(i in mapping for i in range(span['start'],span['end'])):
                residual.append({**span,**rebase(span)})
        if r.get('structured'):r['structured']['residual_spans']=residual
        r['text']=text;r['source_segments']=segments;r['source_refs']=unique(ref for seg in segments for ref in seg['source_refs'])
        if prefix:r.setdefault('context_prefixes',[]).append(prefix)
        self.report['edits'].append({'requirement_id':rid,'original_sha256':sha(old),'new_sha256':sha(text),'reason':reason})

    def trim(self,rid,marker):
        r=self.byid[rid];at=r['text'].index(marker);body=r['text'][:at].strip();refs=self.fragment_refs(rid,body,'Einzelpunkt')
        self.edit(rid,body,[{'start':0,'end':len(body),'source_refs':refs}],f'Nachfolgende Abschnittsüberschrift ab „{marker}“ vom Einzelpunkt getrennt.')

    def prefix(self,rid,text,refs,from_id,reason,heading=None):
        r=self.byid[rid];body=r['text'];new=text+' '+body
        prefix={'text':text,'source_refs':refs,'original_requirement_id':from_id,'relation':'introductory_context'}
        if heading:prefix['heading']=heading
        segments=[{'start':0,'end':len(text),'source_refs':refs,'role':'context'}]
        segments.extend({**s,'start':s['start']+len(text)+1,'end':s['end']+len(text)+1} for s in r.get('source_segments',[{'start':0,'end':len(body),'source_refs':r['source_refs']}]))
        self.edit(rid,new,segments,reason,prefix)
        if r.get('role')=='source_context':
            r.pop('role',None)
            r['review']={**r.get('review',{}),'status':'reviewed_ambiguous','method':METHOD,'reviewed_at':DAY,
              'reason':'Die Einleitung wurde mit dem Listenpunkt verbunden. Seine fachliche Struktur wird über die beigefügte Quellenkontextprüfung dokumentiert; eine eigenständige Faktableitung bleibt gesondert zu prüfen.'}

    def retire(self,rid,targets):
        r=self.byid.pop(rid);self.reqs.remove(r)
        self.report['retired'][rid]={'target_requirement_ids':targets,'text':r['text'],'source_refs':r['source_refs'],'review':r.get('review'),
          'reason':'Keine eigenständige nummerierte Auflage; als Einleitung oder Satzfortsetzung in den Zielabsätzen enthalten.'}
        for _,m in self.measures:
            if rid in m.get('requirement_ids',[]):m['requirement_ids']=[i for i in m['requirement_ids'] if i!=rid]

    def finish(self):
        # Rebind owners after merging/removing headings; all original source
        # annotations stay available to preserve unrelated fields and geometry.
        reqowners={rid:self.owners(rid) for rid in self.byid}
        for a in self.annotations:
            keep=[o for o in a.get('owners',[]) if not (o.get('kind')=='requirement' or o.get('field_id') in self.report['retired'])]
            for old in a.get('owners',[]):
                if old.get('field_id') in self.report['retired']:
                    for tid in self.report['retired'][old['field_id']]['target_requirement_ids']:
                        if old['measure_id'] in reqowners.get(tid,[]):keep.append({**old,'field_id':tid,'label':self.byid[tid]['text'][:140]})
            a['owners']=keep
        for r in self.reqs:
            for aid in r['source_refs']:
                a=self.ann[aid]
                for mid in reqowners[r['id']]:a['owners'].append({'measure_id':mid,'field_id':r['id'],'kind':'requirement','label':r['text'][:140]})
        for a in self.annotations:
            a['owners']=list({(o['measure_id'],o.get('field_id'),o.get('kind')):o for o in a.get('owners',[])}.values())
        write(self.root/'data/requirements.json',self.reqs);write(self.root/'data/annotations.json',self.annotations)
        for p,m in self.measures:write(p,m)
        write(self.root/'docs/CONTEXT_REPAIRS_V3.json',self.report)
        return {'edited':len(self.report['edits']),'retired':len(self.report['retired'])}

def reviewed(r,reason):
    r.pop('role',None)
    r['review']={**r.get('review',{}),'status':'reviewed_structured','method':METHOD,'reviewer':'ChatGPT','reviewed_at':DAY,'reason':reason}

def simple_fact(r,label,kind='action',op='required',value=None,**extra):
    f={'id':'fact-'+sha(r['id']+label+str(value))[:16],'kind':kind,'subject':{'id':re.sub(r'[^a-z0-9]+','_',label.casefold()).strip('_'),'label':label},
       'operator':op,'modality':extra.pop('modality','condition'),'context':label,
       'evidence':{'source_refs':r['source_refs'],'source_span':{'start':0,'end':len(r['text'])},'quote':r['text']},
       'extraction':{'method':'reviewed_v3','confidence':'high'},**extra}
    if value is not None:f['value']=value
    return f

def apply_contexts(root):
    if (root/'docs/CONTEXT_REPAIRS_V3.json').exists():return {'unchanged':'Context revision already applied'}
    c=ContextRepair(root)
    # Exact, inspected declaration/list groups. A heading is not a numbered duty.
    groups=[
      ('req-cd0ec7c92ea64525','Antragsberechtigt sind:', ['req-b8e38b4f28027987','req-7ba7aaaba5c38d8d'],
       'req-7ba7aaaba5c38d8d','2. Was ist zu beachten?','Förderkriterium ist, dass',
       ['req-f51fd22f103d395c','req-34b3acb45b33fb9d','req-89b1dc470133d096','req-c2d6186fa1d3bb1c']),
      ('req-e4a3c3abcd2351ea','Antragsberechtigt sind:', ['req-a96ecf1b4c5b6a5c','req-c61d8c17b88d680d','req-d65f98dddb82a634','req-89f5cc09c0665484'],
       'req-89f5cc09c0665484','2. Was ist zu beachten?','Förderkriterium ist, dass',
       ['req-b6e7350a4762de16','req-7f0a0e3517978f72']),
    ]
    for header,intro,leaves,tail,marker,criterion,criteria in groups:
        introrefs=c.fragment_refs(header,intro,'Antragsberechtigung')
        criterionrefs=c.fragment_refs(tail,criterion,'Förderkriterium')
        c.trim(tail,marker)
        for rid in leaves:c.prefix(rid,intro,introrefs,header,'Einleitende Antragsberechtigung dem einzelnen Listenpunkt zugeordnet.')
        for rid in criteria:c.prefix(rid,criterion,criterionrefs,tail,'Förderkriterium und dazugehörigen Einzelpunkt gemeinsam gespeichert.')
        c.retire(header,leaves)
    # Restore an actual Alm- und compound hyphen, which was lost by line joining.
    rid='req-b8e38b4f28027987';r=c.byid[rid]
    new=r['text'].replace('Almund','Alm- und')
    if new!=r['text']:
        segments=copy.deepcopy(r['source_segments']);segments[-1]['end']=len(new)
        c.edit(rid,new,segments,'Original-PDF doc-04, S. 35 zeigt „Alm- / und“; verloren gegangenen Ergänzungsstrich wiederhergestellt.')
    # This tiny leaf becomes a meaningful applicant criterion after its intro.
    r=c.byid['req-d65f98dddb82a634'];r['structured']['facts']=[simple_fact(r,'Antragsberechtigte Organisationsform','category','eq','Alm- und Weidegenossenschaften')]
    r['structured']['rules']=[];reviewed(r,'Die wiederholte Einleitung macht eindeutig, dass Alm- und Weidegenossenschaften eine alternative Gruppe von Antragsberechtigten sind.')
    # Older KULAP and VNP introductions are question headings in the original.
    # Preserve the exact question as context rather than inventing source words.
    older=[('req-b6574fd78eddec6a',['req-0eebb997fdfd3e37','req-2f55a8c005118c23','req-f3457dd2a3a52c7d','req-8fe8bcd39a8f5e9f','req-e5380536da38007b']),
      ('req-11f88d54f167a600',['req-90ca0ffb03baebb7','req-d3fea71c02148d51','req-4473dd616954caf4','req-6743c23b928519e6','req-9f3ac7be8c296734'])]
    criterion='Voraussetzungen für die Gewährung der Förderung sind, dass'
    refs=c.fragment_refs('req-489984d4f7a39497',criterion,'Fördervoraussetzung')
    for rid in ['req-111eb903ca727ddc','req-c1a5da5ef743cc3e']:c.prefix(rid,criterion,refs,'req-489984d4f7a39497','Voraussetzungseinleitung mit den zugehörigen Listenpunkten verbunden.')
    c.retire('req-489984d4f7a39497',['req-111eb903ca727ddc','req-c1a5da5ef743cc3e'])
    refs=c.fragment_refs('req-9f3ac7be8c296734',criterion,'Fördervoraussetzung')
    for rid in ['req-a29cce4be6801629','req-104fe76c14c6df3e','req-444fa9e296885c3f','req-c6cebd1c376d4b7f']:
        c.prefix(rid,criterion,refs,'req-9f3ac7be8c296734','Fördervoraussetzungseinleitung aus dem vorherigen Absatz übernommen.')
    for rid in ['req-e5380536da38007b','req-9f3ac7be8c296734']:c.trim(rid,'3. Was ist zu beachten?')
    for header,leaves in older:
        title=c.byid[header]['text'];refs=c.fragment_refs(header,title,'Antragstellung')
        for rid in leaves:c.prefix(rid,title,refs,header,'Frageüberschrift als gemeinsamer Quellenkontext im Einzelpunkt erhalten.')
        c.retire(header,leaves)
    # Remove another pure subheading and repeat its harmless explicit scope.
    rid='req-09b1e106d5b24dc4';refs=c.fragment_refs(rid,c.byid[rid]['text'],'Sonstige Auflagen')
    leaves=['req-d7717ada331bdead','req-7b95b9af37568d0a']
    for leaf in leaves:c.prefix(leaf,'Sonstige Auflagen:',refs,rid,'Zwischenüberschrift als Quellenkontext statt als eigene Auflage gespeichert.')
    c.retire(rid,leaves)
    # Additional individually verified lists in the current/historical PDFs.
    # Only the actual introductory phrase is repeated if the parent also has
    # an independent substantive statement.
    for group in read(root/'tools/context_groups_v3.json'):
        hid=group['context_requirement_id'];parent=c.byid[hid];intro=parent['text']
        if intro.startswith('Zuwendungsempfänger '):intro=intro.removeprefix('Zuwendungsempfänger ')
        for phrase in ['Weiterhin zuwendungsfähig sind Ausgaben','Der Antrag enthält folgende Angaben:','Zur förderfähigen Fläche zählen:']:
            if phrase in intro:intro=intro[intro.index(phrase):]
        refs=c.fragment_refs(hid,intro,group['meaning'])
        for leaf in group['member_requirement_ids']:
            c.prefix(leaf,intro,refs,hid,'Geprüften Listenvorspann übernommen: '+group['meaning'])
        if parent.get('role')=='source_context' and not parent['structured']['facts']:
            c.retire(hid,group['member_requirement_ids'])
    # An overlapping extraction fragment was assigned to Q07 although the
    # complete paragraph belongs to G28. Do not preserve that false ownership.
    c.retire('req-7c833d96ba818721',['req-dc6e7a34d37719cd'])
    c.report['retired']['req-7c833d96ba818721']['reason']='Doppeltes Satzende gehört zum vollständig erfassten G28-Absatz auf doc-01, S. 80. Fehlerhafte Q07-Zuordnung entfernt.'
    # A first physical line of the K88 criterion had been omitted completely.
    import fitz
    from refine_sources import ink_trim
    doc=next(d for d in read(root/'data/documents.json') if d['id']=='doc-01')
    intro='Fördervoraussetzung ist die Anlage von Struktur- und'
    with fitz.open(root/'web'/doc['url']) as pdf:
        page=pdf[72];pix=page.get_pixmap(matrix=fitz.Matrix(2,2),colorspace=fitz.csGRAY,alpha=False)
        found=[line for block in page.get_text('dict')['blocks'] for line in block.get('lines',[])
          if ''.join(s['text'] for s in line['spans']).strip()==intro and line['bbox'][0]>330 and line['bbox'][1]<60]
        assert len(found)==1,'K88 context line must match the original PDF exactly'
        box=[round(v,3) for v in ink_trim(found[0]['bbox'],pix,2,page.rect)]
    aid='context-a-'+sha('K88-doc01-73-missing-first-line')[:16]
    ann={'id':aid,'doc':'doc-01','page':73,'boxes':[box],'quote':intro,'owners':[],
      'origin':METHOD,'locator_status':'verified_original_pdf_line','text_runs':[{'text':intro,'box':box}]}
    c.annotations.append(ann);c.ann[aid]=ann
    c.prefix('req-dcf13c29b89254f8',intro,[aid],'req-dcf13c29b89254f8','Im Original vorhandene, zuvor fehlende erste Zeile des K88-Förderkriteriums ergänzt.')
    # Four line/page continuations are one rule, with two seasonal alternatives.
    pairs=[('req-dbbe813c179012d9','req-439cd3f0ebb5bc70'),('req-533685d4ad4b1e73','req-2a9332c23f14cefe'),
      ('req-404af6b6241afcf2','req-2f8cdd6cc764d9de'),('req-2c6ee9923175691e','req-bf6545cbe5d27408')]
    for head,tail in pairs:
        r=c.byid[head];t=c.byid[tail];old=r['text'];text=old+' '+t['text']
        segs=copy.deepcopy(r['source_segments'])+[{'start':len(old)+1,'end':len(text),'source_refs':t['source_refs']}]
        c.edit(head,text,segs,'Mitten im Satz getrennte Röhrichtmahd-Erlaubnis zusammengeführt; beide Datumsgrenzen zusammen geprüft.')
        f1=simple_fact(r,'Röhrichtmahd vor Frühlingsschutzzeit','date','lt','03-01',unit='date',dimension='date',temporal={'recurrence':'annual'})
        f2=simple_fact(r,'Röhrichtmahd nach Herbstschutzzeit','date','gt','09-30',unit='date',dimension='date',temporal={'recurrence':'annual'})
        action=simple_fact(r,'Röhricht mähen'+(' – abschnittweise' if 'abschnittweise' in text else ''),'action','permitted',modality='permission')
        ref=lambda f:{'op':'fact','fact_id':f['id']}
        rule={'id':'rule-'+sha(head+'seasonal-permission')[:16],'kind':'if','condition':{'op':'any','args':[ref(f1),ref(f2)]},'then':ref(action),'status':'curated','evidence':copy.deepcopy(action['evidence'])}
        r['structured']={'schema_version':'2.0','status':'curated','facts':[f1,f2,action],'rules':[rule],'residual_spans':[],
          'coverage_note':'Die Quelle bezeichnet zwei saisonale Zeiträume für die Erlaubnis; kein unbedingter jährlicher Mahdzwang.'}
        r['constraints']=[];reviewed(r,'Die vollständige Quellenregel erlaubt Röhrichtmahd vor dem 1. März oder nach dem 30. September; beide alternativen Zeitfenster und gegebenenfalls abschnittweise Ausführung sind modelliert.')
        c.retire(tail,[head])
    # The PDF uses subscripts, not two identical erosion-class codes.
    rid='req-e55c76ed40db291d';r=c.byid[rid];text=r['text'].replace('CC und CC','CCWasser1 und CCWasser2')
    assert text!=r['text'];segments=copy.deepcopy(r['source_segments']);segments[-1]['end']=len(text)
    c.edit(rid,text,segments,'Tiefgestellte Originalbezeichnungen Wasser1/Wasser2 aus doc-10, S. 10 wiederhergestellt.')
    for f in r['structured']['facts']:
        for k in ['value','context','scope']:
            if isinstance(f.get(k),str):f[k]=f[k].replace('CC und CC','CCWasser1 und CCWasser2')
    # The old quote alignment skipped the subscript glyphs altogether. Add
    # their own ink-fitted rectangles from the unmodified source PDF.
    import fitz
    from refine_sources import ink_trim
    doc=next(d for d in read(root/'data/documents.json') if d['id']=='doc-10')
    with fitz.open(root/'web'/doc['url']) as pdf:
        page=pdf[9];pix=page.get_pixmap(matrix=fitz.Matrix(2,2),colorspace=fitz.csGRAY,alpha=False)
        a=c.ann[r['source_refs'][0]]
        subs=[]
        for block in page.get_text('dict')['blocks']:
            for line in block.get('lines',[]):
                for span in line['spans']:
                    if span['text'].strip() in ['Wasser1','Wasser2'] and 275<span['bbox'][1]<300:
                        box=[round(v,3) for v in ink_trim(span['bbox'],pix,2,page.rect)]
                        subs.append({'text':span['text'].strip(),'box':box})
        assert len(subs)==2,'Missing original erosion-class subscripts'
        runs=a['text_runs']+subs
        # Baselines of the subscripts differ slightly; they belong between CC
        # and the following word in the same physical text line.
        a['text_runs']=[runs[0],runs[1],subs[0],runs[2],subs[1],*runs[3:-2]]
        a['boxes']=[run['box'] for run in a['text_runs']]
        a['quote']=r['text'];a['subscript_repair']='CCWasser1 / CCWasser2, original PDF glyphs'
    r['structured']['facts']=[simple_fact(r,'Erosionsgefährdungsklasse des Feldblocks','category','in',['CCWasser1','CCWasser2']),
      simple_fact(r,'Erosionsschutzstreifen nach Maßgabe der Bodenschutz- oder Gewässerschutzberatung auf Ackerflächen anlegen',modality='obligation')]
    r['structured']['rules']=[];r['constraints']=[]
    reviewed(r,'Die im Original tiefgestellten Klassennamen Wasser1 und Wasser2 sind visuell bestätigt und vollständig wiederhergestellt. Erosionsklasse, Ackerflächenbezug und zuständige Beratung sind eindeutig modellierbar.')
    # Keep source headings available to PDF/JSON navigation but unnumbered in UI.
    for r in c.reqs:
        if r.get('review',{}).get('status')=='reviewed_context' and not r.get('structured',{}).get('facts'):r['role']='source_context'
    facets(c.reqs)
    return c.finish()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT)
    group=p.add_mutually_exclusive_group(required=True)
    for option in ['reviews','contexts','facets']:group.add_argument('--'+option,action='store_true')
    args=p.parse_args()
    if args.reviews:result=apply_reviews(args.root)
    elif args.contexts:result=apply_contexts(args.root)
    else:
        reqs=read(args.root/'data/requirements.json');result={'added_facets':facets(reqs)};write(args.root/'data/requirements.json',reqs)
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
