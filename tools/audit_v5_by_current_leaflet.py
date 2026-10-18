"""Individually authored doc-01 V5 leaflet and sanctions source additions."""
from __future__ import annotations
import copy
import re


def supplement(a,gm,gv,gr,land):
    from audit_v5_by_current import ref, allof, anyof
    s=a.source
    def add(key,pages,start,end,mids=land,gid=gm,scope='common',**kw):
        rows=s.selection(pages,start,end,column=kw.pop('column',None),footnotes=kw.pop('footnotes',True))
        return a.clause(key,rows,mids,gid,scope,**kw)

    add('budget-reservation',[3],'Es gilt die Haushaltsordnung',None,mids=a.active,gid=gr,context=True,
        builder=lambda f:f.f('budget_reservation','Förderung ohne Rechtsanspruch im Rahmen verfügbarer Haushaltsmittel','category','eq','Haushaltsvorbehalt',modality='definition'),
        reason='Haushaltsvorbehalt aus Richtlinie B als gemeinsamer Förderkontext vollständig zugeordnet.')
    add('leaflet-start-application',[59],'Im Rahmen der Grundantragstellung','Bei den einzuhaltenden',
        builder=lambda f:(f.f('commitment_duration','Voller Verpflichtungszeitraum','duration','eq',5,'year',quote='fünfjährigen'),f.f('online_base_application','Grundantrag ausschließlich online einreichen',communication={'form':'iBALIS'})),
        reason='Merkblatt-Einleitung mit fünfjährigem Zeitraum 2023–2027 und ausschließlichem Online-Antrag.')
    add('leaflet-definition-obligations',[59],'Bei den einzuhaltenden','Ein Rechtsanspruch',context=True,
        builder=lambda f:f.f('requirement_categories','Im Merkblatt unterschiedene Anforderungstypen','category','in',['Fördervoraussetzungen','Fördervoraussetzungen für das erste Verpflichtungsjahr','Förderverpflichtungen','sonstige Auflagen','Hinweise'],modality='definition'),
        reason='Originaldefinitionen der Anforderungstypen und Sanktionsverweis als redaktioneller Quellenkontext; Überschriften werden nicht zu eigenen Arbeitsauflagen.')
    add('leaflet-budget-and-revision',[59],'Ein Rechtsanspruch','Im Zusammenhang mit dem Inkrafttreten',context=True,
        reason='Finanzierungsvorbehalt, mögliche Änderung von Fördersätzen und Revisionsklausel als vollständiger gemeinsamer Kontext; keine Garantie unveränderter Prämien.')

    def buffer(f):
        adjacent=f.f('adjacent_water','Landwirtschaftliche Fläche grenzt an Gewässer','category','eq',True,modality='condition')
        distance=f.f('slope_assessment_distance','Abstand für die Bewertung der Hangneigung','quantity','lte',20,'m',quote='20 Metern',dimension='distance',modality='condition',scope={'reference':'Böschungsoberkante bzw. Mittelwasserlinie'})
        slope=f.f('average_slope','Durchschnittliche Hangneigung im Bewertungsbereich','quantity','gte',5,'percent',quote='mindestens fünf Prozent',dimension='slope',modality='condition')
        width=f.f('water_buffer_width','Breite des landseitigen begrünten Streifens','quantity','eq',5,'m',quote='fünf Metern',dimension='width',modality='consequence')
        cover=f.f('perennial_water_buffer_vegetation','Geschlossene, ganzjährig begrünte Pflanzendecke erhalten oder herstellen',modality='consequence',temporal={'recurrence':'year_round'})
        f.rule('if',condition=allof(adjacent,distance,slope),then=allof(width,cover))
        f.f('water_buffer_digitization','Gewässerrandstreifen nach § 38a WHG in iBALIS digitalisieren',communication={'form':'iBALIS Feldstückskarte, Ebene Gewässerrandstreifen'})
        f.f('water_buffer_aid_exclusions','Förderausschlüsse auf gesetzlich begrünten Gewässerrandstreifen','category','in',['Ackermaßnahmen KULAP/VNP','K58','M10','G18','G20','K18','G27','P21','P22','P23'],scope={'area_basis':'GWR nach § 38a WHG'},modality='prohibition')
    add('water-buffer-law',[59,60],'Zur Erfüllung der Anforderungen','2. Wie lange',builder=buffer,
        reason='Zuvor unzugeordneter zusammenhängender Gewässerrandstreifen-Absatz über den Seitenwechsel: 20-m-Bewertungsbereich, mindestens 5 % Hangneigung, 5-m-Begrünung, Förderausschlüsse und Digitalisierung sind getrennt modelliert.')
    add('leaflet-calendar-period',[60],'Der Bewilligungs- und Verpflichtungszeitraum beginnt','3. Wann',
        builder=lambda f:(f.f('commitment_start','Beginn der Verpflichtung','date','eq','2023-01-01','date',quote='01.01.2023'),f.f('default_commitment_end','Grundsätzliches Verpflichtungsende','date','eq','2027-12-31','date',quote='31.12.2027',scope={'exceptions':['K44','K48']}),f.f('extended_commitment_end','Verpflichtungsende für K44 und K48','date','eq','2028-02-15','date',quote='15.02.2028',scope={'measure_codes':['K44','K48']})),
        reason='Kalendergenaue Fassung 2023–2027 des Merkblatts; Verlängerung bis 15.02.2028 auf K44/K48 beschränkt.')
    add('leaflet-application-deadline',[60],'AUKM sind ausschließlich online','Zusätzlich ist ein jährlicher',
        builder=lambda f:(f.f('base_application_deadline','Vollständiger Grundantrag beim AELF','date','lte','2023-02-23','date',quote='23.02.2023'),f.f('online_graphic_application','Grundantrag in iBALIS und Einzelflächen graphisch erfassen',communication={'form':'iBALIS'})),
        reason='23.02.2023 ist hier ausdrücklich der allgemeine Antragsendtermin; getrennt vom gleich datierten O10-Kontrollvertrag.')
    def late(f):
        f.f('late_application_deduction','Zahlungskürzung je Kalendertag verspäteter Antragstellung','quantity','eq',1,'percent',quote='1 %',dimension='payment_deduction',scope={'basis':'je Kalendertag Verspätung','latest_receipt':'05-31'},modality='consequence')
        after=f.f('late_receipt_after_may','Eingang des Zahlungsantrags nach dem 31. Mai','date','gt','05-31','month_day',quote='Nach dem 31. Mai',modality='condition')
        rejected=f.f('reject_late_payment_application','Zahlungsantrag ablehnen',modality='consequence',actor={'id':'aelf','label':'AELF'})
        f.rule('if',condition=ref(after),then=ref(rejected))
    add('leaflet-annual-claim-penalties',[60],'Zusätzlich ist ein jährlicher','4. Was',builder=late,
        reason='Jährlicher Zahlungsantrag mit 1-%-Kürzung pro Kalendertag, Ausschluss nach 31.05. und Anhörungsvorbehalt als zusammengehöriger Absatz.')
    add('leaflet-digitize-plots-trees',[60],'Mit dem Grundantrag sind','Beim jährlichen Zahlungsantrag',
        builder=lambda f:(f.f('plot_digitization','Einzelflächen in iBALIS auf Ebene AUM beantragt angeben',communication={'form':'iBALIS'}),f.f('orchard_tree_digitization','Beantragte Streuobstbäume als Stützpunkte in Ebene Streuobst beantragt angeben',scope={'measure_codes':['K78','G28','Q07']}),f.f('funding_exclusion_declaration','Förderausschluss spätestens mit Zahlungsantrag erklären',temporal={'deadline_event':'Einreichen des Zahlungsantrags'})),
        reason='Vollständige graphische Antragspflichten für Flächen, Bäume und Förderausschlüsse; Bezug zu den ausdrücklich genannten Maßnahmentypen erhalten.')
    add('leaflet-annual-registers',[60],'Beim jährlichen Zahlungsantrag','Bei Beantragung von VNP',
        builder=lambda f:f.f('annual_complete_register','Alle Tiere, förderfähigen Flächen und beim VNP beantragten nutzbaren Flächen mit aktuellen Nutzungscodes melden',temporal={'recurrence':'annual'}),
        reason='Vollständigkeit von Tier-/Flächenverzeichnis und jeweils aktuelle NC; die im Merkblatt gedruckten Codes können sich ändern.')
    add('leaflet-vnp-coordination',[60],'Bei Beantragung von VNP','Die förderfähige Fläche',mids=a.program('VNP'),gid=gv,
        builder=lambda f:(f.f('vnp_pre_application_consultation','Vor dem Online-Antrag Maßnahmen mit zuständiger uNB abstimmen',temporal={'relative_to':'Online-Antrag','direction':'before'}),f.f('vnp_pond_assessment_submission','Bewertungsblatt für G41/G43 über Mitteilungsfunktion mit AUKM-Antrag einreichen',scope={'measure_codes':['G41','G43']})),
        reason='Gemeinsames Abstimmungsverfahren des VNP mit ausdrücklicher G41/G43-Ausnahme bei Übermittlung des Bewertungsblatts.')
    def landscape(f):
        small=f.f('other_landscape_element_area','Maximalgröße eines anderen Landschaftselements','quantity','lte',500,'m2',quote='500 m2',dimension='area',modality='condition')
        share=f.f('other_landscape_element_share','Anteil anderer Landschaftselemente an der landwirtschaftlichen Parzelle','quantity','lte',25,'percent',quote='höchstens 25 %',dimension='area_share',modality='condition')
        eligible=f.f('other_landscape_elements_eligible','Andere Landschaftselemente unter diesen Grenzen als förderfähige Fläche berücksichtigen','action','permitted',modality='consequence')
        f.rule('if',condition=allof(small,share),then=ref(eligible))
        f.f('tree_area_for_landscape_share','Rechenfläche je Baum für den 25-%-Anteil','quantity','eq',10,'m2',quote='10 m2',dimension='area',scope={'basis':'ein Baum','purpose':'25-%-Landschaftselementanteil'},modality='definition')
        f.f('alpine_canopy_limit','Beschirmungsgrad tatsächlich landwirtschaftlich genutzter Almen/Alpen','quantity','lte',40,'percent',quote='40 %',dimension='canopy_share',modality='condition',scope={'land_use':'Almen/Alpen mit ausreichender Beweidung'})
        f.f('grove_exception_size','Ausgenommene Feldgehölze bei Beschirmung über 40 %','quantity','lte',2000,'m2',quote='2.000 m²',dimension='area',modality='exception')
        f.f('protected_landscape_element_digitization','Im Rahmen der Konditionalität geschützte Landschaftselemente digitalisieren')
    add('leaflet-landscape-elements',[60,61],'Die förderfähige Fläche','5. Flächenzu',builder=landscape,
        reason='Förderfähige Fläche, Landschaftselemente und Beschirmung zusammenhängend erfasst. 500 m², 25 %, 10 m² je Baum, 40 % und 2.000 m² haben ausdrücklich verschiedene Bezugsobjekte; Wald-/Nutzungsänderungsvorbehalte bleiben im Quelltext.')
    add('leaflet-area-additions',[61],'Bei einzelflächenbezogenen Maßnahmen','b) Betriebsübergang',
        builder=lambda f:(f.f('new_base_application_for_added_area','Zusätzliche Einzelflächen grundsätzlich durch neuen bewilligten Grundantrag aufnehmen',scope={'exceptions':['K14','K40','K42','K46','K48']}),f.f('include_added_whole_farm_area','Zusätzliche Fläche für Restlaufzeit der Gesamtbetriebs-/Betriebszweigmaßnahme einbeziehen',scope={'measure_codes':['O10','O12','K10','K12','K30','K31','K32','K33','K34','K54','K99']})),
        reason='Vollständige Merkblattfassung zu Flächenzugängen einschließlich der alternativen neuen Verpflichtung; keine verlorene Listenfortsetzung.')
    add('leaflet-transfer-reallocation',[61],'Gehen während des Verpflichtungszeitraums','6. Wechsel',
        builder=lambda f:f.f('transfer_notice_deadline','Flächen-/Betriebsübergang spätestens mit folgendem Mehrfachantrag an AELF melden',temporal={'deadline_event':'folgender Mehrfachantrag'},recipient={'id':'aelf','label':'AELF'}),
        reason='Übertragung, innerbetriebliche Umnutzung und Bodenordnung sind mit ihren unterschiedlichen Rückforderungsfolgen vollständig zusammengeführt.')
    add('leaflet-switching',[61],'Der Zuwendungsempfänger kann auf Antrag','7. Mehrfachförderung',
        builder=lambda f:(f.f('new_commitment_for_extensification','Bei Höherextensivierung neuen Verpflichtungszeitraum eingehen'),f.f('old_commitments_cannot_extensify','Höherextensivierung bei Verpflichtungsbeginn vor 2023','action','prohibited',temporal={'reference_year':2023,'direction':'before'})),
        reason='Merkblatt enthält zusätzlich den ausdrücklichen Ausschluss laufender Altverpflichtungen vor 2023 von Höherextensivierung.')
    add('leaflet-multiple-funding',[61],'Einzelne Maßnahmen können','b) Auflagenüberschneidung',
        builder=lambda f:(f.f('eco_schemes_priority','Ökoregelungen haben Vorrang gegenüber AUKM','category','eq','Ökoregelungen',modality='definition'),f.f('gloez8_auk_land','AUKM-Flächen grundsätzlich für GLÖZ8 nichtproduktive Ackerflächen verwenden','action','prohibited',scope={'exception_measure':'K99'})),
        reason='Gemeinsame Priorität der Ökoregelungen, GLÖZ8-Grundregel und K99-Ausnahme; konkrete Kombinationen bleiben eigenständige Beziehungen.')
    add('leaflet-overlap-complete',[61,62],'AUKM honorieren freiwillige aktive Leistungen','8. Kürzung',ambiguous=True,
        reason='Vollständige Merkblattfassung aller Überschneidungsregeln, Rechtsquellen, WSG-Ausnahmen, Natura-2000-Ausnahme und Kompensationsmaßnahmen. Eigentümer-/Rechtsprüfung lässt sich nicht seriös auf ein pauschales Ja/Nein reduzieren.')
    add('leaflet-d-combination',[62],'Definition „D“','Betriebe mit mehr als 100',context=True,
        builder=lambda f:f.f('d_combination_payment_basis','Bei D-Kombination wird grundsätzlich die Zuwendung der Einzelflächenmaßnahme gewährt','category','eq','Einzelflächenmaßnahme',modality='definition'),
        reason='Bedeutung des D-Symbols einschließlich Unabhängigkeit von der jeweiligen Zuwendungshöhe als gemeinsamer Kombinationskontext.')
    add('leaflet-monitoring-correction',[62,63],'Die ÄELF sind verpflichtet','10. Mitteilungspflicht',context=True,
        builder=lambda f:(f.f('application_correction_deadline','Antragskorrektur für verwaltungs-/satelliten-/fotokontrollierte Förderbedingungen','date','lte','09-30','month_day',quote='30.09.',scope={'control_methods':['Verwaltungskontrolle','Sentineldatenanalyse','georeferenzierte Fotos']},modality='permission'),f.f('no_correction_after_onsite_violation','Korrektur bei vor Ort kontrollierten und nicht eingehaltenen Anforderungen','action','prohibited'),f.f('georeferenced_photo_app','Georeferenzierte Bilddokumentation über FAL-BY App erbringen',communication={'form':'FAL-BY App'})),
        reason='Verfahrenskontext mit 30.09.-Korrekturfrist, ausdrücklich begrenzten Kontrollmethoden und Ausschluss nach Vor-Ort-Feststellung; kein allgemeines Recht zur nachträglichen Änderung.')
    # Full applicant list replaces a summary that had omitted the detailed special
    # crop alternative. Its existing owners already delimit Section B.
    rid='req-accb67421e3c37fb';mids=a.owners[rid]
    gb=a.group('leaflet-b','Ökolandbau, KULAP und Moorbauernprogramm · Abschnitt B','program',mids,[63],'Abschnitt B ist ausdrücklich allgemeiner Programmteil; nicht einzelne Bewirtschaftungsmaßnahme.')
    def b_eligible(f):
        f.f('farm_minimum_managed_area','Selbst bewirtschaftete Fläche des landwirtschaftlichen Betriebs','quantity','gte',3,'ha',quote='3,0000 ha',dimension='area',scope={'applicant_type':'landwirtschaftlicher Betrieb mit Hofstelle','exceptions':['Teichwirte bei K76','Gartenbau/Sonderkulturbetriebe','Alm-/Weidegenossenschaften','eingetragene Weinbaubetriebe']},modality='condition')
        share=f.f('special_crop_farm_area_share','Anteil der aufgelisteten Gartenbau-/Sonderkulturen','quantity','gt',50,'percent',quote='mehr als 50 %',dimension='area_share',modality='condition')
        insurance=f.f('svlfg_contribution_obligation','Nachweis der Beitragspflicht bei der SVLFG','category','eq',True,modality='condition')
        horticulture=f.f('special_crop_applicant_exception','Gartenbau-/Sonderkulturbetrieb beansprucht Ausnahme unter 3 ha','category','eq',True,modality='condition')
        f.rule('if',condition=ref(horticulture),then=anyof(share,insurance))
    add('leaflet-b-applicants',[63],'Antragsberechtigt sind','Öffentlich-rechtliche Gebietskörperschaften',mids=mids,gid=gb,rid=rid,kind='general',builder=b_eligible,column='left',
        reason='Vollständige Antragstellerliste des allgemeinen Abschnitts B statt verkürzter Zusammenfassung; Sonderkultur-NC, >50-%-Kriterium und alternativer SVLFG-Nachweis bleiben verbunden.')
    add('leaflet-b-maintenance',[63],'Der Antragsteller muss die Flächen','Bei Teilnahme an Ökolandbau',mids=mids,gid=gb,
        builder=lambda f:f.f('ordinary_area_management','Flächen während der Verpflichtung nach ortsüblichen Normen und zusätzlich entsprechend der Maßnahme bewirtschaften/pflegen'),
        reason='Zuvor unzugeordnete allgemeine Bewirtschaftungspflicht aus Abschnitt B.2.')
    add('leaflet-b-average-stock',[63],'Für die Ermittlung des jährlichen Viehbesatzes','C Ökolandbau',mids=mids,gid=gb,context=True,
        builder=lambda f:f.f('annual_stocking_density_basis','Jährlicher Viehbesatz aus durchschnittlichem Viehbestand und Flächen des aktuellen Jahres','category','eq','durchschnittlicher Viehbestand / Flächen des aktuellen Jahres',modality='definition'),
        reason='Allgemeine Berechnungsgrundlage für Viehbesatz statt individuellem Tierbesatzgrenzwert.')

    rid='req-21c7e7e3fe351163';mids=a.owners[rid]
    def vnp_eligible(f):
        f.f('vnp_minimum_managed_area','Selbst bewirtschaftete/gepflegte förderfähige oder nutzbare Fläche','quantity','gte',0.1,'ha',quote='0,1000 ha',dimension='area',temporal={'within':'gesamter fünfjähriger Verpflichtungszeitraum'},modality='condition')
        f.f('vnp_applicant_types','VNP-Antragstellergruppen','category','in',['Landwirte','Zusammenschlüsse von Landwirten','sonstige Landbewirtschafter','Teichbewirtschafter','Jagdgenossenschaften','Landschaftspflegeverbände','anerkannte Naturschutzverbände','satzungsgemäße Naturschutz-/Landschaftspflegeverbände'],modality='condition')
        f.f('vnp_public_applicants_excluded','Landkreise, Gemeinden und Teilnehmergemeinschaften','category','not_in',['Landkreis','Gemeinde','Teilnehmergemeinschaft'],modality='prohibition')
        f.f('vnp_sme_declaration','KMU-Erklärung dem Grundantrag beifügen',scope={'applicant_group':'sonstige Landbewirtschafter'})
    add('leaflet-vnp-applicants',[74],'Antragsberechtigt sind','2. Was ist zu beachten',mids=mids,gid=gv,rid=rid,builder=vnp_eligible,
        reason='Vollständige allgemeine VNP-Antragsberechtigung, zwei Empfängergruppen, KMU-Beschränkung und Ausschlüsse. Einleitung und Aufzählungen bleiben gemeinsam; bisherige zusammenfassende Auflage behält ihre ID.')
    rid='req-389cae1f777e13fa';mids=a.owners[rid]
    def vnp_criteria(f):
        region=f.f('vnp_application_region','Lage der Antragsfläche in Bayern','category','eq','BY',modality='condition')
        area=f.f('vnp_basic_service_area_sum','Flächensumme einer Grundleistung','quantity','gte',0.05,'ha',quote='0,0500 ha',dimension='area',scope={'basis':'Flächensumme einer Grundleistung'},modality='condition')
        advice=f.f('vnp_nature_advice','Naturschutzfachliches Beratungsgespräch durchgeführt','category','eq',True,modality='condition')
        consent=f.f('vnp_authority_consent','uNB stimmt Zuwendung und flächenspezifischen Maßnahmen/Kombinationen zu','category','eq',True,modality='condition')
        zones=f.f('vnp_defined_conservation_zone','Lage in einer benannten naturschutzfachlichen Gebietskulisse','category','in',['Natura 2000','Naturschutzgebiet','Nationalpark','Biosphärenreservat','gesetzlich geschütztes Biotop','Streuobstbestand','Wiesenbrütergebiet','nationales Naturmonument','Naturdenkmal','geschützter Landschaftsbestandteil','geschützte/gefährdete Arten','Biotopverbund nach Art. 19 BayNatSchG','Gewässerrandstreifen','besonders naturverträgliche Weidetierhaltung'],modality='condition')
        f.rule('require',body=allof(region,area,advice,consent,zones))
    add('leaflet-vnp-common-criteria',[74],'Fördervoraussetzung ist, dass','E Maßnahmen',mids=mids,gid=gv,rid=rid,builder=vnp_criteria,
        reason='Vollständige gemeinsame VNP-Förderkriterien mit zusammengehöriger Gebietskulissenliste. Mindestwert bezieht sich hier auf die Flächensumme einer Grundleistung, nicht auf eine einzelne Maßnahmenfläche.')
    # Short but previously unassigned measure-specific NC restrictions.
    specs=[
        ('k12-eligible-nc',64,'Förderfähig sind Grünlandflächen',None,'right','K12', [441,442,443,451,452,453,421,422,423,424,425,426,427,428]),
        ('k14-eligible-nc',65,'Förderfähig sind Wiesen, Mähweiden','K16','left','K14',[421,422,423,424,425,428,429,430,441,442,451,452]),
        ('k48-excluded-prior-nc',69,'Eine Winterbegrünung ist im Anschluss',None,'right','K48',list(range(421,444))+[912,921,922,941,545,560,590,591]),
        ('k51-report-nc',70,'Der Streifen ist mit NC 560','Höhe der Zuwendung','right','K51',[560]),
        ('k54-corn-area',71,'Die Förderfläche entspricht','Höhe der Zuwendung','left','K54',[171,411,412]),
        ('k58-eligible-nc',71,'Förderfähig ist Grünlandeinsaat','Maßnahmen für Vögel','right','K58',[441,442,443]),
        ('pond-variant2-nc',84,'Förderfähig sind bewirtschaftete','Höhe der Zuwendung','left',['G42','G44'],[930,940]),
    ]
    for key,pn,start,end,col,codes,ncs in specs:
        codes=[codes] if isinstance(codes,str) else codes
        mids=a.mids(codes)
        gid=a.group('direct-'+key,' / '.join(codes)+' · Nutzungscodes','shared_source',mids,[pn],'Ausdrücklicher Absatz innerhalb der benannten Maßnahme oder Variante.')
        rows=s.selection([pn],start,end,column=col)
        # Last-page/no-end selectors use a known exact number of source lines so
        # they do not swallow the following measure heading.
        if key=='k12-eligible-nc':rows=rows[:2]
        if key=='k48-excluded-prior-nc':rows=rows[:5]
        if key=='k51-report-nc':rows=rows[:2]
        if key=='k54-corn-area':rows=rows[:3]
        def ncf(f,ncs=ncs,key=key):
            f.f('eligible_land_use_codes' if 'excluded' not in key else 'excluded_prior_land_use_codes',
                'Förderfähige Nutzungscodes' if 'excluded' not in key else 'Nicht förderfähige Vornutzungen',
                'category','in' if 'excluded' not in key else 'not_in',[str(n) for n in ncs],modality='condition',
                scope={'reference':'Vornutzung' if 'excluded' in key else 'geförderte Nutzung'})
        a.clause(key,rows,mids,gid,'direct',kind='eligibility',builder=ncf,
            reason='Zuvor unzugeordneter NC-Absatz der ausdrücklich benannten Maßnahme; historische NC-Fassung des Merkblatts, keine automatisch aktualisierte Codeliste.')

    mowing=a.mids(['G19','G21','G22','G23','G24','G25','G26','D19','D21','D22','D23','D26','E19','E22','E23','E24','E25'])
    gmh=a.group('mowing-habitat-classification','Extensive Mähnutzung · Einstufung der Wiesenlebensräume','source_parent',mowing,[77],'Unmittelbarer Quellenabschnitt vor den nach Lebensraum und Schnitttermin gegliederten Mähvarianten.')
    add('mowing-habitat-classification',[77],'Die Einstufung der Antragsflächen','Extensive Mähnutzung naturschutzfachlich',mids=mowing,gid=gmh,scope='parent',context=True,
        builder=lambda f:f.f('meadow_habitat_categories','Von der uNB festgelegte Wiesenlebensräume','category','in',['A: Wiesenbrüterlebensräume','B: artenreiche Wiesen','C: Nass-/Feuchtwiesen','D: Magerrasen/Heiden','E: Streuwiesen','F: Streuobstwiesen','G: Sonderlebensräume einschließlich Biberlebensräume und Gewässerrandstreifen'],actor={'id':'unb','label':'untere Naturschutzbehörde'},modality='definition'),
        reason='Die Lebensraumliste gehört zum gemeinsamen unmittelbaren Abschnitt der Mähvarianten; Einstufung erfolgt durch die uNB.')
    add('leaflet-conditionality',[84],'Zuwendungsempfänger verpflichten sich','G Hinweise',gid=gm,
        builder=lambda f:f.f('conditionality_directly_related','Während der Verpflichtung die mit der AUKM direkt zusammenhängenden GAB-/GLÖZ-Anforderungen auch bei Teilflächenförderung einhalten'),
        reason='Vollständiger Konditionalitätsabsatz einschließlich Teilflächenbezug und Verweis auf gesonderte Broschüre; gemeinsamer Programmkontext.')
    add('guideline-validity',[52],'Die Richtlinie tritt', 'Bayerisches Staatsministerium',mids=a.active,gid=gr,context=True,
        builder=lambda f:(f.f('guideline_effective_from','Inkrafttreten der gelieferten Richtlinienfassung','date','eq','2023-01-01','date',quote='1. Januar 2023',modality='definition'),f.f('guideline_effective_until','Geltung der gelieferten Richtlinienfassung bis','date','eq','2027-12-31','date',quote='31. Dezember 2027',modality='definition')),
        reason='Fassung gilt für 2023 eingegangene Verpflichtungen; Ausnahme I.6.8 für Altverpflichtungen ist im vollständigen Quelltext enthalten. Keine Behauptung aktueller Rechtsgeltung außerhalb der gelieferten Fassung.')
    remainder(a,gm,gv,gr,land)
    sanctions(a,gr)


