"""Exact-source supplementary annotations, scope assignments and page ledger."""
from __future__ import annotations
import collections
import copy
import json
import re


def norm_symbol(s):
    return '-' if s in ['-','−','–','▬'] else s.strip()


def rect_rows(a,pn,x0,y0,x1,y1):
    """Clip at original character centers, returning narrow actual text runs."""
    rows=[]
    for bi,b in enumerate(a.source.pdf[pn-1].get_text('rawdict')['blocks']):
        for li,l in enumerate(b.get('lines',[])):
            chars=[c for span in l['spans'] for c in span['chars']
                   if x0 <= (c['bbox'][0]+c['bbox'][2])/2 < x1
                   and y0 <= (c['bbox'][1]+c['bbox'][3])/2 < y1]
            while chars and chars[0]['c'].isspace():chars.pop(0)
            while chars and chars[-1]['c'].isspace():chars.pop()
            if not chars:continue
            rows.append({'page':pn,'id':f'p{pn}-b{bi}-l{li}-clip-{x0}-{y0}',
                         'text':''.join(c['c'] for c in chars),
                         'bbox':[min(c['bbox'][0] for c in chars),min(c['bbox'][1] for c in chars),max(c['bbox'][2] for c in chars),max(c['bbox'][3] for c in chars)]})
    return rows


def expand_code_label(label):
    # Only literal printed prefixes/ranges; never fuzzy-match another edition.
    text=re.sub(r'^[*•\-\s]+','',label.strip())
    text=re.sub(r'^([A-Z])\s+(\d)',r'\1\2',text)
    m=re.match(r'([A-Z]+)(\d{2})-(\d{2})\b',text)
    if m:return [m[1]+str(n) for n in range(int(m[2]),int(m[3])+1)]
    m=re.match(r'([A-Z]+(?:/[A-Z]+)*\d{2}(?:/(?:[A-Z]+)?\d{2})*)',text)
    if not m:return []
    parts=m[1].split('/')
    number=re.search(r'\d+',parts[-1]).group()
    prefix=re.match(r'[A-Z]+',parts[0]).group()
    return [p+number if p.isalpha() else prefix+p if p.isdigit() else p for p in parts]


def add_summary_annotation(a,key,pn,rows,codes):
    mids=a.mids(codes)
    if not mids or not rows:return
    owners=[{'measure_id':mid,'field_id':'summary','kind':'summary',
             'label':'Zusätzliche Originalfundstelle in der Maßnahmenübersicht: '+a.measures[mid]['code']} for mid in mids]
    aid=a.annotation(key,rows,owners)
    for mid in mids:
        a.patch['measure_fields_add'].setdefault(mid,{}).setdefault('summary_source_refs',[]).append(aid)
    a.extras.append({'kind':'additional_overview_reference','page':pn,'annotation_id':aid,'measure_ids':mids,'codes':codes,'quote':a.source.join(rows)[0]})


def overview_annotations(a):
    # Physical table boundaries were visually checked; all highlights still use
    # fitted character rectangles, never the rectangles of the table cells.
    for ci,(x0,x1) in enumerate([(27,120),(120,226),(226,375),(375,467),(467,580),(580,714),(714,822)]):
        rr=rect_rows(a,87,x0,105,x1,535)
        starts=[(r['bbox'][1],expand_code_label(r['text'])) for r in rr if expand_code_label(r['text'])]
        for k,(y,codes) in enumerate(starts):
            end=starts[k+1][0] if k+1<len(starts) else 535
            if codes==['T10']:end=165
            if codes==['M18']:end=389
            cell=rect_rows(a,87,x0,y-.1,x1,end-.1)
            add_summary_annotation(a,f'overview-87-{ci}-{k}',87,cell,codes)
    for codes,box in [(['K88'],(120,534,467,547)),(['K99'],(120,546,467,560))]:
        add_summary_annotation(a,'overview-87-'+codes[0],87,rect_rows(a,87,*box),codes)

    cells=[]
    def col(x0,x1,items):
        for codes,y0,y1 in items:cells.append((codes,(x0,y0,x1,y1)))
    col(21,191,[(['K10'],96,155),(['K12'],155,216),(['K14'],216,285),(['K16','K17'],285,324),(['K16'],324,336),(['K17'],336,366),(['K18'],366,425),(['K20'],425,476),(['K22'],476,524)])
    col(191,523,[(['K30','K31','K32','K33','K34'],96,110),(['K34'],132,155),(['K40','K42'],155,170),(['K40'],170,180),(['K42'],180,216)])
    cells += [(['K30'],(191,109,359,121)),(['K32'],(359,109,523,121)),(['K31'],(191,121,359,132)),(['K33'],(359,121,523,132))]
    col(191,354,[(['K44'],216,285),(['K46'],285,366),(['K48'],366,425),(['K50','K51'],425,452),(['K50'],452,464),(['K51'],464,476),(['K52'],476,524)])
    col(354,523,[(['K54'],216,285),(['K56'],285,366),(['K58'],366,425),(['K60','K61'],425,452),(['K60'],452,464),(['K61'],464,476)])
    col(523,658,[(['K70'],96,155),(['K72'],155,216),(['K74'],216,285),(['K76'],285,332),(['K77'],332,366),(['K78'],366,425)])
    col(658,814,[(['I80'],96,155),(['I82'],155,216),(['I84'],216,285),(['I86'],285,366),(['I88'],366,425)])
    col(21,658,[(['K88'],524,548),(['K99'],548,577)])
    for i,(codes,box) in enumerate(cells):
        add_summary_annotation(a,f'overview-88-{i}',88,rect_rows(a,88,*box),codes)

    cells=[]
    col(25,235,[(['G11'],136,159),(['G12','G13'],159,192),(['G12'],192,200),(['G13'],200,209),(['P11'],352,366),(['P12'],366,405)])
    col(235,431,[(['G20'],136,153),(['G18'],153,177),(['G21','D21','G22','D22','E22','G23','D23','E23','G19','D19','E19','G24','E24','G25','E25'],177,200),(['G21','D21'],200,208),(['G22','D22','E22'],208,216),(['G23','D23','E23'],216,224),(['G19','D19','E19'],224,232),(['G24','E24'],232,240),(['G25','E25'],240,248),(['G26','D26'],248,278),(['G29'],278,309),(['G30','D30'],309,329),(['P21'],352,366),(['G27'],366,389),(['P22'],389,410),(['P23'],410,430)])
    col(431,630,[(['G31','D31'],136,181),(['G32','D32'],181,209),(['G33','D33'],209,231)])
    col(630,832,[(['G41','G42','G43','G44'],136,175),(['G41','G43'],175,208),(['G41'],208,216),(['G43'],216,224),(['G42','G44'],230,246),(['G42'],246,254),(['G44'],254,262),(['G45'],268,311)])
    for x0,x1,start,end in [(25,235,436,510),(235,431,436,566),(431,630,436,490),(630,832,436,478)]:
        rows=rect_rows(a,89,x0,start,x1,end)
        starts=[(r['bbox'][1],expand_code_label(r['text'])) for r in rows if expand_code_label(r['text'])]
        for j,(y,codes) in enumerate(starts):
            stop=starts[j+1][0] if j+1<len(starts) else end
            cells.append((codes,(x0,y-.1,x1,stop-.1)))
    for i,(codes,box) in enumerate(cells):
        add_summary_annotation(a,f'overview-89-{i}',89,rect_rows(a,89,*box),codes)


