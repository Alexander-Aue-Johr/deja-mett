#!/usr/bin/env python3
"""Individually reviewed additions for the 683 previously fact-free doc-01/02 rows.

The numbered declarations below were authored after reading every inventory row
in full, with local PDF context checked where list/table placement matters. They
are not a text-classification or regex extraction pass. Explicitly enumerated
repetitions reuse a decision only after each occurrence was inspected.

The immutable review inventory retains the input texts before the independent
v3 context repair. This script produces a patch, never mutates canonical data,
and remains deterministic after canonical headings/prefixes have been repaired.
"""
from __future__ import annotations
import copy
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'analysis/review_v3_a/inventory.json'
OUTPUT = ROOT / 'data/review_v3_a.json'
ROWS = json.loads(SOURCE.read_text(encoding='utf-8'))
assert len(ROWS) == 683 and [r['n'] for r in ROWS] == list(range(1, 684))
DECISIONS = {}


def f(kind, label, operator, value=None, *, modality='obligation', unit=None,
      dimension=None, scope='', temporal=None, quote=None, confidence='high', **extra):
    out = {'kind': kind, 'subject': {'id': 'review_' + hashlib.sha256(label.encode()).hexdigest()[:12], 'label': label},
           'operator': operator, 'modality': modality, 'context': scope or label,
           '_quote': quote, '_confidence': confidence}
    if value is not None:
        out['value'] = value
    if unit:
        out['unit'] = unit
    if dimension:
        out['dimension'] = dimension
    if scope:
        out['scope'] = {'basis': scope}
    if temporal:
        out['temporal'] = temporal
    out.update(extra)
    return out


def a(label, op='required', **kw):
    kw.setdefault('modality', {'required':'obligation', 'prohibited':'prohibition', 'permitted':'permission'}[op])
    return f('action', label, op, **kw)


def c(label, value, **kw):
    kw.setdefault('modality', 'condition')
    return f('category', label, 'eq', value, **kw)


def n(label, operator, value, unit, dimension, **kw):
    return f('quantity', label, operator, value, unit=unit, dimension=dimension, **kw)


def date(label, operator, value, **kw):
    return f('date', label, operator, value, unit='date', dimension='date', **kw)


def node(idx):
    return {'op':'fact', 'index':idx}


def all_(*idxs):
    return {'op':'all', 'args':[node(i) if isinstance(i,int) else i for i in idxs]}


def any_(*idxs):
    return {'op':'any', 'args':[node(i) if isinstance(i,int) else i for i in idxs]}


def require(body):
    return {'kind':'require', 'body':body}


def if_(condition, then):
    return {'kind':'if', 'condition':condition, 'then':then}


def unless(body, exception):
    return {'kind':'unless', 'body':body, 'exception':exception}


def put(nums, reason, *facts, status=None, rules=()):
    if isinstance(nums,int):
        nums=[nums]
    for num in nums:
        assert num not in DECISIONS, f'double decision {num}'
        DECISIONS[num]={'reason':reason, 'facts':copy.deepcopy(list(facts)), 'rules':copy.deepcopy(list(rules)),
                        'status':status or ('reviewed_structured' if facts else 'reviewed_no_fact')}


def no(nums, reason):
    put(nums, reason, status='reviewed_no_fact')


def ambiguous(nums, reason):
    put(nums, reason, status='reviewed_ambiguous')


def heading(nums, reason):
    put(nums, reason, status='reviewed_context')


def base(nums, codes, *, only=True, scope='', reason=None):
    put(nums, reason or ('Die genannten Grundleistungen sind ausdrücklich als notwendige Kombinationsalternativen begrenzt; Codes werden als Kategorien, nicht als Mengen modelliert.' if only else 'Die zulässigen Grundleistungen werden als Kombinationskategorien mit den ausdrücklich genannten Zusatzbedingungen erfasst.'),
        c('Erforderliche kombinierte Grundleistung' if only else 'Kombinierbare Grundleistungen', codes,
          modality='condition' if only else 'permission', scope=scope))


def eligible(nums, codes, *, label='Förderfähige Nutzungsarten', scope=''):
    put(nums, 'Die Zeile grenzt die förderfähigen Nutzungsarten ausdrücklich ein; Nutzungsnummern bleiben kategoriale NC-Bezeichnungen und erzeugen keine numerischen Schwellen.',
        c(label, codes, scope=scope))


def no_combo(nums, codes, *, sanction=False, scope=''):
    fs=[a('Kombination mit ' + codes, 'prohibited', scope=scope)]
    rules=[]
    if sanction:
        fs += [c('Abschluss einer nicht kombinierbaren Ökoregelung', True, scope='Auf der betroffenen VNP-Fläche'),
               c('Förderfolge', 'Bescheidsaufhebung und Rückforderung sämtlicher Zahlungen der betroffenen Fläche im Verpflichtungszeitraum', modality='consequence', scope='Bei Abschluss der nicht kombinierbaren Ökoregelung')]
        rules=[if_(node(1),node(2))]
    put(nums, 'Das ausdrücklich genannte Kombinationsverbot wird abgegrenzt erfasst.' + (' Die Rückforderung ist eine bedingte Förderfolge; die genannte Fünfjahresdauer wird nicht als neue Bewirtschaftungsfrist ausgegeben.' if sanction else ''), *fs, rules=rules)


# 001–070: individually read; KULAP and organic farming.
put(1, 'Die ökologische Bewirtschaftung gilt für den Gesamtbetrieb; Aquakultur, Bienen und die eng begrenzte private Nutzung werden als Ausnahmen erhalten. Verordnungsjahre sind keine Fristen.',
    a('Ökologisch bewirtschaften', scope='Gesamtbetrieb nach VO (EU) 2018/848; ausgenommen Aquakulturen, Bienen sowie geringfügiger privater Anbau und Tierhaltung ohne Erwerbsabsicht'))
no(2, 'Rechtsgrundlage und Internetfundstelle der Öko-Verordnungen; keine zusätzliche eigenständige Handlung oder Grenzgröße wird festgelegt.')
no(3, 'Abweichende Zuordnung einer langen NC-Liste zum Acker-Fördersatz; dies ist eine Prämienklassifikation und keine Anbauverpflichtung.')
no(4, 'Streuobst ohne Wiesen-/Ackernutzung wird dem Grünland-Fördersatz zugeordnet; keine zusätzliche Bewirtschaftungsbedingung.')
no(5, 'Begriffs- und NC-Verzeichnis gärtnerischer Kulturen; daraus wird keine Pflicht zum Anbau einer dieser Kulturen abgeleitet.')
put(6, 'Der explizite Förderausschluss wird als kategoriale Nutzungseinschränkung erfasst; NC-Ziffern sind keine Mengen.',
    c('Von Förderung ausgeschlossene Nutzungen', ['Almen/Alpen','Streuwiesen','nach FELEG/AUKM stillgelegte Flächen','aufgeforstete Ackerflächen','nichtlandwirtschaftliche Natura-2000-/WRRL-Flächen','aus der Erzeugung genommene Flächen','Tabak','Zierpflanzen','Christbaumkulturen','nichtlandwirtschaftliche Hausgärten','Teiche','Naturschutzflächen','sonstige nichtlandwirtschaftliche Flächen','unbefestigte Mieten'],modality='definition'))
put(7, 'Der räumlich und nutzungsbezogen eingeschränkte O10-Ausschluss ist eindeutig; die alternative Beantragungsmöglichkeit für den Erschwernisausgleich wird als Erlaubnis erhalten.',
    a('O10-Förderung für Acker- und Dauerkulturflächen', 'prohibited', scope='Nur in FFH-Gebieten'),
    a('Erschwernisausgleich Pflanzenschutz beantragen','permitted',scope='Betroffene Flächen in FFH-Gebieten; mit dem Mehrfachantrag'))
heading([8,174], 'Reine Angabe des gesamtbetrieblichen Maßnahmenbezugs; Kontext für die eigentlichen Anforderungen, keine eigenständige Verpflichtung.')
no(9, 'Unbestimmter Hinweis auf mögliche Prämienkürzungen bei Ökoregelungen mit externem Tabellenverweis; konkrete Kombination oder Kürzungsbedingung fehlt.')
put(10, 'Die ausgeschlossenen Antragstellergruppen sind ausdrücklich benannt und kategorial modellierbar.',
    c('Ausgeschlossene Antragsteller', ['Öffentlich-rechtliche Gebietskörperschaften','Teilnehmergemeinschaften'],modality='definition'))
put(11, 'Die Einhaltung von Konditionalität und einschlägigem nationalem Recht während der Bindung ist eine eindeutige Handlungspflicht ohne aus dem Verweis erfundene Einzelauflagen.',
    a('Maßnahmenbezogene GAB-/GLÖZ-Anforderungen und nationales Recht einhalten',temporal={'anchor':'commitment_period'}))
ambiguous(12, 'Der Doppelförderungsausschluss verweist zugleich auf nicht ausformulierte Sonderregeln für Natura 2000, Wasserschutz und Ankaufsförderung. Ohne diese Ausnahmen wäre ein pauschales Verbot zu weit.')
put(13, 'Jährlicher Zahlungsantrag sowie gesonderter Ausweis von Förderflächen und Maßnahmencodes sind ausdrücklich verlangt.',
    a('Zahlungsantrag im Mehrfachantrag stellen',temporal={'recurrence':'annual'},scope='Zusätzlich zum Grundantrag'),
    a('Förderflächen und Maßnahmencodes im FNN gesondert ausweisen'))
no(14, 'Erläuterung von Höchstsätzen und der jährlichen Auszahlungsberechnung anhand InVeKoS; keine zusätzliche fachliche Schwelle.')
no(15, 'Flächengrößen und Prozentsätze definieren ausschließlich die Staffel der Prämienkürzung; sie werden nicht als Bewirtschaftungsobergrenzen ausgegeben.')
no(16, 'Begründung und Zweck des O12-Transaktionskostenzuschusses mit Rechtszitaten; kein gesonderter Nachweis oder Arbeitszeitmindestwert ist vorgeschrieben.')
put(17, 'O12 ist ausdrücklich an eine für denselben Verpflichtungszeitraum beantragte und bewilligte O10-Maßnahme gebunden.',
    a('Bewilligte Maßnahme O10',scope='O12-Transaktionskostenzuschuss; O10 für denselben Verpflichtungszeitraum beantragt und bewilligt',modality='condition'))
put(18, 'Die Einmaligkeit bezieht sich auf Beantragung und Bewilligung je Unternehmen; sie ist keine jährliche Bewirtschaftungsfrequenz.',
    f('frequency','Transaktionskostenzuschuss je Unternehmen','lte',1,unit='event',dimension='frequency',modality='condition',scope='Höchstens einmal beantragen und gewähren'))
put(19, 'Die Auflagen gelten ausdrücklich für das gesamte Dauergrünland einschließlich AUM-ausgeschlossener und außerbayerischer Flächen.',
    a('Gesamtes Dauergrünland entsprechend den Auflagen bewirtschaften',scope='Betrieb einschließlich Flächen mit AUM-Förderausschluss und Flächen außerhalb Bayerns'))
heading([20,23,52,59,65,73,78,126], 'Die Zeile nennt ausschließlich den betriebszweigbezogenen Maßnahmenumfang und dient als Kontext, nicht als selbstständige Auflage.')
eligible(21,['Wiesen','Mähweiden','Weiden','Hutungen','Almen','Sommerweiden für Wanderschafe'],scope='NC 441–443, 451–455, 460; Streuwiesen ausgeschlossen')
put(22, 'Milcherzeugerstatus ist zwingende Antragstellervoraussetzung; beide ausdrücklich alternativ zugelassenen Nachweise bleiben erhalten.',
    c('Antragsteller','Milcherzeuger'),
    c('Zulässiger Nachweis',['Milchgeldabrechnung','Registrierung als direktvermarktender Milcherzeuger bei der zuständigen Behörde']),rules=[require(all_(0,1))])
put(24, 'Der geförderte Mähvorgang ist konkret auf ein Messermähwerk ohne Aufbereitung beschränkt.',
    a('Mit Messermähwerk mähen',scope='Insektenschonende Mahd ohne Aufbereitung'))
put([25,275], 'Jeder Schnitt muss die vorgegebene Technik verwenden; die Technik selbst wird im zugehörigen Maßnahmenkontext festgelegt und hier nicht geraten.',
    a('Vorgegebene Technik bei sämtlichen Schnittmaßnahmen verwenden',scope='Technik gemäß der zugehörigen Maßnahme'))
put(26, 'Beide ausdrücklich gleichberechtigten Formen der Arbeitserledigung sind als zulässige Alternativen erfasst.',
    c('Zulässige Arbeitserledigung',['Eigenmechanisierung','Überbetriebliche Arbeitserledigung'],modality='permission'))
heading([27,81,84,94,100], 'Korridormaßnahme mit Flächenfestlegung im Grundantrag bezeichnet den Maßnahmenumfang; als Kontext der konkreten Auflagen zu führen.')
no([28,31], 'Ausschließlich allgemeines Förderziel Lebensräume für Wildtiere; keine bestimmte Handlung, Fläche oder Erfolgsschwelle wird festgelegt.')
heading([29,32,37,42,46,89,110,120,124,132,139,142,146,148,150,154,157,161,173,183], 'Reine Einordnung als einzelflächenbezogene Maßnahme; keine zusätzliche unabhängige Anforderung.')
eligible([30,33],['Wechselgrünland','Wiesen','Mähweiden'],scope='Auch neu eingesäte Flächen; NC 428, 441, 442, 451, 452')
put(34, 'Die Förderfläche muss in mindestens einer aufgeführten wassersensiblen Kulisse liegen. WRRL-Jahreszahlen sind Kategorien der Kulisse, keine Bewirtschaftungsfristen.',
    c('Zulässige Gebietskulisse',['WSG außerhalb der Zonen I und II','Projektgebiete boden:ständig','Überschwemmungsgebiete','Hochwassergefährdung','Rote oder gelbe Gebiete nach AVDüV','WRRL-Zielerreichung nach 2027','WRRL-Zielerreichung voraussichtlich bis 2027','Moore'],scope='Eine der aufgeführten wassersensiblen Kulissen erforderlich'))
put(35, 'Eindeutiger Verzicht auf chemischen Pflanzenschutz ohne numerische Mindestgröße.',a('Chemischen Pflanzenschutz einsetzen','prohibited'))
put([36,513], 'Der Umbruch ist ausdrücklich auf der geförderten Fläche verboten.',a('Geförderte Grünlandfläche umbrechen','prohibited'))
eligible(38,['Wiesen','Weiden','Mähweiden'],scope='Auch neu eingesät; NC 441–443, 451–453')
put(39, 'Nachweisform und verpflichtender Übermittlungsweg sind ausdrücklich vorgegeben.',a('Georeferenzierte Fotos über FAL-BY dokumentieren'))
put(40, 'Beweidung ist nur zusätzlich zur verpflichtenden Mähnutzung und bei fehlender Erosionsgefahr erlaubt.',
    c('Erosionsgefahr',False),a('Zusätzlich zur Mähnutzung beweiden','permitted',scope='Nur soweit keine Erosionsgefahr besteht'),rules=[if_(node(0),node(1))])
no(41, 'Beschreibung der behördlichen Flächenberechnung mit dem digitalen Hangneigungslayer; keine neue Hangneigungsschwelle oder Tätigkeit des Betriebs.')
eligible([43,518],['Wiesen','Mähweiden'],scope='NC 451, 452')
eligible(44,['Anerkannte Almen','Anerkannte Alpen'])
put(45, 'Staatliche Anerkennung der Alm/Alpe ist ein klarer kategorialer Bezug der geförderten erschwerten Bewirtschaftung.',c('Bewirtschaftungsfläche','Staatlich anerkannte Alm/Alpe'))
eligible(47,['NC 455'],scope='Angehängte Überschrift „Acker / Vielfältige Fruchtfolgen“ ist kein Teil der Bedingung')
put([48,55,61,69,74], 'Die Fruchtfolgeauflagen umfassen die gesamte produktive Ackerfläche einschließlich außerbayerischer/AUM-ausgeschlossener Flächen; nichtproduktive Ackernutzungen sind ausdrücklich ausgenommen.',
    a('Gesamte produktive Ackerfläche nach den Fruchtfolgeauflagen bewirtschaften',scope='Gesamter Betrieb einschließlich Flächen mit AUM-Förderausschluss und außerhalb Bayerns; ohne nichtproduktive Ackernutzungen'))
put([49,56,62,70,75], 'Die maßnahmenbezogene Definition einer Hauptfruchtart ist ausdrücklich an die einzelne Nutzungsart der jährlich gültigen NC-Liste gebunden.',
    c('Grundsätzliche Hauptfruchtart','Jeweils eine einzelne Nutzungsart der jährlich gültigen NC-Liste',modality='definition',scope='Spezifische Zusammenfassungen von Mais und Kartoffeln sind gesondert zu beachten'))
put([50,57,63,71,76], 'Mais-Nutzungsarten und Kartoffel-Nutzungsarten werden ausdrücklich jeweils als eine Hauptfruchtart gezählt; NC sind Kennungen, keine Mengen.',
    c('Zusammenfassung von Hauptfruchtarten',['Mais: NC 171, 411, 412 gemeinsam','Kartoffeln: NC 601, 602 gemeinsam'],modality='definition'))
put([51,58,64,72,77], 'Aus der Produktion genommene Ackerflächen sind ausdrücklich weder Hauptfrucht noch zuwendungsfähig.',
    c('Nicht anrechenbare und nicht förderfähige Flächen','Aus der landwirtschaftlichen Produktion genommene Ackerflächen',modality='definition',scope='NC 545, 560, 564, 590, 591, 996'))
no(53, 'Referenzverzeichnis der als großkörnige Leguminosen zählenden Nutzungsarten; keine eigenständige Anbaupflicht oder Mindestzahl.')
put(54, 'Für die genau benannten Hauptfrucht-NC ist die Verwertung zur Körnergewinnung zwingend.',
    a('Hauptfrüchte zur Körnergewinnung verwenden',scope='NC 118, 119, 181–183, 292, 341, 393, 706'))
no(60, 'Referenzliste alter Kulturen mit Nutzungscodes; keine selbstständige Anbauverpflichtung oder Flächenschwelle.')
put(66, 'Der lange Arten-/NC-Katalog erzeugt keine Einzelkulturpflichten. Die abschließende Mischungsregel ist jedoch eindeutig: Mischungen dürfen ausschließlich zulässige blühende Kulturen enthalten, auch bei getrennten Reihen.',
    a('Mischungen auf zulässige blühende Kulturen beschränken',scope='Bei Mischungen, auch in getrennten Reihen; keine anderen Kulturen',quote='Mischungen (auch in getrennten Reihen), sofern sie ausschließlich aus den zulässigen blühenden Kulturen (keine anderen Kulturen) bestehen'))
put(67, 'Der Ausschluss ist ausdrücklich räumlich auf die Moorkulisse begrenzt.',a('Maßnahme innerhalb der Moorkulisse anwenden','prohibited'))
put(68, 'Für aufgenommene organische Düngemittel sind Lieferschein oder Rechnung ausdrücklich alternative Nachweise.',
    c('Zulässiger Nachweis organischer Düngeraufnahme',['Lieferschein','Rechnung'],modality='permission',scope='Bei Aufnahme organischer Düngemittel'))
put(79, 'Die Förderung setzt einen Herbizidverzicht auf den einbezogenen Ackerflächen voraus; die BVL-Liste definiert den Stoffumfang.',
    a('Herbizide einsetzen','prohibited',scope='Ackerflächen im eingegangenen Verpflichtungsumfang; Herbizide nach aktuell zugelassener BVL-Liste'))