def remainder(a,gm,gv,gr,land):
    """Clauses discovered in the second, line-by-line residual review."""
    from audit_v5_by_current import ref,allof
    s=a.source
    mids=a.mids(['G41','G42','G43','G44','G45','Q20','Q21','Q29','R04','R05','R06'])
    a.clause('pond-zone-reference',s.selection([30],'Zuwendungen für die Maßnahmen zum','Zu Nr. 7.2.1'),mids,'byc-v5-rl-pond','parent',context=True,
        builder=lambda f:f.f('vnp_pond_zone_reference','VNP-Teiche auf die im AUKM-Merkblatt näher bestimmten Gebietskulissen beschränkt','category','eq','Biotoptyp Teiche / AUKM-Merkblatt',modality='condition'),
        reason='VNP-spezifischer Gebietskulissenverweis im unmittelbaren Teichabschnitt; nicht auf K76/K77 übertragen, die andere Zugangsvoraussetzungen haben.')
    for code,pn,start,end in [('I82',36,'Bei Abweichungen zwischen','Zu Nr. 7.2.1'),('I84',40,'Bei Abweichungen zwischen','Zu Nr. 7.2.1'),('I88',48,'Bei Abweichungen zwischen','Zu Nr. 7.1'),('T10',51,'Bei Abweichung zwischen','Zu Nr. 6.10')]:
        mids=a.mids([code]);gid=a.group('direct-'+code.lower(),code+' · direkte Quellenangaben','shared_source',mids,[pn],'Abschnitt zur ausdrücklich benannten Maßnahme.')
        a.clause(code.lower()+'-assessed-payment',s.selection([pn],start,end),mids,gid,'direct',context=True,
            builder=None if code=='T10' else lambda f:f.f('assessed_payment_basis','Bei Abweichungen den im Kontrollverfahren ermittelten zuwendungsfähigen Betrag zugrunde legen','category','eq','kontrollierter Betrag',actor={'id':'grant_authority','label':'Bewilligungsbehörde'},modality='definition'),
            reason=code+': bislang nicht zugeordneter Verfahrensabsatz zur Abweichung von beantragten und ermittelten Bäumen/Ausgaben bzw. Tieren; keine neue Produktionsauflage.')
    mids=a.mids(['I80']);gid=a.group('direct-i80','I80 · direkte Quellenangaben','shared_source',mids,[31],'I80-spezifischer Beihilfeabschnitt.')
    a.clause('i80-deminimis-status',s.selection([31],'Die Maßnahme ist auf Grundlage','Es gelten die'),mids,gid,'direct',context=True,
        reason='I80: Antragsteller außerhalb landwirtschaftlicher Primärproduktion erhalten laut gelieferter Fassung De-minimis-Beihilfe Gewerbe; unvollständige SA-Notifizierungsnummer bleibt wörtlich erhalten, kein erfundener Status.')
    mids=a.mids(['I82']);gid=a.group('direct-i82','I82 · direkte Quellenangaben','shared_source',mids,[36],'I82-spezifische Pflegepauschalen.')
    intro=s.selection([36],'Die Pflegepauschalen sind','- Pauschale für Erziehungsschnitt')
    for rid,start,end,amount,op,year,upper in [
        ('req-b67900353fbe7f36','- Pauschale für Erziehungsschnitt','- Pauschale für Entwicklungspflege',25,'gte',2010,None),
        ('req-a66d054cb6248b68','- Pauschale für Entwicklungspflege','- Pauschale für Unterhaltungspflege',50,'between',2000,2009),
        ('req-646313e400a15d32','- Pauschale für Unterhaltungspflege','Die Pauschalen werden',120,'lt',2000,None)]:
        def plant(f,amount=amount,op=op,year=year,upper=upper):
            kw={'max_value':upper} if upper is not None else {}
            y=f.f('orchard_planting_year','Pflanzjahr des zu pflegenden Streuobstbaums','quantity',op,year,'year',dimension='planting_year',modality='condition',**kw)
            pay=f.f('orchard_care_payment','Pflegepauschale je Streuobstbaum','quantity','eq',amount,'EUR/tree',dimension='payment_amount',modality='consequence',scope={'basis':'je Baum und förderfähiger Pflegeschnitt'})
            f.rule('if',condition=ref(y),then=ref(pay))
        a.clause('i82-full-price-'+str(amount),intro+s.selection([36],start,end),mids,gid,'direct',rid=rid,kind=a.byreq[rid]['kind'],builder=plant,
            reason='Reine Pflegepauschalen-Überschrift durch vollständige Aussage mit wiederholter Einleitung, Betrag, Bezugsbaum und Pflanzjahr ergänzt; voneinander getrennte Originalzeilen gemeinsam verlinkt.')
    # Three exclusion entries existed in text but their source rectangles covered
    # only the repeated parent heading. Preserve IDs and add their actual row.
    for rid,pn,start,end,code in [('req-c5cc88d022b13925',40,'- Anteilige Umsatzsteuer','- Preisnachlässe','I84'),('req-7d9efc069f55a95d',47,'- Geldbeschaffungskosten','- Umsatzsteuerbeträge','I88'),('req-6f24d34a6ad9017b',47,'- Umsatzsteuerbeträge','- Preisnachlässe','I88')]:
        mids=a.owners[rid];gid=a.group('direct-'+code.lower(),code+' · direkte Quellenangaben','shared_source',mids,[pn],'Maßnahmenspezifische nicht förderfähige Ausgaben.')
        header=s.selection([pn],'Nicht zuwendungsfähig sind insbesondere','- Eigenleistungen')
        a.clause('full-cost-source-'+rid,header+s.selection([pn],start,end),mids,gid,'direct',rid=rid,kind=a.byreq[rid]['kind'],
            builder=lambda f:f.f('excluded_cost_item','Genannte Kostenposition als zuwendungsfähige Ausgabe ansetzen','action','prohibited'),
            reason='Bereits erfasster Kostenausschluss mit tatsächlich fehlender Detailgeometrie: Einleitung und konkrete Kostenzeile gemeinsam am Original verankert.')
    rid='req-5d8a9a40132cc72b';mids=a.owners[rid]
    gd=a.group('degression','Gesamtbetriebs-/Betriebszweigmaßnahmen · Degression','program',mids,[22,62],'Gilt für die genannten Gesamtbetriebs-/Betriebszweigmaßnahmen, ausdrücklich nicht für VNP und Einzelflächenmaßnahmen.')
    def degression(f):
        f.f('degression_marginal_bands','Berechnungsmethode der Prämienkürzung','category','eq','marginale Flächenstaffeln; daraus flächengewichteter durchschnittlicher Kürzungsfaktor',modality='definition')
        for i,(low,high,rate) in enumerate([(0,100,0),(100,200,10),(200,300,20),(300,None,40)]):
            limits=[]
            if low:
                limits.append(f.f('degression_band_lower_'+str(i),'Untere Grenze der Flächenstaffel '+str(i+1),'quantity','gt',low,'ha',dimension='payment_area_band',modality='condition',scope={'purpose':'Berechnung der Teilfläche dieser Staffel, keine Förderfähigkeitsobergrenze'}))
            if high is not None:
                limits.append(f.f('degression_band_upper_'+str(i),'Obere Grenze der Flächenstaffel '+str(i+1),'quantity','lte',high,'ha',dimension='payment_area_band',modality='condition',scope={'purpose':'Berechnung der Teilfläche dieser Staffel, keine Förderfähigkeitsobergrenze'}))
            deduction=f.f('degression_rate_'+str(i),'Prämienabzug nur für Hektare dieser Staffel','quantity','eq',rate,'percent',dimension='payment_deduction',modality='consequence',scope={'basis':'ausschließlich der in dieser Staffel liegende Flächenanteil'})
            f.rule('if',condition=allof(*limits) if len(limits)>1 else ref(limits[0]),then=ref(deduction))
    # Keep the two differing source representations as one reviewed record,
    # without silently interpreting the marginal rates as whole-farm rates.
    rows=s.selection([62],'Betriebe mit mehr als 100','9. Kontrollen')
    updated=a.clause('degression-complete',rows,mids,gd,'common',rid=rid,kind=a.byreq[rid]['kind'],context=True,builder=degression,
        reason='Vollständige Merkblattstaffel ersetzt Kurzfassung. 10/20/40 % beziehen sich jeweils nur auf die Hektare der betreffenden Staffel; keine pauschale Kürzung der gesamten Betriebsfläche um den höchsten Satz. Ursprünglicher Richtlinienbeleg S22 bleibt in der Quellenhistorie.')
    # The detailed guideline and the leaflet agree on the marginal method;
    # retain both as current evidence while history keeps the former summary.
    updated['source_refs'].extend(x for x in a.byreq[rid]['source_refs'] if x not in updated['source_refs'])
    a.groups[gd]['source_refs'].extend(x for x in a.byreq[rid]['source_refs'] if x not in a.groups[gd]['source_refs'])
    mids=a.mids(['O10']);gid=a.group('direct-o10','O10 · direkte Quellenangaben','shared_source',mids,[64],'O10-spezifische Umstellungsphase.')
    rows=s.selection([64],'Für Neueinsteiger in den ökologischen','Bei Inanspruchnahme von Ökoregelungen',column='left')
    def organic(f):
        phase=f.f('organic_conversion_years','Umstellungsprämie in den ersten Verpflichtungsjahren','duration','eq',2,'year',quote='ersten beiden Verpflichtungsjahren',modality='condition',temporal={'relative_to':'Beginn des Verpflichtungszeitraums'})
        for label,amount in [('Acker-/Grünland',423),('Gemüse/gärtnerisch genutzte Flächen',630),('Landwirtschaftliche Dauerkulturen',1300)]:
            landuse=f.f('organic_conversion_landuse_'+str(amount),'Flächennutzung für Umstellungsprämie','category','eq',label,modality='condition')
            pay=f.f('organic_conversion_payment_'+str(amount),'Umstellungsprämie '+label,'quantity','eq',amount,'EUR/ha',dimension='payment_amount',scope={'basis':'ha und Jahr'},modality='consequence')
            f.rule('if',condition=allof(phase,landuse),then=ref(pay))
    a.clause('organic-conversion-duration',rows,mids,gid,'direct',builder=organic,
        reason='Umstellungsprämientabelle einschließlich der bislang nicht vollständig verknüpften Beschränkung auf die ersten zwei Verpflichtungsjahre; neue Prämien werden nicht erfunden, sondern mit der vorhandenen Tabelle abgeglichen.')
    a.clause('leaflet-followup-use',s.selection([63],'Nach Ablauf des Verpflichtungszeitraums','B Ökolandbau'),land,gm,'common',context=True,
        reason='Gemeinsame Folgebewirtschaftung des Merkblatts mit ausdrücklichem Vorbehalt von EU-/Bundes-/Landesrecht und konkreten Maßnahmenbeschreibungen; M10/G18-Ausnahme bleibt in eigener genauer Richtlinienquelle.')
    mids=a.mids(['G11','G12','G13']);gid=a.group('vnp-arable-nc','VNP · Einstufung der Acker-Grundleistungen','shared_source',mids,[74],'Gemeinsamer Abschnitt Biotoptyp Äcker vor den drei Grundleistungen; kein unmittelbarer Elterncode erfunden.')
    a.clause('vnp-arable-nc-definition',s.selection([74],'Die für die Einstufung als Ackerfläche','Grundleistungen'),mids,gid,'common',context=True,
        builder=lambda f:f.f('arable_nc_reference','Maßgebliche Acker-Nutzungscodes aus Betriebsdatenblatt/FNN','category','eq','Kulturlandschaftsprogramm / Ackerfläche',modality='definition'),
        reason='Gemeinsame Quellendefinition der Ackerfläche anhand des jährlichen FNN, kein eigenständiger zusätzlicher Nutzungscode erfunden.')
    mids=a.mids(['O12']);gid=a.group('direct-o12','O12 · direkte Quellenangaben','shared_source',mids,[90],'O12-Anmerkung zur Öko-Kombinationstabelle.')
    a.clause('o12-matrix-prerequisite',s.selection([90],'Der Ausgleich der Transaktionskosten','Fußnote'),mids,gid,'direct',context=True,
        reason='Bislang unmarkierte Anmerkung zur Öko-Förderung als Voraussetzung für Transaktionskosten. „Gewährt“ wird nicht als zwingend positiver Auszahlungsbetrag umgedeutet; vollständige O12-Bedingungen S64 bleiben maßgeblich.')
    mids=a.program('KULAP','VNP');gid=a.group('program-combination-table-context','KULAP/VNP · Programmübergreifender Kombinationshinweis','cross_program',mids,[93],'Fußnote der KULAP-Kombinationstabelle; nicht aus ihr einen vollständig geprüften universellen Paar-Ausschluss generieren.')
    a.clause('kulap-vnp-table-footnote',s.selection([93],'Die Kombination einer KULAP-Maßnahme','Legende'),mids,gid,'common',context=True,
        reason='Gemeinsamer Tabellenhinweis zum grundsätzlich ausgeschlossenen Nebeneinander von KULAP/VNP und ausdrücklicher Ausnahme K10 mit G/D32; Kombinationstabellen bleiben für konkrete Paarungen separat verknüpft.')