def payment_variant_sources(a):
    """Attach the printed conditions as well as the printed numeric amounts."""
    specs=[('K20',65,'right','Hangneigungsstufe 1:','Hangneigungsstufe 2:',450),
           ('K20',65,'right','Hangneigungsstufe 2:','Förderfähig sind Wiesen und Mähweiden',650),
           ('K76',72,'right','Teichflächen bis 0,5000 ha:','Teichflächen größer',440),
           ('K76',72,'right','Teichflächen größer 0,5000 ha:','K77',380)]
    for i,amount in enumerate([4000,2500,1500,1000],1):
        specs.append(('K74',72,'right',f'Erschwernisstufe {i}:',f'Erschwernisstufe {i+1}:' if i<4 else 'Die Höhe der Zuwendung ist',amount))
    for i,amount in enumerate([400,550,700,900,1100],1):
        specs.append(('K56',71,'left',f'– {i}. Stufe:',f'– {i+1}. Stufe:' if i<5 else 'Förderfähig sind Flächen mit NC 560',amount))
    for code,pn,col,start,end,amount in specs:
        mid=a.mids([code])[0];m=a.measures[mid]
        payment=next(p for p in m['payments'] if p['amount']==amount)
        rows=a.source.selection([pn],start,end,column=col)
        if code=='K56':
            rows=a.source.selection([pn],'In Abhängigkeit von der einzelflächenbezogenen','– 1. Stufe:',column='left')+rows
        aid=a.annotation('payment-variant-'+payment['id'],rows,[{'measure_id':mid,'field_id':payment['id'],'kind':'payment','label':'Vollständige Prämienvariante einschließlich gedruckter Bedingung'}])
        a.patch.setdefault('payment_refs_add',{}).setdefault(mid,{}).setdefault(payment['id'],[]).append(aid)
        a.extras.append({'kind':'payment_variant_reference','page':pn,'annotation_id':aid,'measure_id':mid,'payment_id':payment['id'],'quote':a.source.join(rows)[0]})
    for code,note in [('K99','Quellenabweichung in doc-01: Übersicht S88 nennt für die Staffelgrenzen <0,5000 bzw. >0,5000 und <1,0000 ha; das detaillierte Merkblatt S73 nennt 0,0100–0,5000 sowie 0,5001–1,0000 ha. Die kanonischen Varianten folgen dem detaillierten Merkblatt; die abweichende Übersicht bleibt sichtbar belegt.')]:
        mid=a.mids([code])[0]
        a.patch['measure_fields_add'].setdefault(mid,{}).setdefault('quality_notes',[]).append(note)
        a.extras.append({'kind':'source_edition_difference','measure_id':mid,'pages':[73,88],'note':note})


def complete_existing_payment_lines(a):
    """Restore printed units omitted by old amount-only anchors.

    Ownership is copied only from an existing payment anchor intersecting the
    same original physical text line. No nearest-measure/code inference.
    """
    payments={p['id']:p for m in a.measures.values() for p in m.get('payments',[])}
    for pn in range(64,87):
        active=[z for z in a.anns+a.patch['annotations_add'] if z['doc']=='doc-01' and z['page']==pn and z.get('owners') and not z.get('historical_only')]
        words=a.source.pdf[pn-1].get_text('words')
        def intersects(x,b):return min(x[2],b[2])>max(x[0],b[0]) and min(x[3],b[3])>max(x[1],b[1])
        for row in a.source.rows(pn):
            match=re.search(r'(\d[\d.]*(?:,\d+)?)\s*€\s*/\s*(?:ha|Baum)',row['text'])
            if not match:continue
            value=float(match[1].replace('.','').replace(',','.'))
            rw=[w for w in words if intersects(w,row['bbox'])]
            if rw and all(any(b[0] <= (w[0]+w[2])/2 <= b[2] and b[1] <= (w[1]+w[3])/2 <= b[3] for z in active for b in z['boxes']) for w in rw):continue
            owners={}
            for z in active:
                if not any(intersects(row['bbox'],b) for b in z['boxes']):continue
                for o in z['owners']:
                    if o['kind']=='payment' and o['field_id'] in payments and payments[o['field_id']]['amount']==value:
                        owners[o['measure_id'],o['field_id']]=o
            if not owners:
                a.extras.append({'kind':'unresolved_payment_line','page':pn,'line_id':row['id'],'quote':row['text'],'box':row['bbox'],'reason':'Kein vorhandener Prämienanker mit übereinstimmendem Betrag auf genau dieser Originalzeile; keine Eigentümerinferenz.'})
                continue
            aid=a.annotation('complete-payment-line-'+row['id'],[row],list(owners.values()))
            for mid,pid in owners:
                a.patch.setdefault('payment_refs_add',{}).setdefault(mid,{}).setdefault(pid,[]).append(aid)
            a.extras.append({'kind':'payment_line_reference','page':pn,'annotation_id':aid,'quote':row['text'],'payment_ids':sorted({pid for mid,pid in owners})})