eligible([80,83],['Winterungen gemäß Kulturartenliste'])
put(82, 'Das Pflanzenschutzverbot hat einen eindeutig ereignisbezogenen Zeitraum von der Anbauvorbereitung bis einschließlich Ernte.',
    a('Chemisch-synthetische Pflanzenschutzmittel einsetzen','prohibited',scope='Einbezogene Flächen; im MFA angegebene Kultur',temporal={'start_event':'Anbauvorbereitung einschließlich Boden- und Saatbettbereitung','end_event':'Ernte einschließlich'}))
put(85, 'Die Auflagen gelten für die einbezogenen Ackerflächen, deren Nutzungsbezug ausdrücklich über das Betriebsdatenblatt bestimmt wird.',
    a('Einbezogene Ackerflächen entsprechend den Auflagen bewirtschaften',scope='Ackerfläche gemäß FNN-Betriebsdatenblatt, Bereich Kulturlandschaftsprogramm'))
put(86, 'Die räumliche Einschränkung nennt abschließend die hier zulässigen wassersensiblen Gebietskategorien; WRRL-Jahre sind keine Fristen.',
    c('Zulässige Gebietskulisse',['WSG außerhalb der Zonen I und II','Überschwemmungsgebiete','Hochwassergefährdung','Rote oder gelbe Gebiete nach AVDüV','WRRL-Zielerreichung nach 2027','WRRL-Zielerreichung voraussichtlich bis 2027'],scope='Mindestens eine genannte wassersensible Kulisse erforderlich'))
put(87, 'Der Anbau der genannten Kulturen ist ausdrücklich ausgeschlossen; GPS-Ausnahmen und NC-Bezüge werden als Umfang der Regel erhalten.',
    a('Winterweizen, Raps, Mais, Kartoffeln, Körnerleguminosen oder Feldgemüse anbauen','prohibited',scope='NC 115, 311, 312, 171, 411, 412, 601, 602, 210–292, 330, 610–648; auch genannte GPS-Hauptnutzungen'))
put(88, 'Rübenanbau ist erlaubt, führt aber im betroffenen Anbaujahr zum Prämienausschluss; daraus wird kein Anbauverbot gemacht.',
    a('Rüben anbauen','permitted'),c('Prämie für Rübenflächen','Keine Zahlung im jeweiligen Anbaujahr',modality='consequence',scope='Bei Rübenanbau'))
put(90, 'Streifen- und Direktsaat sind für die konkret genannten Reihenkulturen förderfähige Verfahren.',
    c('Förderfähiges Saatverfahren',['Streifensaat','Direktsaat'],scope='Mais, Rüben, Kartoffeln, Sonnenblumen, Ackerbohnen, Feldgemüse, Soja oder Hirse'))
put(91, 'Das gezielte chemische Abspritzen der Winterzwischenfrucht im Frühjahr ist ausdrücklich verboten.',a('Winterzwischenfrucht gezielt chemisch abspritzen','prohibited',temporal={'within':'Im Frühjahr'}))
put(92, 'Eindeutiges Ernteverbot für die Zwischenfrucht.',a('Zwischenfrucht beernten','prohibited'))
put(93, 'Der Ausschluss hängt von einer konkret benannten Vorjahresförderung derselben Fläche ab; keine beliebige Kombination wird ausgeschlossen.',
    a('Maßnahme auf vorgeförderter Fläche anwenden','prohibited',scope='Wenn die Fläche im vorangegangenen Verpflichtungsjahr B35/B36/K48, B47/B48/B61/K56 oder ÖR1 zugeordnet war; keine doppelte Förderung derselben Ansaat'))
put(95, 'Verpflichtende Ansaat einer spezifizierten Äsungs- und Deckungsmischung als Zwischenfrucht ist eindeutig.',
    a('Äsungs- und Deckungsmischung aussäen',scope='Ackerflächen; wildtiergerechte Zwischenfrucht gemäß Qualitätsblühmischungen Bayern (QBB)'))
put(96, 'Chemischer Pflanzenschutz ist zur Zwischenfruchtbehandlung ab deren Aussaat untersagt.',a('Zwischenfrucht chemisch behandeln','prohibited',temporal={'start_event':'Aussaat der Zwischenfrucht'}))
put([97,538], 'Ein funktional ausreichender Bestand bis Vegetationsende ist ausdrücklich verlangt; es wird kein unbelegter Deckungsgrad erfunden.',
    a('Erosions- und nitratmindernden Pflanzenbestand etablieren',temporal={'end_event':'Vegetationsende'}))
put(98, 'Die Aufwuchsbeseitigung ist auf mechanische Verfahren beschränkt.',c('Zulässige Aufwuchsbeseitigung','Ausschließlich mechanisch',scope='Aufwuchs aus Zwischenfrucht oder Untersaat'))
put([99,537], 'Hauptfruchtanbau im selben Jahr und Erfassung im aktuellen FNN sind gemeinsam erforderlich.',
    c('Vorherige Nutzung im Ansaatjahr','Mit einer Hauptfrucht bestellt'),a('Fläche im aktuellen FNN erfassen',modality='condition'),rules=[require(all_(0,1))])

# 101–200: strips, flowering areas, moor conversion and VNP arable measures.
put(101, 'Die ausdrücklich genannte Mindestbreite von zehn Metern ist eine echte Flächengeometrie-Anforderung.',n('Streifenbreite','gte',10,'m','length',quote='Mindeststreifenbreite 10 Meter.'))
put([102,113], 'Beibehaltung und gezielte Einsaat sind ausdrückliche Alternativen zur Herstellung des Grünstreifens.',
    a('Grünstreifen beibehalten',scope='Alternative zur gezielten Einsaat'),a('Grünstreifen gezielt einsäen',scope='Alternative zur Beibehaltung'),rules=[require(any_(0,1))])
put([103,114], 'Die räumliche Identität des digitalisierten Streifens ist für die gesamte Verpflichtung einzuhalten.',
    a('Digitalisierten Grünstreifen beibehalten',temporal={'anchor':'commitment_period'}))
put(104, 'Der digitalisierte Streifen unterliegt ausdrücklich der Mindestbewirtschaftung; eine nicht genannte Frequenz wird nicht ergänzt.',a('Mindestbewirtschaftung des digitalisierten Streifens einhalten'))
put([105,116], 'Düngung und flächendeckender chemischer Pflanzenschutz sind getrennte Verbote; Kalkung bleibt ausdrücklich ausgenommen.',
    a('Grünstreifen düngen','prohibited',scope='Ausgenommen Kalkung'),
    a('Flächendeckenden chemischen Pflanzenschutz einsetzen','prohibited',scope='Auf dem Grünstreifen'))
put(106, 'Die optische Unterscheidbarkeit des Streifens von der übrigen Feldstücksfläche ist eine ausdrückliche qualitative Vorgabe.',a('Grünstreifen optisch von der Restfläche abheben'))
put([107,117], 'Bodenmodellierung ist nur bei der Streifenanlage vor Aussaat ausdrücklich förderunschädlich erlaubt.',
    a('Boden bei der Streifenanlage modellieren','permitted',temporal={'relative_to':'sowing','direction':'before'},scope='Beispielsweise zur Anlage von beetle banks'))
put([108,118], 'Der Pflanzenbestand ist auf Gras, Leguminosen, Kräuter oder entsprechende Mischungen begrenzt; Blühflächensaatgut ist ausgeschlossen.',
    c('Erforderlicher Grünstreifenbestand',['Gras','Leguminosen','Kräuter','Mischungen daraus']),a('Blühflächensaatgut verwenden','prohibited',scope='Für den Grünstreifen'))
put([109,119,138], 'Die Unterbrechung der Dauergrünlandentstehung ist eine Statusregel. Beispieljahre und Fünfjahresfrist werden nicht als neue Bewirtschaftungsdauer ausgegeben.',
    c('Dauergrünlandentstehung','Frist während der Maßnahme unterbrochen',modality='consequence',scope='Maßnahmenfläche; Beispieljahre begründen keinen allgemeinen Stichtag',temporal={'anchor':'commitment_period'}))
eligible(111,['NC 421–425','NC 428','NC 430','NC 441','NC 442','NC 443','NC 591'],scope='Codierte Grünstreifen')
put(112, 'Die ausdrücklich genannte Mindestbreite von sechs Metern ist eine echte Flächengeometrie-Anforderung.',n('Streifenbreite','gte',6,'m','length',quote='Mindeststreifenbreite 6 Meter.'))
put(115, 'Das Nutzungs- und Bearbeitungsverbot gilt für den digitalisierten Streifen während des gesamten Verpflichtungszeitraums.',
    a('Digitalisierten Streifen nutzen oder bearbeiten','prohibited',temporal={'anchor':'commitment_period'}))
put(121, 'Eine standortangepasste Mischung der genannten LWG-Liste ist zur Ansaat vorgeschrieben; die Artenliste selbst wird nicht erfunden.',
    a('Standortangepasste Saatgutmischung aussäen',scope='Gemäß Mischungslisten auf der LWG-Hanfmix-Homepage'))
put(122, 'Die drei Handlungen sind ausschließlich behördlich genehmigungsfähige Ausnahmen. Eine Genehmigung wird nicht als bereits erteilt behandelt; Ernteverzicht setzt zusätzlich höhere Gewalt/außergewöhnliche Umstände voraus.',
    a('Pflanzenschutzmittel anwenden','permitted',scope='Nur ausnahmsweise mit Genehmigung des AELF und soweit zur Sicherung des Maßnahmeziels notwendig'),
    a('Schröpfschnitt durchführen','permitted',scope='Nur ausnahmsweise mit Genehmigung des AELF und soweit zur Sicherung des Maßnahmeziels notwendig'),
    a('Auf die Ernte verzichten','permitted',scope='Nur mit AELF-Ausnahmegenehmigung bei höherer Gewalt/außergewöhnlichen Umständen und soweit zur Zielerreichung notwendig'))
put(123, 'Meldepflicht und Neubestellung werden nur bei gescheiterter Bestandesetablierung ausgelöst; Frühjahr des Folgejahres bleibt ein relativer, nicht erfundener Kalendertag.',
    c('Geeigneter Bestand im Aussaatjahr',False),
    a('AELF über gescheiterte Bestandesetablierung informieren',scope='Falls im Aussaatjahr kein geeigneter Bestand gelingt'),
    a('Fläche neu bestellen',scope='Falls im Aussaatjahr kein geeigneter Bestand gelingt',temporal={'year_offset':1,'within':'Spätestens im Frühjahr nach dem Aussaatjahr'}),rules=[if_(node(0),all_(1,2))])
eligible(125,['NC 866','NC 871'])
put(127, 'Die Blühflächen müssen auf während der Verpflichtung nicht wechselnden Ackerflächen bereitgestellt werden.',
    a('Blühflächen auf unveränderten Ackerflächen bereitstellen',scope='Wirts-, Nahrungs- oder Schutzpflanzen für Wildtiere, Bienen oder Nützlinge',temporal={'anchor':'commitment_period'}))
put(128, 'Saatgutstandard und relativer Aussaatzeitraum im ersten Verpflichtungsjahr sind ausdrücklich festgelegt.',
    a('Förderfläche mit QBB-Saatgut einsäen',scope='Spezielles Saatgut gemäß Qualitätsblühmischungen Bayern',temporal={'within':'Frühjahr des ersten Verpflichtungsjahres'}))
put(129, 'Das grundsätzliche Nutzungsverbot wird mit den ausdrücklich vorgesehenen Beratungs- und Wiederansaatfällen abgegrenzt; bedingte Neubestellung wird nicht allgemein verlangt.',
    a('Blühfläche befahren, bearbeiten oder nutzen','prohibited',scope='Grundsatz ab Aussaat; ausdrücklich abgestimmte Strukturaufwertung und erforderliche Wiederansaat bleiben ausgenommen',temporal={'start_event':'Aussaat','end_event':'Ende des Verpflichtungszeitraums'}),
    a('Strukturaufwertung mit Wildlebensraumberatung abstimmen',scope='Vor förderunschädlicher Aufwertung; zuständiges AELF'),
    c('Geeigneter Bestand im Aussaatjahr',False),
    a('AELF über gescheiterte Bestandesetablierung informieren',scope='Falls kein geeigneter Bestand im Aussaatjahr gelingt'),
    a('Fläche neu bestellen',scope='Falls kein geeigneter Bestand im Aussaatjahr gelingt',temporal={'year_offset':1,'within':'Spätestens im Frühjahr des Folgejahres'}),rules=[if_(node(2),all_(3,4))])
no([130,197], 'Erläuterung der behördlichen EMZ-Berechnung anhand der Antrags- oder Kontrollfläche; kein eigenständiger EMZ-Mindestwert.')
put(131, 'Nach- oder Neuansaat ist als problembezogene, vorher abzustimmende Erlaubnis erfasst.',
    a('Nach- oder neu ansäen','permitted',scope='Zur Vermeidung starker Verunkrautung oder bei Problemunkräutern; in Absprache mit der örtlichen Wildlebensraumberatung'))
eligible([133,143,572],['NC 560'])
put([134,232,570], 'Die Nutzung als Acker in beiden unmittelbar vorangehenden Jahren ist eine eindeutige Vornutzungsbedingung.',
    f('duration','Vornutzung als Acker','gte',2,unit='year',dimension='duration',modality='condition',scope='Hauptnutzung als Acker in beiden unmittelbar vorhergehenden Jahren',temporal={'relative_to':'erstes Verpflichtungsjahr','direction':'before'}))
put(135, 'Die zulässigen wassersensiblen Gebietskategorien werden als Alternativen erfasst; hier sind Wasserschutzgebiete ohne Zonenausschluss genannt.',
    c('Zulässige Gebietskulisse',['Wasserschutzgebiete','Projektgebiete boden:ständig','Überschwemmungsgebiete','Hochwassergefährdung','Rote oder gelbe Gebiete nach AVDüV','WRRL-Zielerreichung nach 2027','WRRL-Zielerreichung voraussichtlich bis 2027'],scope='Mindestens eine genannte Kulisse erforderlich'))
put([136,179], 'Hauptnutzung als Wiese, Weide oder Mähweide ist ab dem ersten und während aller Verpflichtungsjahre verlangt.',
    c('Erforderliche Hauptnutzung',['Wiese','Weide','Mähweide'],modality='obligation',temporal={'start_event':'Erstes Verpflichtungsjahr','end_event':'Ende des Verpflichtungszeitraums'}))
put(137, 'Das Bodenbearbeitungsverbot gilt bedingt bei Grünlanderneuerung ab dem zweiten Verpflichtungsjahr.',
    a('Wendende oder lockernde Bodenbearbeitung durchführen','prohibited',scope='Bei Grünlanderneuerung ab dem zweiten Verpflichtungsjahr'))
put([140,144], 'Es ist eine von zwei ausdrücklich benannten Naturschutzkulissen erforderlich; die Kartierungsjahreszahl ist kein Termin.',
    c('Erforderliche Gebietskulisse',['Feldvogelkulisse Kiebitz (LfU 2020)','Wiesenbrüterkulisse']))
put(141, 'Digitalisierung, Brachecodierung und Verbot der Kombination mit anderen Brachen sind eigenständige klare Vorgaben.',
    a('Inseln digitalisieren'),a('Inseln als Brache codieren'),a('Inseln mit anderen Brachen kombinieren','prohibited',scope='Auch Konditionalitätsbrachen und geförderte Brachen'))
put(145, 'Die Aussetzung gilt ausschließlich in Jahren ohne Mais als Hauptfrucht und ist keine allgemeine Befreiung.',
    c('Hauptfrucht Mais im betroffenen Jahr',False),c('Förderverpflichtungen und sonstige Auflagen','Im betreffenden Jahr ausgesetzt',modality='consequence'),rules=[if_(node(0),node(1))])
put(147, 'Herbizidverzicht ist für die einbezogenen Hopfenflächen ausdrücklich Fördergegenstand.',a('Herbizide einsetzen','prohibited',scope='Hopfenflächen NC 856 im Verpflichtungsumfang; Herbizide nach BVL-Liste'))
put(149, 'Herbizidverzicht ist für die einbezogenen Rebflächen ausdrücklich Fördergegenstand.',a('Herbizide einsetzen','prohibited',scope='Rebflächen NC 843, 845, 848 im Verpflichtungsumfang; Herbizide nach BVL-Liste'))
put(151, 'Die LWG-Kartierung begrenzt grundsätzlich die räumliche Förderfähigkeit; das einschränkende „grundsätzlich“ bleibt erhalten.',
    c('Grundsätzliche Lage der Rebflächen','Innerhalb der LWG-Kartierung der Steil- und Terrassenlagen',scope='Grundsätzliche Lagevoraussetzung; kein aus dem Text ableitbarer konkreter Ausnahmefall'))
eligible(152,['Bestockte Rebflächen in Steil- und Terrassenlagen'],scope='NC 843; erschwerte Bewirtschaftung aufgrund Hangneigung oder Stützmauern')
put(153, 'Die Beantragung des konkret genannten Weinbauprogramms ist während der Verpflichtung ausgeschlossen.',
    a('Weinbauprogramm Teil A zur Umstrukturierung und Sortenumstellung beantragen','prohibited',temporal={'anchor':'commitment_period'}))
no(155, 'Die Arbeitserschwernisstufe der Weinbaukartierung bestimmt den Fördersatz; kein zusätzlicher numerischer Hanggrenzwert wird genannt.')
no([156,158], 'Reiner Auskunfts- und Merkblattverweis zur extensiven Teichwirtschaft ohne ausformulierte zusätzliche Auflage.')
base(159,['K76'],reason='Die Kombination mit K76 ist ausdrücklich notwendig; die knappe Zeile wird als Abhängigkeit der zugehörigen Maßnahme erhalten.')
base(160,['K76'],scope='Zuwendung für K77 setzt eine laufende Maßnahme K76 voraus',reason='K77 verlangt ausdrücklich eine laufende K76-Maßnahme; dies ist eine Förderabhängigkeit und keine Prämienhöhe.')
put(162, 'Fördergegenstand ist die erschwerte Bewirtschaftung landwirtschaftlicher Fläche unter bestehenden oder neuen Streuobstbäumen.',
    c('Förderfähiger Flächenbezug','Landwirtschaftlich genutzte Fläche unter bestehenden oder neu gepflanzten Streuobstbäumen'))
put(163, 'Die abschließende LfL-Liste ist eine echte kategoriale Beschränkung förderfähiger Baumarten. Taxonomische Kategorien und Unterarten werden nicht zu Mengen oder Pflanzpflichten.',
    c('Förderfähige Baumarten',['Kultur-Apfel','Birne','Pflaume mit den aufgelisteten Unterarten','Kulturformen der Süß-Kirsche und Sauer-Kirsche','Walnuss','Quitte','Vogel-Kirsche','Eberesche','Speierling','Elsbeere','Holz-Apfel','Wild-Birne','Esskastanie','Maulbeere'],scope='Abschließende LfL-Liste; botanische Arten und Pflaumen-Unterarten gemäß Quelltabelle'))
no(164, 'Begriffsdefinition verschiedener räumlicher Streuobstformen; keine selbstständige Pflanz- oder Pflegepflicht.')
put(165, 'Streuobstbäume innerhalb der zwei ausdrücklich genannten Landschaftselemente sind von der Förderung ausgeschlossen.',
    c('Nicht förderfähiger Baumstandort',['Landschaftselement Hecke','Landschaftselement Feldgehölz'],modality='definition'))
