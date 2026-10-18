"""Position-level audit ledger, including meaningful residual gaps and exclusions."""
from __future__ import annotations
import collections,hashlib,re
from audit_v5_nw import METHOD,DAY,read,sha

# Read and visually compared in this pass. Updated only after viewing the render.
VISUAL_FILE='analysis/v5/nw/visual_reviewed.json'
HEADINGS={
 'LRMB - Landesrecht Ministerialblatt','Stammnorm','Fassung','Richtlinien zur Förderung','von Agrarumweltmaßnahmen',
 'Allgemeine Bestimmungen','Zuwendungszweck, Rechtsgrundlage','Zuwendungszweck, Rechtsgrundlagen',
 'Gegenstand der Förderung','Allgemeine Zuwendungsvoraussetzungen','Allgemeine Verpflichtungen',
 'Fördermaßnahmen im Einzelnen','Maßnahmespezifische Verpflichtungen','Maßnahmenspezifische Verpflichtungen',
 'Maßnahmespezifische Zuwendungsvoraussetzungen','Maßnahmenspezifische Zuwendungsvoraussetzungen',
 'Höhe der Zuwendung','Bemessungsgrundlage','Art der Zuwendung','Zuwendungsvoraussetzungen, Förderausschluss',
 'Verpflichtungen','Art und Umfang, Höhe der Zuwendung','Sonstige Verpflichtungen','Sonstige Zuwendungsbestimmungen',
 'Zu- und Abgänge von Flächen','Zugänge von Flächen','Aufhebung, Änderung des Zuwendungsbescheides, Rückzahlung',
 'Kürzungen und Ausschlüsse','Kürzungen, Aufhebungen und Ausschlüsse aufgrund von Verstößen','Verfahren','Schlussbestimmungen','Inkrafttreten, Außerkrafttreten','Förderkulisse',
 'Anrechnungspflichten und Kumulation','Änderung oder Anpassung der Verpflichtung sowie Rückzahlungsverpflichtungen',
 'Aufhebung, Änderung des Zuwendungsbescheides','Symbol','Erläuterung','Anlagen','Höhenlage',
 'Höhenlage der','Fläche m ü. NN','und Zeitraum für','eingeschränkte','Beweidungsdichte','Fläche','m ü. NN und','Ende der','Frühjahrsbear-','beitung','Paket',
 'Deutsche Bezeichnung','Botanische Bezeichnung','Gräser','Zwischenfrüchte','Leguminosen,','einjährig','mehrjährig','Wildfutterpflanzen',
 'Saatgutmischungen zur Anlage von Blüh- und Schonstreifen','oder Blüh- und Schonflächen',
 'Saatgutmischungen zum Anbau von mehrjährigen Wildpflanzenmischungen',
 'Kombinationsmöglichkeiten bei der Förderung','des ökologischen Landbaus mit Agrarumweltmaßnahmen',
 'Agrarumwelt-/Klimaschutzverpflichtungen','Ökologischer Landbau','Verpflichtungen / Maßnahmen',
 'Agrarumweltmaßnahmen / Ökolandbau / Vertragsnaturschutz/ Ausgleichszahlung','Agrarumweltmaßnahmen / Ökolandbau / Vertragsnaturschutz/',
 'Agrarumwelt-','maßnahmen/','Ökolandbau/','Vertragsnatur-','schutz','Öko-Regelungen','gem. § 20','GAPDZG',
 'Agrarumweltmaßna','hmen Ökolandbau','Vertragsnaturschutz','Ausgl. a','Öko-Regelungen b',
 'Ausgleichsbetrag/ha/Jahr','Ausgleichsbetrag m²/ Jahr','Fördervoraussetzung:','Ergänzungspflanzung und Pflege durch:','Dazu gehören:',
 'Grünlandextensivierung mit zeitlichen Bewirtschaftungseinschränkungen',
 'Vertragsnaturschutz auf Ackerflächen - zum Schutz des Feldhamsters',
 'Maßnahmenspezifische Verpflichtungen (Getreideanbau mit weiter Reihe)',
}
# Introductory headings cross-refer to already captured general provisions; not separate requirements.
INTRO_PATTERNS=[r'^Über die allgemeinen Zuwendungsvoraussetzungen',r'^derung (?:von|des) .+ (?:Voraussetzungen:|spezifische Voraussetzungen:)$',r'^derung von Stoppelbrachen folgende spezifische Voraussetzungen:$',r'^derung des Anbaus von Zwischenfüchten folgende spezifische Voraussetzungen:$',r'^derung von Uferrand- und Erosionsschutzstreifen folgende spezifische Voraussetzungen:$']