def checked_payment_lines(a):
    """Five remaining rates visually checked with the same-line code label."""
    for pn,code,amount,column,label in [(78,'G24',430,'left','Schnittzeitpunkt ab 01.08. – G24'),(78,'E24',430,'right','Schnittzeitpunkt ab 01.08. – E24'),(79,'Q03',60,'right','Höhe der Zuwendung – Q03:'),(79,'Q04',175,'right','Höhe der Zuwendung – Q04:'),(83,'Q07',12,'left','Höhe der Zuwendung – Q07:')]:
        rows=a.source.rows(pn)
        heading=next(r for r in rows if r['text']==label)
        chosen=[r for r in rows if abs(r['bbox'][1]-heading['bbox'][1])<.5 and (r['bbox'][0]<a.source.pdf[pn-1].rect.width/2)==(column=='left') and r['text']!='•']
        assert any('€/' in r['text'] and str(amount) in r['text'] for r in chosen),(pn,code,chosen)
        mid=a.mids([code])[0];pay=next(p for p in a.measures[mid]['payments'] if p['amount']==amount)
        aid=a.annotation('checked-payment-line-'+code,chosen,[{'measure_id':mid,'field_id':pay['id'],'kind':'payment','label':'Im V5-Originalabgleich visuell geprüfte weitere Prämienfundstelle mit Codebeschriftung'}])
        a.patch.setdefault('payment_refs_add',{}).setdefault(mid,{}).setdefault(pay['id'],[]).append(aid)
        a.extras.append({'kind':'payment_line_reference','page':pn,'annotation_id':aid,'quote':a.source.join(chosen)[0],'payment_ids':[pay['id']],'method':'visual_code_and_rate_on_same_original_line'})


def cluster(vals,tolerance=.45):
    groups=[]
    for v in sorted(vals):
        if groups and abs(v-sum(groups[-1])/len(groups[-1]))<tolerance:groups[-1].append(v)
        else:groups.append([v])
    return [sum(g)/len(g) for g in groups]


def mirror_matrix_annotations(a):
    from audit_v5_by_current import objsha,unique
    changes={}
    for pn,n,xmin,ymin,ymax in [(55,14,430,115,272),(56,35,300,92,355),(57,7,575,130,219),(58,11,500,135,302)]:
        words=[w for w in a.source.pdf[pn-1].get_text('words') if w[0]>=xmin and ymin<=(w[1]+w[3])/2<=ymax and norm_symbol(w[4]) in ['+','-']]
        xs=cluster([(w[0]+w[2])/2 for w in words]);ys=cluster([(w[1]+w[3])/2 for w in words])
        assert len(xs)==len(ys)==n,(pn,len(xs),len(ys),n)
        for row_index,cy in enumerate(ys):
            top=(ys[row_index-1]+cy)/2 if row_index else cy-(ys[1]-cy)/2
            bottom=(cy+ys[row_index+1])/2 if row_index<n-1 else cy+(cy-ys[row_index-1])/2
            label_rows=rect_rows(a,pn,0,top,xs[0]-2,bottom)
            codes=next((expand_code_label(r['text']) for r in label_rows if expand_code_label(r['text'])),[])
            assert codes and a.mids(codes),(pn,row_index,[r['text'] for r in label_rows])
            add_summary_annotation(a,f'matrix-row-label-{pn}-{row_index}',pn,label_rows,codes)
        cells={(min(range(n),key=lambda i:abs(ys[i]-(w[1]+w[3])/2)),min(range(n),key=lambda i:abs(xs[i]-(w[0]+w[2])/2))):w for w in words}
        original=[z for z in a.anns if z['doc']=='doc-01' and z['page']==pn and not z.get('historical_only') and norm_symbol(z.get('quote','')) in ['+','-'] and any(o['kind']=='relation' for o in z['owners'])]
        anchors={}
        for z in original:
            box=z['boxes'][0];xy=((box[0]+box[2])/2,(box[1]+box[3])/2)
            row=min(range(n),key=lambda i:abs(ys[i]-xy[1]));col=min(range(n),key=lambda i:abs(xs[i]-xy[0]))
            anchors[row,col]=z
        assert len(anchors)==n*(n-1)//2,(pn,len(anchors))
        for (r,c),w in cells.items():
            if (r,c) in anchors:continue
            partner=anchors.get((c,r))
            if not partner:continue
            if norm_symbol(w[4])!=norm_symbol(partner['quote']):
                a.extras.append({'kind':'matrix_asymmetric_source','page':pn,'row':r,'column':c,'text':w[4],'counterpart':partner['quote'],'box':list(w[:4])})
                continue
            owners=copy.deepcopy(partner['owners'])
            row={'page':pn,'id':f'mirror-{pn}-{r}-{c}','text':w[4],'bbox':list(w[:4])}
            aid=a.annotation(f'matrix-mirror-{pn}-{r}-{c}',[row],owners)
            for o in owners:
                if o['kind']!='relation':continue
                rid=o['field_id']
                if rid not in changes:
                    before=next(rel for rel in a.rels if rel['id']==rid)
                    changes[rid]={'id':rid,'before_sha256':objsha(before),'after':copy.deepcopy(before)}
                changes[rid]['after']['source_refs']=unique(changes[rid]['after']['source_refs']+[aid])
            a.extras.append({'kind':'reciprocal_matrix_cell','page':pn,'annotation_id':aid,'counterpart_annotation_id':partner['id'],'symbol':w[4],'row':r,'column':c})
    a.patch['relations_update']+=list(changes.values())