put(166, 'Die ausdrücklich ausgeschlossenen NC werden als Kennungsliste für Baumstandorte erfasst; daraus werden keine numerischen Anforderungen.',
    c('Nicht förderfähige Nutzungsarten für Streuobstbäume',['NC 545','NC 546','NC 564','NC 567','NC 583','NC 591','NC 592','NC 825','NC 826','NC 833','NC 834','NC 835','NC 838','NC 841','NC 844','NC 920','NC 930','NC 940','NC 958','NC 983','NC 990','NC 994','NC 996'],modality='definition'))
put(167, 'Der Förderausschluss betrifft digitalisierte Agroforstgehölzstreifen sowohl bei I84-Bindung als auch späterer ÖR3-Digitalisierung.',
    c('Nicht förderfähiger Baumstandort','Digitalisierter Agroforstgehölzstreifen',modality='definition',scope='Während I84-Zweckbindung und bei späterer Digitalisierung für Ökoregelung 3'))
put(168, 'Der lokale PDF-Volltext auf Seite 73 ergänzt den fehlenden Vorspann „Fördervoraussetzung ist die Anlage von Struktur- und“. Dadurch ist die vorher fehlende I88-Anlagevoraussetzung eindeutig; die Quellspanne bleibt am unveränderten Originaltext.',
    a('Struktur- und Landschaftselement im Rahmen von I88 anlegen',modality='condition',scope='Voraussetzung für K88; I88-Förderung durch die Ländliche Entwicklung',confidence='medium'))
put(169, 'Der ALE-Bewilligungsbescheid zu I88 ist bis zum Ende des Antragszeitraums vorzulegen; ein kalendarischer Tag wird nicht ergänzt.',
    a('ALE-Bewilligungsbescheid für I88 vorlegen',temporal={'end_event':'Ende des Antragszeitraums'}))
put(170, 'Das angelegte Element muss digitalisiert und ab diesem Zeitpunkt im FNN angegeben werden.',
    a('Struktur- oder Landschaftselement digitalisieren'),a('Struktur- oder Landschaftselement im FNN angeben',temporal={'start_event':'Digitalisierung des Elements'}))
put(171, 'Die Förderfähigkeit ist an ein neu angelegtes, beseitigungsverbotenes Konditionalitäts-Landschaftselement auf zuvor landwirtschaftlich genutzter Fläche gebunden.',
    c('Förderfähiges Landschaftselement','Neu angelegtes Kondi-LE nach § 23 Abs. 1 GAPKondV',scope='Bereitstellung landwirtschaftlich genutzter Fläche; Element unterliegt dem gesetzlichen Beseitigungsverbot'),
    c('Förderflächenumfang','Tatsächlicher Umfang des neu angelegten Elements',modality='definition'))
put(172, 'Das einzelne neue Landschaftselement darf K88 nur einmal durchlaufen; die Einmaligkeit wird korrekt auf das Element bezogen.',
    f('frequency','Teilnahme des neuen Landschaftselements an K88','lte',1,unit='event',dimension='frequency',modality='condition'))
put(175, 'Der sachliche Flächenbezug ist eindeutig; die angehängte Überschrift zum Moorbauernprogramm wird nicht als Bedingung übernommen. Nicht genannte Größenkategorien bleiben unbeziffert.',
    c('Förderfähige Feldstücke','Feldstücke mit förderfähiger und landwirtschaftlich nutzbarer Fläche',scope='In den einbezogenen Größenkategorien; konkrete Kategorien werden hier nicht beziffert'))
put([176,237], 'Die Lage in der Moor- beziehungsweise Moorbodenkulisse ist eine ausdrückliche räumliche Teilnahmevoraussetzung.',c('Erforderliche Gebietskulisse','Moore / Moorbodenkulisse'))
put([177,238], 'In beiden unmittelbar vorhergehenden Jahren sind Acker oder die benannten Grünland-/Ackerfuttereinsaaten als Hauptnutzung zulässig.',
    f('duration','Zulässige Vornutzung','gte',2,unit='year',dimension='duration',modality='condition',scope='Acker oder Grünlandeinsaat/Ackerfutter NC 441–443 in beiden Vorjahren',temporal={'relative_to':'erstes Verpflichtungsjahr','direction':'before'}))
put([178,182,239], 'Eigentumsnachweis und Zustimmung des Eigentümers sind ausdrücklich alternative vorzulegende Berechtigungsnachweise.',
    a('Berechtigungsnachweis für die Fläche vorlegen'),c('Zulässiger Berechtigungsnachweis',['Eigentumsnachweis','Einverständniserklärung des Flächeneigentümers']),rules=[require(all_(0,1))])
put(180, 'Die Rückumwandlung zu Acker ist ausdrücklich auch nach dem Verpflichtungsende ausgeschlossen.',
    a('Dauergrünland in Acker rückumwandeln','prohibited',temporal={'start_event':'Ende des Verpflichtungszeitraums'}))
put(181, 'Die Einbeziehung ist je Fläche auf eine Teilnahme begrenzt.',f('frequency','Maßnahmenteilnahme je Fläche','lte',1,unit='event',dimension='frequency',modality='condition'))
eligible(184,['NC 451','NC 452','NC 453'])
put(185, 'Der Verzicht betrifft konkret Mais, Zuckerrüben, Kartoffeln und Ackergras; die NC-Liste dient nur zur Identifizierung.',
    a('Mais, Zuckerrüben, Kartoffeln oder Ackergras anbauen','prohibited',scope='Einbezogene Ackerflächen; NC 171, 411, 412, 424, 601–603, 912, 921, 922'))
put(186, 'Das mechanische/thermische Unkrautverbot hat eine ausdrückliche behördliche Ausnahme nur für Einzelpflanzen.',
    a('Mechanische oder thermische Unkrautbekämpfung durchführen','prohibited',scope='Ausgenommen Einzelpflanzenbekämpfung nach Zustimmung der uNB'),
    a('Einzelpflanzen mechanisch oder thermisch bekämpfen','permitted',scope='Nur nach Zustimmung der uNB'))
put([187,603], 'Die Untersaat ist ausdrücklich ausgeschlossen.',a('Untersaat anlegen','prohibited'))
put(188, 'Mindestens zwei Getreide-Winterungen innerhalb der Verpflichtung sind ausdrücklich verlangt; die Zahl ist eine echte Anbauanforderung.',
    f('frequency','Anbau von Winterungen (Getreide)','gte',2,unit='event',dimension='frequency',temporal={'anchor':'commitment_period'}))
put(189, 'Die Herbsteinsaat im letzten Jahr ist nur bei ausbleibender unmittelbar anschließender fünfjähriger Verpflichtung erlaubt; die Fünfjahreszahl ist keine zusätzliche neue Mindestdauer.',
    a('Folgende Winterung im Herbst einsäen','permitted',scope='Nur im letzten Verpflichtungsjahr und wenn unmittelbar danach keine weitere fünfjährige Verpflichtung eingegangen wird'))
put([190,605], 'Der Nutzungscode der stillgelegten AUM-Ackerfläche ist ausdrücklich ausgeschlossen; die Kennnummer 560 wird nicht als Menge interpretiert.',
    c('Unzulässige Nutzungsart','Stillgelegte Ackerfläche im Rahmen von AUM (NC 560)',modality='definition'))
no_combo([191,198],'ÖR 1a, ÖR 1b oder ÖR 6',sanction=True,scope='Betroffene VNP-Ackerfläche')
put(192, 'Die Anerkennung als nichtproduktive GLÖZ8-Fläche ist ausdrücklich im Brachejahr ausgeschlossen.',
    a('Fläche als nichtproduktive GLÖZ8-Fläche anrechnen','prohibited',scope='Im Brachejahr'))
put([193,199], 'Auf GLÖZ8 angerechnete Landschaftselemente werden von der Maßnahmenfläche abgezogen; es ist keine zusätzliche Bewirtschaftungsquote.',
    c('Berechnung der Maßnahmenfläche','Abzug der für GLÖZ8 angerechneten Landschaftselemente',modality='definition'))
put(194, 'Acker-Hauptnutzung im unmittelbar vorhergehenden Jahr ist eine eindeutige Vornutzungsbedingung.',
    c('Vornutzung','Ackerfläche',temporal={'year_offset':-1,'relative_to':'erstes Verpflichtungsjahr'}))
put(195, 'Brachlegung und anschließende Selbstbegrünung sind beide verlangt; es wird keine Ansaatpflicht erfunden.',a('Ackerfläche brachlegen'),a('Selbstbegrünung zulassen',temporal={'relative_to':'Brachlegung','direction':'after'}),rules=[require(all_(0,1))])
eligible(196,['NC 560','NC 583'])
put([200,203], 'Die Schwefeldüngung ist eine eng begrenzte Erlaubnis: bestimmte Futterleguminosen, nachgewiesener Bedarf und Öko-Zulassung des Ergänzungsdüngers müssen zusammen vorliegen.',
    a('Mit mineralischem Ergänzungsdünger Schwefel düngen','permitted',scope='Nur bei Kleegras/kleinkörnigen Leguminosen NC 421–423, 425, 430; nachgewiesener Bedarf zur Mangelvorbeugung; Dünger im ökologischen Landbau zugelassen'))

# 201–310: VNP combination conditions and mowing/weiding techniques.
base([201,204,206,209,211,215,220,229,622,624],['G11'])
put([202,205], 'Die Zahlung ist im Brachejahr und bei den genannten Futterleguminosen-NC ausgeschlossen; dies wird als Förderfolge, nicht als Anbauverbot erfasst.',
    c('Auszahlung','Ausgeschlossen',modality='consequence',scope='Im Brachejahr, etwa NC 591, sowie bei NC 421–423, 425, 430'))
put([207,228], 'Der Zahlungsausschluss gilt allein für das Brachejahr und ist keine allgemeine Pflicht zur Produktion.',c('Auszahlung','Im Brachejahr ausgeschlossen',modality='consequence'))
no_combo(208,'Zusatzleistung Q24 Lerchenfenster')
base([210,212],['G/D21','G/D/E22','G/D/E23','G/D/E19','G/E24','G/E25','G/D26','G/D30'],only=False,scope='Gegebenenfalls zusätzlich G18/G20')
put(213, 'Die Q05-Prämie entfällt ausschließlich in Jahren ohne Stoppelbrache; dies ist eine bedingte Zahlungsaussage.',c('Auszahlung für Q05','Ausgeschlossen',modality='consequence',scope='In Jahren ohne Stoppelbrache'))
eligible(214,['Getreide','Körnerleguminosen','Ölsaaten'],label='Förderfähige Stoppelfrucht',scope='NC 112–157, 210–292, 330, 311–393; auch Hauptnutzung GPS')
base([216,217],['G12','G13'])
put([218,221,225,257], 'Die Streuobstbestände sind durch angepasste Flächennutzung zu erhalten; die konkrete Pflegetechnik wird nicht vorgegeben.',a('Streuobstbestände durch angepasste Flächennutzung erhalten'))
put([219,222,226,258], 'Die VNP-Förderung bereits pflanzgeförderter Streuobstbäume ist grundsätzlich auch während der Zweckbindung zulässig, bleibt aber an fachliche Flächeneignung gebunden.',
    a('Bereits pflanzgeförderte Streuobstbäume im VNP fördern','permitted',scope='Pflanzförderung nach Landschaftspflege-/Naturparkrichtlinien; auch während dortiger Zweckbindungsfrist; nur bei Erfüllung der fachlichen VNP-Flächenvoraussetzungen'))
put(223, 'Q07 ist in den Wiesenlebensräumen B, D und F mit den genannten Grundleistungen kombinierbar; im Lebensraum F ist diese Kombination ausdrücklich verpflichtend.',
    c('Zulässige Wiesenlebensräume',['B','D','F']),
    c('Kombinierbare Grundleistungen',['G/D21','G/D/E22','G/D/E23','G/D/E19','G/E24','G/E25','G/D26','G27','G/D30'],scope='Q07; gegebenenfalls in Verbindung mit G18/G20'),
    c('Wiesenlebensraum','F'),a('Q07 mit einer Grundleistung kombinieren',scope='Im Wiesenlebensraum F verpflichtend'),rules=[if_(node(2),node(3))])
heading(224, 'Abgetrennter Schluss der bereits vollständig in req-dc6e7a34d37719cd erfassten NC-Liste zur G28-Einzelleistung. Annotation a-bb554b861c9bbde1 bestätigt diesen Bezug; als eigene Q07-Anforderung zu entfernen, nicht als neue Q07-Nutzungsbedingung zu strukturieren.')
base(227,['G/D31','G/D33'])
put(230, 'Der Zahlungsausschluss hängt ausdrücklich vom Fehlen der Lerchenfenster im jeweiligen Jahr ab.',c('Auszahlung','Ausgeschlossen',modality='consequence',scope='In Jahren ohne Lerchenfenster'))
put(231, 'G11 ist erforderliche Grundleistung und Q01 zugleich ausdrücklich unzulässige Zusatzkombination.',
    c('Erforderliche kombinierte Grundleistung','G11'),a('Mit Zusatzleistung Q01 kombinieren','prohibited'),rules=[require(all_(0,1))])
put(233, 'Die Unterbrechung der Dauergrünlandfrist ist eine Rechtsstatusfolge der Maßnahme, keine zusätzliche fünfjährige Bewirtschaftungspflicht.',
    c('Dauergrünlandentstehung','Frist unterbrochen',modality='consequence',temporal={'anchor':'commitment_period'}))
base(234,['G19','G21','G22','G23','G24','G25','G26','G27'])
no_combo([235,242,245,309,314,318,349,356],'ÖR 1d',sanction=True,scope='Betroffene VNP-Fläche')
eligible(236,['NC 441','NC 442','NC 443'])
put(240, 'Die G18-Flächen erhalten ab dem ersten Verpflichtungsjahr Dauergrünlandstatus; förderfähige Nutzungsarten werden als Codes, nicht Zahlen erfasst.',
    c('Status der G18-Flächen','Dauergrünland',modality='consequence',temporal={'start_event':'Erstes Verpflichtungsjahr'}),
    c('Förderfähige Nutzungsarten',['NC 451','NC 452','NC 453','NC 454','NC 458','NC 958','NC 592']))
base(241,['G/D21','G/D/E22','G/D/E23','G/D/E19','G/E24','G/E25','G/D26','G27'],only=False)
put([243,639], 'Die Fläche ist ausdrücklich brachzulegen; kein über den Text hinausgehendes Nutzungsdetail wird ergänzt.',a('Fläche brachlegen'))
no_combo(244,'anderen Leistungen',scope='Grundleistung G29')
eligible(246,['NC 567','NC 583','NC 592'])
put(247, 'Für G30/D30 sind die drei ausdrücklich genannten Zusatzleistungen als zulässige Kombinationen erfasst.',
    c('Kombinierbare Zusatzleistungen',['Q03','Q04','Q07'],modality='permission',scope='Grundleistung G30/D30'))
eligible(248,['NC 451','NC 452'])
no_combo(249,'ÖR 1d oder ÖR 5',sanction=True,scope='Betroffene VNP-Fläche')
base([250,254,256],['G/D21','G/D/E22','G/D/E23','G/D/E19','G/D26'],scope='Auch in Verbindung mit G18/G20')
put(251, 'Beweidung ist die konkrete Handlung. Der Verweis auf Zufütterungsregeln von G/D31 beziehungsweise G/D33 wird als Kontext erhalten, ohne eine nicht ausgeschriebene Futtermittelgrenze zu behaupten.',
    a('Beweiden',scope='Zufütterungsregelung analog G/D31 beziehungsweise G/D33; Einzelvorgaben im Bezugstext'))
ambiguous(252, 'Der Text erlaubt Q07 für Lebensraum A und untersagt im selben Satz in A andere Kombinationen außer G18/G20. Diese überlappenden Aussagen lassen den Umfang der Q07-Ausnahme nicht eindeutig erkennen.')
eligible(253,['NC 441','NC 442','NC 443','NC 451','NC 452','NC 453','NC 454','NC 822','NC 958','NC 592'])
put(255, 'Art, Menge und Ausbringung richten sich im ersten Jahr nach der konkreten uNB-Vereinbarung; keine nicht genannte Düngermenge wird ergänzt und keine Düngung an sich verlangt.',
    a('uNB-Vereinbarung zu Düngemitteln einhalten',scope='Art, Menge und Ausbringung im ersten Verpflichtungsjahr'))
put(259, 'G28 ist hier als Einzelleistung im Lebensraum F ohne andere Grund- oder Zusatzleistungen zulässig; die ausdrücklich genannten NC werden erhalten.',
    c('Zulässige Durchführung','G28 als Einzelleistung im Wiesenlebensraum F'),
    a('G28 mit Grund- oder Zusatzleistungen kombinieren','prohibited',scope='Diese Einzelleistungsvariante im Lebensraum F'),
    c('Förderfähige Nutzungsarten',['NC 441','NC 442','NC 451','NC 452','NC 454','NC 458','NC 592','NC 822','NC 958']))
put(260, 'Die Verwendung des Messermähwerks steht im lokalen PDF unter Förderverpflichtungen und ist eine konkrete technische Handlung.',a('Messermähwerk verwenden'))
base([261,266,270,274,285,298,302],['G/D21','G/D/E22','G/D/E23','G/D/E19','G/E24','G/E25','G/D26'],only=False,scope='Gegebenenfalls zusätzlich G18/G20')
put([262,267,271], 'Jeder Schnitt muss die vorgegebene Technik verwenden; Aufbereiter sind zusätzlich ausdrücklich verboten.',
    a('Vorgegebene Technik bei sämtlichen Schnitten verwenden'),a('Mähgutaufbereiter verwenden','prohibited'))
put(263, 'Q09 ist ausdrücklich als zusätzliche Kombinationsmöglichkeit benannt.',c('Zusätzlich kombinierbare Leistung','Q09 Spezialmaschinen',modality='permission'))
put(264, 'Eine Grundleistung ist ausdrücklich notwendig; die konkrete Auswahlliste ist im Text nur verwiesen und wird nicht erfunden.',
    a('Mit einer zulässigen Grundleistung kombinieren',modality='condition',scope='Zulässige Grundleistung gemäß Einzelangaben bzw. Kombinationstabelle Anlage 12'))
put(265, 'Zur Mahd ist eine anerkannte Spezialmaschine ausdrücklich vorgeschrieben.',a('Anerkannte Spezialmaschine zur Mahd verwenden'))
put(268, 'Die Verwendung von Motormähern steht unter Förderverpflichtungen und ist eine echte Tätigkeitsvorgabe.',a('Motormäher verwenden'))
eligible(269,['Handgeführte, selbstfahrende Einachsmäher mit Mähbalken'],label='Förderfähige Mähtechnik')
put(272, 'Lokale PDF-Prüfung bestätigt „Handmahd.“ als Förderverpflichtung im Q11-Abschnitt, nicht bloß als Maßnahmenüberschrift.',a('Von Hand mähen'))
eligible(273,['Handgeführte Sensen','Handgeführte Motorsensen'],label='Förderfähige Mähtechnik')
put(276, 'Für die Mähgutbergung ist ausdrücklich ein anerkanntes Gerät oder Verfahren einzusetzen.',a('Anerkanntes Gerät oder Verfahren zur Mähgutbergung einsetzen'))
put(277, 'Förderfähigkeit ist an erschwerte Standorte und Abstimmung der Bergungstechnik mit der uNB gebunden.',
    c('Förderfähige Bergungstechnik','Maschinen oder Verfahren für schwierig zu bewirtschaftende Standorte',scope='In Abstimmung mit der uNB; etwa nasse/wenig tragfähige Böden oder Hanglagen'))