def make_ledger(v):
    seen=set(tuple(x) for x in read(v.root/VISUAL_FILE)) if (v.root/VISUAL_FILE).exists() else set()
    bypage=collections.defaultdict(list)
    for a in v.anns.values():
        if a.get('owners') and not a.get('historical_only'):bypage[a['doc'],a['page']].append(a)
    matrixrels=collections.defaultdict(list)
    for r in v.rels:
        if r.get('matrix_document') in ['doc-09','doc-14','doc-17']:matrixrels[r['matrix_document']].append(r)
    matrixcoords={}
    for doc,rels in matrixrels.items():
        rows={};cols={};cells=set()
        for r in rels:
            aa=[v.anns[x] for x in r['source_refs'] if v.anns[x]['doc']==doc]
            if len(aa)<3:continue
            cell,row,col=aa[:3];bb=cell.get('original_boxes',cell['boxes']);cb=col.get('original_boxes',col['boxes'])
            if len(bb)!=1 or not cb:continue
            rows.setdefault(r['matrix_row'],[]).append((bb[0][1]+bb[0][3])/2)
            cols.setdefault(r['matrix_column'],[]).append((cb[0][0]+cb[0][2])/2)
            cells.add((r['matrix_row'],r['matrix_column']))
        header_indices={'doc-09':list(range(5,17)),'doc-14':list(range(26,39)),'doc-17':list(range(32,45))}[doc]
        header_keys=({'doc-09':['A','E','D','C','B','vns-arable','vns-grass','vns-orchard','long-fallow','organic','organic-entry','organic-maintain'],
                     'doc-14':['A','C','D','E','G','F','B','organic','vns-grass','vns-arable','vns-orchard','environment-base','environment-topup'],
                     'doc-17':['A','C','D','E','G','F','B','organic','vns-grass','vns-arable','vns-orchard','environment-base','environment-topup']})[doc]
        for key,index in zip(header_keys,header_indices):
            b=v.pages[doc,1][index]['box'];cols[key]=[(b[0]+b[2])/2]
        matrixcoords[doc]={'rows':{k:sum(x)/len(x) for k,x in rows.items()},'cols':{k:sum(x)/len(x) for k,x in cols.items()},'cells':cells}
    def hits(word,boxes):
        cx=(word[0]+word[2])/2;cy=(word[1]+word[3])/2
        for b in boxes:
            if b[0]-.5<=cx<=b[2]+.5 and b[1]-.8<=cy<=b[3]+.8:return True
            ix=max(0,min(word[2],b[2])-max(word[0],b[0]));iy=max(0,min(word[3],b[3])-max(word[1],b[1]))
            if word[2]-word[0]>=word[3]-word[1]:
                if ix/max(1,word[2]-word[0])>.8 and iy/max(1,min(word[3]-word[1],b[3]-b[1]))>.7:return True
            elif iy/max(1,word[3]-word[1])>.8 and ix/max(1,min(word[2]-word[0],b[2]-b[0]))>.7:return True
        return False
    result=[]
    for (doc,pn),lines in v.pages.items():
        p=v.pdfs[doc][pn-1];words=p.get_text('words',sort=True);anns=bypage[doc,pn];boxes=[b for a in anns for b in a['boxes']]
        recorded=[];residual=[]
        for line in lines:
            matrix_cell=None
            bb=line['box'];ww=[w for w in words if bb[0]-.3<=w[0] and w[2]<=bb[2]+.3 and bb[1]-.3<=w[1] and w[3]<=bb[3]+.3]
            covered=[w for w in ww if hits(w,boxes)];uncovered=[w[4] for w in ww if not hits(w,boxes)]
            ratio=len(covered)/len(ww) if ww else 0
            # Some extracted lines contain superscript/index runs whose word bboxes differ.
            directanns=[a for a in anns if any(hits(bb,[b]) for b in a['boxes'])]
            if not ww and directanns:ratio=1
            s=line['text'];status='assigned';reason='Aktive zugeordnete Quellenregion; Maßnahme-/Fakten-/Prämien-/Beziehungs- oder Geltungsbereichsanker.'
            if ratio<.9:
                if re.match(r'^(Herausgeber:|Friedrichstr\.|falen, Friedrichstr\.|\d+ / \d+$|Ausfertigungsdatum:|Gültig (?:ab|bis):|MBl\. NRW\.|zum RdErl\.)',s) or (doc in ['doc-10','doc-15'] and pn==1 and line['i']<14) or (doc=='doc-18' and pn==1 and line['i']<6):
                    status='publication_metadata';reason='Titel, Ausfertigungs-/Fassungsangabe, Herausgeber oder Seitenzählung: Dokumentmetadatum, keine zusätzliche Maßnahmenauflage.'
                elif re.fullmatch(r'(?:\d+(?:\.\d+)*\.?|[IVX]+\.|[-•*]|Anlage \d+(?: \(Anlage \d+\))?|URL zur Anlage \[Anlage \d+\])',s) or s in HEADINGS or any(re.match(pattern,s) for pattern in INTRO_PATTERNS):
                    status='structure_only';reason='Gliederungs-/Listen-/Tabellenbeschriftung oder Einleitung zu bereits erfassten Unterpunkten; keine eigenständige Klausel.'
                elif uncovered and all(re.fullmatch(r'[-•*]',x) for x in uncovered):
                    status='assigned_with_unmarked_list_marker';reason='Inhalt ist zugeordnet; nur typografischer Aufzählungsmarker bleibt unmarkiert.'
                elif doc in ['doc-09','doc-14','doc-17'] or (doc=='doc-18' and pn==26):
                    md='doc-17' if doc=='doc-18' else doc;mc=matrixcoords[md];x=(bb[0]+bb[2])/2;y=(bb[1]+bb[3])/2
                    row=min(mc['rows'],key=lambda k:abs(mc['rows'][k]-y));col=min(mc['cols'],key=lambda k:abs(mc['cols'][k]-x))
                    if re.fullmatch(r'[+/%↑↓\d\s\-]+',s):
                        status='external_pair_not_in_measure_catalog' if (row,col) not in mc['cells'] else 'matrix_symbol_partial_region'
                        matrix_cell={'source_matrix_document':md,'row':row,'column':col}
                        reason=f'Matrixzeile {row}, Spalte {col}: '+('beide Endpunkte als fremde Programme/Programmteile geführt; keine passende erfasste Einzelmaßnahme. Als offene Zuordnung dokumentiert, nicht pauschal einer AUM angehängt.' if status.startswith('external') else 'Mehrteiliger Matrixhinweis: verbleibende Geometrie einzeln prüfen.')
                    else:
                        status='matrix_header_context';reason='Matrixbeschriftung für Programme/Zeilen/Spalten; Beziehungsaussagen sind zellweise erfasst. Kein eigener Bewirtschaftungssatz.'
                else:
                    status='open_passage';reason='Nicht vollständig von aktiven Annotationen erfasst; explizit offen, keine pauschale Vollständigkeitsfreigabe.'
            entry={'line':line['i'],'text':s,'box':[round(x,3) for x in bb],'status':status,'reason':reason,'covered_word_fraction':round(ratio,3)}
            if matrix_cell:entry['matrix_cell']=matrix_cell
            if status not in ['assigned','assigned_with_unmarked_list_marker']:entry['uncovered_words']=uncovered
            if directanns:entry['annotation_ids']=[a['id'] for a in directanns]
            recorded.append(entry)
            if status in ['open_passage','matrix_symbol_partial_region','external_pair_not_in_measure_catalog']:residual.append(entry)
        dup=None
        if doc=='doc-18' and pn>=13:
            od='doc-16' if pn<=25 else 'doc-17';op=pn-12 if pn<=25 else 1;source=v.pdfs[od][op-1]
            tx=p.get_text();stx=source.get_text();rx=p.get_pixmap(alpha=False).samples;sr=source.get_pixmap(alpha=False).samples
            assert tx==stx and rx==sr,(doc,pn,od,op)
            dup={'doc':od,'page':op,'proof':'exact_text_and_raster','text_sha256':sha(tx),'raster_sha256':hashlib.sha256(rx).hexdigest()}
        result.append({'doc':doc,'page':pn,'page_numbering':'physical_1_based','method':METHOD,'reviewed_at':DAY,
            'text_read':True,'visual_review':(doc,pn) in seen,'duplicate_of':dup,'annotation_count_after':len(anns),
            'status':'reviewed_with_precisely_located_residuals' if residual else 'reviewed_assigned_content_with_metadata_exclusions',
            'lines':recorded,'residual_passages':residual,'summary_by_status':dict(collections.Counter(x['status'] for x in recorded))})
    return result