def premium_footnote_sources(a):
    from audit_v5_by_current import objsha,unique
    for index,(quotes,start) in enumerate([(['0*'],'O10-Förderung wird nicht gewährt'),(['0**'],'nur die höhere Prämie'),(['G20***','G18***'],'G20 und G18 jeweils nur')]):
        owners=[]
        for original in a.anns:
            if original['doc']=='doc-01' and original['page']==53 and original['quote'] in quotes:
                owners.extend(original['owners'])
        owners=list({(o['measure_id'],o['field_id'],o['kind']):o for o in owners}.values())
        rows=[r for r in a.source.rows(53) if r['text'].startswith(start)]
        assert owners and rows,(quotes,start)
        aid=a.annotation('premium-footnote-53-'+str(index),rows,owners)
        for rid in {o['field_id'] for o in owners if o['kind']=='relation'}:
            change=next((r for r in a.patch['relations_update'] if r['id']==rid),None)
            if change is None:
                original=next(r for r in a.rels if r['id']==rid)
                change={'id':rid,'before_sha256':objsha(original),'after':copy.deepcopy(original)}
                a.patch['relations_update'].append(change)
            change['after']['source_refs']=unique(change['after']['source_refs']+[aid])
        a.extras.append({'kind':'explicit_premium_footnote','page':53,'annotation_id':aid,'quote':a.source.join(rows)[0]})


def scopes(a):
    from audit_v5_by_current import unique
    processed={x['requirement_id'] for x in a.assignments}
    gr='byc-v5-rl-common';gm='byc-v5-leaflet-common';gv='byc-v5-rl-vnp'
    for r in a.reqs:
        rid=r['id']
        if rid in processed:continue
        refs=[ref for ref in r['source_refs'] if a.byann[ref]['doc']=='doc-01']
        if not refs:continue
        owners=a.owners[rid]
        if not owners:continue
        pages=sorted({a.byann[x]['page'] for x in refs})
        codes={a.measures[mid].get('code') for mid in owners}
        reason='Der Quellabsatz steht innerhalb der unmittelbar benannten Maßnahme; keine Übernahme allein aufgrund einer Kombinationsbeziehung.'
        scope='direct';gid=None
        if rid=='req-31a1022aa346f268':
            scope='direct';reason='Die abweichende Endfrist nennt unmittelbar K44 und K48; sie ist keine gemeinsame Fünfjahres-Grundregel.'
        elif rid=='req-82f59088cb86a6d1':
            scope='common';gid=gm;reason='Gemeinsamer Jahreszahlungsantrag und Flächen-/Nutzungsnachweis; die Belege stehen im gemeinsamen Richtlinien- und Merkblattteil (S10 und S60).'
        elif rid=='req-43663d955f59c2a8' or rid=='req-12ef3449befb4c87':
            scope='parent';gid=a.group('vnp-pond-parent','VNP · Biotoptyp Teiche: gemeinsame Zugangsvoraussetzungen','source_parent',owners,pages,'Unmittelbarer gemeinsamer Teichabschnitt, keine beliebige gemeinsame Auflage anderer Biotoptypen.')
        elif set(pages)<=set([27,28]):
            scope='parent';gid='byc-v5-rl-moor';reason='Richtlinie Teil IV: unmittelbarer gemeinsamer Quellabschnitt M10–M18, keine Kombinationsvererbung.'
        elif set(pages)<=set([29,30]):
            scope='parent';gid='byc-v5-rl-pond';reason='Richtlinie Teil V: unmittelbarer gemeinsamer Quellabschnitt für die ausdrücklich benannten Teichmaßnahmen.'
        elif max(pages)<=30 or rid=='req-v4-588f4718946ae95e' or (min(pages)>=59 and max(pages)<=63 and len(owners)>1):
            scope='common';gid=gr if max(pages)<=21 else gv if min(pages)>=24 and max(pages)<=26 else 'byc-v5-rl-kulap' if max(pages)<=23 else gm
            reason='Die Quellenstelle liegt in ausdrücklich gemeinsamen Richtlinien-/Programmbestimmungen, nicht unter einem unmittelbaren Maßnahmen-Elterncode.'
        elif any(p>=84 for p in pages) and len(owners)>50:
            scope='common';gid=gm;reason='Allgemeine Schlussabschnitte des Merkblatts (Veröffentlichung/Datenschutz/Schwarzarbeit), gemeinsam für die dort beschriebenen Programme.'
        elif codes=={'G12','G13'}:
            scope='parent';gid=a.group('fallow-arable-parent','VNP · Brachlegung auf Acker mit Selbstbegrünung (G12/G13)','source_parent',owners,pages,'Gemeinsamer unmittelbarer Absatz vor Aufteilung nach EMZ-Stufe.')
        elif len(owners)==12 and set(pages)=={77}:
            scope='parent';gid=a.group('mowing-gd-parent','VNP / EA-D · Extensive Mähnutzung: gemeinsame Grundbedingungen','source_parent',owners,pages,'Unmittelbarer Mähnutzungsabschnitt vor den einzelnen Schnitttermin- und EA-Varianten.')
        elif codes=={'E19','E22','E23','E24','E25'}:
            scope='parent';gid=a.group('mowing-e-parent','EA-E · Extensive Mähnutzung mit Mahdmeldung','source_parent',owners,pages,'Unmittelbarer EA-E-Quellenabschnitt vor den einzelnen Schnittterminen.')
        elif codes=={'Q08','Q09','Q10','Q11','Q12','Q15','Q25'}:
            scope='parent';gid=a.group('mowing-effort-parent','VNP · Gemeinsame Voraussetzungen der Bewirtschaftungserschwernisse','source_parent',owners,pages,'Der unmittelbare Sammelabsatz nennt diese sieben Erschwernisse ausdrücklich.')
        elif codes=={'G41','G42','G43','G44'}:
            scope='parent';gid=a.group('pond-basic-parent','VNP · Ökologisch wertvolle Teiche mit Verlandungszone','source_parent',owners,pages,'Gemeinsame Grundleistung vor Stufe A/B und Variante 1/2.')
        elif codes=={'G41','G43'}:
            scope='parent';gid=a.group('pond-variant1-parent','VNP-Teiche · Variante 1 mit Besatzvorgaben und Zufütterung','source_parent',owners,pages,'Gemeinsamer unmittelbarer Variantenabschnitt für beide Verlandungsstufen.')
        elif codes=={'G42','G44'}:
            scope='parent';gid=a.group('pond-variant2-parent','VNP-Teiche · Variante 2 ohne Zufütterung und Besatzvorgaben','source_parent',owners,pages,'Gemeinsamer unmittelbarer Variantenabschnitt für beide Verlandungsstufen.')
        if gid is None:
            code_label=' / '.join(sorted(str(c) for c in codes))
            gid=a.group('direct-'+__import__('hashlib').sha256('|'.join(sorted(owners)).encode()).hexdigest()[:12],code_label+' · direkte Quellenangaben','shared_source',owners,pages,reason)
        a.assign(rid,owners,scope,gid,refs,reason)