no(278, 'Nicht abschließende Beispiele möglicherweise anerkennbarer Bergungsverfahren auf feuchten Flächen; Anerkennung ist nicht automatisch erteilt, daher keine verbindliche Technikliste.')
no(279, 'Nicht abschließende Beispiele möglicherweise anerkennbarer Bergungsverfahren auf trockenen Flächen mit behördlichem Rücksprachevorbehalt; keine eigenständige Anwendungspflicht.')
put(280, 'Standardtechnik und Laubbläser sind ausdrücklich nicht förderfähig; daraus wird kein generelles Nutzungsverbot im Betrieb gemacht.',
    c('Nicht förderfähige Bergungstechnik',['Standardschlepper einschließlich Allrad','Ladewagen','Ballenpresse','Laubbläser'],modality='definition'))
put([281,284], 'Die vorgegebene Bergungs-/Rechentechnik ist nach jedem Schnitt anzuwenden; Bezug ist jede tatsächliche Schnittnutzung.',
    a('Vorgegebene Technik nach jedem Schnitt anwenden',temporal={'relative_to':'Jeder Schnitt','direction':'after'}))
base(282,['G/D21','G/D/E22','G/D/E23','G/D/E19','G/E24','G/E25','G/D26'],only=False,scope='Gegebenenfalls zusätzlich G18')
put(283, 'Lokale PDF-Prüfung bestätigt Zusammenrechen per Hand als Förderverpflichtung von Q12.',a('Mähgut per Hand zusammenrechen'))
put(286, 'Mahd und Abfuhr des Mähguts sind ausdrücklich gemeinsam verlangt.',a('Mähen'),a('Mähgut abfahren'),rules=[require(all_(0,1))])
put([287,350,357], 'Mähgutaufbereiter sind ausdrücklich verboten.',a('Mähgutaufbereiter verwenden','prohibited'))
put(288, 'Die Pflicht zur speziellen Mähtechnik beim Zusatzschnitt entsteht nur bei einer bestehenden Kombination mit Q08–Q11.',
    c('Grundleistung mit spezieller Mähtechnik kombiniert','Q08, Q09, Q10 oder Q11'),
    a('Spezielle Mähtechnik auch beim Zusatzschnitt verwenden',scope='Bei Kombination der Grundleistung mit Q08–Q11'),rules=[if_(node(0),node(1))])
base([289,300,304],['G/D21','G/D/E22','G/D/E23','G/D/E19','G/E24','G/E25'],only=False,scope='Gegebenenfalls zusätzlich G18/G20')
put(290, 'Altgrasstreifen/-flächen müssen überjährig erhalten bleiben; eine aus dem Text nicht ableitbare Tageszahl wird nicht ergänzt.',
    a('Altgrasstreifen und Altgrasflächen überjährig erhalten',temporal={'wraps_year':True}))
base(291,['G/D21','G/D22','G/D23','G/D19','G24','G25'],only=False,scope='Gegebenenfalls zusätzlich G18/G20')
base(292,['E22','E23','E19','E24','E25'],only=False,scope='Gegebenenfalls zusätzlich G18')
put(293, 'Die Einstufung durch die uNB ist eine ausdrückliche Fördervoraussetzung, keine selbst vorgenommene Geländeklassifikation.',
    c('Erforderliche uNB-Einstufung',['Feuchtwiese','Nasswiese','Streuwiese']))
base(294,['G/D21','G/D/E22','G/D/E23','G/D/E19','G/E24','G/E25','G/D26'],scope='Nur Wiesenlebensräume C/E oder im Rahmen weitergehender Naturschutzmaßnahmen vernässte Flächen; gegebenenfalls G18/G20')
put(295, 'EMZ größer oder gleich 4000 steht ausdrücklich unter Fördervoraussetzung und ist eine belastbare numerische Grenze.',
    n('Ertragsmesszahl (EMZ)','gte',4000,'EMZ','soil_quality',modality='condition',quote='Ertragsmesszahl (EMZ) größer/gleich 4000.'))
put(296, 'Die zulässigen Grundleistungen unterscheiden sich ausdrücklich zwischen Wiesenlebensraum B und allen anderen Wiesenlebensräumen.',
    c('Wiesenlebensraum B',True),c('Kombinierbare Grundleistungen',['G/D21','G/E/D22','G/D26'],modality='permission',scope='Im Wiesenlebensraum B; gegebenenfalls G18/G20'),
    c('Wiesenlebensraum B',False),c('Kombinierbare Grundleistungen',['G/D21','G/E/D22','G/E/D23','G/D26'],modality='permission',scope='In allen anderen Wiesenlebensräumen; gegebenenfalls G18/G20'),rules=[if_(node(0),node(1)),if_(node(2),node(3))])
put(297, 'Der lokale PDF-Abschnitt Q17 bestimmt den fehlenden Gegenstand: Bewirtschaftungsruhe ist in Wiesenbrüterlebensräumen bei Schnittzeitmaßnahmen verpflichtend, außer G/D26 oder Kombination R03.',
    a('Bewirtschaftungsruhe vereinbaren',scope='Q17; Wiesenbrüterlebensräume A sowie teilweise C/E, bei Schnittzeitpunktmaßnahmen; ausgenommen G/D26 und Kombination mit R03',confidence='medium'))
put(299, 'Der lokale PDF-Abschnitt Q27 bestimmt den fehlenden Gegenstand: Bewirtschaftungsruhe ist in Wiesenbrüterlebensräumen bei Schnittzeitmaßnahmen verpflichtend, außer G/D26 oder Kombination R03.',
    a('Bewirtschaftungsruhe vereinbaren',scope='Q27; Wiesenbrüterlebensräume A sowie teilweise C/E, bei Schnittzeitpunktmaßnahmen; ausgenommen G/D26 und Kombination mit R03',confidence='medium'))
put(301, 'Die Vorweide ist ausdrücklich verboten; keine unbelegte allgemeine Beweidungssperre wird daraus abgeleitet.',a('Vorweide durchführen','prohibited'))
no_combo(303,'Q17 oder Q27')
base(305,['G/D21','G/D22','G/D23','G/D19','G24','G25','G/D26'],only=False,scope='Gegebenenfalls zusätzlich G18/G20')
put(306, 'Die Beweidung wird auf konkret benannte Tierartengruppen bezogen; die Tiere werden als Alternativen und nicht als Stückzahlen modelliert.',
    a('Mit zulässigen Tierarten beweiden'),c('Zulässige Weidetiere',['Schafe','Rinder einschließlich Wasserbüffel','Pferde einschließlich Esel','Kamelartige']),rules=[require(all_(0,1))])
put([307,312,316], 'Andere Tierarten dürfen nur in geringer Anzahl oder untergeordneter Bedeutung mitgeführt werden; keine aus dem Text nicht ableitbare Zahlenobergrenze.',
    a('Andere Tierarten mitführen','permitted',scope='Nur in geringer Anzahl beziehungsweise untergeordneter Bedeutung'))
eligible([308,317],['NC 442','NC 443','NC 452–454','NC 460','NC 958'])
put(310, 'Die Lage in der spezifischen Naturschutzkulisse für Almen/Alpen ist eine klare Gebietsvoraussetzung.',c('Erforderliche Gebietskulisse','Spezielle naturschutzfachliche Gebietskulisse für Almen/Alpen'))

# 311–400: ponds, investment beneficiaries, applications and cost definitions.
put(311, 'Beweidung durch Rinder auf Almen/Alpen ist die ausdrücklich geforderte Nutzung.',a('Almen/Alpen mit Rindern beweiden'))
eligible(313,['NC 455','NC 958'])
put(315, 'Beweidung durch Ziegen ist die ausdrücklich geforderte Nutzung.',a('Mit Ziegen beweiden'))
put(319, 'Das Mitführen von Ziegen steht als konkrete Förderverpflichtung; eine Mindestanzahl ist hier nicht angegeben.',a('Ziegen bei der Beweidung mitführen'))
base(320,['G31','D31'])
put(321, 'Die Einstufung erschwerter Beweidung liegt ausdrücklich bei der zuständigen uNB; kein eigener Erschwerniswert wird ergänzt.',
    c('Feststellung erschwerter Beweidung','Einstufung durch die zuständige uNB',modality='definition'))
base(322,['G31','D31','G33','D33'])
put(323, 'Die Nutzung unerschlossener Almen/Alpen wird konkret verlangt; es wird keine fiktive Entfernung zur Erschließung ergänzt.',a('Unerschlossene Almen/Alpen bewirtschaften'))
base(324,['G32','D32'])
put(325, 'Fischbesatz ist nur im naturschutzfachlich sinnvollen Umfang erlaubt; der Text nennt keine Stück- oder Gewichtsobergrenze.',a('Fische besetzen','permitted',scope='Nur soweit zur Erreichung der Naturschutzziele sinnvoll'))
put(326, 'Die Verlandungszone bleibt erhaltungspflichtig. Nur Schwimmblatt- und Submersvegetation sind im vereinbarten Q20-Sömmerungsjahr ausgenommen.',
    a('Verlandungszone erhalten'),a('Schwimmblatt- und Submersvegetation erhalten',scope='Ausgenommen im Jahr der Sömmerung bei vereinbarter Zusatzleistung Q20'))
put([327,337], 'Vorherige uNB-Zustimmung ist nur für Freiwasserkalkung vorgesehen; Kalkung des abgelassenen Bodens und der Verlandung bleibt ausdrücklich verboten.',
    a('Vorherige uNB-Zustimmung zur Freiwasserkalkung einholen',scope='Vor beabsichtigter Kalkung auf die Freiwasserfläche'),
    a('Abgelassenen Teichboden oder Verlandungsbereiche kalken','prohibited'))
put(328, 'Die benannten Eingriffe dürfen nur nach vorheriger uNB-Zustimmung erfolgen; keine dieser Tätigkeiten wird als generell erforderlich dargestellt.',
    a('Vorherige uNB-Zustimmung für Teicheingriffe einholen',scope='Bei Grabungen, Baggerungen, Entschlammung, Entlandung, Teichüberspannung oder Mahd von Wasserpflanzen'))
put(329, 'Besatzvorgaben werden ausdrücklich von der uNB festgelegt; naturschutzfachlich sinnvolle Varianten bleiben möglich und es werden keine Zahlen erfunden.',
    c('Festlegung der Fischbesatzvorgaben','Durch die uNB',modality='definition',scope='Verschiedene Optionen möglich, soweit naturschutzfachlich sinnvoll'))
put(330, 'Das uNB-Bewertungsblatt ist zwingend als Anlage zum Grundantrag verlangt.',a('uNB-Bewertungsblatt dem Grundantrag beifügen'))
put(331, 'Getreide oder Leguminosen sind die einzigen ausdrücklich erlaubten Futtermittel; eine Pflicht zur Fütterung folgt daraus nicht.',
    c('Zulässige Futtermittel',['Getreide','Leguminosen'],scope='Wenn gefüttert wird'))
eligible([332,673],['Bewirtschaftete Teichflächen','Nicht bewirtschaftete Teichflächen'],scope='NC 930, 940')
put(333, 'Das Zufütterungsverbot enthält eine ausdrücklich begrenzte Ausnahme für notwendige Medikamente über Futtermittel.',
    a('Zufüttern','prohibited',scope='Ausgenommen Verabreichung notwendiger Medikamente mittels Futtermitteln'),
    a('Notwendige Medikamente über Futtermittel verabreichen','permitted'))
no(334, 'Die ausdrückliche Aussage „Keine Besatzvorgaben“ enthält keine positive Zahl oder zusätzliche Pflicht; sie wird nicht in eine unbegrenzte Erlaubnis umgedeutet.')
no(335, 'Allgemeines Arten- und Lebensraumziel ohne konkrete Tätigkeit oder messbaren Erfolgswert.')
put(336, 'Düngung, Einbringung von Stroh/Heu und Fütterung sind ausdrücklich untersagt.',
    a('Düngen','prohibited'),a('Stroh oder Heu einbringen','prohibited'),a('Füttern','prohibited'))
eligible([338,679],['Unbewirtschaftete Teichflächen'],scope='NC 940')
put(339, 'Sömmerung ist im ersten Verpflichtungsjahr ausdrücklich mit dem Zeitraum Mai bis September und höchstens der halben bespannten Teichfläche definiert.',
    a('Teich sömmern',temporal={'within':'Im ersten Verpflichtungsjahr'}),
    date('Sömmerungszeitraum','between','05-01',max_value='09-01',temporal={'within':'Im ersten Verpflichtungsjahr'},quote='01.05. – 01.09.'),
    n('Bespannter Anteil der Teichfläche','lte',50,'percent','percentage',scope='Höchstens die Hälfte der gesamten Teichfläche',temporal={'within':'01.05. bis 01.09. im ersten Verpflichtungsjahr'}),rules=[require(all_(0,1,2))])
base([340,341,342],['G41','G42','G43','G44'])
base([343,345],['G41','G43'])
put(344, 'Angelfischerei ist ausdrücklich unzulässig.',a('Angelfischerei betreiben','prohibited'))
put([346,353], 'Das Mulchverbot bezieht sich ausschließlich auf den ersten Schnitt, einschließlich NC 592.',
    a('Beim ersten Schnitt mulchen','prohibited',scope='Auch bei Nutzungscode NC 592'))
put(347, 'Der Absatz definiert den Anwendungsbereich des Erschwernisausgleichs D über bestimmte geschützte Biotoptypen; 2019 und Rechtsziffern sind keine neuen Bewirtschaftungstermine.',
    c('Flächen für Erschwernisausgleich D',['Arten- und strukturreiches Dauergrünland im Wiesenlebensraum B mit dem seit 2019 benannten Biotopschutz','Bestimmte geschützte Magerrasen und Heiden im Wiesenlebensraum D'],modality='definition',scope='Biotopschutz nach § 30 Abs. 2 BNatSchG beziehungsweise Art. 23 Abs. 1 BayNatSchG; Maßnahmen D21–D23, D19, D26, D30'))
put(348, 'Freiwillige und verpflichtende Altgrasanteile dürfen nicht gemeinsam auf derselben Fläche belassen werden.',
    a('Freiwillige und verpflichtende Altgrasstreifen/-flächen kombinieren','prohibited',scope='Auf derselben Fläche'))
no_combo(351,'Q34')
eligible(352,['NC 441','NC 442','NC 451','NC 452','NC 454','NC 455','NC 458','NC 592','NC 958'])
put(354, 'Der vereinbarte Naturschutz-Schnitttermin ist einzuhalten; Problemartenbekämpfung davor ist nur nach uNB-Zustimmung erlaubt.',
    a('Naturschutzfachlich erforderlichen Schnittzeitpunkt einhalten'),
    a('Problempflanzen vor dem Schnittzeitpunkt bekämpfen','permitted',scope='Nur nach Zustimmung der uNB; beispielsweise Neophyten'))
put(355, 'Der Erschwernisausgleich E wird bestimmten geschützten Feucht-/Streuwiesen und Magerrasen-/Heidetypen zugeordnet; kein eigenständiger Mengenwert folgt daraus.',
    c('Flächen für Erschwernisausgleich E',['Nass- und Feuchtwiesen im Lebensraum C','Streuwiesen im Lebensraum E','Bestimmte Magerrasen und Heiden im Lebensraum D'],modality='definition',scope='Geschützt nach § 30 Abs. 2 BNatSchG beziehungsweise Art. 23 Abs. 1 BayNatSchG; E19, E22–E25'))
no_combo(358,'Q14')
eligible(359,['NC 451','NC 452','NC 454','NC 455','NC 458','NC 592','NC 958'])
heading([360,412,458], 'Einleitung des folgenden Ausschlusskatalogs von Zuwendungsempfängern; die Aussage benötigt die nachfolgenden Unternehmensgruppen und ist allein keine Anforderung.')
put([361,413,461], 'Der einzeln gelesene Listenpunkt gehört zur unmittelbar vorangestellten Ausschlusseinleitung; Unternehmen in Schwierigkeiten sind die ausgeschlossene Gruppe, Rechtsziffern keine Grenzwerte.',
    c('Ausgeschlossene Antragsteller','Unternehmen in Schwierigkeiten gemäß der jeweils genannten EU-Beihilfedefinition',modality='definition',scope='Ausschlusskatalog der Zuwendungsempfänger',confidence='medium'))
put([362,414,462], 'Der Listenpunkt schließt Unternehmen mit nicht befolgter EU-Beihilfe-Rückforderungsanordnung aus; der Kontext der Ausschlusseinleitung wird erhalten.',
    c('Ausgeschlossene Antragsteller','Unternehmen, die einer einschlägigen Rückforderungsanordnung der EU-Kommission nicht nachgekommen sind',modality='definition',scope='Ausschlusskatalog der Zuwendungsempfänger',confidence='medium'))
put(363, 'Die zusätzlichen berechtigten Trägergruppen sind konkret benannt; Rechtsverweise werden nicht als Zahlenbedingungen interpretiert.',
    c('Zusätzlich berechtigte Zuwendungsempfänger',['Landschaftspflegeverbände','Träger von Naturparken gemäß BayNatSchG','Anerkannte Naturschutzvereine gemäß UmwRG']))
no(364, 'Verweist für I80 vollständig auf das Merkblatt zur Erneuerung von Hecken/Feldgehölzen; hier wird keine daraus isolierbare fachliche Einzelauflage genannt.')
no(365, 'Reine Festbetragsberechnung von 3,80 Euro je erneuertem Quadratmeter einschließlich Konzept; keine Mindestfläche oder Ausführungsfrequenz.')
heading([366,384,419,450], 'Einleitung „Der Antrag enthält folgende Angaben“ gehört als Kontext zu den folgenden Pflichtangaben und ist keine eigenständige sachliche Anforderung.')
put([367,385,406,420,451,467], 'Der einzeln geprüfte Listenpunkt nennt verpflichtende Antragsangaben: Name und Unternehmensgröße; gegebenenfalls KMU-Bezug wird im Quelltext konkretisiert.',
    a('Name und Größe des Unternehmens im Antrag angeben',scope='Pflichtangaben des Förderantrags'))
put([368,386,407,421,452,468], 'Vorhabensbeschreibung und zeitlicher Beginn/Abschluss sind ausdrücklich verlangte Antragsangaben, keine vorgegebenen Durchführungstermine.',
    a('Vorhaben einschließlich Beginn und Abschluss beschreiben',scope='Pflichtangaben des Förderantrags'))
put([369,387,408,422,453,469], 'Der Standort ist eine ausdrücklich geforderte Antragsangabe.',a('Standort des Vorhabens im Antrag angeben',scope='Pflichtangaben des Förderantrags'))
put([370,388,409,423,454], 'Der Antrag muss eine Aufstellung der zuwendungsfähigen Ausgaben enthalten; die Liste verlangt keinen bestimmten Betrag.',
    a('Zuwendungsfähige Ausgaben im Antrag aufstellen',scope='Pflichtangaben des Förderantrags'))
put([371,389,410,424,455,470], 'Art und Höhe der benötigten Beihilfe sind als Angaben verpflichtend; daraus wird kein Geldmindestwert abgeleitet.',
    a('Art und Höhe des benötigten Beihilfebetrags im Antrag angeben',scope='Pflichtangaben des Förderantrags'))
