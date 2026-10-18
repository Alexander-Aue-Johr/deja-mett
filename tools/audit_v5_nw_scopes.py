"""Evidence-based NW requirement applicability; no grouping by req.kind alone."""
from __future__ import annotations
import collections
from audit_v5_nw import METHOD,DAY,uniq

def build_scopes(v):
    old=[m for m in sorted(v.measures) if m.startswith('nw-2014-aum-')]
    new=[m for m in sorted(v.measures) if m.startswith('nw-2023-aum-')]
    vns=[m for m in sorted(v.measures) if m.startswith('nw-2023-vns-')]
    arable=[m for m in vns if m.rsplit('-',1)[-1].startswith('50')]
    grass=[m for m in vns if m not in arable and m.rsplit('-',1)[-1] not in ['5301','5302','5400']]
    orchard=[m for m in vns if m.rsplit('-',1)[-1] in ['5301','5302','5400']]
    groups={}
    spans={}
    def group(key,label,typ,owners,source_spans=(),parent=None):
        gid='scope-nw-v5-'+key
        groups[gid]={'id':gid,'label':label,'kind':typ,'measure_ids':owners,'source_refs':[],
          'method':METHOD,'reviewed_at':DAY,'reason':'Geltungsbereich an ausdrücklicher Gliederung bzw. unmittelbarer Voraussetzung der gelieferten Quelle geprüft.'}
        if parent:groups[gid]['parent_measure_id']=parent
        spans[gid]=source_spans
        return gid
    go=group('aum2014-common','AUM 2014–2022 · gemeinsame Programm- und Verfahrensregeln','program',old,[('doc-10',1,14,15),('doc-10',3,16,19),('doc-10',4,17,19),('doc-10',18,5,10)])
    gn=group('aum2023-common','AUM 2023–2027 · gemeinsame Programm- und Verfahrensregeln','program',new,[('doc-15',1,13,14),('doc-15',3,5,8),('doc-15',4,0,4),('doc-15',18,7,12)])
    gv=group('vns-common','Vertragsnaturschutz 2023–2027 · gemeinsame Rahmenrichtlinie','program',vns,[('doc-18',1,1,5)])
    ga=group('vns-arable-common','Vertragsnaturschutz · gemeinsame Regeln der Maßnahmengruppe 1 (Acker)','shared_source',arable,[('doc-16',1,1,2)])
    gg=group('vns-grass-common','Vertragsnaturschutz · gemeinsame Regeln der Maßnahmengruppe 2 (Grünland)','shared_source',grass,[('doc-16',5,14,15)])
    gs=group('vns-orchard-hedge-common','Vertragsnaturschutz · gemeinsame Regeln zu Streuobst und Hecken','shared_source',orchard,[('doc-16',11,0,1)])
    gc=group('matrix2023-common','NRW 2023–2027 · gemeinsame Erläuterungen der Kombinationstabellen','cross_program',new+vns,[('doc-14',1,2,2),('doc-17',1,1,3)])
    gl=group('vns-livestock-common','Vertragsnaturschutz · gemeinsamer Umrechnungsschlüssel Viehbesatz','shared_source',v.owners('req-e31b297e1f850f20'),[('doc-16',13,0,1)])
    gul=group('vns-geography-statewide','Vertragsnaturschutz · landesweite Förderkulisse (Acker, Umwandlung, Streuobst)','shared_source',v.owners('req-46d4e4272ca8b6fb'),[('doc-18',2,4,7)])
    gub=group('vns-geography-designated','Vertragsnaturschutz · Förderkulissen für Grünland/Biotoppflege und Hecken','shared_source',v.owners('req-da907323e51837f9'),[('doc-18',2,4,6),('doc-18',2,8,11)])
    gad=group('vns-addons-common','Vertragsnaturschutz · gemeinsame Regeln für zusätzliche Grünland-/Biotoppflegemaßnahmen','shared_source',v.owners('req-347d85141c60fd3a'),[('doc-16',9,22,25)])
    p512=group('parent-5121-5124','Pakete 5121–5124 · Aushagerung ohne zeitliche Bewirtschaftungseinschränkung','source_parent',v.owners('req-7060f68a7de23d9a'),[('doc-16',6,0,1)])
    pp=group('parent-5131-5146','Pakete 5131–5146 · Extensive Weidenutzung','source_parent',v.owners('req-9189d4e889c063dd'),[('doc-16',6,21,21)])
    pp1=group('parent-pasture-stage1','Pakete 5131–5146 · Extensive Weidenutzung · Extensivierungsstufe 1','source_parent',v.owners('req-63e05cb1340486eb'),[('doc-16',6,21,21),('doc-16',7,1,1)])
    pp2=group('parent-pasture-stage2','Pakete 5131–5146 · Extensive Weidenutzung · Extensivierungsstufe 2','source_parent',v.owners('req-6528d7b9e3b3d06a'),[('doc-16',6,21,21),('doc-16',7,2,2)])
    pm=group('parent-5151-5168','Pakete 5151–5168 · Extensive Wiesennutzung','source_parent',v.owners('req-f0ef79e3f1d84ab7'),[('doc-16',7,48,48),('doc-16',8,0,0)])
    pm1=group('parent-meadow-stage1','Pakete 5151–5168 · Extensive Wiesennutzung · Extensivierungsstufe 1','source_parent',v.owners('req-f11b7c067deadd15'),[('doc-16',8,0,1)])
    pm2=group('parent-meadow-stage2','Pakete 5151–5168 · Extensive Wiesennutzung · Extensivierungsstufe 2','source_parent',v.owners('req-ccbcd867b2759a02'),[('doc-16',8,0,0),('doc-16',8,2,2)])
    pb=group('parent-5200-5210','Pakete 5200/5210 · Naturschutzgerechte Pflege von Offenlandbiotopen','source_parent',v.owners('req-ebe8f063b00c1bae'),[('doc-16',9,0,0)])
    pg=group('parent-aum-g','G · Getreideanbau mit weiter Reihe','measure_parent',['nw-2023-aum-g-stoppel'],[('doc-15',16,3,3),('doc-15',17,10,16)],'nw-2023-aum-g')
    po=group('parent-5301','Paket 5301 · Pflege und Nachpflanzung bestehender Streuobstbestände','measure_parent',['nw-2023-vns-5302'],[('doc-16',11,2,2),('doc-16',11,26,26)],'nw-2023-vns-5301')
    parentmap={
        'req-7060f68a7de23d9a':p512,'req-73059b7e71ea2cd7':p512,'req-e5cebe522eb7cee5':p512,'req-770efeb27f256193':p512,
        'req-9189d4e889c063dd':pp,'req-c6fc39bf1f6381d5':pp,'req-965bed1ea10aef70':pp,'req-6250a964db0fdb02':pp,'req-0e883b95c84da11e':pp,'req-451d4356151b54a8':pp,'req-6ab23ee808423ed8':pp,
        'req-63e05cb1340486eb':pp1,'req-6528d7b9e3b3d06a':pp2,
        'req-f0ef79e3f1d84ab7':pm,'req-1872a67df90f3ccb':pm,'req-1f6a38ca5bf998df':pm,'req-8fa593a54e6f9a18':pm,'req-4a8bd8a14108154b':pm,'req-dff6d066265f2bbe':pm,'req-3f38ac1469512699':pm,
        'req-f11b7c067deadd15':pm1,'req-ccbcd867b2759a02':pm2,
        'req-ebe8f063b00c1bae':pb,'req-00f462b1bf26ca19':pb,
        'req-e5cebe522eb7cee5':p512,
    }
    commonmap={'req-d5f84c612e5bd5cc':ga,'req-a6c8a8d3ffd61450':gg,'req-e31b297e1f850f20':gl,'req-46d4e4272ca8b6fb':gul,'req-da907323e51837f9':gub,'req-9e37efaa1fbcb6ec':gad,'req-347d85141c60fd3a':gad,'req-8dd6b8cdc79131f4':ga,'req-6814adf396811d60':gg,'req-bc9a990a62c6d1dc':gs,
               v.new_keys['new_matrix_legend']:gc,v.new_keys['vns_matrix_legend']:gc}
    assignments=[]
    for rid,r in v.reqs.items():
        owners=v.owners(rid)
        source_owners=[mid for mid in owners if (mid,rid) not in v.inherited]
        if not owners:continue
        buckets=collections.defaultdict(list)
        for mid in owners:
            if (mid,rid) in v.inherited:
                info=v.inherited[mid,rid];gid=pg if info['parent_measure_id']=='nw-2023-aum-g' else po
                buckets['parent',gid,info['reason']].append(mid);continue
            if rid in parentmap:
                gid=parentmap[rid];buckets['parent',gid,'Unmittelbare, ausdrücklich bezeichnete Paket-/Tabellengruppe; die konkrete Variantenbedingung bleibt gesondert direkt.'].append(mid);continue
            if rid in commonmap:
                buckets['common',commonmap[rid],'Gemeinsame Regel einer ausdrücklich benannten breiteren Quellgruppe; nicht als eigene oder unmittelbare Basisauflage der Einzelmaßnahme ausgegeben.'].append(mid);continue
            sources=[v.anns[x] for x in r['source_refs']]
            # The source section determines breadth. Single explicitly targeted provisions remain direct.
            if mid in old:
                broad= len(source_owners)>1 or any(a['doc']=='doc-10' and (a['page']<6 or a['page']>19) for a in sources)
                if rid=='req-c3c6e52a99344327':broad=False
                if broad:buckets['common',go,'Allgemeine/übergreifende AUM-Bestimmung der alten Programmfassung; der inhaltlich eingeschränkte Anwendungsfall steht im Quelltext.'].append(mid);continue
            elif mid in new:
                broad=len(source_owners)>1 or any(a['doc']=='doc-15' and a['page']<5 for a in sources)
                # Chapter 15.6 names an exception solely for C: it remains directly targeted.
                if rid=='req-d9cbc793555850bf':broad=False
                if broad:buckets['common',gn,'Allgemeine/übergreifende AUM-Bestimmung der neuen Programmfassung; ausdrücklich genannte Teilgruppen bleiben im Text/Fakt erhalten.'].append(mid);continue
            else:
                if any(a['doc']=='doc-18' and a['page']<=12 for a in sources):
                    buckets['common',gv,'Rahmenrichtlinie, unabhängig von der nummerierten Paketbeschreibung; gemeinsame Rechts-/Verfahrensregel.'].append(mid);continue
                if len(source_owners)>1:
                    gid=gs if set(source_owners)<=set(orchard) else ga if set(source_owners)<=set(arable) else gg
                    buckets['common',gid,'Breiter gemeinsam verwendeter Quellenabschnitt; keine bloß aus Kombinierbarkeit abgeleitete Vererbung.'].append(mid);continue
            buckets['direct',None,'Direkt bezeichnetes Förderpaket bzw. seine konkrete Variante; Quellstelle gehört zur Einzelmaßnahme.'].append(mid)
        for (scope,gid,reason),mids in buckets.items():
            item={'requirement_id':rid,'measure_ids':mids,'scope':scope,'source_refs':list(r['source_refs']),'reason':reason,'method':METHOD,'reviewed_at':DAY}
            if gid:item['group_id']=gid;item['label']=groups[gid]['label']
            if gid in [pg,po]:item['parent_measure_id']=groups[gid]['parent_measure_id']
            assignments.append(item)
    # Headers belong to their dependent records, never become numbered pseudo-requirements.
    for gid,g in groups.items():
        related=[a for a in assignments if a.get('group_id')==gid]
        if not related:continue
        refs=[]
        by_page=collections.defaultdict(list)
        for doc,pn,lo,hi in spans[gid]:
            by_page[doc,pn].extend(x for x in v.pages[doc,pn] if lo<=x['i']<=hi)
        for assignment in related:
            for (doc,pn),lines in by_page.items():
                aid=v.annotation('scope-'+gid,doc,pn,lines,assignment['measure_ids'],assignment['requirement_id'],g['label']);refs.append(aid)
                if doc=='doc-16':
                    ml=[v.pages['doc-18',pn+12][x['i']] for x in lines]
                    aid=v.annotation('scope-'+gid,'doc-18',pn+12,ml,assignment['measure_ids'],assignment['requirement_id'],g['label']);refs.append(aid)
        g['source_refs']=uniq(refs)
    # Every NW (measure, requirement) edge must have exactly one classification.
    expected={(mid,rid) for mid,m in v.measures.items() for rid in m['requirement_ids']}
    counted=collections.Counter((mid,a['requirement_id']) for a in assignments for mid in a['measure_ids'])
    assert expected==set(counted),(len(expected),len(counted),expected-set(counted))
    assert set(counted.values())=={1}
    return list(groups.values()),assignments