def retire_obsolete_annotation_owners(a):
    """Preserve old boxes for history, but remove stale live reverse links."""
    from audit_v5_by_current import objsha
    retired=set()
    retained={(u['id'],ref) for u in a.patch['requirements_update'] for ref in u['after']['source_refs']}
    for u in a.patch['requirements_update']:
        retired.add(u['id'])
        retired.update(f['id'] for f in u['before'].get('structured',{}).get('facts',[]))
        retired.update(f['id'] for f in u['before'].get('structured',{}).get('rules',[]))
    for original in a.anns:
        old=[o for o in original.get('owners',[]) if o['field_id'] in retired and (o['field_id'],original['id']) not in retained]
        if not old:continue
        after=copy.deepcopy(original)
        after['owners']=[o for o in after['owners'] if o not in old]
        if not after['owners']:
            after['historical_only']=True
            after['retirement_reason']='V5: vollständige Quellenfassung ersetzt frühere Kurzfassung; Originalgeometrie bleibt für Quellenhistorie erhalten.'
        a.patch['annotations_update'].append({'id':original['id'],'before_sha256':objsha(original),'after':after})


def structural(text):
    text=text.replace('\u00ad','')
    return bool(re.match(r'^(www\.|Stand:|Fördervoraussetzung|Förderverpflichtung|Sonstige Auflage|Hinweise:?$|Höhe der Zuwendung|Kombination mit folgenden|Weitere Zusatzleistung|Unentgeltliche Nebenbestimmung|Grundleistung|[A-Z] Bestimmungen|[A-Z] Hinweise|[A-Z] Schwarzarbeits)',text)
                or re.fullmatch(r'[\s•\-–—+()\d.,IVX*/]+',text)
                or re.search(r'Seite \d+ von 52',text))


def compact(text):
    return re.sub(r'[^\w]','',text.casefold())


# These are the actual remaining headings individually checked in the V5
# residual review. They are not automatically generated from requirement text.
CHECKED_HEADINGS={compact(s) for s in '''Gemeinsame Bestimmungen
zu den Zahlungen für Agrarumwelt-, Klima- und Tierschutzmaßnahmen
Art der Zuwendung
Art und Höhe der Zuwendung
Ausgleichszulage und Direktzahlungen
Kombination von KULAP und VNP
Inanspruchnahme anderer öffentlicher Mittel
Sonderfälle
Richtlinienbestandteile
Flächenzugang
Betriebsübergang/Flächenabgang
Bodenneuverteilung
Ahndung von Abweichungen und Verstößen
Nichteinhaltung anderer Fördervoraussetzungen als Größe der Fläche bzw.
Zahl der Tiere, von Förderverpflichtungen oder sonstigen Auflagen
Höhere Gewalt, außergewöhnliche Umstände
Nichteinhaltung des Verpflichtungszeitraumes („vorzeitiger Ausstieg“)
Anpassung der Laufzeit („Synchronisationsregelung“)
Anwendung der Revisionsklausel bei Anpassungen
Zuständige Behörde
Aufgaben der Bewilligungsbehörde
Verwaltungstechnische Hinweise
Verwaltungs- und Vor-Ort-Kontrollen
Rechtsgrundlagen bei Rückforderungen, Verzinsung und Kosten
Kulturlandschaftsprogramm (KULAP) und Förderung des ökologischen
Landbaus gemäß Artikel 70 der Verordnung (EU) 2021/2115
Ausschluss der Doppelförderung
Vertragsnaturschutzprogramm inkl. Erschwernisausgleich (VNP)
gemäß Art. 70 Verordnung (EU) 2021/2115
Maßnahmen zur moorbodenschonenden Bewirtschaftung (M10 bis M18)
Extensive Teichwirtschaft (KULAP K76/K77) und Biotoptyp Teiche (VNP)
Schlussvorschriften
In-Kraft-Treten
BAYERISCHES STAATSMINISTERIUM FÜR ERNÄHRUNG, LANDWIRTSCHAFT UND FORSTEN
Ökolandbau, Bayerisches Kulturlandschaftsprogramm
Bayerisches Vertragsnaturschutzprogramm inkl.
Erschwernisausgleich (VNP) VP 2023 bis 2027
a) Flächenzugänge
b) Betriebsübergang/Flächenabgang
a) Kombinationsmöglichkeiten
b) Auflagenüberschneidung
programm“ – allgemeine Bestimmun
gen und Auflagen
programm“ – Maßnahmenbeschrei
Sonderbereiche
gen des Bayerischen Vertragsnatur
schutzprogramms inkl. Erschwernis
ausgleichs (VNP)
auflagen (einzelflächenbezogen) nach
Zusatzleistungen zur Düngebeschränkung:
Zusatzleistungen Düngebeschränkung:
Lebensräume i.R. VNP und EA/D
Lebensräume i. R. EA/E (mit Mahdmeldung)
Extensive Weidenutzung naturschutzfachlich wertvol
stimmungen möglich:
Anmerkungen:'''.splitlines()}
CHECKED_HEADINGS.update(compact(s) for s in ['Fläche','bung','VNP'])


