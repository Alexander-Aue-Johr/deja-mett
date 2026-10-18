"""Edit the discussion sidecar only; catalogue, taxonomy and spreadsheet stay read-only.

Clustering preserves original comparison cases and their array pointers. Old
feedback identifiers survive, except one mixed cluster split by preference.
"""
from pathlib import Path
import json, copy, collections, hashlib
ROOT=Path(__file__).resolve().parents[1]
FILE=ROOT/'web/data/canonical/review/assignment-review.json'

def load(p): return json.loads(p.read_text(encoding='utf-8'))

def main():
    review=load(FILE);source=load(ROOT/'docs/zuordnungsabgleich/source_records.json')
    annotations={a['id']:a for a in load(ROOT/'data/annotations.json')}
    ms={p.stem:load(p) for p in (ROOT/'data/measures').glob('*.json')}
    originals=[r for r in source if r['zeilentyp']=='Original']
    codes=set(review['classification_codes'])
    # User-facing text only, never the old AI verdict or rationale.
    wording={
      'k10_usage_codes': ('Bei K10 stehen Sommerweiden für Wanderschafe in der Liste förderfähiger Nutzungen. Zusätzlich gilt ein Mindestbesatz an Raufutterfressern. Die bisherige KI-Zuordnung begründet SHGT mit der genannten Schafnutzung. Ob dieser mögliche Teilfall einen Code für die ganze Maßnahme rechtfertigt, bleibt zu klären.', 'Soll SHGT die ganze Maßnahme kennzeichnen oder nur den Nutzungsfall mit Wanderschafen? Für vergleichbare Nutzungslisten brauchen wir denselben Maßstab.'),
      'roughage_general': ('Die Auflagen nennen Raufutterfresser und einen Mindestbesatz, aber keine vollständige Tierartenliste. Bei B20/B21 gehören Sommerweiden für Wanderschafe zu den förderfähigen Flächen; die alte KI-Begründung liest diese Stelle anders. Ausgeschlossen werden dort Streuwiesen.', 'Reicht der Sammelbegriff Raufutterfresser für einzelne Tiercodes? Die zusätzliche Nennung einer Schafnutzung sollte davon getrennt beurteilt werden.'),
      'nw_large_grazing': ('5170 regelt ganzjährige Großbeweidung mit Mindestfläche und GVE-Grenze. Eine bestimmte Tierartenliste steht in diesem Abschnitt nicht.', 'Welche Tierarten lassen sich aus den Projektunterlagen belegen? Ein Besatzwert allein reicht dafür nicht.'),
      'nw_stocking': ('Die Pakete 5131–5146 nennen Beweidung und Besatzgrenzen. In der Handzuordnung stehen alle sieben Tiergruppen. Der im Düngeverbot genannte Geflügelmist belegt dabei keine Geflügelhaltung.', 'Sollen hier mögliche Tierarten oder nur nachgewiesene Tierarten stehen? Welche Quelle legt den möglichen Tierkreis fest?'),
      'nw_depletion': ('5121/5123 regeln eine Aushagerung durch Beweidung. Die sieben Tiergruppen aus der Handzuordnung werden im Abschnitt nicht einzeln genannt.', 'Welche Tierarten sind für diese Pakete belegt? Kann der allgemeine Beweidungsbezug bis dahin ohne einzelne Tiercodes erhalten bleiben?'),
      'haymilk': ('K12/B50 nennen Grünland und Ackerfutter. Die Antragsberechtigung verlangt Milcherzeuger, nennt aber keine bestimmte Tierart. Die alte KI-Bewertung schlägt deshalb ARAB und GRAS vor; in der Handliste stehen außerdem DCOW und SHGT.', 'Welche Tierarten dürfen wir aus „Milcherzeuger“ ableiten? Die verwendete Regel sollte auch bei anderen breiten Tierbegriffen gelten.'),
      'cattle_only': ('Die geprüfte B60-Referenz von 2022 beschränkt die Zahlung auf Rinder. SHGT und OANI in der Handliste passen nicht zu dieser Beschränkung. Die Excel-Zeile erwähnt allerdings 2018; diese Fassungsfrage bleibt beim Vergleich zu beachten.', 'Bezieht sich die Handliste auf eine anders geregelte Fassung von 2018? Für die vorhandene 2022-Quelle sind zusätzliche Schaf- und sonstige Tiercodes nicht belegt.'),
      'partial_title': ('Die Übersicht oder der Titel benennt den groben Fördergegenstand. Für eine vollständige Prüfung fehlen bei diesen Referenzen noch die Detailauflagen.', 'Welche Kategorien sind schon aus diesem kurzen Beleg klar, und für welche brauchen wir die vollständige Fassung?'),
      'unknown_source': ('Bei B43/B59 reicht die vorliegende Referenz nicht aus, um den genauen Geltungsbereich zu prüfen. Die leere KI-Zuordnung bedeutet hier nicht, dass keine Kategorie passt.', 'Welche Detailunterlage gehört zu dieser Vertragsfassung?'),
    }
    wording.update({'land_conversion': ['Die Auflage verbindet eine bisherige Ackernutzung mit einer anschließenden Grünlandnutzung. Eine weitergeführte Buchung als Ackerland und die tatsächlich verlangte Grasnutzung sind dabei nicht dasselbe.', 'Sollen Ausgangs- und Zielnutzung beide sichtbar sein? Wie trennen wir den rechtlichen Flächenstatus von der vorgeschriebenen Bewirtschaftung?'], 'conditional_area': ['Zusätzliche Flächen kommen hier nur bei geeigneten Geräten oder in anerkannten Gewässer- und Naturschutzprojekten in Frage. Diese Bedingung gilt nicht für jede Ausführung der Maßnahme.', 'Soll der zusätzliche Code in der Suche auftauchen, wenn die zugehörige Bedingung direkt erkennbar ist?'], 'crop_specific': ['Die Quelle nennt bestimmte Kulturen, etwa Feldgemüse, Hopfen, Wein oder Erwerbsobst. Diese Varianten sind ausdrücklich zugelassen, müssen aber nicht alle auf einem Betrieb vorkommen.', 'Welche zugelassenen Kulturvarianten sollen zusätzliche Codes erhalten? Wie behandeln wir dabei Schreibweisen wie OPRMo?'], 'sheep_alternative': ['K18, A24 und B30 nennen Hüteschafhaltung ausdrücklich als Alternative zur Mahd. Schafe sind damit ein geregelter Nutzungsfall, aber kein notwendiger Tierbestand jedes teilnehmenden Betriebs.', 'Soll die erlaubte Hüteschafhaltung über SHGT auffindbar sein, wenn die Alternative zur Mahd dabei sichtbar bleibt?'], 'sheep_exception': ['A32 erlaubt traditionelle Hüteschafhaltung als Ausnahme innerhalb der Begrünungsregel. Die Ausnahme verpflichtet den Betrieb nicht zur Schafhaltung.', 'Soll die Suche eine ausdrücklich erlaubte Ausnahme genauso mitfinden wie eine Hauptnutzungsalternative?'], 'open_land': ['5210 betrifft die Mahd und Pflege von Offenland. Aus dem Begriff allein ergibt sich noch kein Ackerbezug.', 'Reicht GRAS als Suchkategorie, oder brauchen wir einen gesonderten Bezug auf den jeweiligen Offenlandbiotoptyp?'], 'cattle_parent': ['Q19/W19 können nur mit bestimmten Beweidungs-Grundleistungen genutzt werden. Die Tiergruppen ergeben sich aus diesen Grundmaßnahmen, nicht allein aus dem Zuschlagstext.', 'Welche Codes dürfen aus einer notwendigen Grundmaßnahme übernommen werden? Wie unterscheiden wir mehrere alternativ mögliche Grundmaßnahmen?'], 'alpine_unspecified': ['B22/B23 verlangen Beweidung auf Alm- und Alpflächen sowie einen Mindestbesatz. Die genannten GV/RGV teilen diesen Besatz nicht nach konkreten Tierarten auf.', 'Wie lässt sich die verpflichtende Beweidung erfassen, solange die Tierarten im Beleg offenbleiben?'], 'cattle_explicit': ['Die Quelle nennt Rinder, ohne die Nutzungsrichtung vollständig einzugrenzen. Die bisherige Bewertung verwendet DCOW und OCAT zur Abdeckung dieses Oberbegriffs. DCOW bedeutet dabei weiterhin Milchkühe.', 'Soll der Rinderbezug als DCOW oder OCAT, als ergänzender Sammelbegriff oder vorerst ohne Aufteilung geführt werden?'], 'nw_individual': ['Bei 5200 werden Weidetierart, Besatz und Zeitraum erst im Einzelvertrag festgelegt. Die separat genannte Ziegen-Zusatzleistung ist nicht automatisch Teil jedes Vertrags.', 'Soll die konkrete Tierklasse erst aus dem Einzelvertrag folgen? Wie zeigen wir vorher den offenen Tierbezug?'], 'orchard_grass': ['Z24 betrifft den Erhalt der Obstbäume und ist in dieser historischen Fassung an eine Wiesen-Grundleistung gebunden. ORCH und GRAS beschreiben also zwei Teile derselben Förderfläche.', 'Sollen Bäume und Unterfläche beide erfasst werden, wenn die Grundmaßnahme die Unternutzung festlegt?'], 'organic_whole': ['A11/B10/O10 beziehen sich auf den Gesamtbetrieb und nennen verschiedene Kultur- und Prämiengruppen. Mehrere Codes beschreiben hier das mögliche Spektrum, nicht die Ausstattung jedes einzelnen Betriebs.', 'Wann reicht der Sammelbegriff Dauerkulturen für einzelne Unterkategorien, und wann brauchen wir konkrete Kulturbelege?'], 'permanent_unspecified': ['Die Streifen- oder Brachemaßnahme ist auf Acker- und Dauerkulturflächen zugelassen. Die Quelle zählt die Dauerkulturen aber nicht einzeln auf.', 'Dürfen ORCH, VINE und OPRM den Oberbegriff gemeinsam abdecken, oder sollte er zunächst als Sammelbegriff erhalten bleiben?'], 'landscape_broad': ['Die Übersicht nennt Acker- und Grünlandbezüge. Die Handliste führt weitere Sonderkulturen, die im einzelnen Abschnitt nicht vollständig genannt sind. Eine neu angelegte Hecke ist dabei nicht automatisch eine landwirtschaftliche Dauerkultur.', 'Wie weit soll die Bereichsübersicht für die einzelne Maßnahme gelten? Welche Sonderkulturen sind zusätzlich belegt?'], 'orchard_arable': ['In den hier geprüften historischen Fassungen verlangen W07/Z14 den Erhalt von Obstbäumen und eine Acker-Grundleistung. Die damaligen Hand- und KI-Listen bilden jeweils nur einen dieser Teile ab.', 'Wie machen wir Baumkomponente und Acker-Unterfläche gemeinsam sichtbar, ohne sie miteinander zu verwechseln?'], 'organic_support': ['B11/O12 setzen die Ökolandbau-Grundmaßnahme voraus. Die Kulturarten müssen deshalb nicht nochmals vollständig im Zuschlagstext aufgezählt sein.', 'Welche Codes folgen aus der notwendigen Grundmaßnahme? Frei kombinierbare Maßnahmen sollten dafür nicht ausreichen.'], 'broad_size': ['K99 betrifft kleine landwirtschaftlich genutzte Feldstücke und steht in der Übersicht in mehreren Bereichen. ARAB allein ist enger als dieser allgemeine Bezug. Eine vollständige Liste sämtlicher Sonderkulturen ergibt sich aus der Größenregel aber nicht.', 'Wie kann der breite Flächenbezug erfasst werden, ohne einzelne Kulturarten vorauszusetzen?'], 'landscape_hedge': ['5400 betrifft bestehende Hecken und ihren Saum. Dass die Pflanzen mehrjährig sind, macht daraus noch keine Obstplantage oder produktive Dauerkultur.', 'Wäre ein eigener Landschaftselement-Bezug passender als eine Zuordnung zu OPRM?'], 'pond_wrong_grass': ['Z45 gehört zum Biotoptyp Teiche und ist an Teich-Grundleistungen gebunden. Ein Grünlandbezug ist in dieser Fassung nicht belegt. OANI wurde aus dem Fisch- und Teichbezug vorgeschlagen, nicht aus den wildlebenden Schutzzielarten.', 'Wie trennen wir Schutzzielarten, bewirtschaftete Tiere und die betroffene Fläche?'], 'fish_exclusion': ['Die Quelle beschränkt oder untersagt Fischbesatz, Fütterung oder Angelfischerei. OANI kann hier den betroffenen Gegenstand benennen, aber keine ausgeübte Fischproduktion.', 'Sollen Verbotsgegenstände über die Klassenfilter auffindbar sein? Dieselbe Regel sollte dann auch für andere Tier- und Pflanzenarten gelten.'], 'pond_sector': ['Titel und Prämie nennen extensive Teichwirtschaft. Der Fischbezug ist damit nachvollziehbar; konkrete Arten und Besatzmengen fehlen jedoch in der vorliegenden Teilquelle.', 'Genügt der Sektorbezug für OANI? Für welche genaueren Angaben wird das fehlende Detailmerkblatt benötigt?'], 'pond_parent': ['Wasserstand, Sömmerung oder Amphibienschutz setzen hier bestimmte Teich-Grundleistungen voraus. Der Fischbezug folgt aus dieser Bindung, nicht allein aus dem Schutzziel.', 'Wie soll die notwendige Grundmaßnahme verknüpft sein, damit der Tierbezug nachvollziehbar bleibt?']})
    for g in review['groups']:
        for co in g['codes']:
            for cl in co['clusters']:
                if cl['profile'] in wording:
                    cl['observation'],cl['question']=wording[cl['profile']]
    for c in review['cases']:
        if c['measure_id'] in ('by-2014-b20-2015','by-2014-b21-2015'):
            c['review_note']={'kind':'Hinweis zur Quellenstelle','text':'Die ursprüngliche KI-Begründung nennt Sommerweiden für Wanderschafe als ausgeschlossen. Auf der angegebenen PDF-Seite stehen sie jedoch in der Liste förderfähiger Flächen. Ausgeschlossen sind dort Streuwiesen. Die Bewertung oben bleibt im Wortlaut erhalten.','source':'BY_14_20_v3.pdf · PDF-Seite 28 · B20/B21, förderfähige Flächen'}
    preferences=[('ai','Bevorzugt: KI-Zuordnung','Deja METT'),('hand','Bevorzugt: Handzuordnung','Handzuordnung'),('both','Beide korrigieren','Beide zu korrigieren'),('open','Noch offen','Nicht eindeutig entscheidbar')]
    outer=[]
    for pid,title,assessment in preferences:
        groupcases=[i for i,c in enumerate(review['cases']) if c['assessment']==assessment]
        p={'id':pid,'title':title,'assessment':assessment,'case_count':len(groupcases),'row_count':sum(len(review['cases'][i]['original_records']) for i in groupcases),'groups':[]}
        for oldg in review['groups']:
            g={k:copy.deepcopy(v) for k,v in oldg.items() if k!='codes'};g['codes']=[]
            seen=set()
            for oldco in oldg['codes']:
                co={k:copy.deepcopy(v) for k,v in oldco.items() if k!='clusters'};co['clusters']=[]
                for oldcl in oldco['clusters']:
                    idx=[i for i in oldcl['case_indices'] if review['cases'][i]['assessment']==assessment]
                    if not idx:continue
                    cl=copy.deepcopy(oldcl);cl['case_indices']=idx
                    assessments={review['cases'][i]['assessment'] for i in oldcl['case_indices']}
                    if len(assessments)>1:
                        cl['legacy_id']=oldcl['id'];cl['id']=oldcl['id']+'--'+pid
                    co['clusters'].append(cl);seen.update(idx)
                if co['clusters']:g['codes'].append(co)
            g['measure_count']=len({review['cases'][i]['measure_id'] for i in seen})
            g['row_count']=sum(len(review['cases'][i]['original_records']) for i in seen)
            p['groups'].append(g)
        outer.append(p)
    review['preference_groups']=outer
    review['stats']['display_clusters']=sum(len(co['clusters']) for p in outer for g in p['groups'] for co in g['codes'])

    # Additional discussion evidence also includes rows WITHOUT historical mismatches.
    studycases=[]
    def case(mid, specific_refs=None):
        if mid in [c['measure_id'] for c in studycases]:return next(i for i,c in enumerate(studycases) if c['measure_id']==mid)
        rs=[r for r in originals if r['deja_mett_id']==mid]
        assert rs,mid
        m=ms[mid];existing=next((c for c in review['cases'] if c['measure_id']==mid),None)
        refs=specific_refs or (existing['source_refs'] if existing else m.get('title_source_refs',[]))
        for ref in refs:assert ref in annotations,ref
        c={'measure_id':mid,'code':m.get('code',''),'title':m['title'],'edition':m['edition'],'region':m['region'],
           'original_records':[int(float(r['original_datensatz_nr'])) for r in rs],
           'excel_rows':sorted({n for r in rs for n in r.get('excel_rows',[])}),
           'hand_codes':sorted(set(rs[0]['jrc_class_code'].split('-')) & codes),
           'raw_hand_codes':rs[0]['jrc_class_code'],
           'rows':[{k:r[k] for k in ['original_datensatz_nr','bezeichnung','fp','jrc_class_code']} for r in rs],
           'source_refs':refs,'evidence':[{'id':ref,'doc':annotations[ref]['doc'],'page':annotations[ref]['page'],'quote':annotations[ref]['quote']} for ref in refs]}
        studycases.append(c);return len(studycases)-1
    def cases(*ids):return [case(mid) for mid in ids]
    k10=case('by-2023-k10');b20=case('by-2014-b20-2015');b21=case('by-2014-b21-2015')
    b40=case('by-2014-b40-2015',['a-3bfa2f6744c0e4d7','a-df6ebd35ba81bfcf'])
    a27=case('by-2007-a27-2012',['a-64c07b41e11ac023','a-60237132ee1ab7f3','fact-a-a61b0191ede8902a'])
    findings=[
      {'id':'sheep-usage','title':'Wanderschaf-Nutzung: Was sich tatsächlich vergleichen lässt','status':'Unterschiedliche Ausgangslagen',
       'observation':'K10 sowie B20/B21 enthalten in der Handzuordnung bereits SHGT. Alle drei nennen sowohl Raufutterfresser als auch Sommerweiden für Wanderschafe. B40 nennt ebenfalls solche Sommerweiden, verlangt im maßnahmenspezifischen Abschnitt aber keinen Raufutterfresserbesatz; die Handliste enthält dort nur GRAS. A27 hat dagegen SHGT und regelt ausdrücklich eine Nutzung durch Schafe und Ziegen.',
       'interpretation':'In den sicher zugeordneten und mit PDF belegbaren Zeilen fand sich kein eindeutiger Fall, bei dem SHGT nur über einen Schaf-Nutzungscode begründet wäre, während eine allgemeine Raufutterfresserregel fehlt. B40 spricht eher für eine Unterscheidung zwischen Nutzungsoption und Tierhaltungsbezug. Bei A27 sind die Schafe nicht nur eine beiläufige Flächennennung. Die alte KI-Begründung zu B20/B21 liest die Sommerweiden zudem irrtümlich als ausgeschlossen; ausgeschlossen werden in der Quelle Streuwiesen.',
       'question':'Welche Rolle soll ein förderfähiger Nutzungscode spielen? Und begründet der zusätzliche Raufutterfresserbesatz die Aufnahme sämtlicher möglicher Tiergruppen?',
       'case_indices':[k10,b20,b21,b40,a27]},
      {'id':'sheep-alternative','title':'Ausdrückliche Hüteschafhaltung ohne SHGT in der Handliste','status':'Unterschiedliche Gewichtung belegt; Maßstab offen',
       'observation':'K18, A24 und B30 nennen Hüteschafhaltung als Alternative zur Mahd. A32 erlaubt sie ausdrücklich trotz des sonstigen Nutzungsverzichts. Die Handlisten enthalten GRAS beziehungsweise ARAB, aber kein SHGT. Bei K10 und B20/B21 steht SHGT hingegen neben den Raufutterfresser- und Flächennutzungsregeln.',
       'interpretation':'Unter einem einheitlichen Themenkriterium wäre eine ausdrücklich geregelte Hüteschafnutzung mindestens ebenso relevant wie eine mögliche Schafnutzung. Eine Trennung zwischen gesamtbetrieblichem Tierbesatz und einer einzelnen Flächenauflage könnte die Unterschiede erklären. Diese Regel ist in der Tabelle selbst aber nicht festgehalten.',
       'question':'Zählen erlaubte Alternativen und Ausnahmen für die Klassifikation der Maßnahme mit, oder nur für den jeweiligen Unterfall?',
       'case_indices':cases('by-2023-k18','by-2007-a24-2012','by-2014-b30-2015','by-2007-a32-2012')},
      {'id':'cattle-restriction','title':'B60: zusätzliche Tiercodes trotz Rinderbeschränkung in der Referenz','status':'Quelle und Handliste weichen ab; Vertragsjahr offen',
       'observation':'In Excel-Datensatz 365 stehen GRAS, DCOW, OCAT, SHGT und OANI. Die ausgewählte B60-Referenz von 2022 sagt ausdrücklich: Zuwendungen werden nur für Rinder gewährt. Die alte KI-Liste war zugleich leer. Beide Seiten ließen sich für diese Referenz nicht unverändert übernehmen.',
       'interpretation':'SHGT und OANI sind in der geprüften Fassung nicht durch den Fördergegenstand gedeckt. Allerdings erwähnt die Excel-Beschreibung die Antragstellung 2018. Ohne diese Fassung ist damit kein abschließender Fehler der damaligen Handbewertung nachgewiesen. Der andere B60-Excel-Eintrag für 2023–2027 hat nur GRAS/DCOW/OCAT und ist keiner aktuellen Referenz zugeordnet.',
       'question':'Welche Vertragsfassung liegt Datensatz 365 zugrunde? Bei einer Rinderbeschränkung sollten die übrigen Tiercodes nicht ohne weiteren Beleg übernommen werden.',
       'case_indices':cases('by-2014-b60-2022')},
      {'id':'haymilk','title':'Milcherzeugung: Tierarten abgeleitet, Ackerfutter nicht mitgeführt','status':'Unterschiedliche Detailtiefe',
       'observation':'K12 und B50 nennen Milcherzeuger ohne bestimmte Tierart sowie Grünland und Ackerfutter als Förderflächen. Die Handliste ergänzt DCOW und SHGT, führt bei den Flächen aber nur GRAS. Die damalige KI-Liste ließ sogar die ausdrücklich benannten Flächen offen.',
       'interpretation':'Hier werden Tierklassen aus einem allgemeinen Produktbezug abgeleitet, während eine ausdrücklich genannte Flächenkategorie fehlt. Wenn nur wörtlich belegte Kategorien zulässig sein sollen, passt das nicht zum gleichen Maßstab. Fachwissen über die in Frage kommenden Milcherzeuger kann eine Ergänzung rechtfertigen, sollte aber als Ableitung erkennbar sein.',
       'question':'Welche Ableitungen aus „Milcherzeuger“ sind gewollt? ARAB und GRAS sind im Wortlaut vorhanden; die Auswahl der Milchtiere braucht eine eigene Begründung.',
       'case_indices':cases('by-2023-k12','by-2014-b50-2015')},
      {'id':'orchard-components','title':'Streuobst: einmal Bäume und Unterfläche, einmal nur die Unterfläche','status':'Uneinheitliche Berücksichtigung von Maßnahmenteilen',
       'observation':'Z24 führt in der Handliste GRAS und ORCH. Bei Z14 und der ausgewählten W07-Fassung steht dagegen nur ARAB. Auch diese beiden fördern ausdrücklich den Erhalt von Streuobstbäumen und binden ihn an eine Acker-Grundleistung. Die damalige KI führte dort umgekehrt nur ORCH.',
       'interpretation':'Die unterschiedlichen Unterflächen erklären GRAS gegenüber ARAB, nicht jedoch das Weglassen der ausdrücklich erhaltenen Bäume. Wenn Baumkomponente und Unternutzung beide zählen sollen, müssten sie bei beiden Ausprägungen erkennbar sein. W07 wird hier ausschließlich in der belegten Acker-Fassung verglichen.',
       'question':'Sollen Baumkomponente und Unterfläche stets getrennt mitgeführt werden? Dann reicht weder die reine Hand- noch die reine alte KI-Zuordnung für Z14/W07.',
       'case_indices':cases('by-2007-z24-2012','by-2007-z14-2012','by-2014-w07-2015')},
      {'id':'crop-options','title':'Konkrete Kulturvarianten und breite Kulturgruppen','status':'Unterschiedliche Granularität; Exportkonvention fehlt',
       'observation':'K46 sowie B37/B38 nennen Feldgemüse unter den förderfähigen Reihenkulturen. B37 nennt zusätzlich Hopfen, Wein und Erwerbsobst. Die Handlisten führen ARAB; bei B37 steht zusätzlich das Originaltoken OPRMo, aber kein HORT, ORCH oder VINE. Beim Ökolandbau B10/O10 werden aus Kultur- und Prämiengruppen dagegen mehrere Flächenklassen geführt.',
       'interpretation':'Ein Detailcode kann als zusätzliche Rolle neben ARAB gewollt sein oder bewusst nicht. Die Tabelle lässt jedoch keine durchgängige Regel erkennen, nach der explizite Kulturvarianten anders als breite Kulturgruppen behandelt werden. Das Suffix o wird dabei nicht stillschweigend entfernt.',
       'question':'Wann sollen zulässige Unterkulturen zusätzliche Codes erhalten? Sollte dieselbe Regel bei konkreten und allgemeinen Förderbereichen gelten?',
       'case_indices':cases('by-2023-k46','by-2014-b37-2015','by-2014-b38-2015','by-2014-b10-2015','by-2023-o10')},
      {'id':'unspecified-animals','title':'Beweidung und GVE werden in NRW sehr weit in Tiercodes übersetzt','status':'Breite Handzuordnung ohne vollständige Artenliste im Beleg',
       'observation':'Die aktuellen NRW-Pakete 5131–5146, 5121/5123, 5170 und 5200 erhalten per Hand sämtliche sieben CSP-Tiergruppen, einschließlich Schweinen und Geflügel. Die geprüften Abschnitte nennen Beweidung und Besatzgrenzen; bei 5200 wird die Weidetierart sogar ausdrücklich erst im Einzelfall festgelegt.',
       'interpretation':'GVE ist eine Besatzeinheit, keine Liste eingesetzter Arten. Die Codes könnten als potenziell zulässiger Bereich gemeint sein; dafür fehlt hier aber eine entsprechende Begrenzungs- oder Ableitungsregel. Ältere, nicht eindeutig zugeordnete NRW-Zeilen verwenden teilweise nur vier Tiergruppen. Ohne passende alte PDF-Fassungen wird daraus kein nachgewiesener Versionswiderspruch gemacht.',
       'question':'Soll die Zuordnung alle denkbaren Vertragsfälle abdecken oder die belegte Tierart? Wo lässt sich ein möglicher Tierkreis verbindlich nachlesen?',
       'case_indices':cases('nw-2023-vns-5131','nw-2023-vns-5200','nw-2023-vns-5170')},
      {'id':'negative-scope','title':'Nutzungsverzicht und Umwandlung brauchen eine klare Bezugsrolle','status':'Verschiedene Zuordnungsziele möglich',
       'observation':'Bei H45/R05 wird OANI in der Handliste trotz Besatz- oder Angelbeschränkung geführt. Bei K18 fehlt SHGT trotz ausdrücklich erlaubter Hüteschafhaltung. Bei K58/M10 steht nur ARAB, obwohl die Maßnahme eine Grünlandnutzung herstellt.',
       'interpretation':'Die Fälle betreffen unterschiedliche Dinge: den Gegenstand eines Verbots, eine zulässige Tätigkeit und Ausgangs- beziehungsweise Zielnutzung. Sie sind deshalb kein Beweis für denselben Fehler. Ohne eine gemeinsame Bezugsregel kann eine unveränderte Übernahme aber leicht Verbotsgegenstände als Produktion oder Ausgangsflächen als gesamte Wirkung darstellen.',
       'question':'Welche Rollen sollen in der einfachen Codeliste sichtbar sein, und welche müssen als Zusatzinformation erhalten bleiben?',
       'case_indices':cases('by-2014-h45-2015','by-2023-r05','by-2023-k58','by-2023-m10')},
    ]
    matched=collections.defaultdict(list)
    for row in originals:
        if row['deja_mett_id']:matched[row['deja_mett_id']].append(row)
    divergent=[]
    for mid,rs in matched.items():
        sets={tuple(sorted(set(r['jrc_class_code'].split('-')) & codes)) for r in rs}
        if len(sets)>1:divergent.append(mid)
    review['consistency_analysis']={'version':'1.0','cases':studycases,'findings':findings,
        'checked_scope':{'original_rows':len(originals),'matched_rows':sum(len(rs) for rs in matched.values()),'matched_editions':len(matched),'divergent_hand_sets_same_matched_edition':divergent,'unmatched_rows':len(originals)-sum(len(rs) for rs in matched.values()),'exact_optional_sheep_only_counterexample_confirmed':False},
        'summary':'Die Tabelle enthält unterschiedliche Entscheidungen darüber, ob ein Code eine Hauptnutzung, eine erlaubte Alternative, einen Oberbegriff oder einen Verbotsgegenstand bezeichnet. Einige Handlisten sind breiter als der Beleg, andere lassen ausdrücklich genannte Teilbereiche weg. Das betrifft auch alte KI-Zuordnungen. Vor einer pauschalen Übernahme sollten wir die jeweilige Bezugsregel festhalten.',
        'limits':'Die Handtabelle nennt keine allgemeine Vergaberegel. Unterschiede belegen daher zunächst unterschiedliche Behandlung, nicht die Absicht oder Fehlerursache. Nicht zugeordnete Vertragsfassungen wurden nicht anhand einer fremden PDF-Fassung abschließend bewertet.'}
    FILE.write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    out=ROOT/'docs/audit_v10_6';out.mkdir(exist_ok=True)
    (out/'discussion_review.json').write_text(json.dumps({'display_clusters':review['stats']['display_clusters'],'preferences':[{k:v for k,v in p.items() if k!='groups'} for p in outer], 'scope':review['consistency_analysis']['checked_scope'], 'evidence_case_count':len(studycases),'findings':len(findings),'source_xlsx_unchanged':True,'classification_changes':0},ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(review['stats'],ensure_ascii=False));print('Study cases',len(studycases))

if __name__=='__main__':main()