put(372, 'Die zu erneuernden Gehölze müssen im Antrag benannt sein; Bewilligung setzt ein erfolgreiches Auswahlverfahren voraus.',
    a('Zu erneuernde Hecken und Feldgehölze im Antrag angeben',scope='Gemäß jeweiligem Erneuerungskonzept'),
    a('Auswahlverfahren erfolgreich durchlaufen',modality='condition',scope='Voraussetzung für Bewilligung'))
put(373, 'Umfangsmeldung mit Zahlungsantrag bis zum auf die Erneuerungsperiode folgenden 15. März ist ausdrücklich vorgegeben; die Auszahlung hängt vom abschließend erneuerten Umfang ab.',
    a('Umfang durchgeführter Erneuerungsmaßnahmen im Zahlungsantrag melden'),
    date('Frist für die Umfangsmeldung','lte','03-15',temporal={'relative_to':'Jeweilige Erneuerungsperiode','direction':'after'},quote='15. März'),
    c('Auszahlungsgrundlage','Je Erneuerungsperiode abschließend erneuerte Hecke beziehungsweise Feldgehölz',modality='definition'))
put([374,391,425], 'Die Empfänger müssen KMU sein. Unternehmen in Schwierigkeiten und mit nicht befolgter EU-Rückforderungsanordnung sind ausdrücklich ausgeschlossen; Rechtsziffern sind keine Mengen.',
    c('Erforderliche Unternehmensgröße','Kleine und mittlere Unternehmen gemäß Anhang I der VO (EU) 2022/2472'),
    c('Ausgeschlossene Antragsteller',['Unternehmen in Schwierigkeiten nach der einschlägig genannten EU-Definition','Unternehmen mit nicht befolgter EU-Beihilfe-Rückforderungsanordnung'],modality='definition'))
no(375, 'Verweist für I82 auf das eigenständige Merkblatt Streuobstpflege; enthält keine ausformulierte zusätzliche Pflegevorgabe.')
put(376, 'Grundantragsjährige Einbeziehung in K78/B57 und eindeutige Standortdigitalisierung sind gemeinsam erforderliche Baumvoraussetzungen.',
    c('Erforderliche KULAP-Einbeziehung',['K78','B57'],scope='Im Grundantragsjahr'),a('Baumstandort eindeutig digitalisieren',modality='condition'),rules=[require(all_(0,1))])
no(377, 'Erläutert Festbetragsfinanzierung und altersabhängige Pflegepauschalen, ohne selbst eine Pflegetätigkeit oder einen Altersgrenzwert festzulegen.')
heading(378, 'Unvollständige Tarifüberschrift zur Pauschale für Erziehungsschnitt; der Doppelpunkt leitet die eigentliche Tarifangabe ein.')
heading(379, 'Unvollständige Tarifüberschrift zur Pauschale für Entwicklungspflege; keine eigenständige Pflegepflicht.')
heading(380, 'Unvollständige Tarifüberschrift zur Pauschale für Unterhaltungspflege; keine eigenständige Pflegepflicht.')
no(381, 'Beschreibt ausschließlich die behördliche Ermittlung und Überprüfung von Pauschalen durch die LWG; keine konkrete Antragstellerpflicht oder festgelegte Prüffrequenz.')
put(382, 'Ein förderfähiger Pflegeschnitt je Baum ist eine Zuschussbegrenzung für die ausdrücklich genannte Förderperiode, keine Pflicht zu genau einem Schnitt.',
    f('frequency','Förderfähige Pflegeschnitte je Streuobstbaum','lte',1,unit='cut',dimension='frequency',modality='condition',temporal={'within':'Förderperiode 2023 bis 2027'}))
put(383, 'Eindeutige Digitalisierung, KULAP-Einbeziehung und Ausschlüsse wiederholter bzw. paralleler Pflegeförderung sind explizit; die Zweckbindungsfrist wird nur als deren Geltungszeitraum geführt.',
    a('Baumstandort eindeutig digitalisieren',modality='condition'),
    c('Erforderliche KULAP-Einbeziehung',['B57','K78']),
    a('Denselben Baum innerhalb der Zweckbindung erneut beantragen','prohibited',temporal={'within':{'value':5,'unit':'year'}}),
    a('Streuobstpflege zusätzlich über LNPR fördern','prohibited',temporal={'within':{'value':5,'unit':'year'}}))
put(390, 'Zahlungsantrag nach Durchführung und höchstens zwei Teilzahlungsanträge je Grundantrag sind ausdrücklich festgelegt. Der zentral bestimmte Einreichungszeitraum bleibt relativ.',
    a('Zahlungsantrag als Verwendungsnachweis stellen',scope='Nach Durchführung des Vorhabens; im unmittelbar folgenden zentral vorgegebenen Einreichungszeitraum'),
    n('Zahlungs- oder Teilzahlungsanträge je Grundantrag','lte',2,'event','application_count',modality='condition',quote='maximal zwei (Teil-)Zahlungsanträge'))
no(392, 'Verweist für I84 auf das Merkblatt zur Einrichtung von Agroforstsystemen; keine eigenständige Geometrie- oder Pflanzauflage in diesem Absatz.')
put(393, 'Agroforstsysteme müssen bei der Anlage den Vorgaben für Ökoregelung 3 entsprechen; konkrete Maße werden aus diesem Verweis nicht ergänzt.',
    a('Agroforstsystem entsprechend Ökoregelung 3 anlegen',modality='condition'))
put(394, 'Die Kostenbasis wird ausdrücklich auf notwendige Nettoausgaben begrenzt; dies ist eine Förderdefinition und keine Investitionssumme.',
    c('Zuwendungsfähige Kostenbasis','Für die Ausführung notwendige Nettoausgaben',modality='definition'))
heading([395,439], 'Einleitung zum folgenden Katalog nicht zuwendungsfähiger Kosten; als Kontext der einzelnen Kostenpositionen zu führen.')
put([396,440], 'Eigenleistungen stehen im direkt eingeleiteten Ausschlusskatalog der Ausgaben; sie sind nicht förderfähig, aber nicht als Tätigkeit verboten.',
    c('Nicht zuwendungsfähige Ausgaben','Eigenleistungen',modality='definition',scope='Kostenkatalog der Investitionsförderung',confidence='medium'))
put([397,441], 'Genehmigungsgebühren sind ausdrücklich eine ausgeschlossene Kostenposition, keine verbotene Antragshandlung.',
    c('Nicht zuwendungsfähige Ausgaben','Gebühren für Genehmigungen',modality='definition',scope='Kostenkatalog der Investitionsförderung',confidence='medium'))
put([398,443], 'Die im Ausschlusskatalog genannte Umsatzsteuer ist eine nicht zuwendungsfähige Kostenposition; kein Steuersatz wird erfunden.',
    c('Nicht zuwendungsfähige Ausgaben','Umsatzsteuerbeträge',modality='definition',scope='Kostenkatalog der Investitionsförderung',confidence='medium'))
put([399,444], 'Preisnachlässe mindern die zuwendungsfähige Kostenbasis; sie werden als ausgeschlossene Ausgabenposition erfasst, nicht als Einkaufsverbot.',
    c('Nicht zuwendungsfähige Ausgaben','Skonto, Rabatte und sonstige Preisnachlässe',modality='definition',scope='Kostenkatalog der Investitionsförderung',confidence='medium'))
put([400,446], 'Entwicklungs- und Unterhaltungspflege sind im vorangestellten Ausgabenausschluss gemeint; die Pflegetätigkeit selbst wird nicht verboten.',
    c('Nicht zuwendungsfähige Ausgaben','Entwicklungs- und Unterhaltungspflege',modality='definition',scope='Kostenkatalog der Investitionsförderung',confidence='medium'))

# 401–470: remaining investment and summer-grazing conditions.
no(401, '65 Prozent ist der Zuschusssatz; der anschließende Doppelpunkt leitet tarifliche Höchstbeträge ein. Keine Managementquote oder Mindestfläche.')
no(402, 'Der Betrag für Kurzumtriebsplantagen ist ein tariflicher Zuwendungshöchstwert je Hektar Gehölzstreifen, keine Mindestinvestition oder Flächenschwelle.')
no(403, 'Der Betrag für Sträucher ist ein tariflicher Zuwendungshöchstwert je Hektar Gehölzstreifen, keine Anforderung an Pflanzenzahl oder Fläche.')
no(404, 'Der Betrag für Nutz-/Wertholz ist ein tariflicher Zuwendungshöchstwert je Hektar Gehölzstreifen, keine Bewirtschaftungsbedingung.')
put(405, 'Eigene Digitalisierung der Agroforststreifen ist ausdrücklich als Mittel gegen Doppelförderung verlangt.',a('Angelegte Agroforststreifen gesondert digitalisieren'))
put(411, 'Vorzeitiger Beginn ist nur nach AELF-Zustimmung vor Bewilligung möglich; reine Antragsvorbereitung zählt ausdrücklich nicht als Maßnahmenbeginn.',
    a('Vor Bewilligung mit der Maßnahme beginnen','permitted',scope='Nur mit vorheriger Zustimmung des AELF'),
    c('Maßnahmenbeginn','Vorbereitende Maßnahmen zur Antragstellung zählen nicht dazu',modality='definition'))
no(415, 'Verweist für I86 ausschließlich auf das Merkblatt Wiederaufbau von Steinmauern; keine zusätzliche bauliche Einzelvorgabe in diesem Absatz.')
put(416, 'Die Flächen-/Treppenpauschalen bleiben reine Vergütung. Der ausdrücklich notwendige Mindestförderbetrag von 500 Euro je Empfänger und Antrag ist dagegen eine tatsächliche finanzielle Bewilligungsschwelle.',
    n('Mindestförderbetrag je Empfänger und Antrag','gte',500,'EUR','funding_amount',modality='condition',quote='mindestens ein Förderbetrag von 500 Euro'))
no(417, 'Priorität des Förderwegs Flurneuordnung gegenüber dieser Steinmauerförderung; keine eindeutig isolierbare zusätzliche Durchführungspflicht oder Zahlenschwelle.')
put(418, 'Die zuständige Antrags- und Bewilligungsbehörde ist konkret benannt.',c('Antrags- und Bewilligungsbehörde','Bayerische Landesanstalt für Weinbau und Gartenbau (LWG)',modality='definition'))
no(426, 'Verweist für I88 auf das Merkblatt Anlage von Struktur- und Landschaftselementen; weitere Einzelauflagen sind hier nicht ausgeschrieben.')
heading(427, 'Zweckeinleitung für den Förderzweig Wasserrahmenrichtlinie/Boden/Wasser; das Verb und die eigentlichen Voraussetzungen stehen in den nachfolgenden Listenpunkten.')
put(428, 'Im Förderzweig Wasserrahmenrichtlinie ist eine vom zuständigen ALE eingerichtete oder geförderte Projektbegleitung erforderlich.',
    a('Fachliche Projektbegleitung sicherstellen',modality='condition',scope='Förderzweig Wasserrahmenrichtlinie; durch das zuständige ALE eingerichtet oder gefördert'))
put(429, 'Drei Voraussetzungen gelten gemeinsam für den boden:ständig-Förderzweig: Landwirtschaftsfläche, festgelegtes Projektgebiet und Entwicklung im zugehörigen Projekt.',
    c('Lage des Elements','Landwirtschaftlich genutzte oder nutzbare Fläche',scope='Förderzweig Wasserrahmenrichtlinie / boden:ständig'),
    c('Erforderliches Projektgebiet','Durch das ALE festgelegtes boden:ständig-Gebiet',scope='Förderzweig Wasserrahmenrichtlinie'),
    a('Element im Rahmen eines boden:ständig-Projekts entwickeln',modality='condition',scope='Förderzweig Wasserrahmenrichtlinie'),rules=[require(all_(0,1,2))])
heading(430, 'Zweckeinleitung für den eigenständigen Förderzweig Artenvielfalt; die nachfolgenden Listenpunkte enthalten die eigentlichen Voraussetzungen.')
put(431, 'Im Förderzweig Artenvielfalt sind Beratung und Konzept durch die Landwirtschaftsverwaltung gemeinsam erforderlich.',
    a('Fachliche Beratung durch Landwirtschaftsverwaltung einholen',modality='condition',scope='Förderzweig Artenvielfalt'),
    a('Konzept durch Landwirtschaftsverwaltung erstellen lassen',modality='condition',scope='Förderzweig Artenvielfalt'),rules=[require(all_(0,1))])
put(432, 'Im Förderzweig Artenvielfalt muss das Element auf landwirtschaftlich genutzter oder nutzbarer Fläche liegen.',
    c('Lage des Elements','Landwirtschaftlich genutzte oder nutzbare Fläche',scope='Förderzweig Artenvielfalt'))
put(433, 'Der Antragsteller muss ausdrücklich zur Durchführung berechtigt sein; Eigentum wird nicht als einzig möglicher Rechtsgrund angenommen.',a('Berechtigung zur Durchführung besitzen',modality='condition'))
put(434, 'Der Absatz beschreibt die zuwendungsfähige Kostenbasis. Fremdleistungen zur Vorbereitung/Abwicklung können zusätzlich förderfähig sein; keine Auftragspflicht wird daraus erzeugt.',
    c('Zuwendungsfähige Ausgaben',['Notwendige Ausgaben zur Maßnahmendurchführung','Von beauftragten Fachleuten erbrachte Vorbereitung und Abwicklung'],modality='definition'))
put(435, 'Der Punkt steht unter förderfähigen Fremdleistungskosten und ist keine Pflicht zur Erstellung sämtlicher aufgezählter Planunterlagen.',
    c('Zuwendungsfähige Fremdleistungen','Planzeichnungen, Erläuterungsberichte, Gutachten oder gutachtliche Stellungnahmen',modality='definition',scope='Vorbereitung des Vorhabens durch beauftragte Fachleute',confidence='medium'))
put(436, 'Der Punkt benennt zuwendungsfähige Kosten für Kostenberechnungen, Leistungsverzeichnisse und Angebote; keine zusätzliche allgemeine Vergabepflicht.',
    c('Zuwendungsfähige Fremdleistungen','Kostenberechnungen, Leistungsverzeichnisse und Einholung von Angeboten',modality='definition',scope='Vorbereitung/Abwicklung durch beauftragte Fachleute',confidence='medium'))
put(437, 'Bauleitung, Abnahme und Abrechnung sind hier förderfähige professionelle Leistungen, keine unabhängigen Ausführungsvorschriften.',
    c('Zuwendungsfähige Fremdleistungen','Bauleitung, Abnahme und Abrechnung der Leistungen',modality='definition',scope='Abwicklung durch beauftragte Fachleute',confidence='medium'))
put(438, '„Dokumentation“ ist hier ein Eintrag in der Liste zuwendungsfähiger Fremdleistungen. Der Kontext trägt ausdrücklich keine allgemeine Dokumentationspflicht.',
    c('Zuwendungsfähige Fremdleistungen','Dokumentation',modality='definition',scope='Vorbereitung/Abwicklung durch beauftragte Fachleute',confidence='medium'))
put(442, 'Geldbeschaffungskosten und Zinsen stehen im expliziten Ausgabenausschluss; keine Finanzierungsform wird generell verboten.',
    c('Nicht zuwendungsfähige Ausgaben',['Geldbeschaffungskosten','Zinsen'],modality='definition',scope='Kostenkatalog der Investitionsförderung',confidence='medium'))
put(445, 'Kosten, die Dritte tragen müssen, sind eine ausgeschlossene Zuschussposition.',
    c('Nicht zuwendungsfähige Ausgaben','Ausgaben, zu deren Tragung Dritte verpflichtet sind',modality='definition',scope='Kostenkatalog der Investitionsförderung',confidence='medium'))
put(447, '80 Prozent ist nur der Zuschusssatz. Das ausdrücklich erforderliche Investitionsvolumen von 500 Euro je Antragsteller ist eine tatsächliche Bewilligungsbedingung.',
    n('Mindestinvestitionsvolumen je Antragsteller','gte',500,'EUR','investment_amount',modality='condition',quote='Mindestinvestitionsvolumen von 500 Euro je Antragsteller'))
put(448, 'Das zuständige ALE ist ausdrücklich als Antrags- und Bewilligungsbehörde festgelegt.',c('Antrags- und Bewilligungsbehörde','Zuständiges Amt für Ländliche Entwicklung (ALE)',modality='definition'))
put(449, 'Das Verfahren erlaubt ganzjährige Anträge mit amtlichem Formblatt; das Aushändigen des Merkblatts ist eine Pflicht der zuständigen Stelle gegenüber dem Antragsteller.',
    c('Zulässige Antragstellung','Ganzjährig mit amtlichem Formblatt',modality='permission'),
    a('Merkblatt I88 an Antragsteller aushändigen',actor='Zuständige Stelle'))
put(456, 'Vorzeitiger Beginn ist nur nach ALE-Zustimmung vor Bewilligung möglich; reine Antragsvorbereitung zählt ausdrücklich nicht als Maßnahmenbeginn.',
    a('Vor Bewilligung mit der Maßnahme beginnen','permitted',scope='Nur mit vorheriger Zustimmung des ALE'),
    c('Maßnahmenbeginn','Vorbereitende Maßnahmen zur Antragstellung zählen nicht dazu',modality='definition'))
put(457, 'KMU-Eigenschaft, Betriebssitz und Hofstelle in Bayern sind ausdrücklich gemeinsam erforderlich.',
    c('Erforderliche Unternehmensgröße','KMU gemäß Anhang I VO (EU) 2022/2472'),c('Betriebssitz','Bayern'),c('Hofstelle','Bayern'),rules=[require(all_(0,1,2))])
put(459, 'Die vorangestellte Ausschlussüberschrift bezieht sich auf Betriebe mit entsprechendem Weideprämienantrag in einem anderen Land/Mitgliedstaat.',
    c('Ausgeschlossene Antragsteller','Betriebe mit Antrag auf entsprechende Weideprämie in einem anderen Land oder Mitgliedstaat',modality='definition',scope='Ausschlusskatalog der Weideprämie',confidence='medium'))
put(460, 'Alm- und Weidegenossenschaften sind in diesem spezifischen Weideprämienprogramm ausdrücklich ausgeschlossene Empfänger.',
    c('Ausgeschlossene Antragsteller','Alm- und Weidegenossenschaften',modality='definition',scope='Ausschlusskatalog der Weideprämie',confidence='medium'))
no(463, 'Verweist für T10 auf das Merkblatt Sommerweidehaltung; konkrete Tier- oder Weidezeitgrenzen werden hier nicht genannt.')
put(464, 'Nur Rinder sind förderfähig; Eigentum, mehrjährige Vertragsaufzucht oder langfristige Nutzungsüberlassung sind Alternativen. Vorübergehende Abgabe bleibt ausdrücklich unschädlich.',
    c('Förderfähige Tierart','Rinder'),
    c('Erforderliche Bindung an den Antragsteller',['Eigentum','Mehrjährige Vertragsaufzucht','Langfristige Nutzungsüberlassung']),
    a('Rinder vorübergehend an andere Halter abgeben','permitted',scope='Beispielsweise Sommer-Pensionstierhaltung auf Almen/Alpen'),rules=[require(all_(0,1))])
no(465, '75 Euro je GV ist der reine Höchstfördersatz; Anzahl GV und Weidedauer bestimmen den Zahlbetrag, ohne dass hier ein Besatz- oder Zeitgrenzwert genannt wird.')
put(466, 'Die jährliche Beantragung im Mehrfachantrag ist eine eindeutige Verfahrenspflicht; Merkblattfundstelle und Einleitung der Pflichtangaben werden als Kontext belassen.',
    a('Antrag im Rahmen der Mehrfachantragstellung stellen',temporal={'recurrence':'annual'}))