def rest_decision(pn,row,missed,annotations,reqtexts,anntexts):
    """Give each remainder a specific, auditable disposition."""
    text=row['text'];n=compact(text)
    if text in ['oder','und','und/oder']:
        return 'structural_connector','Im Original zwischen benachbarten Zusatzleistungen stehender UND-/ODER-Konnektor. Keine alleinstehende Auflage; er bleibt für die Prüfung der angrenzenden Kombinationsangaben lesbar. Aus diesem Rest wird keine neue Paarbeziehung abgeleitet.',{}
    if structural(text) or n in CHECKED_HEADINGS or re.match(r'^(Zu Nr\.|[IVX]+\.\d+\s+Veröffentlichung)',text) or re.match(r'^(?:[A-H] (?:Gemeinsame|Ökolandbau|Bestimmungen|Maßnahmen)|\d{1,2}\. (?:Wer|Was|Wie|Wann|Flächen|Wechsel|Mehrfach|Kürzung|Kontrollen|Mitteilung|Bewirtschaftung|Förderung|KULAP|Biotop))',text):
        return 'structural_label','Einzeln geprüfte Abschnittsüberschrift, Aufzählungskennung oder Kopf-/Fußzeile; ihr Inhalt steht im zugehörigen Absatz, sie ist keine eigenständige Auflage.',{}
    if pn in [54,94]:
        return 'unresolved_edition_mapping',('S54: VNP-Altmaßnahmen H/F mit O10, ältere Prämiensätze und Alt-EMZ-Stufen. Der zugehörige konkrete Alt-Bewilligungsjahrgang ist nicht eindeutig bezeichnet; keine Übertragung auf aktuelle G/D/E-Codes.' if pn==54 else 'S94: Kombinationen B58/B59 mit aktuellen K/M/O-Codes. Die alte Verpflichtungsfassung B58/B59 ist nicht eindeutig ausgewiesen; gleichlautende Kennung begründet keine sichere periodenübergreifende Beziehung.'),{}
    def intersects(w,b):
        return min(w[2],b[2])>max(w[0],b[0]) and min(w[3],b[3])>max(w[1],b[1])
    contacts={z['id'] for z in annotations for b in z['boxes'] if any(intersects(w,b) for w in missed)}
    if contacts and all(any(intersects(w,b) for z in annotations for b in z['boxes']) for w in missed):
        return 'narrow_glyph_geometry','Die Original-Wortboxen schneiden aktive enge Glyphenrechtecke; nur der geometrische Wortmittelpunkt liegt außerhalb. Betroffene aktive Quellenanker sind angegeben; daraus wird keine zusätzliche inhaltliche Vollständigkeit abgeleitet.',{'intersecting_source_refs':sorted(contacts)}
    hits=[rid for rid,t in reqtexts if len(n)>=4 and n in t]
    if hits:
        return 'existing_detail_repetition','Diese Textzeile kommt bereits in den benannten, aktiven doc-01-Auflagen vor. Die zusätzliche Wiederholungs-/Restposition hat keinen eigenen Detailanker; die vorhandene inhaltliche Zuordnung ist ausdrücklich angegeben.',{'existing_requirement_ids':hits}
    hits=[aid for aid,t in anntexts if len(n)>=4 and n in t]
    if hits:
        return 'existing_source_repetition','Diese Zeile ist wörtlich Bestandteil der angegebenen aktiven doc-01-Quellenzitate. Die Restposition ergibt sich aus einer zusätzlichen Wiederholung oder enger Einzelgeometrie.',{'existing_source_refs':hits}
    if pn<=7:
        return 'legal_editorial_context','Vorspann A/B/C: Rechtsgrundlagen, Förderzweck, Finanzierung/Zuständigkeit und Verzeichnis der Richtlinienteile/Anlagen. Haushaltsvorbehalt wurde separat zugeordnet; diese verbleibende Vorspannzeile formuliert keine einzelne Maßnahmeauflage.',{}
    if pn in [8,9,10]:
        return 'definition_and_appendix_reference','I.3/I.4/I.5 erläutern die Bedeutung von Fördervoraussetzung/Verpflichtung, die Kalkulation auf durchschnittlichen Standorten sowie die Fundorte der NC- und Kombinationstabellen. Es wird kein zusätzlicher betrieblicher Grenzwert genannt. Die konkreten Bedingungen und Tabellen sind separat zugeordnet.',{}
    if pn==12:
        return 'appendix_reference','I.6.1 erklärt die beigefügten Anlagen zu Bestandteilen der Richtlinie; redaktioneller Querverweis ohne zusätzliche eigenständige Bewirtschaftungsvorgabe.',{}
    if pn in [18,19] or pn in [27,29] and ('Merk' in text or 'blatt' in text or 'Teichwirtschaft' in text or 'Anlage' in text or 'geregelt' in text or 'gehörigen' in text):
        return 'external_document_reference','Querverweis auf das beigefügte AUKM-Merkblatt bzw. gesonderte Maßnahme-Merkblätter. Die Richtlinienteile VI–X sind im PDF vorhanden; die zusätzlich genannten vollständigen Spezialmerkblätter I80/I82/I84/I86/I88, K76/K77 und T10 gehören nicht vollständig zum gelieferten Anhang und bleiben als externe Quellenlücke ausgewiesen.',{}
    if text.startswith('Es gelten die „Gemeinsamen Bestimmungen“'):
        return 'source_scope_preamble','Vorspann ordnet die folgenden Maßgaben den gemeinsamen Bestimmungen unter. Diese tatsächliche Quellenhierarchie ist in den Scope-Gruppen verwendet; der Vorspannsatz wird nicht als eigene Auflage dupliziert.',{}
    if pn in [24,27,29,35,39,43,46,50]:
        return 'legal_notification_context',f'Vorspann des besonderen Richtlinienteils auf S{pn}: EU-Beihilfegrundlage/Notifizierung bzw. Freistellung. Keine neue betriebliche Auflage; unvollständige SA-Nummern werden nicht ergänzt und kein aktueller Rechtsstatus behauptet.',{}
    if pn==23:
        return 'appendix_reference','Verweist zur Vermeidung von Doppelförderung ausdrücklich auf Anlagen 8 und 9. Die gedruckten Paarzellen sind separat zugeordnet; kein zusätzliches pauschales Paarverbot aus dem Verweissatz erzeugt.',{}
    if pn==52:
        return 'signature_metadata','Schlusszeichnung mit den beiden Ministerien, Namen und Dienstbezeichnungen. Die Geltungs-/Inkrafttretensregel ist separat zugeordnet; Unterzeichnungsmetadaten sind keine Auflagen.',{}
    if pn==59:
        return 'legislative_background','Einleitender historischer Hinweis auf das Volksbegehren/BayNatSchG vom 01.08.2019 und Pflichten ab 2020. Die anschließenden konkreten Verbote und der Gewässerrandstreifen-Absatz sind zugeordnet; die Einleitung enthält keine zusätzliche alleinstehende Verpflichtung.',{}
    table_context={53:'Tabellenachsen, Kurzbezeichnungen und Farblegende der Öko/VNP-Prämientabelle; Prämienzellen und zugehörige Fußnoten sind aktiv verknüpft.',55:'Tabellentitel/Fassung 2025–2029 und Achsen der Acker-Kombinationsmatrix. Gedruckte Paarzellen und zugehörige Zeilenbeschreibungen sind aktiv verknüpft.',56:'Legende der Wiesenlebensräume A–G, Codetypen G/D/E und Gebietskulissen 1–11 sowie Tabellenachsen. Paarzellen/Zeilenbeschreibungen sind aktiv verknüpft; die Begriffe werden in den konkreten Auflagen bzw. im Mähnutzungsabschnitt verwendet.',57:'Tabellentitel/Fassung 2025–2029 und Achsen der Weide-Kombinationsmatrix; Paarzellen und Zeilenbeschreibungen sind aktiv verknüpft.',58:'Tabellentitel/Fassung 2025–2029 und Achsen der Teich-Kombinationsmatrix; Paarzellen und Zeilenbeschreibungen einschließlich R04 sind aktiv verknüpft.',87:'Übersichtstitel und Programmrubriken. „BayProTier“ und Maßnahmen der Ländlichen Entwicklung werden nur als Programme erwähnt; kein ausreichend beschriebener weiterer Maßnahmendatensatz.',88:'Übersichtstitel, Spaltenrubriken und Stand September 2023; alle beschriebenen Maßnahmenzellen sind als zusätzliche Fundstellen verknüpft.',89:'Maßnahmenüberschrift, Biotop-Rubriken, Schutzziele und Verweis auf Kombinationstabellen. Schutzziele formulieren den Förderzweck, keine zusätzliche messbare Einzelauflage.',90:'Achsen-/Legendeneinträge der ÖR/Öko-Kombinationstabelle; die O12-Anmerkung wurde separat zugeordnet. Gedruckte Paarzellen sind bereits erfasst.',91:'Achsen-/Legendeneinträge der ÖR/AUKM-Kombinationstabelle; die vorhandenen Paarzellen/Fußnoten bleiben getrennte Beziehungen, leere graue Bereiche werden nicht als Verbot erfunden.',92:'Achsen-/Legendeneinträge der ÖR/Alt-KULAP-Tabelle. Vorhandene ursprüngliche Zuordnungen werden beibehalten; keine neue Altperiodenidentität aus der Überschrift abgeleitet.',93:'Zeilen-/Spaltenbezeichnungen und Legende der dreieckigen AUKM-Matrix. Nur eine Hälfte ist gedruckt; kein Spiegelwert für eine leere Tabellenhälfte erzeugt. KULAP/VNP-Fußnote separat zugeordnet.',95:'Achsen-/Legendeneinträge der ÖR/VNP-Tabelle; bestehende Original-Paarzellen sind zugeordnet. Die Symbole sind teilweise schmaler als ihre PDF-Wortbox.',96:'Achsen-/Legendeneinträge der ÖR/Alt-VNP-Tabelle; vorhandene V4-Paarzuordnungen bleiben erhalten. Keine zusätzliche Varianten-/Periodenzuordnung aus identischen Altkennungen.',97:'Überschrift, Anlagekennung und Tabellenstruktur der Sanktionsmatrix. Die sieben ausgefüllten Bewertungsspalten und Anmerkungen S98 sind getrennt als Verwaltungskontext zugeordnet.'}
    if pn in table_context:return 'reviewed_table_metadata',table_context[pn],{}
    return 'open_unassigned','Diese einzelne Restzeile wurde im V5-Abgleich festgestellt; weder ein sicherer bestehender Detailbezug noch eine eindeutige Kontext-/Überschriftenzuordnung wurde festgestellt. Sie bleibt ausdrücklich offen.',{}