def sanctions(a,gr):
    from audit_v5_by_current import ref
    # Individually read and visually verified seven-column matrix. Each stage
    # links separate source cells, including repeated original row headings.
    s=a.source
    rows=s.rows(97)
    columns=[(240,334),(334,402),(402,463),(463,547),(547,609),(609,694),(694,812)]
    bands=[('Bewertungsstufe',145,174),('Ausmaß',174,239),('Schwere',239,321),('Dauer, einjährig',321,376),('Dauer, mehrjährig',376,412),('Häufigkeit',412,446),('Kürzung',446,505)]
    labels={name:[r for r in rows if r['bbox'][0]>=55 and r['bbox'][2]<=241 and lo<=r['bbox'][1]<hi and r['text']!='Merkmal'] for name,lo,hi in bands}
    gid=a.group('sanctions','AUKM · Sanktionsmatrix 2023 und Anmerkungen','cross_program',a.active,[97,98],'Anlage 14 ist allgemeiner Bewertungs-/Verfahrenskontext und keine Produktions- oder Pflegeauflage.')
    for index,(x0,x1) in enumerate(columns):
        stage=['0','I','II','III','IV','V','VI'][index]
        picked=[];values={}
        for name,y0,y1 in bands:
            cell=[r for r in rows if x0<=(r['bbox'][0]+r['bbox'][2])/2<x1 and y0<=r['bbox'][1]<y1]
            cell.sort(key=lambda r:(r['bbox'][1],r['bbox'][0]))
            picked.extend(labels[name]);picked.extend(cell)
            values[name]=s.join(cell)[0]
        assert values['Bewertungsstufe']==stage,(stage,values)
        def build(f,stage=stage,index=index,values=values):
            st=f.f('sanction_assessed_stage','Bereits fachlich ermittelte Bewertungsstufe','category','eq',stage,modality='condition')
            if index<6:
                rate=f.f('sanction_reduction_for_stage','Kürzung bei dieser abschließenden Bewertungsstufe','quantity','eq',[0,10,30,50,75,100][index],'percent',dimension='sanction_rate',modality='consequence',actor={'id':'grant_authority','label':'Bewilligungsbehörde'})
                f.rule('if',condition=ref(st),then=ref(rate))
            else:
                loss=f.f('sanction_revocation_recovery','Entzug der Bewilligung und Rückforderung',modality='consequence',actor={'id':'grant_authority','label':'Bewilligungsbehörde'})
                f.rule('if',condition=ref(st),then=ref(loss))
            for name in ['Ausmaß','Schwere','Dauer, einjährig','Dauer, mehrjährig','Häufigkeit']:
                f.f('sanction_criterion_'+str(len(f.facts)),name+' · Tabellenstufe '+stage,'category','eq',values[name],modality='definition',actor={'id':'grant_authority','label':'Bewilligungsbehörde'})
        a.clause('sanction-stage-'+stage,picked,a.active,gid,'common',context=True,builder=build,
            reason='Sanktionsmatrix Stufe '+stage+': einzeln transkribierte Spalte mit separaten PDF-Zellen. Die Kriterien sind Bewertungsdimensionen, keine automatische UND-Bedingung; die Gesamtbewertung richtet sich zusätzlich nach den Anmerkungen S98.')
    a.clause('sanction-notes',s.selection([98],'Die beantragte Förderung',None),a.active,gid,'common',context=True,
        reason='Vollständige Anmerkungen zur Sanktionsmatrix einschließlich Gesamtbewertung, Mehrfachverstößen, Vorjahreszahlungen und Wiederholung. Ohne fachliche Ermessensentscheidung kein hinreichend eindeutiger automatischer Einstufungsfilter.')