# 471–550: historical 2012 programme; all dates remain in the historical context.
heading(471, 'Gliederungs- und Maßnahmentitel „Ökologischer Landbau im Gesamtbetrieb – A11“; keine selbstständige zusätzliche Förderanforderung.')
no(472, 'Rechtsgrundlage und Internetfundstelle der damaligen Öko-Verordnungen; 2007/2008 sind Zitationsjahre, keine Bewirtschaftungsfristen.')
put(473, 'Die ausdrücklich nicht geförderten Nutzungsgruppen werden als Kategorien erfasst; die historische NC-Liste ist keine numerische Bedingung.',
    c('Von Förderung ausgeschlossene Nutzungen',['Mais mit Bejagungsschneise','Hutungen','Almen/Alpen','Streuwiesen','Sommerweiden für Wanderschafe','Stillgelegte oder aufgeforstete Ackerflächen','Nichtlandwirtschaftliche Natura-2000-/WRRL-Flächen','Aus der Erzeugung genommene Flächen','Gemüse/Erdbeeren/Pilze unter Glas','Blumen und Zierpflanzen unter Glas','Tabak','Gartenbausämerei','Streuobst ohne Unternutzung','Christbaumkulturen','Kurzumtriebsniederwald','Nichtlandwirtschaftliche Hausgärten','Teiche','Naturschutzflächen','Nichtlandwirtschaftliche Flächen','Unbefestigte Mieten'],modality='definition',scope='Historische Nutzungsarten des A11-Programms'))
put(474, 'Prämien und die 15-ha-Grenze des Kontrollkostenzuschusses sind Vergütungsangaben, keine Betriebsflächenobergrenze. Der Text benennt aber die Teilnahme am Kontrollverfahren ausdrücklich als verpflichtend.',
    a('Am Kontrollverfahren teilnehmen',scope='Ökologischer Landbau A11',quote='verpflichtende Teilnahme am Kontrollverfahren'))
heading([475,607], 'Gliederungsfrage zum Kreis der Antragsteller; der eigentliche Inhalt folgt in den nachstehenden Absätzen.')
put(476, 'Alm- und Weidegenossenschaften dürfen hier ausdrücklich als Vertreter ihrer Mitglieder beantragen.',a('Antrag im Namen und Auftrag der Mitglieder stellen','permitted',actor='Alm- und Weidegenossenschaft'))
put(477, 'Weinbaubetriebe sind nur mit Weinbaukartei-Eintrag und Erfüllung der benannten Weinverordnungsbedingungen antragsberechtigt.',
    a('In der Weinbaukartei erfasst sein',modality='condition',scope='Weinbaubetriebe'),a('Voraussetzungen nach § 5 Abs. 1 und 2 Weinverordnung erfüllen',modality='condition',scope='Weinbaubetriebe'),rules=[require(all_(0,1))])
put([478,609], 'Empfänger der beiden konkret genannten Rentenarten sind ausdrücklich von der Förderung ausgeschlossen.',
    c('Ausgeschlossene Antragsteller',['Empfänger einer ALG-Rente','Empfänger einer FELEG-Produktionsaufgabenrente'],modality='definition'))
put(479, 'Öffentlich-rechtliche Gebietskörperschaften und Teilnehmergemeinschaften sind ausdrücklich ausgeschlossen; die angehängte Folgeüberschrift ist kein Teil der Bedingung.',
    c('Ausgeschlossene KULAP-Antragsteller',['Öffentlich-rechtliche Gebietskörperschaften','Teilnehmergemeinschaften'],modality='definition'))
heading(480, 'Unvollständige Einleitung „Voraussetzungen … sind, dass“; der Inhalt steht in den folgenden Voraussetzungen.')
put([481,611], 'Die Förderfläche muss ausdrücklich in Bayern liegen; die vorangestellte Voraussetzungen-Einleitung liefert den Modalbezug.',c('Lage der Antragsfläche','Bayern'))
heading(482, 'Reine Abschnittsüberschrift „Gebietskulisse“; keine eigenständige räumliche Bedingung.')
put(483, 'Der Gebietskulissen-Listenpunkt verlangt landwirtschaftliche Nutzung ohne entgegenstehende besondere Naturschutzauflagen.',
    c('Erforderlicher Flächenzustand','Landwirtschaftlich genutzt',scope='Keine entgegenstehenden besonderen naturschutzfachlichen Auflagen'))
put(484, 'Der Listenpunkt beschreibt landwirtschaftlich genutzte Flächen mit flächenhaft extensiver, kulturlandschaftserhaltender Bewirtschaftung.',
    c('Erforderliche Flächennutzung','Landwirtschaftliche Nutzung mit flächenhaft extensiver Bewirtschaftung',scope='Zur Erhaltung und Gestaltung der Kulturlandschaft'))
put(485, 'Die konkrete Gebietskulissenalternative sind Einzelflächen aus naturschutzfachlichen Programmen/Plänen.',
    c('Gebietskulissenalternative','Einzelflächen naturschutzfachlicher Programme und Pläne',scope='Schwerpunktmäßig für Natur- und Artenschutz bereitgestellt'))
heading(486, 'Abschnittsüberschrift zu Verpflichtungen während des Bewilligungszeitraums; die eigentlichen Auflagen folgen.')
put(487, 'Die Besatzberechnung verwendet grundsätzlich den durchschnittlichen Vorjahresbestand und die Fläche des aktuellen Jahres; dies ist eine Bezugsdefinition und kein Besatzlimit.',
    c('Berechnungsgrundlage jährlicher Viehbesatz','Aktueller Mehrfachantrag; in der Regel durchschnittlicher Viehbestand des Vorjahres und Fläche des aktuellen Jahres',modality='definition',scope='Während des verlängerten Verpflichtungszeitraums'))
put(488, 'Die Geltung der Cross-Compliance-Anforderungen für die damaligen AUM ist eindeutig. Konkrete Pflichten werden aus dem Broschürenverweis nicht hinzugefügt; 2007 ist kein laufender Termin.',
    a('Geltende Cross-Compliance-Anforderungen einhalten',scope='Historische KULAP- und VNP/EA-Maßnahmen'))
put(489, 'Die zusätzlichen Grundsätze für phosphathaltige Düngemittel gelten ausdrücklich neben Cross Compliance.',
    a('Grundsätze zur Anwendung phosphathaltiger Düngemittel einhalten',scope='Betriebe mit flächenbezogenen KULAP- oder VNP/EA-Maßnahmen; zusätzlich zu Cross Compliance'))
put(490, 'Vollständige Flächen-/Tierangaben sind verlangt; beim jährlichen Zahlungsantrag sind aktuelle NC statt unverändert historischer Codes zu verwenden.',
    a('Alle relevanten Flächen im FNN angeben',scope='Alle landwirtschaftlich genutzten Flächen und im VNP/EA beantragte nutzbare Flächen'),
    a('Alle Tiere im Viehverzeichnis angeben'),
    a('Aktuelle Nutzungscodes beim Zahlungsantrag verwenden',scope='Jeweilige FNN-Anleitung des Mehrfachantrags; historische NC können sich ändern'))
heading(491, 'Gliederung zu Mehrfachförderung und Kombinationsmöglichkeiten; der Titel selbst trägt keine konkrete Regel.')
no(492, 'Unbestimmter Hinweis auf teilweise mögliche Kombinationen mit Auskunftsverweis an AELF/UNB; konkrete zulässige Kombination fehlt.')
put(493, 'Förderweg KULAP oder VNP/EA und Verbot weiterer Programmförderung derselben Maßnahme auf derselben Fläche sind eindeutig abgegrenzt.',
    c('Förderweg für dieselbe Fläche',['KULAP','VNP/EA'],scope='Entweder der eine oder der andere Förderweg gemäß Förderkulisse'),
    a('Dieselbe Maßnahme auf derselben Fläche aus anderen Programmen fördern','prohibited'))
put(494, 'Die ausdrückliche Kombinationsmöglichkeit mit Betriebsprämie und Ausgleichszulage bleibt an deren Voraussetzungen gebunden. Allgemeine Begründungen zu Auflagenüberschneidung werden nicht als zusätzliche Pflichten ausgegeben.',
    a('Betriebsprämie oder Ausgleichszulage zusätzlich erhalten','permitted',scope='Neben KULAP/VNP/EA, sofern die jeweiligen Voraussetzungen erfüllt sind'))
put(495, 'Ein Förderausschluss setzt hier sowohl überschneidungsrelevante identische/teilidentische Auflagen als auch eine weitere öffentliche/private Zahlung voraus. A02-Kennzeichnung ist dann erforderlich.',
    c('Überschneidungsrelevante AUM-Auflagen','Identisch oder teilidentisch mit verbindlichen Bewirtschaftungsbeschränkungen'),
    c('Zusätzliche Zahlung für dieselben Auflagen',True),
    c('Förderung der betroffenen Fläche','Ausgeschlossen',modality='consequence'),
    a('Betroffene Fläche im FNN mit A02 kennzeichnen',scope='Bei überschneidungsrelevanter Doppelzahlung'),rules=[if_(all_(0,1),all_(2,3))])
ambiguous(496, 'Das Kennzeichnungssymbol nach „mit“ fehlt im extrahierten Text; es ist weder eine konkrete Kennzeichnung noch eine neue Bewirtschaftungsvorgabe erkennbar.')
put(497, 'Bei Wasserschutz- oder den konkret ankaufsgeförderten Flächen genügt Teilidentität relevanter Auflagen auch ohne Drittzahlung. A02-Kennzeichnung und Abklärung bei Pacht sind ausdrücklich verlangt.',
    c('Förderausschluss bei Auflagenüberschneidung','Bereits bei Identität oder Teilidentität überschneidungsrelevanter Auflagen',modality='consequence',scope='Wasserschutzgebiete oder Ankaufförderung nach Landschaftspflege-/Naturpark-, Naturschutzfonds-, Hochwasserschutz- oder Flurneuordnungsprogrammen; jeweilige Zweckbindung beachten; unabhängig von Drittzahlungen'),
    a('Betroffene Fläche im FNN mit A02 kennzeichnen',scope='Bei dem beschriebenen Förderausschluss'),
    a('Ankaufförderung der Pachtfläche mit Eigentümer abklären',scope='Bei Pachtflächen'))
put(498, 'Private Bewirtschaftungsvereinbarungen sind grundsätzlich kein Förderhindernis; für Wasserschutz bleibt der Verordnungstext maßgeblich.',
    c('Privatrechtliche Bewirtschaftungsbeschränkung','Grundsätzlich kein Hindernis für AUM-Förderung',modality='definition',scope='Auch freiwillige Wasserversorgervereinbarungen und wasserwirtschaftliche Pachtverträge; maßgeblich bleibt die Schutzgebietsverordnung'))
put(499, 'Naturschutzfachpläne und Natura-2000-Erhaltungsziele gelten hier nicht als rechtliche Verpflichtungen für die Prüfung der Auflagenüberschneidung.',
    c('Auflagenüberschneidung durch Fachpläne','Keine rechtliche Verpflichtung allein aus den genannten Plänen oder Erhaltungszielen',modality='definition',scope='Management-, Pflege-/Entwicklungspläne, Gutachten und Natura-2000-Erhaltungsziele'))
put(500, 'Die Ausnahme für rechtliche Beschränkungen in Natura 2000 setzt zusätzliche freiwillige aktive Leistungen voraus; sie wird nicht als allgemeine Doppelförderungserlaubnis ausgegeben.',
    a('VNP/EA trotz Schutzgebiets-Bewirtschaftungsbeschränkungen fördern','permitted',scope='In Natura-2000-Gebieten gemäß Art. 38 VO (EG) 1698/2005, wenn zusätzliche freiwillige aktive Leistungen zur nachhaltigen FFH-/Vogelschutzbewirtschaftung erbracht werden'))
put(501, 'Sämtliche geltenden Auflagen sind unabhängig von Überschneidungsrelevanz einzuhalten; die unbezifferte Sanktionsbeschreibung erzeugt keine Toleranzschwelle.',
    a('Alle geltenden Maßnahmenauflagen einhalten',scope='Unabhängig von der Überschneidungsrelevanz'))
no(502, 'Behördliche Information der Wasserversorger zum Zweck des Förderabgleichs; keine ausdrückliche zusätzliche Mitteilungspflicht des Antragstellers oder Frist.')
put(503, 'Die Förderhöchst-/Mindestbeträge sind Zahlungsregeln. Eindeutig eigenständig ist die Fortgeltung der eingegangenen Pflichten auch ohne Mindestzahlung, außer bei Antragsrücknahme.',
    a('Eingegangene Verpflichtungen trotz Unterschreitung des Mindestförderbetrags einhalten',scope='Über den gesamten Verpflichtungszeitraum; ausgenommen wenn der Antrag zurückgezogen wird'))
put(504, 'Die Auflagen erfassen gesamtes Dauergrünland einschließlich Flächen ohne fünfjähriges Nutzungsrecht und außerhalb Bayerns; die Fünfjahresangabe ist hier ausdrücklich kein Zulassungserfordernis.',
    a('Gesamtes Dauergrünland nach den Maßnahmenauflagen bewirtschaften',scope='A22/A23; auch Flächen ohne fünfjähriges Nutzungsrecht und außerhalb Bayerns'))
put(505, 'Flächendeckender chemischer Pflanzenschutz ist verboten; Einzelpflanzenbehandlung mit den genannten Geräten bleibt erlaubt.',
    a('Flächendeckenden chemischen Pflanzenschutz einsetzen','prohibited'),
    a('Einzelpflanzen chemisch behandeln','permitted',scope='Mit Streichgerät oder Rückenspritze'))
put(506, 'Der Dauergrünlandumbruch ist generell ausdrücklich verboten.',a('Dauergrünland umbrechen','prohibited'))
put(507, 'Der Teilnahmeausschluss betrifft Betriebe, die eine Ausnahmeregelung von der genannten Stickstoffobergrenze nutzen. 170 kg ist die referenzierte Norm, keine neu extrahierte Düngervorgabe dieser Maßnahme.',
    c('Ausgeschlossene Antragsteller','Betriebe mit beanspruchter Ausnahmegenehmigung von der genannten Wirtschaftsdünger-Stickstoffobergrenze für intensiv genutztes Grünland',modality='definition'))
put(508, 'Pfluglose Grünlanderneuerung ist nur auf stark verunkrauteten Teilflächen nach vorheriger AELF-Begutachtung/Genehmigung erlaubt; im Wiederansaatjahr entfällt die Zahlung.',
    a('Grünland pfluglos erneuern','permitted',scope='Stark verunkrautete Teilflächen; vorherige Begutachtung und Genehmigung des AELF erforderlich'),
    c('Auszahlung auf erneuerten Teilflächen','Im Jahr der Wiederansaat ausgeschlossen',modality='consequence'))
eligible(509,['Wiesen','Mähweiden','Weiden'],scope='Auch neu eingesät; NC 441, 451, 452, 453; ausgeschlossen: Streuwiesen, Hutungen, Almen/Alpen und Sommerweiden für Wanderschafe')
no(510, 'Tarifmatrix ordnet A22/A23 Besatzstufen und Euro-Prämien zu. Die Zeile wird nicht in eine einheitliche Besatzpflicht für beide Varianten umgedeutet; fachliche Variantenauflagen sind separat maßgeblich.')
heading(511, 'Maßnahmentitel A24 zur extensiven Grünlandnutzung; kein eigenständiger numerischer oder räumlicher Einzelgrenzwert.')
put(512, 'Mindestens eine der ausdrücklich aufgezählten Kulissen muss erfüllt sein. Lage/Umfang sind zusätzlich mit dem AELF abzustimmen und in der FeKa-Kopie einzuzeichnen.',
    c('Zulässige Gebietskulisse',['Unmittelbar an ständig wasserführendem Gewässer','Kartiertes Überschwemmungsgebiet','Hochwasserretentionsgebiet','Wasserschutzgebiet','Donaumoosentwicklungskonzept','Gesamtökologisches Gutachten Donauried','Entlang besonders schützenswertem kartiertem Biotop','Feldstück mit Doline','Grundwasserkörper mit unwahrscheinlicher WRRL-Zielerreichung','Von Wasserwirtschaft als sensibel eingestufte Fläche'],scope='Mindestens eine Alternative erforderlich'),
    a('Flächenlage und -umfang mit AELF abstimmen'),a('Fläche in einer FeKa-Kopie einzeichnen'))
eligible(514,['Wiesen','Weiden','Mähweiden'],scope='Auch neu eingesät; NC 441, 451–453')
no(515, 'Reiner Fördersatz von 350 Euro je Hektar; keine flächenbezogene Mindest- oder Höchstgröße.')
heading(516, 'Gliederungs-/Maßnahmentitel Mahd von Steilhangwiesen A25/A26; keine zusätzliche eigenständige Mahdfrist.')
put(517, 'Die Fläche muss ausdrücklich auf Karten beim AELF ausgewiesen sein.',a('Flächenausweisung auf AELF-Karten nachweisen',modality='condition'))
no(519, 'Tarifstaffel der Varianten A25 und A26 nach Hangneigung; keine einheitliche Hangobergrenze oder zusätzliche Managementpflicht wird aus dem Fördersatztableau erzeugt.')
heading(520, 'Gliederungs-/Maßnahmentitel A27 Extensive Weidenutzung durch Schafe und Ziegen; die eigentlichen Pflichten folgen separat.')
eligible(521,['Extensive Sommerweiden für Wanderschafe/-ziegen','Hutungen','Ausgewiesene vergleichbare Sonderflächen'],scope='Grundsätzliche Einschränkung; Beispiele: Truppenübungsplätze, Flugplätze, Kanal- und Hochwasserschutzdämme')
put(522, 'Der extensive Zustand ist zu bewahren; Weidepflege insbesondere gegen Verbuschung bleibt ausdrücklich möglich.',
    a('Extensiven Zustand der Weideflächen verändern','prohibited'),a('Weidepflege durchführen','permitted',scope='Insbesondere zur Bekämpfung fortschreitender Verbuschung'))
eligible(523,['Sommerweiden für Wanderschafe/-ziegen','Hutungen'],scope='NC 454, 460')
no(524, 'Reiner Fördersatz von 110 Euro je Hektar; keine eigenständige Weidebedingung.')
put(525, 'A31 umfasst die gesamte betriebliche Ackerfläche einschließlich außerbayerischer Flächen und solcher ohne fünfjähriges Nutzungsrecht; der Titel allein wird nicht als weitere Pflicht genutzt.',
    a('Gesamte Ackerfläche nach den Fruchtfolgeauflagen bewirtschaften',scope='A31; auch Flächen ohne fünfjähriges Nutzungsrecht und außerhalb Bayerns'))
put(526, 'Mindestens fünf Hauptfruchtarten in jedem Verpflichtungsjahr sind ausdrücklich verlangt und numerisch eindeutig.',
    n('Verschiedene Hauptfruchtarten','gte',5,'count','crop_count',scope='Im Betrieb',temporal={'recurrence':'annual','anchor':'commitment_period'}))
put(527, 'Aus der Produktion genommene Ackerflächen sind keine Hauptfrucht und ausdrücklich von der Förderung ausgeschlossen.',
    c('Nicht anrechenbare und nicht förderfähige Flächen','Aus der landwirtschaftlichen Produktion genommene Ackerflächen',modality='definition',scope='Historische NC 545, 560, 564, 591'))