def page_ledger(a):
    from audit_v5_by_current import write
    updated={x['id']:x['after'] for x in a.patch['annotations_update']}
    all_anns=[updated.get(x['id'],x) for x in a.anns]+a.patch['annotations_add']
    before=[x for x in a.anns if x['doc']=='doc-01' and x.get('owners') and not x.get('historical_only')]
    active=[x for x in all_anns if x['doc']=='doc-01' and x.get('owners') and not x.get('historical_only')]
    req_updates={x['id']:x['after'] for x in a.patch['requirements_update']}
    reqs=[req_updates.get(r['id'],r) for r in a.reqs]+a.patch['requirements_add']
    doc_aids={x['id'] for x in all_anns if x['doc']=='doc-01'}
    reqtexts=[(r['id'],compact(r['text'])) for r in reqs if any(x in doc_aids for x in r.get('source_refs',[]))]
    anntexts=[(z['id'],compact(z['quote'])) for z in active]
    result=[]
    table_pages={53,54,55,56,57,58,87,88,89,90,91,92,93,94,95,96,97}
    for pn in range(1,99):
        page=a.source.pdf[pn-1];words=page.get_text('words')
        aa=[x for x in active if x['page']==pn];ba=[x for x in before if x['page']==pn]
        boxes=[b for x in aa for b in x['boxes']];oldboxes=[b for x in ba for b in x['boxes']]
        def covered(w,bs):
            cx=(w[0]+w[2])/2;cy=(w[1]+w[3])/2
            return any(b[0]<=cx<=b[2] and b[1]<=cy<=b[3] for b in bs)
        flags=[covered(w,boxes) for w in words];old=[covered(w,oldboxes) for w in words]
        leftovers=[]
        for r in a.source.rows(pn):
            rw=[w for w in words if r['bbox'][0]-.3 <= (w[0]+w[2])/2 <= r['bbox'][2]+.3 and r['bbox'][1]-.3 <= (w[1]+w[3])/2 <= r['bbox'][3]+.3]
            missed=[w for w in rw if not covered(w,boxes)]
            if not missed:continue
            ratio=len(missed)/max(1,len(rw))
            text=r['text']
            category,reason,evidence=rest_decision(pn,r,missed,aa,reqtexts,anntexts)
            leftovers.append({'line_id':r['id'],'text':text,'box':[round(v,3) for v in r['bbox']],
                              'unassigned_words':[w[4] for w in missed], 'category':category,'reason':reason,**evidence})
        result.append({'document_id':'doc-01','page':pn,'status':'reviewed_against_active_source_assignments',
                       'method':'Original-PDF-Wortpositionen gegen aktive Detailrechtecke; sämtliche unzugeordneten Textzeilen einzeln protokolliert. Geometrische Abdeckung ist keine juristische oder semantische Vollständigkeitsquote.',
                       'text_words':len(words),'covered_words_before':sum(old),'covered_words_after':sum(flags),
                       'new_requirement_ids':[c['requirement_id'] for c in a.changes if pn in c['pages']],
                       'active_annotation_count':len(aa),'remaining_lines':leftovers,
                       'visually_reviewed_in_v5':pn in [8,13,54,56,59,60,74,77,78,79,83,87,88,89,94,97],
                       'visual_review':pn in [8,13,54,56,59,60,74,77,78,79,83,87,88,89,94,97],
                       'visual_reviewer':'root (V5)' if pn==77 else 'v5_by_current (V5)' if pn in [8,13,54,56,59,60,74,78,79,83,87,88,89,94,97] else None})
    totals={'pages':98,'words':sum(x['text_words'] for x in result),'covered_words_before':sum(x['covered_words_before'] for x in result),
            'covered_words_after':sum(x['covered_words_after'] for x in result),'remaining_lines':sum(len(x['remaining_lines']) for x in result),
            'remaining_line_categories':dict(collections.Counter(r['category'] for x in result for r in x['remaining_lines']))}
    write(a.root/'docs/audit_v5/by_current_pages.json',{'document_id':'doc-01','pdf_sha256':__import__('audit_v5_by_current').PDF_SHA,'counts':totals,'pages':result})
    return totals


def finalize(a):
    from audit_v5_by_current import write
    overview_annotations(a)
    payment_variant_sources(a)
    checked_payment_lines(a)
    complete_existing_payment_lines(a)
    mirror_matrix_annotations(a)
    premium_footnote_sources(a)
    retire_obsolete_annotation_owners(a)
    scopes(a)
    totals=page_ledger(a)
    write(a.root/'docs/audit_v5/by_current_extra_sources.json',a.extras)
    summary={'counts':totals,'new_requirements':len(a.patch['requirements_add']),'updated_requirements':len(a.patch['requirements_update']),
             'new_facts':sum(len(r['structured']['facts']) for r in a.patch['requirements_add']),
             'updated_fact_counts':sum(len(x['after']['structured']['facts']) for x in a.patch['requirements_update']),
             'new_annotations':len(a.patch['annotations_add']),'new_overview_references':sum(x['kind']=='additional_overview_reference' for x in a.extras),
             'reciprocal_matrix_cells':sum(x['kind']=='reciprocal_matrix_cell' for x in a.extras),
             'matrix_asymmetric_cells':sum(x['kind']=='matrix_asymmetric_source' for x in a.extras),
             'assignment_scopes':dict(collections.Counter(x['scope'] for x in a.assignments)),
             'scope_assignment_count':len(a.assignments),'reviewed_at':'2026-10-08'}
    write(a.root/'docs/audit_v5/by_current_summary.json',summary)