no(528, 'Erster Teil der historischen Hauptfruchtarten-/NC-Referenzliste. Die Codezahlen und Kulturanzahl in der Liste sind keine zusätzlichen Anbaupflichten.')
no(529, 'Fortsetzung der historischen Hauptfruchtarten-/NC-Referenzliste; keine eigenständige Mindestzahl oder Pflicht zum Anbau der aufgezählten Kulturen.')
no(530, 'Referenzverzeichnis der historischen Leguminosen und Leguminosengemenge; keine selbstständige Fruchtarten- oder Flächenanforderung.')
no(531, 'Fördersätze 85 beziehungsweise 42 Euro je Hektar bei A11-Kombination; reine Prämienhöhe, keine zusätzliche Bewirtschaftungsbedingung.')
heading(532, 'Gliederungs-/Maßnahmentitel Winterbegrünung A32; keine selbstständige Aussaatfrist.')
put(533, 'Zwischenfruchtanbau sowie Ansaat oder Beibehaltung von Untersaaten sind ausdrücklich alternative Begrünungsmaßnahmen nach Hauptfruchternte.',
    c('Zulässige Begrünungsmaßnahme',['Zwischenfrucht anbauen','Untersaat ansäen','Untersaat beibehalten'],modality='obligation',scope='Ackerbau oder Dauerkulturen; nach Ernte der Hauptfrüchte'))
put(534, 'Dauerkulturbegrünung muss aus dauerhafter Grassamenmischung oder winterharter/abfrierender Zwischenfrucht bestehen; Neuansaat ist bei Gras nicht zwingend.',
    c('Erforderliche Dauerkulturbegrünung',['Dauerhafte Grassamenmischung','Winterharte Zwischenfrucht','Abfrierende Zwischenfrucht'],scope='Bei dauerhafter Grassamenmischung keine zwingende Neuansaat'))
put(535, 'Das Verbot ausgleichsberechtigter Kulturen hat ausdrücklich Ausnahmen für Körnersenf und Mischungen mit nicht ausgleichsberechtigten Kulturen; Mischungen nur aus ausgleichsberechtigten Kulturen bleiben verboten.',
    a('Nur ausgleichsberechtigte Kulturen zur Begrünung verwenden','prohibited',scope='Nach Anhang IX VO (EG) 1782/2003; Getreide, Mais, Ölsaaten außer Körnersenf, Eiweißpflanzen, Leinsamen, Faserflachs und Hanf; auch Mischungen ausschließlich solcher Arten'),
    a('Ausgleichsberechtigte mit nicht ausgleichsberechtigten Kulturen mischen','permitted',scope='Als Begrünungsansaat'),
    c('Zulässige Zwischenfruchteigenschaft',['Winterhart','Abfrierend'],modality='permission'))
put(536, 'Gleichjährige Kombination von Winterbegrünung und Mulchsaat auf derselben Fläche ist nur bei neuer Ansaat nach Ernte der Reihenkultur möglich.',
    a('Winterbegrünung nach Ernte der Mulchsaat-Reihenkultur neu ansäen',modality='condition',scope='Wenn Winterbegrünung und Mulchsaat auf derselben Fläche im selben Jahr gefördert werden'))
put([539,544], 'Die Erfüllung der Erosionsvermeidungsanforderungen wird als Rechtsstatusfolge der Teilnahme definiert, nicht als zusätzliche Tätigkeit oder Normzahl.',
    c('Erosionsvermeidungsanforderungen','Gelten durch Teilnahme als erfüllt',modality='consequence',scope='§ 2 Abs. 2 bis 4 DirektZahlVerpflV'))
put([540,550], 'Das Verbot bestimmter organischer Stoffe gilt im Ansaatjahr und Folgejahr; unbedenkliche Bioabfälle sind ausdrücklich ausgenommen. Der angehängte Unterabschnitt in Zeile 550 wird nicht als Verbotsteil behandelt.',
    a('Abwasser, Klärschlamm, Fäkalien oder sonstige Abfall-Düngestoffe ausbringen','prohibited',scope='Einschließlich vergleichbarer Stoffe wie Fleischknochenmehl; ausgenommen unbedenkliche Bioabfälle',temporal={'within':'Kalenderjahr der Begrünungsansaat und folgendes Kalenderjahr'}))
no(541, 'Fördersätze 80 beziehungsweise 50 Euro je Hektar bei A11-Kombination; kein zusätzlicher Flächen- oder Zeitgrenzwert.')
heading(542, 'Maßnahmen-/Abschnittstitel Mulchsaatverfahren A33 / Allgemeine Bestimmungen; die Auflagen folgen anschließend.')
put(543, 'Der Förderausschluss ist auf dieselbe Fläche mit Winterbegrünung im vorangegangenen Verpflichtungsjahr begrenzt; keine Doppelförderung derselben Ansaat.',
    a('Mulchsaat auf einer im Vorjahr winterbegrünungsgeförderten Fläche fördern','prohibited',scope='Vorangegangenes Verpflichtungsjahr; dieselbe Zwischenfruchtansaat'))
put(545, 'Beim Hopfen sind ausdrücklich die amtlichen Beratungsvorgaben zum Mulchsaatverfahren zu beachten; keine nicht ausgeschriebene Technik wird ergänzt.',
    a('Amtliche Mulchsaat-Beratungsvorgaben beachten',scope='Beim Hopfen'))
put(546, 'Die Festlegung auf eine Reihenkultur ist ausdrücklich nicht erforderlich; Kulturwechsel bleibt damit innerhalb der übrigen Vorgaben möglich.',
    a('Reihenkultur während der Verpflichtung wechseln','permitted',scope='Keine Festlegung auf eine bestimmte Reihenkultur erforderlich'))
put(547, 'Der tatsächliche jährliche Reihenkultur-/Dauerkulturumfang bildet die Förderfläche und ist jeweils im FNN anzugeben; kein fester Flächenwert.',
    c('Bemessung der Förderfläche','Tatsächliche Fläche der Mulchsaat-Reihenkultur beziehungsweise Dauerkultur mit Mulchverfahren zwischen den Reihen',modality='definition',temporal={'recurrence':'annual'}),
    a('Tatsächlichen Maßnahmenflächenumfang im FNN angeben',temporal={'recurrence':'annual'}))
no(548, 'Die Kennzeichnung vorbereitender Zwischenfruchtsaatflächen wird ausdrücklich nur empfohlen; daraus wird keine Pflicht im strukturierten Anforderungsschema erzeugt.')
put(549, 'Nicht abfrierende Winterzwischenfrüchte mit notwendigem gezieltem chemischem Abspritzen im Frühjahr sind ausdrücklich ausgeschlossen; kein allgemeines Verbot aller winterharten Arten.',
    a('Nicht abfrierende Winterzwischenfrüchte mit notwendigem chemischem Abspritzen anbauen','prohibited',scope='Wenn im Frühjahr gezieltes Abspritzen erforderlich wäre'))

# 551–683: remaining historical programme requirements.
put(551, 'Jährliches Mulchen von Fahrgassen und Vorgewenden ist ausdrücklich verlangt; der lokale Unterabschnitt betrifft Obstdauerkulturen ohne Streuobstanlagen.',
    a('Fahrgassen und Vorgewende mulchen',temporal={'recurrence':'annual'},scope='Mulchverfahren in Obstdauerkulturen, ausgenommen Streuobstanlagen'))
put(552, 'Bewuchsfreie Baumstreifen und Begrenzung gegebenenfalls verwendeter Herbizide auf die Zulassungsliste sind klare getrennte Vorgaben.',
    a('Baumstreifen bewuchsfrei halten',scope='Obstdauerkulturen, ausgenommen Streuobstanlagen'),
    c('Zulässige Herbizide','Nach Richtlinien für integrierten Obstbau der Bundesfachgruppe Obstbau zugelassen',scope='Wenn Herbizide verwendet werden'))
put(553, 'Begrünung erfolgt bei Neuanlage grundsätzlich unmittelbar nach Pflanzende; für Winter-/Frühjahrspflanzung nennt der Text eine gesonderte Höchstfrist Ende des folgenden Mai.',
    a('Neuanlage nach Pflanzarbeiten begrünen',scope='Grundsätzlich unmittelbar nach Abschluss; gesonderte Höchstfrist bei Winter-/Frühjahrspflanzung'),
    c('Winter- oder Frühjahrspflanzung',True),
    date('Höchstfrist für die Begrünung','lte','05-31',scope='Nur bei Winter- oder Frühjahrspflanzung',temporal={'relative_to':'Pflanzarbeiten','direction':'after','within':'Ende des folgenden Monats Mai'}),rules=[if_(node(1),node(2))])
no(554, 'Fördersätze 100 beziehungsweise 60 Euro je Hektar bei A11-Kombination; keine zusätzliche technische oder flächenbezogene Grenze.')
heading(555, 'Gliederungs-/Maßnahmentitel A34 zur Ackerumwandlung; keine eigenständige Dauer oder räumliche Mindestentfernung.')
put(556, 'Zweijährige Acker-Vornutzung, Neueinsaat als Grünland und Nutzung ab dem ersten Verpflichtungsjahr sind gemeinsam ausdrücklich festgelegt.',
    f('duration','Vornutzung als Acker','gte',2,unit='year',dimension='duration',modality='condition',temporal={'relative_to':'erstes Verpflichtungsjahr','direction':'before'},scope='Hauptnutzung als Acker in beiden unmittelbar vorhergehenden Jahren'),
    a('Als Wiese, Mähweide oder Weide neu einsäen'),
    c('Erforderliche Hauptnutzung',['Wiese','Mähweide','Weide'],modality='obligation',temporal={'start_event':'Erstes Verpflichtungsjahr','end_event':'Ende des Verpflichtungszeitraums'}),rules=[require(all_(0,1,2))])
put(557, 'Das Dauergrünlandumbruchverbot gilt ausdrücklich für den gesamten Betrieb, nicht nur für die geförderte Umwandlungsfläche.',
    a('Dauergrünland umbrechen','prohibited',scope='Gesamter Betrieb; NC 441, 451–460, 546, 567, 592, 994'))
put(558, 'Die räumliche Einschränkung verweist ausdrücklich auf die Gewässer-/Sensibilitätskulisse in Abschnitt C 2.3; die dortigen Alternativen werden nicht zu einer einzigen Ortsbedingung verdichtet.',
    c('Erforderliche Gebietskulisse','Gewässer- und sensible Gebietskulisse nach Abschnitt C 2.3'))
put([559,565], 'Die eingesäten beziehungsweise beibehaltenen Flächen behalten im damaligen Cross-Compliance-System Ackernutzung ohne Dauergrünlandstatus; fünf Jahre beschreibt nur den vorhandenen Verpflichtungsbezug.',
    c('Flächenstatus','Ackernutzung ohne Entstehung von Dauergrünlandstatus',modality='consequence',scope='Im damaligen Cross-Compliance-System auch nach Ablauf des Verpflichtungszeitraums'))
eligible(560,['Grünlandeinsaat (NC 441)'])
no(561, 'Jährlicher Fördersatz von 370 Euro je Hektar; keine zusätzliche Nutzungsdauer oder Mindestfläche.')
heading(562, 'Gliederungs-/Maßnahmentitel Grünstreifen zum Gewässer- und Bodenschutz A35; keine selbstständige Breitenvorgabe.')
put(563, 'Mindestens eine jährliche Bewirtschaftung ist ausdrücklich verlangt, wobei Mahd, Beweidung und Mulchen echte Alternativen sind.',
    a('Grünstreifen mähen',scope='Eine der zulässigen Bewirtschaftungsalternativen'),
    a('Grünstreifen beweiden',scope='Eine der zulässigen Bewirtschaftungsalternativen'),
    a('Grünstreifen mulchen',scope='Eine der zulässigen Bewirtschaftungsalternativen'),
    f('frequency','Bewirtschaftung des Grünstreifens','gte',1,unit='event',dimension='frequency',temporal={'recurrence':'annual'},scope='Mahd oder Beweidung oder Mulchen'),rules=[require(all_(any_(0,1,2),node(3)))])
put(564, 'Die Zahlung ist jahresweise an die Ackernutzung des Bezugsfeldstücks gebunden; die genannten Stilllegungs- und weiteren NC führen trotz möglicher Nutzung zum Zahlungsausschluss.',
    c('Voraussetzung der Grünstreifenförderung','Bezugsfeldstück im betreffenden Verpflichtungsjahr als Acker genutzt',scope='Keine Zahlung bei NC 545, 560, 591, 421–424, 428, 429, 811–896 oder 912–958'))
eligible(566,['NC 421–424','NC 428','NC 441','NC 591'],scope='Codierte Grünstreifen')
no(567, 'Reiner Fördersatz von 920 Euro je Hektar Grünstreifen; keine Hektarvorgabe.')
heading(568, 'Maßnahmentitel Agrarökologische Ackernutzung A36; keine unabhängige Verpflichtung.')
put(569, 'Die Bereitstellung für agrarökologische Zwecke verlangt Einstellung oder starke Reduzierung der Produktion, ohne einen bezifferbaren Minderungsanteil zu nennen.',
    a('Landwirtschaftliche Produktion einstellen oder stark reduzieren',scope='Bereitgestellte Ackerflächen für agrarökologische Zwecke; keine feste Reduktionsquote genannt'))
put(571, 'Bodenbearbeitung, Melioration und Nutzung sind nur insoweit untersagt, wie sie den ausdrücklich genannten Umweltzielen entgegenstehen; kein generelles Bearbeitungsverbot.',
    a('Den Schutzzielen entgegenstehende Bearbeitung, Melioration oder Nutzung durchführen','prohibited',scope='Belange des Umweltschutzes und Erhaltung der natürlichen Lebensgrundlagen'))
no(573, 'EMZ-Werte 2000 und Schritte zu 100 definieren ausschließlich die Förderbetragsberechnung; keine Bodenqualitäts-Zulassungsschwellen.')
heading(574, 'Gliederungs-/Maßnahmentitel Blühflächen auf Stilllegungs-/glöZ-Flächen A37; keine unabhängige Ansaatvorgabe.')
put(575, 'Fördergegenstand ist konkret die Ansaat spezieller mehrjähriger Kultur-/Wildpflanzenmischungen; die Fußnotenziffer ist keine Mengenanforderung.',
    a('Mehrjährige Kultur- und heimische Wildpflanzenmischung ansäen',scope='Blühflächen/Buntbrachen als Wirts-, Nahrungs- oder Schutzpflanzen für Nützlinge, Bienen oder andere Wildtiere'))
put(576, 'Bestellung bis 15. Juni des ersten Verpflichtungsjahres ist eine eindeutig genannte Handlungsfrist.',
    a('Blühflächen bestellen'),date('Frist zur Bestellung der Blühflächen','lte','06-15',temporal={'within':'Im ersten Verpflichtungsjahr'},quote='15. Juni'))
put(577, 'Saatgutzukauf durch den Antragsteller und Nachweis beim AELF bis 15. Juni im ersten Jahr sind ausdrücklich verlangt; die Vorlage wird sinnvoll auf den Zukaufnachweis bezogen.',
    a('Saatgut als Antragsteller zukaufen'),a('Saatgutzukauf beim zuständigen AELF nachweisen'),
    date('Vorlagefrist für Saatgutzukauf','lte','06-15',temporal={'within':'Im ersten Verpflichtungsjahr'},quote='15. Juni'))
put(578, 'Düngung und flächendeckender chemischer Pflanzenschutz sind verboten; Einzelpflanzenbehandlung bleibt ausdrücklich möglich.',
    a('Düngemittel anwenden','prohibited'),a('Flächendeckenden chemischen Pflanzenschutz einsetzen','prohibited'),a('Unkräuter als Einzelpflanzen behandeln','permitted'))
put(579, 'Die Aufwuchsnutzung ist ausdrücklich einschließlich Futter- und Biogasverwertung ausgeschlossen.',
    a('Aufwuchs nutzen','prohibited',scope='Einschließlich Futternutzung und Biogasanlagenverwertung'))
put(580, 'Unkrautbekämpfung/Pflege ist nur bei notwendiger Bekämpfung starker Verunkrautung oder Problemunkräutern erlaubt; Mahd mit Abfuhr ist zusätzlich auf glöZ-Flächen begrenzt.',
    a('Unkrautbekämpfung oder Mulchpflege durchführen','permitted',scope='Nur bei notwendiger Bekämpfung starker Verunkrautung beziehungsweise Problemunkräutern'),
    a('Mähen und Mähgut abfahren','permitted',scope='Nur auf glöZ-Flächen bei notwendiger Bekämpfung starker Verunkrautung beziehungsweise Problemunkräutern'))
no(581, 'Reiner Verweis auf weitere Bestimmungen im Blühflächen-Merkblatt; keine ausformulierte zusätzliche Einzelanforderung.')
eligible(582,['Stilllegungsflächen (NC 545)','glöZ-Flächen (NC 591)'])
no(583, 'Reiner jährlicher Fördersatz von 60 Euro je Hektar; kein zusätzlicher Mengenwert.')
heading(584, 'Gliederungs-/Maßnahmentitel der Behirtungsprämie; die tatsächlichen Personal- und Flächenbedingungen stehen in Folgeabsätzen.')
put(585, 'Die geförderte Handlung ist ausdrücklich personelle Behirtung auf einer staatlich anerkannten Alm/Alpe.',a('Staatlich anerkannte Alm/Alpe behirten',scope='Behirtung durch Personal'))
put(586, 'Alm/Alpe samt Nieder-/Hochlegern bildet eine Einheit. Bei gemischter Behirtung ist ausschließlich ständiges Personal förderfähig.',
    c('Förderbezogene Alm-/Alpeinheit','Alm/Alpe einschließlich etwaiger Nieder- und Hochleger',modality='definition'),
    c('Förderfähiges Behirtungspersonal','Nur ständiges Personal',scope='Wenn zugleich ständiges und nichtständiges Personal eingesetzt wird'))
eligible([587,659],['Almen/Alpen (NC 455)'])
no(588, 'Vergütungstabelle für ständiges/nichtständiges Personal samt finanziellen Mindest-/Höchstbeträgen und einmalig nutzbarer Obergrenze; keine zusätzliche Personalzahl oder Weideflächenbedingung.')
heading(589, 'Gliederungs-/Maßnahmentitel Streuobstbau A45; keine unabhängige Erhaltungsauflage.')
put([590,631,652,666], 'Streuobstbäume sind ausdrücklich zu erhalten; eine nicht genannte Schnittzahl oder Nachpflanzquote wird nicht ergänzt.',a('Streuobstbäume erhalten'))
no(591, 'Begriffsdefinition räumlicher Streuobstformen und Obstgruppen; keine konkrete Pflanz- oder Pflegeanforderung.')
put(592, 'Bereits aus Naturschutz-/Landschaftspflegemitteln geförderte Streuobstbäume sind während deren Zweckbindung vom damaligen KULAP ausgeschlossen.',
    a('Bereits naturschutzgeförderte Streuobstbäume in KULAP einbeziehen','prohibited',scope='Während der Zweckbindungsfrist der Förderung aus Naturschutz-/Landschaftspflegeprogramm'))
no(593, 'Fünf Euro je Baum und 500 Euro je Hektar sind ausschließlich Prämienparameter; 500 wird nicht zu einer Baumzahl- oder Flächenobergrenze.')
heading(594, 'Gliederungs-/Maßnahmentitel Umweltgerechter Weinbau in Steil-/Terrassenlagen A46/A47; kein eigener Hangneigungswert.')
no(595, 'Verweist auf die Kennzeichnung überschneidungsrelevanter Auflagen im Weinbau-Merkblatt; benennt keine dieser Auflagen.')
no(596, 'Reine Spanne der Förderung von 360 bis 2250 Euro je Hektar, keine Flächen- oder Hangbedingung.')
heading(597, 'Maßnahmentitel Extensive Teichwirtschaft A48 mit allgemeinem Auskunftshinweis; keine ausgeschriebene sachliche Auflage.')
no(598, 'Verweis auf gekennzeichnete überschneidungsrelevante Teichwirtschaftsauflagen im separaten Merkblatt; keine konkret ausformulierte Bedingung.')
no(599, 'Reiner Fördersatz von 200 Euro je Hektar Teichfläche; keine Teichmindestgröße.')
heading(600, 'Übergeordnete Gliederungsüberschrift zu investiven Heckenpflegemaßnahmen; keine einzelne Förderverpflichtung.')
heading(601, 'Gliederungs-/Maßnahmentitel G11 Extensive Ackernutzung für Feldbrüter/Ackerwildkräuter; keine zusätzliche Anbaugrenze.')
put(602, 'Die genannten Hauptkulturen sind ausdrücklich vom Anbau ausgeschlossen; Nutzungscodes identifizieren die Kulturen und werden nicht numerisch interpretiert.',
    a('Mais, Klee, Kleegras, Luzerne, Kartoffeln oder Zuckerrüben anbauen','prohibited',scope='Extensive Ackerflächen der historischen G11-Maßnahme; angegebene NC maßgeblich'))
put(604, 'Der Nutzungsausschluss NC 591 gilt nur bei Kombination mit Z16 Stoppelbrache, nicht generell.',
    c('Unzulässige Nutzungsart','NC 591',modality='definition',scope='Nur bei Kombination mit Z16 Stoppelbrache'))
no(606, 'EMZ 3500/3501 trennt Förderbeträge für Ackerlagen; die Tabelle setzt keine generelle EMZ-Mindestanforderung.')
put(608, 'Antragsteller müssen landwirtschaftliche Unternehmer nach ALG sein und die einbezogenen Flächen selbst bewirtschaften.',
    c('Berechtigte Antragsteller','Landwirtschaftliche Unternehmer im Sinne des ALG'),a('Einbezogene genutzte oder nutzbare Flächen selbst bewirtschaften',modality='condition'),rules=[require(all_(0,1))])
put(610, 'Öffentlich-rechtliche Gebietskörperschaften und Teilnehmergemeinschaften sind ausdrücklich vom VNP/EA ausgeschlossen; angehängte Überschriften und Einleitungen werden nicht zu Fakten.',
    c('Ausgeschlossene VNP/EA-Antragsteller',['Öffentlich-rechtliche Gebietskörperschaften','Teilnehmergemeinschaften'],modality='definition'))
put(612, 'Die Zustimmung der unteren Naturschutzbehörde ist eine ausdrückliche Fördervoraussetzung.',a('Zustimmung der uNB zur Förderung einholen',modality='condition'))
put(613, 'Selbstnutzung der Produktionsfaktoren, grundsätzlich Berufsgenossenschaftsbeiträge, ortsübliche Pflege und Nutzungsrecht über die gesamte Verpflichtung werden ausdrücklich verlangt.',
    a('Notwendige betriebliche Produktionsfaktoren selbst nutzen'),
    a('Beiträge zur landwirtschaftlichen Berufsgenossenschaft entrichten',scope='Grundsätzlich für die einbezogenen Flächen'),
    a('Einbezogene Flächen ortsüblich bewirtschaften oder pflegen'),
    a('Nutzungsrecht für die gesamte Verpflichtung besitzen',modality='condition',scope='Muss bereits bei Antragstellung bestehen',temporal={'anchor':'commitment_period'}))
put(614, 'Der Listenpunkt benennt gesetzlich geschützte Biotope als förderfähige Kulissenalternative; Paragrafen-/Nummernangaben sind Rechtsbezüge.',
    c('Gebietskulissenalternative','Gesetzlich geschützte Biotope',scope='§ 30 Abs. 2 Satz 1 Nr. 1, 2, 3 oder 5 BNatSchG sowie Art. 23 Abs. 1 Nr. 1, 3, 4 oder 5 BayNatSchG'))
put(615, 'Die genannten Schutzgebiets-/Biotoptypen sind räumliche Alternativen des Kulissenkatalogs, keine kumulativen Schutzstatusanforderungen.',
    c('Gebietskulissenalternativen',['Nationalparke Berchtesgaden oder Bayerischer Wald','Schutzwürdige Flächen in Biosphärenreservaten','Naturschutzgebiete','FFH-/Vogelschutzgebiete','Feuchtflächen nach Art. 23 Abs. 5 BayNatSchG','Nach §§ 28/29 BNatSchG geschützte Flächen','In der Biotopkartierung Bayern erfasste Flächen']))
put(616, 'FFH-/Vogelschutz-Lebensräume beziehungsweise Arten und BayernNetzNatur sind ausdrücklich benannte Kulissenalternativen.',
    c('Gebietskulissenalternativen',['Flächen mit Lebensraumtypen oder Arten der FFH-/Vogelschutz-Richtlinien','Flächen des Biotopverbunds BayernNetzNatur']))
put(617, 'Der Absatz enthält zwei eindeutige Aussagen: eine weitere Kulissenalternative sowie das Erfordernis identischer Maßnahmenkombinationen innerhalb eines Bewertungsblatts.',
    c('Gebietskulissenalternative','Für Natur-/Artenschutz bereitgestellte Einzelflächen naturschutzfachlicher Programme oder Pläne'),
    a('In einem Bewertungsblatt nur identisch kombinierte Flächen aufnehmen',scope='Identische Einzelmaßnahmen, Grund- und Zusatzleistungen'))
heading(618, 'Gliederungs-/Maßnahmentitel der Ackerbrachevarianten G12 und G13; die Bedingungen stehen im Folgeabsatz.')
put(619, 'Brachlegung mit anschließender Selbstbegrünung setzt ausdrücklich Ackernutzung im Vorjahr des ersten Verpflichtungsjahres voraus.',
    c('Vornutzung','Ackerfläche',temporal={'year_offset':-1,'relative_to':'erstes Verpflichtungsjahr'}),
    a('Ackerfläche brachlegen'),a('Anschließende Selbstbegrünung zulassen'),rules=[require(all_(0,1,2))])
eligible(620,['NC 560'])
no(621, 'EMZ-Stufen und Eurobeträge bilden ausschließlich die Vergütungsstaffel der Ackerbrache; keine eigenständige Bodenqualitätszulassung.')
no(623, 'Reiner Fördersatz von 360 Euro je Hektar ohne zusätzliche fachliche Anforderung.')
no(625, 'Reiner Fördersatz von 310 Euro je Hektar ohne zusätzliche fachliche Anforderung.')
heading([626,647,661], 'Wiederholte Gliederungsüberschrift Naturschonende standortspezifische Bewirtschaftungsmaßnahmen; die fachlichen Kriterien stehen im Bewertungsblatt bzw. Folgeabsätzen.')
put(627, 'Die Kombination ist auf G11 mit der ausdrücklich eingeschränkten Variante Flächeneigenschaften oder G12 begrenzt.',
    c('Zulässige kombinierte Grundleistung',['G11 ausschließlich Flächeneigenschaften nach 0.3 Nr. 2','G12']))
put([628,649,663], 'Erschwerniskriterien, Auflagen und Stufe werden konkret im uNB-Bewertungsblatt festgelegt. Das Blatt gehört zum Antrag; keine unbekannte Stufe wird numerisch ergänzt.',
    c('Festlegung von Erschwerniskriterien, Auflagen und Stufe','Durch die uNB im Bewertungsblatt',modality='definition'),
    a('uNB-Bewertungsblatt als Antragsbestandteil vorlegen'))
no(629, 'ZC1–ZC4 und ihre Beträge sind Erschwernisstufen-/Vergütungscodes; keine neue Zahl an Bewirtschaftungsmaßnahmen.')
heading(630, 'Gliederungs-/Maßnahmentitel Z14 Erhalt von Streuobstäckern; die Erhaltungspflicht ist im Folgeabsatz separat erfasst.')
base(632,['G11','G12'])
no(633, 'Sechs Euro je Baum und 600 Euro je Hektar sind ausschließlich Prämienparameter; keine Baumdichtevorgabe.')
heading(634, 'Gliederungsüberschrift Extensive Mähnutzung naturschutzfachlich wertvoller Lebensräume; keine separate Mahdfrist.')
put(635, 'Die zuständige UNB ordnet die Antragsfläche ausdrücklich einem Wiesenlebensraum zu; Buchstaben A–H sind Kategorien, keine Mengen.',
    c('Einstufung des Wiesenlebensraums','Durch die UNB',modality='definition'),
    c('Wiesenlebensraumtypen',['Wiesenbrüterlebensräume','Artenreiche Wiesen','Nass-/Feuchtwiesen','Magerrasen/Heiden','Streuwiesen','Streuobstwiesen','Biberlebensräume','Sonderlebensräume'],modality='definition'))
put(636, 'Der naturschutzfachlich erforderliche Schnittzeitpunkt ist einzuhalten; der konkrete Tag ist in diesem Absatz nicht beziffert.',a('Naturschutzfachlich erforderlichen Schnittzeitpunkt einhalten'))
eligible(637,['NC 441','NC 451','NC 452','NC 454','NC 455','NC 458','NC 592','NC 958'])
heading(638, 'Gliederungs-/Maßnahmentitel Brachlegung in Biberlebensräumen G28; keine selbstständige zusätzliche Bracheregel.')
eligible(640,['NC 567'])
no(641, 'EMZ 3500/3501 und die Eurobeträge bilden ausschließlich die Vergütung für Wiesen; keine allgemeine EMZ-Zulassungsschwelle.')
put([642,645], 'Es gibt zwei ausdrücklich räumlich beschränkte Kombinationsalternativen: G21–G25 in A/B/C/F oder E22–E25 nur in C.',
    c('Kombinationsalternative',['G21','G22','G23','G24','G25'],scope='Nur Wiesenlebensräume A, B, C oder F'),
    c('Kombinationsalternative',['E22','E23','E24','E25'],scope='Nur Wiesenlebensraum C'),rules=[require(any_(0,1))])
no(643, 'Reiner Fördersatz 300 Euro je Hektar für Z21; die Codeziffer ist keine Menge.')
put(644, 'G26 darf in Sonderlebensräumen als Einzelleistung laufen und nur mit G27 kombiniert werden; der Eurobetrag ist lediglich Vergütung.',
    c('Zulässige Durchführung','G26 als Einzelmaßnahme in Sonderlebensräumen'),
    a('G26 mit anderen Grund- oder Zusatzleistungen kombinieren','prohibited',scope='Ausgenommen ausdrücklich die Einzelmaßnahme G27'),
    a('G26 mit G27 kombinieren','permitted'))
no(646, 'Reiner Fördersatz 240 Euro je Hektar; keine zusätzliche Bewirtschaftungsbedingung.')
put(648, 'Die Kombinationsalternativen haben unterschiedliche Wiesenlebensräume: G21–G25 in A bis F oder E22–E25 in C/E.',
    c('Kombinationsalternative',['G21','G22','G23','G24','G25'],scope='Nur Wiesenlebensräume A bis F'),
    c('Kombinationsalternative',['E22','E23','E24','E25'],scope='Nur Wiesenlebensräume C oder E'),rules=[require(any_(0,1))])
no(650, 'ZW1–ZW9 und ihre Eurobeträge sind Erschwernisstufen-/Tarifcodes; daraus wird keine Menge oder fachliche Mindeststufe erzeugt.')
heading(651, 'Gliederungs-/Maßnahmentitel Z24 Erhalt von Streuobstwiesen; die Erhaltungspflicht steht im Folgeabsatz.')
put(653, 'Im Lebensraum F ist die Kombination mit G21–G25 verpflichtend; weitere ausdrücklich erlaubte Kombinationen bleiben als solche erhalten.',
    c('Wiesenlebensraum','F'),a('Mit G21, G22, G23, G24 oder G25 kombinieren',scope='Im Wiesenlebensraum F verpflichtend'),
    a('Mit G20 kombinieren','permitted'),
    a('Mit G21, G22, G23, G24 oder G25 kombinieren','permitted',scope='In Wiesenlebensräumen A, B oder D'),rules=[if_(node(0),node(1))])
no(654, 'Vergütung für Z24/G27 mit sechs Euro je Baum und 600 Euro je Hektar; keine zusätzliche Baumanzahl- oder Dichteanforderung.')
heading(655, 'Gliederungs-/Maßnahmentitel der Weidevariante G31 mit benannten Tierarten; als Maßnahmenkontext zu führen, nicht als doppelte eigenständige Pflicht.')
eligible(656,['NC 441','NC 452','NC 453','NC 454','NC 460','NC 958'])
no(657, 'Reiner Fördersatz 270 Euro je Hektar; kein Besatz- oder Flächenlimit.')
heading(658, 'Teilüberschrift der alpinen Rinderweide-Variante G32; keine selbstständige Weidezeit- oder Tierzahlvorgabe.')
no(660, 'Reiner Fördersatz 120 Euro je Hektar; kein Mindestbesatz oder Weidezeitlimit.')
base([662,667],['G31'])
no(664, 'ZE1–ZE4 und ihre Eurobeträge sind reine Erschwernis-/Vergütungsstufen, keine unabhängige fachliche Mindeststufe.')
heading(665, 'Gliederungs-/Maßnahmentitel Z34 Erhalt von Streuobstweiden; die Erhaltungspflicht ist separat vorhanden.')
no(668, 'Sechs Euro je Baum und 600 Euro je Hektar sind lediglich Tarif- und Auszahlungshöchstwerte; keine Baumdichte.')
heading(669, 'Maßnahmentitel G41–G43 mit allgemeinem Lebensraumziel; keine konkrete zusätzliche Teichbewirtschaftungsbedingung.')
put(670, 'Fischbesatz ist nur im zur Erreichung der Naturschutzziele notwendigen Umfang erlaubt; keine nicht genannte Besatzdichte wird ergänzt.',
    a('Fische besetzen','permitted',scope='Nur soweit zur Erreichung der Naturschutzziele notwendig'))
put(671, 'Die Verlandungszone ist ausdrücklich zu erhalten.',a('Verlandungszone erhalten'))
ambiguous([672,678], 'Isolierter Satzrest „30.09. eines Jahres zulässig.“ enthält weder Handlung noch vollständigen Zeitraum oder Richtung. Ein Septemberstichtag wäre ohne den fehlenden Satzanfang nicht belastbar.')
no(674, 'Röhrichtanteile und Eurobeträge dienen der Stufen-/Tarifzuordnung G41–G43; die Zeile wird nicht in eine allgemeine Röhricht-Mindest- oder Höchstpflicht umgedeutet.')
put(675, 'Teiche müssen ablassbar und teichwirtschaftlich nutzbar sein sowie Verlandungszone oder besondere Artenvorkommen aufweisen. Nicht ablassbare Stillgewässer sind ausdrücklich ausgeschlossen.',
    a('Ablassbarkeit und teichwirtschaftliche Nutzbarkeit aufweisen',modality='condition',scope='Geförderter Teich'),
    c('Erforderliches Naturschutzmerkmal',['Verlandungszone','Vorkommen endemischer und/oder stark gefährdeter Tier- und Pflanzenarten']),
    c('Nicht förderfähige Gewässer','Nicht ablassbare Stillgewässer',modality='definition',scope='Beispielsweise Seen, Altwässer, Moorkolke oder Abbaugewässer'),rules=[require(all_(0,1))])
put(676, 'Der direkt vorangestellte Flächenkatalog ordnet Verlandung im Wasserschwankungsbereich der Förderfläche zu, mit ausdrücklichem Gehölz-/Waldausschluss; keine Erhaltungspflicht wird aus dem Listenpunkt erfunden.',
    c('Zur Förderfläche zählender Bestandteil','Verlandungszone im Wasserschwankungsbereich',modality='definition',scope='Ausgenommen zusammenhängende Gehölz- und Waldbestände wie Erlenbruchwald oder Weidenbestand',confidence='medium'))
heading(677, 'Maßnahmentitel G44 mit allgemeinem Ziel zum Artenschutz; konkrete Nutzungsverzichtspflichten sind separat formuliert.')
no(680, 'Reiner Fördersatz 580 Euro je Hektar; keine zusätzliche Teichbedingung.')
heading(681, 'Gliederungs-/Maßnahmentitel Z45 zur Entwicklung spezieller Amphibien-/Libellenlebensräume; keine selbstständige quantitative Anforderung.')
base(682,['G41','G42','G43'])
no(683, 'Reiner Fördersatz 75 Euro je Hektar; keine zusätzliche fachliche Anforderung.')

# Precise additions/corrections to two separately inspected members of groups.
DECISIONS[198]['facts'].append(a('Fläche als nichtproduktive GLÖZ8-Fläche anrechnen','prohibited'))
DECISIONS[198]['reason'] += ' Zusätzlich wird der ausdrückliche Ausschluss der GLÖZ8-Anerkennung erfasst.'


def build_patch():
    expected=set(range(1,684))
    missing=expected-set(DECISIONS)
    extra=set(DECISIONS)-expected
    assert not missing and not extra, {'missing':sorted(missing),'extra':sorted(extra)}
    patches=[]
    for row in ROWS:
        raw=row['text']
        decision=DECISIONS[row['n']]
        facts=[]
        for idx,spec in enumerate(decision['facts']):
            fact=copy.deepcopy(spec)
            quote=fact.pop('_quote')
            confidence=fact.pop('_confidence')
            if quote is None:
                quote=raw
                start=0
            else:
                assert quote in raw, (row['n'], quote, raw)
                start=raw.index(quote)
            end=start+len(quote)
            assert raw[start:end]==quote
            fact['id']='fact-'+hashlib.sha256((row['id']+'|individual_text_review_v3|'+str(idx)).encode()).hexdigest()[:16]
            fact['evidence']={'source_refs':list(row['source_refs']),'source_span':{'start':start,'end':end},'quote':quote}
            fact['extraction']={'method':'reviewed_v3','confidence':confidence}
            facts.append(fact)
        def resolve(value):
            if isinstance(value,list):
                return [resolve(v) for v in value]
            if not isinstance(value,dict):
                return value
            if value.get('op')=='fact':
                return {'op':'fact','fact_id':facts[value['index']]['id']}
            return {k:resolve(v) for k,v in value.items()}
        rules=[]
        for idx,spec in enumerate(decision['rules']):
            rule=resolve(spec)
            rule['id']='rule-'+hashlib.sha256((row['id']+'|review_v3|'+str(idx)).encode()).hexdigest()[:16]
            rule['evidence']={'source_refs':list(row['source_refs']),'source_span':{'start':0,'end':len(raw)},'quote':raw}
            rule['status']='curated'
            rules.append(rule)
        status=decision['status']
        assert bool(facts)==(status=='reviewed_structured'),(row['n'],status)
        patches.append({'requirement_id':row['id'],
                        'input_sha256':hashlib.sha256(raw.encode()).hexdigest(),
                        'review':{'status':status,'method':'individual_text_review_v3','reviewer':'ChatGPT','reviewed_at':'2026-10-07','reason':decision['reason']},
                        'facts':facts,'rules':rules})
    assert len({p['requirement_id'] for p in patches})==683
    return patches


if __name__=='__main__':
    patches=build_patch()
    OUTPUT.write_text(json.dumps(patches,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'reviewed':len(patches),'statuses':dict(Counter(p['review']['status'] for p in patches)),
                      'facts':sum(len(p['facts']) for p in patches),'rules':sum(len(p['rules']) for p in patches),
                      'output':str(OUTPUT)},ensure_ascii=False))
