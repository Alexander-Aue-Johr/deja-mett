#!/usr/bin/env python3
"""Reproduce the individually authored V3 review of 508 formerly fact-free rows.

This is an audit patch generator, not a text extractor. Every decision below was
written after reading its complete inventory row; source PDFs were consulted for
broken continuations and lists. No text-regex fallback is used. The immutable
inventory retains the ORIGINAL requirement text, ID, hash and source references
so later contextual repairs cannot silently change the reviewed evidence.

The output modifies no canonical requirements, annotations, measures or UI.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / 'analysis/review_v3_b/inventory.json'
OUTPUT = ROOT / 'data/review_v3_b.json'


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def slug(value):
    normalized = unicodedata.normalize('NFKD', value.lower().replace('ß', 'ss'))
    return re.sub('[^a-z0-9]+', '_', ''.join(c for c in normalized if not unicodedata.combining(c))).strip('_')[:80]


class Review:
    def __init__(self, inventory):
        self.rows = {row['n']: row for row in inventory}
        self.out = {}

    def status(self, n, status, reason):
        assert n not in self.out, (n, 'duplicate decision')
        row = self.rows[n]
        assert digest(row['text']) == row['sha256']
        self.out[n] = {
            'requirement_id': row['id'], 'input_sha256': row['sha256'],
            'review': {'status': status, 'method': 'individual_text_review_v3',
                       'reviewer': 'ChatGPT', 'reviewed_at': '2026-10-07', 'reason': reason},
            'facts': [], 'rules': [],
        }

    def no(self, n, reason):
        self.status(n, 'reviewed_no_fact', reason)

    def context(self, n, reason):
        self.status(n, 'reviewed_context', reason)

    def ambiguous(self, n, reason):
        self.status(n, 'reviewed_ambiguous', reason)

    def structured(self, n, reason):
        self.status(n, 'reviewed_structured', reason)

    def evidence(self, n, quote=None):
        row = self.rows[n]
        if quote is None:
            start, end = 0, len(row['text'])
        else:
            start = row['text'].index(quote)
            end = start + len(quote)
        return {'source_refs': list(row['source_refs']),
                'source_span': {'start': start, 'end': end},
                'quote': row['text'][start:end]}

    def fact(self, n, label, *, kind='action', op='required', value=None,
             modality=None, quote=None, context=None, confidence='high', **extra):
        if n not in self.out:
            role = {'required': 'Verpflichtung', 'prohibited': 'Verbot', 'permitted': 'Erlaubnis'}.get(op, 'Vorgabe')
            self.structured(n, f'Einzeln geprüft: {role} zu „{label}“ ist im Wortlaut belegt; Modalität und Geltungsbereich werden erhalten.')
        assert self.out[n]['review']['status'] == 'reviewed_structured'
        if modality is None:
            modality = {'prohibited': 'prohibition', 'permitted': 'permission'}.get(op, 'obligation')
        fact = {'id': 'fact-' + digest(f"review_v3_b:{self.rows[n]['id']}:{len(self.out[n]['facts'])}:{label}")[:16],
                'kind': kind, 'subject': {'id': slug(label), 'label': label}, 'operator': op,
                'modality': modality, 'context': context or label,
                'evidence': self.evidence(n, quote),
                'extraction': {'method': 'reviewed_v3', 'confidence': confidence}}
        if value is not None:
            fact['value'] = value
        fact.update(extra)
        self.out[n]['facts'].append(fact)
        return fact

    def cat(self, n, label, value, *, modality='condition', **kwargs):
        return self.fact(n, label, kind='category', op='eq', value=value, modality=modality, **kwargs)

    def action(self, n, label, op='required', **kwargs):
        return self.fact(n, label, op=op, **kwargs)

    def rule(self, n, kind, *, reason=None, **nodes):
        rule = {'id': 'rule-' + digest(f"review_v3_b:{self.rows[n]['id']}:{len(self.out[n]['rules'])}")[:16],
                'kind': kind, 'status': 'curated', 'evidence': self.evidence(n), **nodes}
        if reason:
            rule['context'] = reason
        self.out[n]['rules'].append(rule)
        return rule

    def done(self):
        assert set(self.rows) == set(self.out), {'missing': sorted(set(self.rows) - set(self.out)), 'extra': sorted(set(self.out) - set(self.rows))}
        ids = set()
        for n, row in self.out.items():
            assert row['review']['reason'].strip()
            assert bool(row['facts']) == (row['review']['status'] == 'reviewed_structured'), n
            local = {f['id'] for f in row['facts']}
            for fact in row['facts']:
                assert fact['id'] not in ids
                ids.add(fact['id'])
                ev = fact['evidence']; span = ev['source_span']
                assert self.rows[n]['text'][span['start']:span['end']] == ev['quote']
            def check(node):
                if not isinstance(node, dict):
                    return
                if node.get('op') == 'fact':
                    assert node['fact_id'] in local, (n, node)
                for arg in node.get('args', []):
                    check(arg)
                check(node.get('arg'))
            for rule in row['rules']:
                for key in ['condition', 'then', 'body', 'exception']:
                    check(rule.get(key))
        return [self.out[n] for n in sorted(self.out)]


def ref(f):
    return {'op': 'fact', 'fact_id': f['id']}


def all_of(*facts):
    return {'op': 'all', 'args': [f if 'op' in f and 'id' not in f else ref(f) for f in facts]}


def any_of(*facts):
    return {'op': 'any', 'args': [f if 'op' in f and 'id' not in f else ref(f) for f in facts]}


def neg(fact):
    return {'op': 'not', 'arg': ref(fact)}


def build(inventory):
    r = Review(inventory)
    # Each number refers to one immutable, individually read inventory record.
    contexts = {
        1: 'Reine Überschrift B10 mit Angabe der gesamtbetrieblichen Ebene; die eigentlichen Ökolandbauauflagen folgen separat.',
        6: 'Überschrift und Einleitung der Liste der Antragsberechtigten; noch kein bezeichnetes Förderkriterium.',
        7: 'Unvollständiger Listenpunkt „Alm- und Weidegenossenschaften oder“; muss an die Einleitung der Antragsberechtigten gebunden werden.',
        11: 'Reine Zwischenüberschrift „Sonstige Auflagen“ ohne eigenständiges Gebot.',
        14: 'Abschnittsüberschrift und unvollständiger Verpflichtungsvorspann; die drei folgenden Listenpunkte konkretisieren ihn.',
        18: 'Frageförmige Abschnittsüberschrift zur Antragstellung ohne Termin oder Handlungsvorgabe.',
        24: 'Abschnittsüberschrift zu Flächenzugängen und -abgängen ohne eigenständige Flächenregel.',
        41: 'B20/B21-Überschrift und Geltungsbereichsvorspann für die nachfolgenden Auflagen auf dem gesamten Dauergrünland; kein eigenständiger Arbeitsgang.',
        45: 'B22/B23-Überschrift und räumlicher Geltungsbereich für nachfolgende Alm-/Alpauflagen; als Vorspann zu erhalten.',
        49: 'Reine Maßnahmenüberschrift B25/B26 zur emissionsarmen Wirtschaftsdüngerausbringung.',
        53: 'Reine Maßnahmenüberschrift B28/B29 zur Umwandlung von Ackerland in Grünland.',
        62: 'Reine Maßnahmenüberschrift B30 zur extensiven Grünlandnutzung.',
        67: 'Reine Maßnahmenüberschrift B34 zu Gewässer- und Erosionsschutzstreifen.',
        76: 'Reine Maßnahmenüberschrift B35 zur Winterbegrünung mit Zwischenfrüchten.',
        87: 'Maßnahmenüberschrift B36 mit ungeschlossener beschreibender Klammer; keine eigenständige Aussaatregel.',
        97: 'Reine Maßnahmenüberschrift B37 zum Mulchsaatverfahren bei Reihenkulturen.',
        98: 'Reine Maßnahmenüberschrift B38 zum Streifen-/Direktsaatverfahren.',
        105: 'B39-Überschrift mit Vorspann zum Geltungsbereich auf einbezogenen Ackerflächen; konkrete Anbauverbote stehen im Folgeabsatz.',
        110: 'B40-Überschrift und allgemeine Zielbeschreibung zum Erhalt artenreicher Dauergrünlandflächen; kein bestimmter Arbeitsgang oder Grenzwert.',
        113: 'B41-Überschrift und Ziel der Schaffung von Wildtierlebensräumen; keine selbständige Bewirtschaftungsvorgabe.',
        116: 'Reine Maßnahmenüberschrift B44 zur vielfältigen Fruchtfolge mit Eiweißpflanzen.',
        122: 'Einleitung „Höhe der Zuwendung“ ohne eigenständigen fachlichen Regelungsinhalt.',
        126: 'Reine Maßnahmenüberschrift B45 zu großkörnigen Leguminosen.',
        127: 'B46-Überschrift mit Geltungsbereichsvorspann für die gesamte Ackerfläche; die konkreten Fruchtfolgeauflagen folgen.',
        128: 'Reine Maßnahmenüberschrift B47 zu jährlich wechselnden Blühflächen.',
        135: 'Reine Maßnahmenüberschrift B48 zu ortsfesten Blühflächen.',
        141: 'Reine Maßnahmenüberschrift B50 zur Heumilch und extensiven Futtergewinnung.',
        142: 'Abgeschnittener Vorspann des B50-Kombinationskriteriums; der folgende Eintrag nennt B20/B21 oder B10. PDF-Seite 34 bestätigt die Fortsetzung.',
        147: 'Reine Maßnahmenüberschrift B51 zur Mahd von Steilhangwiesen.',
        151: 'Reine Maßnahmenüberschrift B52 zur ständigen Behirtung anerkannter Almen/Alpen.',
        155: 'Reine Maßnahmenüberschrift B55 zum Weinbau in Steil- und Terrassenlagen.',
        162: 'Reine Maßnahmenüberschrift B57 zu Streuobst.',
        167: 'B58-Überschrift und Verweis auf gesondertes Merkblatt bzw. AELF; keine ausformulierte Teichbewirtschaftungsauflage.',
        170: 'Reine Maßnahmenüberschrift H11 zur extensiven Ackernutzung.',
        177: 'Überschrift und Einleitung der VNP-Liste der Antragsberechtigten; kein eigenständiges Kriterium.',
        181: 'Reine Maßnahmenüberschrift H12–H14 zur Ackerbrachlegung mit Selbstbegrünung.',
        209: 'Reine Überschrift für Stoppelbrache W05/H15.',
        218: 'Reine Überschrift der Zusatzleistung W07 zum Streuobsterhalt; nachfolgendes Gebot gesondert erfasst.',
        222: 'Reine Überschrift W07/H28 zum Streuobsterhalt; nachfolgender Erhaltungsabsatz ist die konkrete Auflage.',
        226: 'Einleitung der optional kombinierbaren unentgeltlichen Nebenbestimmungen; keine benannte Nebenbestimmung enthalten.',
        228: 'Reine Maßnahmenüberschrift H20 zur Acker-Grünland-Umwandlung.',
        235: 'Reine Abschnittsüberschrift zur extensiven Mähnutzung wertvoller Lebensräume.',
        238: 'Reine Maßnahmenüberschrift H29 zur Wiesenbrachlegung aus Artenschutzgründen.',
        243: 'Reine Maßnahmenüberschrift H30 zur ergebnisorientierten Grünlandnutzung.',
        249: 'Fragment einer Variantenüberschrift für H27 als Einzelleistung; Kombinationsregeln folgen gesondert.',
        254: 'Reine Überschrift W08 zur Verwendung eines Messermähwerks; an den W08-Maßnahmenkontext anbinden.',
        257: 'Reine Überschrift W09 zur Verwendung von Spezialmaschinen.',
        259: 'Reine Überschrift W10 zur Verwendung von Motormähern; das folgende Kriterium definiert die zulässige Maschine.',
        262: 'Reine Überschrift W11 zur Handmahd.',
        264: 'Reine Überschrift W12 zum Zusammenrechen per Hand.',
        266: 'Reine Überschrift W13 zum naturschutzfachlich erforderlichen Zusatzschnitt.',
        269: 'Reine Überschrift W15 zum Feuchtezuschlag; die Habitatzuordnung ist separat geregelt.',
        272: 'Reine Überschrift W16 zur tierschonenden Mahd.',
        280: 'Abschnitts- und Maßnahmenüberschrift H31/F31 mit Weidetiergruppen; Geltungsbereich der folgenden Weideauflagen.',
        284: 'Variantenüberschrift H32/F32 zur Rinderbeweidung auf Almen/Alpen; als Tier- und Flächenkontext erhalten.',
        289: 'Variantenüberschrift H33/F33 zur Ziegenbeweidung; als Tierkontext an die Folgeauflagen binden.',
        293: 'Reine Überschrift W18 zum Mitführen von Ziegen.',
        298: 'H41–H44-Überschrift und allgemeines Entwicklungsziel für ökologisch wertvolle Teiche; konkrete Erhaltungsauflagen folgen.',
        304: 'Bloße Variantenmarkierung „Variante 1“; an die nachfolgenden Besatz- und Fütterungsregeln binden.',
        311: 'Bloße Variantenmarkierung „Variante 2“; an die nachfolgenden Besatz- und Fütterungsregeln binden.',
        316: 'H45-Überschrift und allgemeines Ziel zum Schutz endemischer/gefährdeter Arten; konkrete Nutzungsverbote sind gesondert formuliert.',
        322: 'Reine Überschrift W20 zur Sömmerung; der konkrete Zeitraum und Flächenanteil folgen im nächsten Absatz.',
        330: 'Isolierte Überschrift „Struktur- und Landschaftselemente“ ohne fachliche Bedingung.',
        339: 'Fußnotenartige Maßnahmenliste ohne Prädikat; ihr sachlicher Geltungsbereich ergibt sich erst aus der verweisenden Passage.',
        349: 'Reiner Geltungsbereichsvorspann zur produktiv genutzten Ackerfläche des Betriebs; kein eigener Arbeitsgang.',
        355: 'Abgeschnittener räumlicher Vorspann „Auf dem Dauergrünland“; an die folgenden Dünge-/Nutzungsregeln anbinden.',
        395: 'Reiner Geltungsbereich zur gesamten produktiv genutzten Ackerfläche; als Kontext der Folgeauflagen erhalten.',
        401: 'Räumlicher Geltungsbereich der Verpflichtungen auf produktive Ackerflächen in NRW; kein eigener Bewirtschaftungsakt.',
        483: 'Fußnote 21 ergänzt laut PDF Seite 9 die Ausnahme vom Mähgutentfernungsgebot; ohne diesen Bezug kein selbständiger Ausnahmetatbestand.',
        484: 'Abschnittsüberschrift der zusätzlichen Maßnahmen zur Grünland-/Offenlandpflege.',
        486: 'Paketbezeichnung 5500 im Vergütungsverzeichnis: Ziegeneinsatz aus Naturschutzgründen; keine zusätzliche, selbständige Auflage außerhalb des Paketkontexts.',
        487: 'Paketbezeichnung 5510 im Vergütungsverzeichnis: Handarbeit beim Mähen/Bergen; als Maßnahmenkontext statt doppelter Auflage erhalten.',
        488: 'Paketbezeichnung 5520 im Vergütungsverzeichnis: schonende Mähtechnik; der Seitenwechsel trennt Paketnummer und Titel.',
        489: 'Paketbezeichnung 5530 im Vergütungsverzeichnis: Gehölzaufwuchs beseitigen; als Paketinhalt, nicht doppelte unabhängige Auflage führen.',
    }
    for n, reason in contexts.items():
        r.context(n, reason)

    no_facts = {
        2: 'Rechtsgrundlagen und Fundstellen zum EG-Ökolandbau; die Verordnungsjahre sind Zitationsbestandteile, keine Bewirtschaftungsfristen.',
        3: 'Zuordnung aufgezählter Nutzungscodes zur Vergütungsstufe Acker-/Grünland; daraus folgt keine bestimmte Bewirtschaftungshandlung.',
        28: 'Verwaltungsregel zur Übertragung/Beendigung von Verpflichtungen bei öffentlicher Neuparzellierung und zur Rückzahlung; kein einheitlicher neuer Bewirtschaftungswert.',
        32: 'Förderrechtliche Kombinierbarkeit mit Ausgleichszulage, Direktzahlungen und Greening; keine operative Bewirtschaftungsauflage.',
        36: 'Einordnung privatrechtlicher Beschränkungen für die Förderunschädlichkeit; keine konkrete Zusatzpflicht für die Flächenbewirtschaftung.',
        37: 'Fachpläne und Erhaltungsziele werden förderrechtlich von rechtsverbindlichen Auflagen abgegrenzt; keine zusätzliche Bewirtschaftungsnorm.',
        38: 'Förderrechtliche Ausnahme für Natura-2000-Flächen mit freiwilligen aktiven Zusatzleistungen; Art und Umfang dieser Leistungen sind hier nicht festgelegt.',
        40: 'Mindestbeträge und gestaffelte Kürzung der Zahlung nach Betriebsgröße. Euro-, Hektar- und Prozentwerte dienen ausschließlich der Vergütungsberechnung.',
        44: 'Vergütungstabelle für B20/B21 einschließlich Alm-/Alpsätzen; die Besatzstufen werden hier zur Prämienzuordnung genannt, nicht als neue allgemeine Besatzpflicht.',
        48: 'Vergütungstabelle für B22/B23; Besatzstufen sind Merkmale der Zahlstufen, keine zusätzlich zu extrahierenden Managementwerte.',
        51: 'Berechnung der berücksichtigungsfähigen Förderfläche je eingesetzter Ausbringtechnik; kein Einsatzgebot und keine Bewirtschaftungsschwelle.',
        52: 'Zahlungsberechnung für B25/B26 mit Volumen- und Eurodeckeln. 18 m³/GV bzw. kWel begrenzen hier die förderfähige Menge, nicht die Ausbringung.',
        58: 'Rechtsfolgen für Ackernutzungs-/Dauergrünlandstatus; die genannte Fünfjahresdauer beschreibt das Statusfortbestehen und setzt keinen neuen Managementgrenzwert.',
        60: 'Ausschließlich jährlicher Fördersatz B28 von 370 Euro/ha; keine zusätzliche Nutzungsauflage.',
        61: 'Ausschließlich B29-Fördersatz von 570 Euro/ha in der Moorkulisse; keine selbständige Flächen- oder Pflegeschwelle.',
        71: 'Rechtsstatus der Schutzstreifen als Ackernutzung auch nach Vertragsende; keine neue fünfjährige Pflegepflicht ableitbar.',
        73: 'Ausschließlich Fördersatz von 920 Euro/ha Grünstreifen.',
        74: 'Abzüge von der Prämie bei Kombination mit ökologischen Vorrangflächen; Geldwerte sind keine Flächengrößenauflagen.',
        75: 'CC-Landschaftselemente werden von der für die Zahlung maßgeblichen Maßnahmenfläche abgezogen; keine eigenständige Landschaftspflegeauflage.',
        84: 'Ausschließlich Zahlstufen B35 mit und ohne Kombination B10.',
        85: 'Regelt ausschließlich das Ausbleiben der Auszahlung im Antragsjahr als ökologische Vorrangfläche.',
        86: 'Bereinigung der zahlungsrelevanten Maßnahmenfläche um angerechnete CC-Landschaftselemente, ohne zusätzliche Bewirtschaftungsvorgabe.',
        94: 'Ausschließlich Zahlstufen B36 mit und ohne Kombination B10.',
        95: 'Ausschließlich Prämienkürzung um 75 Euro/ha bei Kombination mit ökologischen Vorrangflächen.',
        96: 'Abzug angerechneter CC-Landschaftselemente von der Förderflächenberechnung; keine zu leistende Bewirtschaftungshandlung.',
        100: 'Gesetzliche Fiktion der Erfüllung der Erosionsanforderungen bei Maßnahmenteilnahme; keine neue eigenständige Erosionsschutzpflicht.',
        103: 'Vergütungstabelle B37/B38 und Abschläge bei B10-Kombination; Geldwerte bleiben außerhalb der Bewirtschaftungsfakten.',
        104: 'Zahlungsrelevanter Flächenabzug für CC-Landschaftselemente; keine zusätzliche Pflege- oder Nutzungsauflage.',
        109: 'Ausschließlich Fördersätze B39 mit und ohne Kombination B10.',
        112: 'Ausschließlich Fördersatz B40 von 250 Euro/ha.',
        115: 'Ausschließlich Fördersatz B41 von 250 Euro/ha.',
        123: 'Ausschließlich Fördersätze B44 mit und ohne Kombination B10.',
        124: 'Ausschließlich Fördersätze B45/B46 mit und ohne Kombination B10.',
        125: 'Nur der Verzicht auf eine Prämienkürzung bei ökologischen Vorrangflächen wird bestimmt, keine Bewirtschaftungshandlung.',
        132: 'Ausschließlich jährlicher Fördersatz B47 von 600 Euro/ha.',
        133: 'Ausschließlich Prämienkürzung B47 um 380 Euro/ha bei ökologischen Vorrangflächen.',
        134: 'Flächenabzug angerechneter CC-Landschaftselemente bei der Zahlung; keine selbständige Managementauflage.',
        139: 'Ausschließlich Prämienkürzung B48 um 380 Euro/ha bei ökologischen Vorrangflächen.',
        140: 'Abzug der angerechneten CC-Landschaftselemente von der maßgeblichen Förderfläche; kein neuer Mindest-/Höchstanteil.',
        146: 'Ausschließlich Fördersatz B50 von 100 Euro/ha.',
        148: 'Beschreibt die technische Ermittlung von Hangneigungsanteilen durch das AELF; kein eigener Grenzwert und kein Antragsteller-Arbeitsgang.',
        150: 'Hangneigungsstufen sind Teil der Vergütungstabelle einschließlich De-minimis-Einordnung; kein zusätzliches pauschales Hangneigungsgebot.',
        153: 'Verwaltungsseitige Einstufung der Alm/Alpe über die AELF-Datei; keine vom Empfänger durchzuführende Maßnahme.',
        154: 'Prämienstaffel für erschlossene/nicht erschlossene Almen und die ersten 30 ha. Diese Zahlen sind Zahlungsparameter, keine Flächenvorgaben.',
        158: 'Beschreibt die Bemessung der Prämie anhand der Weinbaukartierung, ohne konkrete zusätzliche Bewirtschaftungsauflage.',
        159: 'Beginn der Vergütungstabelle für Weinbau-Erschwernisstufe 1; keine eigenständige Handlungs- oder Messvorgabe.',
        160: 'Fragment der Weinbau-Prämientabelle; Betrag und Erschwernisstufe werden nicht in fachliche Managementwerte umgedeutet.',
        161: 'Isolierter Vergütungsbetrag 1.300 Euro/ha; fachlicher Bezugsparameter ist in diesem Fragment nicht selbständig bestimmt.',
        166: 'Ausschließlich Fördersatz Streuobst von 8 Euro/Baum; keine Baumdichte oder Mindestzahl.',
        168: 'Ausschließlich Fördersatz Teichwirtschaft von 200 Euro/ha Teichfläche.',
        174: 'Ausschließlich H11-Fördersatz von 420 Euro/ha.',
        176: 'Berechnung der Maßnahmenfläche nach Abzug angerechneter CC-Landschaftselemente; kein neuer Bewirtschaftungsauftrag.',
        185: 'EMZ-Stufen dienen in diesem Absatz allein der H12/H13/H14-Prämienzuordnung; keine allgemeine Bodenwertpflicht.',
        186: 'Verwaltungsseitige Berechnung der Ertragsmesszahl anhand der Flächenangaben; kein eigener EMZ-Grenzwert.',
        189: 'Abzug angerechneter CC-Landschaftselemente von der zahlungsrelevanten Fläche; keine Handlungsauflage.',
        191: 'Ausschließlich Nichtauszahlung der Zusatzleistung im Brachejahr.',
        192: 'Ausschließlich N11-Fördersatz von 180 Euro/ha.',
        194: 'Ausschließlich Nichtauszahlung der Zusatzleistung im Brachejahr.',
        195: 'Ausschließlich N12-Fördersatz von 130 Euro/ha.',
        197: 'Ausschließlich W01-Fördersatz von 75 Euro/ha.',
        200: 'Ausschließlich W02-Fördersatz von 50 Euro/ha.',
        202: 'Ausschließlich W02-Fördersatz für Wiesen von 50 Euro/ha.',
        204: 'Ausschließlich W03-Fördersatz von 60 Euro/ha.',
        205: 'Ausschließlich W03-Fördersatz für Wiesen von 60 Euro/ha.',
        207: 'Ausschließlich Fördersatz von 220 Euro/ha, keine Flächengrößenangabe.',
        208: 'Ausschließlich W04-Fördersatz für Wiesen von 220 Euro/ha.',
        210: 'Bestimmt nur Nichtauszahlungsjahre für W05/H15 bei fehlender Stoppelbrache oder Brachlegung, keine neue Anbaupflicht.',
        213: 'Ausschließlich W05-Fördersatz von 100 Euro/ha.',
        215: 'Ausschließlich H15-Fördersatz als Einzelleistung von 130 Euro/ha.',
        217: 'Ausschließlich W06-Fördersatz von 30 Euro/ha.',
        221: 'W07-Vergütung je Baum und Förderhöchstbetrag je Hektar; daraus wird keine Baumdichte von 100 Bäumen/ha errechnet.',
        225: 'W07/H28-Vergütung je Baum mit Hektar-Förderdeckel; kein bewirtschaftungsbezogener Höchstbaumbestand.',
        231: 'Rechtsstatus der Umwandlungsfläche nach Direktzahlungsrecht; Vertragsdauer wird nicht als zusätzliche Dauerpflicht dupliziert.',
        234: 'Ausschließlich jährlicher H20-Fördersatz von 370 Euro/ha.',
        236: 'Zuständigkeit der uNB und Katalog der Wiesenlebensräume zur Einstufung; die Passage legt keine konkrete Nutzung einer Fläche fest.',
        242: 'Ausschließlich H29-Fördersatz von 300 Euro/ha.',
        246: 'Ausschließlich H30-Fördersatz von 320 Euro/ha.',
        248: 'Fehlerhaft eingeleiteter, aber erkennbarer N21-Vergütungsbetrag von 150 Euro/ha; kein fachlicher Grenzwert.',
        251: 'Ausschließlich H27-Fördersatz von 350 Euro/ha.',
        253: 'Ausschließlich N22-Fördersatz von 90 Euro/ha.',
        256: 'Ausschließlich W08-Fördersatz von 120 Euro/ha.',
        258: 'Ausschließlich W09-Fördersatz von 190 Euro/ha.',
        261: 'Ausschließlich W10-Fördersatz von 270 Euro/ha.',
        263: 'Ausschließlich W11-Fördersatz von 680 Euro/ha.',
        265: 'Ausschließlich W12-Fördersatz von 220 Euro/ha.',
        267: 'Ausschließlich W13-Fördersatz von 100 Euro/ha.',
        268: 'Ausschließlich W14-Fördersatz von 50 Euro/ha.',
        271: 'Ausschließlich W15-Fördersatz von 80 Euro/ha.',
        274: 'Ausschließlich W16-Fördersatz von 50 Euro/ha.',
        275: 'Ausschließlich W17-Fördersatz von 20 Euro/ha.',
        283: 'Ausschließlich H31/F31-Fördersatz von 310 Euro/ha.',
        288: 'Ausschließlich H32/F32-Fördersatz von 150 Euro/ha.',
        292: 'Ausschließlich H33/F33-Fördersatz von 500 Euro/ha.',
        295: 'Ausschließlich W18-Fördersatz von 70 Euro/ha.',
        297: 'Ausschließlich W19-Fördersatz von 50 Euro/ha.',
        305: 'Fischbesatzvorgaben und Optionen werden erst im Einzelfall von der uNB festgelegt; keine allgemein bestimmte Art, Dichte oder Dauer steht im Absatz.',
        308: 'Verlandungsanteile von 25 Prozent sind hier Abgrenzungen der H41/H43-Vergütungsstufen, keine neue Besatz-/Pflegevorgabe.',
        312: 'Expliziter Verzicht auf Besatzvorgaben in Variante 2; daraus folgt weder ein Mindestbestand noch eine unbeschränkte Besatzerlaubnis.',
        315: 'Verlandungsanteile von 25 Prozent gliedern H42/H44-Prämienstufen; kein eigenständiger Managementgrenzwert.',
        321: 'Ausschließlich H45-Fördersatz von 590 Euro/ha.',
        325: 'Ausschließlich W20-Fördersatz von 30 Euro/ha.',
        327: 'Ausschließlich W21-Fördersatz von 40 Euro/ha.',
        331: 'G20-Maßnahmentitel mit Fördersatz von 400 Euro/ha; die Tabellenzeile nennt keine weiteren operativen Bedingungen.',
        332: 'G30-Maßnahmentitel mit Fördersatz von 400 Euro/ha; kein zusätzlicher Bewirtschaftungswert.',
        334: 'Zusammenfassende B25/B26-Zahltabelle mit förderfähigem Volumendeckel und wechselnden Eurobeträgen; keine pauschale maximale Düngermenge.',
        335: 'B49-Maßnahmentitel mit Vergütung je Quadratmeter; keine Heckenbreite oder Flächenmindestgröße.',
        336: 'B56-Maßnahmentitel mit Vergütung je sichtbarer Mauerfläche; keine bauliche Mindestgröße.',
        337: 'B59-Maßnahmentitel mit Vergütung der Flächenbereitstellung je Ar; keine Flächenmindestgröße.',
        342: 'Verweist ausschließlich auf die bereits andernorts geregelten Voraussetzungen nach Nummer 3; kein eigenständiges zusätzliches Kriterium.',
        351: 'Jährliche Bagatellgrenze von 650 Euro; reiner Auszahlungsschwellenwert, keine Fläche oder Bewirtschaftungsleistung.',
        352: 'Sanktionsregeln zu Aufbewahrung, Publizität und Mitwirkung einschließlich Wiederholungen; Prozentwerte und Vierjahresbezug sind keine Förderauflagen.',
        353: 'Sanktionsstaffeln zur vielfältigen Fruchtfolge; referenzierte Arten-/Anteilswerte werden nicht als neue Bewirtschaftungsfakten aus Sanktionsnormen gewonnen.',
        354: 'Maßnahmenübergreifende Sanktionskumulation und Wiederholungsfälle; keine Mindestdauer, Flächenquote oder Handlungspflicht.',
        357: 'Jährliche Bagatellgrenze von 900 Euro; ausschließlich finanzieller Förderdeckungswert.',
        358: 'Ausdrückliche GV-Umrechnungstabelle mit Tieraltersklassen und Koeffizienten; keine Mindesttierzahl, Besatzdichte oder Haltungsdauer.',
        359: 'Sanktionsstaffeln der extensiven Grünlandnutzung; selbst die genannten Tage und Quadratmeter sind Verstoß-/Kürzungsparameter.',
        367: 'Jährliche Bagatellgrenze von 220 Euro, keine Mindestfläche.',
        368: 'Sanktionsstaffeln für Uferrand-/Erosionsschutzstreifen; Breitenabweichungen und Prozentkürzungen sind hier keine eigenständigen Auflagen.',
        372: 'Jährliche Bagatellgrenze von 600 Euro, ausschließlich finanzielle Schwelle.',
        373: 'Beschreibender Überblick zu Anlage-2-Mischungen A/B mit nicht vollständig ausformulierten Artenlisten; „acht“ ist eine Katalogbeschreibung, keine Artenmindestzahl.',
        374: 'Sanktionsstaffeln für Blüh-/Schonstreifen einschließlich referenzierter Breite und Pflegeintervalle; keine Managementextraktion aus Kürzungstatbeständen.',
        381: 'Jährliche Bagatellgrenze von 194 Euro mit nachfolgender Abschnittsüberschrift; keine operative Auflage.',
        383: 'Sanktionsregeln zum Zwischenfruchtanbau einschließlich Fristen und Nachweisfolgen; keine unmittelbaren Anbaugrenzen aus den Sanktionen abgeleitet.',
        386: 'Rückverweis auf Empfängervoraussetzungen nach Nummer 3 ab Verpflichtungsbeginn; ohne erneute inhaltliche Ausformulierung kein zusätzlicher atomarer Sachverhalt.',
        392: 'Allgemeine Auffangklausel zur Einhaltung nationalen und EU-Rechts; kein bestimmtes Verbot, Gebot oder Messkriterium wird genannt.',
        397: 'Jährliche Bagatellgrenze von 500 Euro, kein Bewirtschaftungsparameter.',
        398: 'Sanktionsregel bei wiederholten allgemeinen Verstößen im Programmzeitraum 2023–2027; Jahreszahlen sind kein neuer Verpflichtungszeitraum.',
        399: 'Sanktionsstaffeln der vielfältigen Kulturen mit großkörnigen Leguminosen; keine neuen Arten-/Anteilsschwellen aus Kürzungsangaben.',
        400: 'Allgemeine Sanktionserhöhung, Nichtkumulation und Aufhebung bei Wiederholungen; keine Bewirtschaftungsfakten.',
        402: 'Jährliche Bagatellgrenze von 500 Euro, ausschließlich finanziell.',
        403: 'Sanktionsstaffel für kleine Ackerschläge einschließlich Toleranz bis 3 Prozent/höchstens 2 ha; Toleranz ist keine zulässige Schlaggröße.',
        407: 'Jährliche Bagatellgrenze von 200 Euro, keine Flächenmindestgröße.',
        408: 'Sanktionsstaffeln der Uferrandstreifen; referenzierte 10-Meter-Breite, Abweichungen und Kürzungssätze sind hier keine zusätzlichen Managementauflagen.',
        413: 'Jährliche Bagatellgrenze von 500 Euro, keine fachliche Mindestleistung.',
        414: 'Sanktionsstaffeln der Erosionsschutzstreifen; Breitenabweichungen und Sanktionen werden nicht als neue Breitenfakten ausgegeben.',
        418: 'Jährliche Bagatellgrenze von 500 Euro für Buntbrachen, ausschließlich finanziell.',
        419: 'Sanktionsstaffeln der Buntbrachen; aufgeführte Fehlerarten und Zweijahresverweis sind Teil der Sanktionstatbestände.',
        422: 'Jährliche Bagatellgrenze von 500 Euro für Wildpflanzenmischungen, ausschließlich finanziell.',
        424: 'Sanktionsstaffeln zu mehrjährigen Wildpflanzenmischungen; keine unmittelbaren Pflege-/Erntepflichten aus Fehlerkatalogen abgeleitet.',
        429: 'Jährliche Bagatellgrenze von 500 Euro mit anschließendem Abschnittstitel; keine fachliche Auflage.',
        430: 'Sanktionsregel zum Getreideanbau mit weiter Reihe und Stoppelbrache; April-/Februartermine stehen hier nur in Verstoßbeschreibungen.',
        435: 'Bagatellgrenze von 100 Euro je Jahr der Grundbewilligung; keine Mindestflächengröße.',
        445: 'Die uNB entscheidet über Ausnahmen von einer andernorts genannten Teilschlaggröße. Weder Regelgröße noch konkretes Ausnahmeausmaß sind hier bestimmt.',
        447: 'Pflegemanagement und Pflegezeiträume sind ausdrücklich erst im Einzelfall festzulegen; keine feste allgemeine Pflegedauer oder Tätigkeit im Text.',
        450: 'Individuelle Festsetzung von Pflegemanagement und Pflegezeiträumen, ohne hier vorgegebenen Termin oder Arbeitsgang.',
        458: 'Pflegeart und Pflegezeitraum bleiben einer Einzelfallfestlegung vorbehalten; eine bestimmte Mäh- oder Nutzungsfrist wäre erfunden.',
        467: 'Ankündigung einer individuellen Stickstoffobergrenze in Stufe 1 ohne Zahlenwert; kg/ha/Jahr allein ist keine extrahierbare Menge.',
        469: 'GV-Umrechnungstabelle mit Altersgruppen und Faktoren; keine Tiermindestbestände oder Besatzdichten.',
        473: 'Individuell festzulegende Stickstoffmenge in Stufe 1 ohne Wert; aus der Einheit kg/ha/Jahr folgt kein allgemeiner Düngegrenzwert.',
        478: 'Weidetierart, Dichte und Zeitraum werden ausdrücklich individuell festgesetzt; keine allgemeine Tierartenzulassung oder Besatzschwelle genannt.',
        481: 'Mahdzeitpunkte und sonstige Pflege einschließlich Nachbeweidung richten sich nach Einzelfallvorgaben; keine allgemein bestimmte Frist oder Zahl von Nutzungen.',
        485: 'Regelt ausschließlich die Auszahlung von Zusatzprämien in tatsächlichen Durchführungsjahren; legt Art, Umfang und Termin der Zusatzmaßnahme nicht fest.',
        490: 'Einzelfallvergütung für zusätzliche Auflagen/Erschwernisse mit Höchstprämie 300 Euro/ha/Jahr; kein fachlicher Höchstaufwand oder Managementgrenzwert.',
        491: 'Beispiel eines potentiell vergütbaren besonderen Aufwands unter Paket 5560, kein pauschales Mähgutentsorgungsgebot für alle Flächen.',
        492: 'Beispiel eines zuschussfähigen erschwerten Abtransports; örtliche Erschwernis beschreibt Kosten, nicht einen verpflichtenden Transportweg.',
        493: 'Beispiel eines vergütbaren Mehraufwands in Steillagen/engen Tälern; keine allgemein vorgeschriebene Pflegehandlung.',
        494: 'Beispiel erhöhter Pflegekosten auf schwierigen Böden; keine Pflicht zur Pflege staunasser Flächen unter diesen Bedingungen.',
        495: 'Völliger Beweidungsverzicht wird nur als mögliches Beispiel individuell vergütbarer Zusatzauflagen aufgeführt; kein allgemeines Beweidungsverbot.',
        496: 'Beispiel eines individuell geforderten Spezialgeräteeinsatzes außerhalb Paket 5520; kein für alle Förderflächen geltender Gerätetyp.',
        497: 'Finanzierungsherkunft der Zusatzleistung ohne EU-Beteiligung; kein fachlicher Regelungsinhalt.',
        503: 'Die Behörde bestimmt erst im Einzelfall die notwendigen Heckenpflegemaßnahmen; dieser Zuständigkeitssatz schreibt keinen bestimmten Schnitt vor.',
        504: 'Beispiele der von der Behörde festzulegenden Heckenpflegearten, nicht zwei kumulativ oder jährlich auszuführende Schnittpflichten.',
        506: 'Alternative behördlich festzulegende Reisigbehandlung: Entfernen oder Aufschichten. Ohne individuelle Auswahl keine allgemeine Pflicht zu einer oder beiden Methoden.',
        507: 'Beschreibung der Standard-Vergütungsstufe für ortsübliche Heckenpflege; kein bestimmter Pflegezyklus oder Arbeitsumfang.',
        508: 'Beschreibung der höheren Vergütungsstufe anhand beispielhafter Erschwernisse; weder Heckenbreite noch Schnitturnus werden zahlenmäßig vorgeschrieben.',
    }
    for n, reason in no_facts.items():
        r.no(n, reason)

    r.ambiguous(66, 'Der Absatz verbindet einen Fördersatz mit einer verwaisten Fußnote zu AELF-Projektgebietsausnahmen. Ohne Bezug der Fußnote lässt sich weder Gegenstand noch Reichweite einer fachlichen Ausnahme festlegen.')
    r.ambiguous(237, 'Die Nutzungscodeliste enthält bereits im PDF Seite 37 eine fehlende schließende Klammer bei „822 (nur bei H28, 958“. Der Geltungsbereich des H28-Vorbehalts darf nicht geraten werden.')
    for n in [301, 318]:
        r.ambiguous(n, 'Abgeschnittenes Satzende ohne Handlung und ohne Beginn des Zeitfensters. PDF Seite 40 zeigt die Fortsetzung der Röhricht-Mahd-Regel „vor dem 01.03. und nach dem 30.09.“; vor Zusammenführung keine isolierte Septemberfrist extrahieren.')
    r.ambiguous(361, 'Die Gefährdungsklassen sind im Text zu „CC und CC“ verstümmelt. Das PDF Seite 10 zeigt CCWasser1 und CCWasser2; diese nicht im Originaltext vorhandenen Bezeichnungen werden nicht mit erfundenen Evidenzspannen strukturiert.')

    # Individually authored structured decisions. Reuse here is restricted to
    # patterns actually read in every explicitly enumerated occurrence.
    def codes(n, values, *, excluded=False, quote=None, context=None):
        return r.cat(n, 'Nicht förderfähige Nutzungscodes' if excluded else 'Förderfähige Nutzungscodes', values,
                     modality='definition', quote=quote, context=context)

    def combo(n, values, *, required=True, context=None):
        return r.cat(n, 'Erforderliche Grundleistung' if required else 'Zulässige Kombinationspartner', values,
                     modality='condition' if required else 'permission', context=context)

    def condition(n, label, quote=None, **extra):
        return r.cat(n, label, True, modality='condition', quote=quote, **extra)

    def if_then(n, conds, effects):
        return r.rule(n, 'if', condition=all_of(*conds), then=all_of(*effects))

    def location(n, label='Lage in der maßnahmenspezifischen Förderkulisse', **extra):
        return condition(n, label, **extra)

    def whole_pesticide_exception(n):
        r.structured(n, 'Flächendeckender chemischer Pflanzenschutz ist grundsätzlich verboten; nur eine Ausnahmegenehmigung des AELF hebt dieses konkrete Verbot auf.')
        ban = r.action(n, 'Flächendeckenden chemischen Pflanzenschutz einsetzen', 'prohibited', quote='Verzicht auf flächendeckenden chemischen Pflanzenschutz')
        approval = condition(n, 'Ausnahmegenehmigung des AELF für flächigen Pflanzenschutz', quote='AELF kann im Ausnahmefall den flächigen Einsatz genehmigen')
        r.rule(n, 'unless', body=ref(ban), exception=ref(approval))

    def sowing_combination(n, description):
        r.structured(n, 'Die gleichzeitige Förderung von Winterbegrünung und Mulch-/Streifen-/Direktsaat verlangt nach der Reihenkulturernte eine gezielte neue Ansaat; kein generelles jährliches Doppelansaatgebot.')
        together = r.cat(n, 'Kombinierte Förderung auf derselben Fläche im selben Jahr', description)
        sow = r.action(n, 'Winterbegrünung gezielt neu ansäen', temporal={'relative_to': 'Ernte der Reihenkultur im Mulch-/Streifen-/Direktsaatverfahren', 'direction': 'after'})
        if_then(n, [together], [sow])

    # BY 2014, allgemeine Regeln und B10.
    r.cat(4, 'Gärtnerisch genutzte Kulturen', ['Gemüse (NC 610–649)', 'Küchenkräuter, Heil- und Gewürzpflanzen (NC 650–685)', 'Rollrasen (NC 702)', 'Mohn (NC 706)', 'Erdbeeren (NC 707)'], modality='definition')
    codes(5, ['455', '458', '545', '546', '560', '567', '061', '564', '583', '054–062', '591', '592', '705', '720–778', '983', '059', '841', '920', '930', '940', '958', '990', '994', '996'], excluded=True,
          context='Von B10 generell ausgeschlossene Nutzungen; Nutzungscodes sind Kategorien, keine numerischen Grenzwerte.')
    r.structured(8, 'Die Passage enthält drei getrennte Empfängerregeln: Weinbauregistrierung samt Voraussetzungen, Ausschluss öffentlich-rechtlicher Körperschaften/Teilnehmergemeinschaften und B10-Beschränkung auf aktive Betriebsinhaber. Der angehängte Abschnittstitel bleibt Kontext.')
    condition(8, 'Erfassung in der Weinbaukartei', quote='Weinbaubetriebe, die in der Weinbaukartei erfasst sind', scope={'entity': 'holding', 'basis': 'Weinbaubetriebe'})
    condition(8, 'Voraussetzungen nach § 5 Absatz 1 und 2 Weinverordnung', quote='die Voraussetzungen nach § 5 Abs. 1 und 2 der Weinverordnung erfüllen', scope={'entity': 'holding', 'basis': 'Weinbaubetriebe'})
    r.cat(8, 'Ausgeschlossene KULAP-Empfänger', ['Öffentlich-rechtliche Gebietskörperschaften', 'Teilnehmergemeinschaften'], modality='definition', quote='Öffentlich-rechtliche Gebietskörperschaften wie Landkreise und Gemeinden, sowie Teilnehmergemeinschaften können nicht am KULAP teilnehmen.')
    r.cat(8, 'Empfängerstatus B10', 'Aktiver Betriebsinhaber nach Artikel 9 VO (EU) Nr. 1307/2013', applies_to={'measure_codes': ['B10']}, quote='An der Maßnahme B10 „Ökologischer Landbau“ können ausschließlich aktive Betriebsinhaber im Sinne des Artikels 9 der VO (EU) Nr. 1307/2013 teilnehmen.')
    for n, agricultural in [(9, 'Landwirtschaftliche Nutzung'), (178, 'Landwirtschaftliche Nutzung oder Nutzbarkeit')]:
        r.structured(n, 'Drei kumulative Flächenvoraussetzungen sind ausdrücklich genannt: Lage in Bayern, landwirtschaftliche Nutzung bzw. Nutzbarkeit und keine entgegenstehenden Naturschutzauflagen.')
        a = r.cat(n, 'Lage der Antragsfläche', 'Bayern')
        b = condition(n, agricultural)
        c = condition(n, 'Keine entgegenstehenden besonderen Naturschutzauflagen')
        r.rule(n, 'require', body=all_of(a, b, c))
    location(10, context='Die nachfolgende Tabelle legt die jeweilige Kulisse fest; keine bestimmte Kulisse wird aus dem Verweis ergänzt.')
    r.action(12, 'Flächen nach ortsüblichen Normen bewirtschaften', temporal={'anchor': 'commitment_period'}, quote='Der Antragsteller muss die Flächen für die Dauer des Verpflichtungszeitraums nach ortsüblichen Normen bewirtschaften (z. B. Ansaat, Pflege).')
    r.action(12, 'Maßnahmengerechte Bewirtschaftung oder Pflege durchführen', quote='Darüber hinaus ist eine Bewirtschaftung bzw. Pflege entsprechend der jeweiligen Maßnahme durchzuführen.')
    r.structured(13, 'Klärschlamm/Fäkalien sind auf AUM-Flächen verboten. B35–B38 haben den ausdrücklich genannten Bezugszeitraum Aussaatjahr und Folgejahr. Die Viehbesatzberechnung ist eine Definition, keine neue Dichte.')
    r.action(13, 'Klärschlamm und Fäkalien ausbringen', 'prohibited', quote='Klärschlamm und Fäkalien dürfen auf den in AUM einbezogenen Flächen nicht ausgebracht werden.', scope={'entity': 'funded_area', 'basis': 'AUM-Flächen'}, applies_to={'excluded_measure_codes': ['B35', 'B36', 'B37', 'B38']})
    r.action(13, 'Klärschlamm und Fäkalien ausbringen', 'prohibited', temporal={'within': 'im Kalenderjahr der Zwischenfruchtaussaat und im darauffolgenden Kalenderjahr'}, applies_to={'measure_codes': ['B35', 'B36', 'B37', 'B38']})
    r.cat(13, 'Bezugsdaten des jährlichen Viehbesatzes', 'Durchschnittlicher Viehbestand und Flächen des aktuellen Jahres', modality='definition', quote='Für die Ermittlung des jährlichen Viehbesatzes werden der durchschnittliche Viehbestand und die Flächen des aktuellen Jahres herangezogen.')
    r.action(15, 'Obligatorische Grundanforderungen der Cross Compliance einhalten', temporal={'anchor': 'commitment_period'}, context='Listenpunkt unter dem vorherigen Vorspann „Zuwendungsempfänger verpflichten sich …“; konkrete CC-Vorgaben stehen in der referenzierten Broschüre.')
    r.action(16, 'Mindesttätigkeiten einhalten', temporal={'anchor': 'commitment_period'}, context='Listenpunkt unter dem vorherigen Verpflichtungsvorspann; keine Frequenz aus dem Wort Mindesttätigkeiten abgeleitet.')
    r.action(17, 'Relevante Mindestanforderungen für Phosphatdünger und Pflanzenschutzmittel beachten', temporal={'anchor': 'commitment_period'}, scope={'entity': 'holding', 'basis': 'Auch bei Förderung nur einer Teil- oder Einzelfläche'}, quote='die Mindestanforderungen für die Anwendung phosphathaltiger Düngemittel und Pflanzenschutzmittel zu beachten, die mit den spezifischen Agrarumwelt-Klima-Verpflichtungen der jeweiligen Vorhabenart in direktem Zusammenhang stehen (relevante Grundanforderungen).')
    r.action(19, 'Zahlungsantrag im Mehrfachantrag stellen', temporal={'recurrence': 'annual'}, quote='Zusätzlich ist ein jährlicher Zahlungsantrag im Rahmen des Mehrfachantrags zu stellen.')
    r.action(20, 'Maßnahmenflächen mit Maßnahmen-Code im Grundantrag angeben', temporal={'anchor': 'Grundantragstellung'}, action={'method': 'Feldstücksdruckliste oder AUM-Spalte der FNN-Kopie'}, scope={'basis': 'Einzelflächenmaßnahmen und im Text genannte Sperrcodes'})
    r.action(20, 'Feldstücksdruckliste oder FNN-Kopie dem Grundantrag beifügen', quote='Die Feldstücksdruckliste bzw. die Kopie des FNN ist daher grundsätzlich dem Grundantrag beizufügen.')
    r.action(21, 'Alle Tiere und relevanten Flächen im Zahlungsantrag angeben', temporal={'recurrence': 'annual'}, action={'method': 'Viehverzeichnis und Flächen- und Nutzungsnachweis'}, scope={'entity': 'holding', 'basis': 'Alle Tiere, landwirtschaftlich genutzte Flächen und beim VNP beantragte nutzbare Flächen'})
    r.action(21, 'Aktuelle Nutzungscodes des jeweiligen Mehrfachantrags verwenden', quote='Dabei ist auf die jeweils aktuellen Nutzungscodes (NC) aus der o. g. Anleitung zum Ausfüllen des FNN beim jeweiligen Mehrfachantrag zu achten.')
    r.structured(22, 'Grundsatz ganze Feldstücke und ausdrücklich bezeichnete Ausnahmen für Teilflächen werden getrennt geführt; aus einer Ausnahme wird keine Pflicht zur Teilflächenbeantragung.')
    exceptions = ['B34', 'B35', 'B36', 'B37', 'B38', 'B47', 'B48', 'B51', 'B55']
    r.cat(22, 'Umfang der in eine Fördermaßnahme einbezogenen Flächeneinheit', 'Ganzes Feldstück', applies_to={'excluded_measure_codes': exceptions}, quote='In eine Fördermaßnahme können grundsätzlich nur ganze Feldstücke einbezogen werden.')
    r.action(22, 'Maßnahme auf Teilflächen eines Feldstücks beantragen', 'permitted', applies_to={'measure_codes': exceptions})
    r.action(23, 'VNP-Bewertungsblatt bei der uNB ausfüllen', temporal={'relative_to': 'Antragstellung am AELF', 'direction': 'before'}, action={'recipient': 'Zuständige untere Naturschutzbehörde'})
    r.action(23, 'VNP-Bewertungsblatt dem Antrag beifügen')
    r.structured(25, 'Flächenzugänge sind von der laufenden einzelflächenbezogenen Bewilligung ausgeschlossen; für ihre Förderung ist ein eigener Grundantrag nötig. Die ausdrücklich genannten Maßnahmen ohne festen Feldstücksbezug bleiben ausgenommen.')
    ex25 = ['B26', 'B35', 'B36', 'B37', 'B38', 'B47', 'B52']
    r.action(25, 'Zusatzflächen in einen bestehenden Bewilligungsbescheid aufnehmen', 'prohibited', temporal={'anchor': 'commitment_period'}, scope={'basis': 'Einzelflächenbezogene Maßnahmen'}, applies_to={'excluded_measure_codes': ex25})
    r.action(25, 'Grundantrag für die Förderung von Flächenzugängen stellen', modality='condition', applies_to={'excluded_measure_codes': ex25}, scope={'basis': 'Einzelflächenbezogene Maßnahmen'}, quote='Für Flächenzugänge bzw. eine Ausweitung der Fläche einer Maßnahme kann nur dann eine Zuwendung gewährt werden, wenn hierfür ein entsprechender Grundantrag gestellt wird.')
    r.fact(25, 'Verpflichtungszeitraum der einzelflächenbezogenen Bewilligung', kind='duration', op='eq', value=5, unit='year', dimension='duration', quote='5-jährigen Verpflichtungszeitraums', scope={'basis': 'Einzelflächenbezogene Maßnahmen'}, applies_to={'excluded_measure_codes': ex25})
    r.structured(26, 'Bei Flächenzuwachs gilt grundsätzlich die Einbeziehung unter bisherigen Bedingungen. Als ausdrücklich erlaubte Alternative kann eine neue, mindestens gleich strenge Gesamtflächenverpflichtung beantragt werden.')
    growth = condition(26, 'Vergrößerung der landwirtschaftlich genutzten Fläche im Verpflichtungszeitraum')
    included = r.action(26, 'Zusatzflächen unter bisherigen Verpflichtungen einbeziehen', temporal={'anchor': 'restlicher Bewilligungszeitraum'}, action={'method': 'Mitteilung im FNN des Mehrfachantrags'})
    replacement = r.action(26, 'Neue Verpflichtung für die gesamte Fläche beantragen', modality='condition', temporal={'within': 'AUM-Antragszeitraum'}, context='Alternative zur Einbeziehung in die bestehende Bewilligung')
    strictness = condition(26, 'Neue Bedingungen mindestens so strikt wie die bisherigen')
    r.rule(26, 'if', condition=ref(growth), then=any_of(included, all_of(replacement, strictness)))
    for fact in r.out[26]['facts']:
        fact['applies_to'] = {'measure_codes': ['B10', 'B20', 'B21', 'B22', 'B23', 'B25', 'B44', 'B45', 'B46', 'B50']}
    r.structured(27, 'Die Meldung beim Übergang an andere Personen ist eine Bedingung für Rückzahlungsfreiheit; sie wird nicht als pauschaler Flächenabgangstatbestand behandelt. Innerbetriebliche Umnutzung/Bebauung bleibt ausdrücklich ausgenommen.')
    transfer = condition(27, 'Betrieb oder Förderfläche geht während der Verpflichtung auf eine andere Person über')
    notice = r.action(27, 'Übergang dem AELF rechtzeitig mitteilen', modality='condition', temporal={'within': 'spätestens mit dem folgenden Mehrfachantrag'}, action={'recipient': 'AELF'})
    no_repayment = r.cat(27, 'Rückzahlung bei mitgeteiltem Übergang an andere Personen', 'Keine Rückerstattung der auf die abgegebenen Flächen entfallenden Zuwendungen', modality='consequence')
    if_then(27, [transfer, notice], [no_repayment])
    r.structured(29, 'Ein beantragter Wechsel ist nur zu höherem Extensivierungsgrad erlaubt und löst einen neuen fünfjährigen Zeitraum aus; die neue Dauer ist bedingt durch den Wechsel.')
    switch = r.action(29, 'Zu einer Maßnahme höheren Extensivierungsgrads wechseln', 'permitted', temporal={'within': 'AUM-Antragszeitraum'}, action={'method': 'Grundantrag'})
    duration = r.fact(29, 'Neuer Verpflichtungszeitraum bei Maßnahmenwechsel', kind='duration', op='eq', value=5, unit='year', dimension='duration', quote='neuer 5-jähriger Verpflichtungszeitraum')
    switched = condition(29, 'Beantragter Wechsel zu höherem Extensivierungsgrad wird vollzogen')
    if_then(29, [switched], [duration])
    r.action(30, 'Zwischen KULAP- und VNP-Maßnahmen wechseln', 'prohibited', temporal={'anchor': 'commitment_period'}, quote='Ein Wechsel zwischen KULAP- und VNP-Maßnahmen innerhalb des Verpflichtungszeitraums ist jedoch ausgeschlossen.')
    r.cat(31, 'Förderprogramm derselben Fläche', 'Entweder KULAP oder VNP nach jeweiliger Förderkulisse', quote='Die Förderung von Flächen kann grundsätzlich nur entweder über KULAP oder VNP gemäß der jeweiligen Förderkulisse erfolgen.')
    r.action(33, 'Dieselbe Maßnahme auf derselben Fläche zusätzlich aus einem anderen Programm fördern', 'prohibited', scope={'entity': 'funded_area', 'basis': 'Bereits nach einer AUM dieses Merkblatts geförderte Fläche'})
    r.structured(34, 'B02-Kennzeichnung ist an die beschriebene Überschneidung rechtsverbindlicher Auflagen mit anderweitig bezahlten Verpflichtungen gebunden. Die Liste der Rechtsakte enthält keine Zeit- oder Flächengrenzwerte.')
    overlap = condition(34, 'Rechtliche Beschränkung überschneidet sich mit relevanter AUM-Verpflichtung')
    other_funds = condition(34, 'Sonstige öffentliche oder private Mittel für die identische Beschränkung')
    mark = r.action(34, 'Betroffene Flächen im FNN mit B02 kennzeichnen', quote='Entsprechende Flächen sind im FNN mit B02 zu kennzeichnen.')
    if_then(34, [overlap, other_funds], [mark])
    r.structured(35, 'Kennzeichnung mit B02 ist auf die genannten Auflagenüberschneidungen in Wasserschutz- bzw. ankaufsgeförderten Flächen begrenzt. Bei Pachtflächen muss die Ankaufsförderung mit dem Eigentümer geklärt werden.')
    overlap = condition(35, 'Auflagenüberschneidung in Wasserschutz- oder zweckgebunden ankaufsgeförderter Fläche')
    mark = r.action(35, 'Betroffene Flächen im FNN mit B02 kennzeichnen', quote='Entsprechende Flächen sind im FNN mit B02 zu kennzeichnen.')
    if_then(35, [overlap], [mark])
    r.action(35, 'Ankaufsförderung einer Pachtfläche mit dem Eigentümer klären', quote='Ob eine Pachtfläche ankaufsgefördert wurde, ist mit dem Eigentümer der Fläche abzuklären.', scope={'basis': 'Pachtflächen'}, action={'recipient': 'Eigentümer der Fläche'})
    r.structured(39, 'Zusätzliche Naturschutzmaßnahmen sind bei fehlender Auflagenidentität kombinierbar; alle eigentlichen Maßnahmenauflagen bleiben verbindlich. Die anschließenden Sanktionsfolgen ergeben keine zusätzlichen Managementwerte.')
    distinct = condition(39, 'Keine ganze oder teilweise Identität der zusätzlichen Naturschutzmaßnahme mit Förderauflagen')
    allowed = r.action(39, 'Erforderliche zusätzliche Naturschutzmaßnahmen auf derselben Fläche kombinieren', 'permitted')
    if_then(39, [distinct], [allowed])
    r.action(39, 'Alle Auflagen und Verpflichtungen der jeweiligen Maßnahme einhalten', quote='Unabhängig von der Überschneidungsrelevanz sind alle für die jeweilige Maßnahme geltenden Auflagen und Verpflichtungen einzuhalten.')

    # B20 bis B40.
    whole_pesticide_exception(42)
    r.cat(43, 'Förderfähige Grünlandnutzungen', ['Wiesen', 'Mähweiden', 'Weiden einschließlich Neuansaat', 'Hutungen', 'Sommerweiden für Wanderschafe', 'Anerkannte Almen und Alpen'], modality='definition')
    r.cat(43, 'Von der Zuwendung ausgeschlossene Grünlandnutzung', 'Streuwiese', modality='definition', quote='Streuwiesen sind von der Zuwendung ausgeschlossen.')
    whole_pesticide_exception(46)
    r.cat(47, 'Förderfähige Flächenart', 'Anerkannte Almen und Alpen (NC 455)')
    codes(50, ['455', '458', '545', '546', '567', '564', '583', '591', '592', '821–854', '857'], excluded=True)
    r.cat(50, 'Weitere ausgeschlossene Förderflächen', 'Flächen in Maßnahmen mit generellem Verbot organischer Düngung', modality='definition', quote='Zudem werden alle Flächen, die in Maßnahmen mit generellem Verbot einer organischen Düngung (B30, B34, B48 bestimmte VNP-Maßnahmen) einbezogen sind, nicht gefördert.')
    r.cat(54, 'Hauptnutzung der Umwandlungsfläche', ['Wiese', 'Weide', 'Mähweide'], temporal={'start_event': 'erstes Verpflichtungsjahr', 'anchor': 'gesamter Verpflichtungszeitraum'}, modality='obligation')
    for n in [55, 229]:
        r.structured(n, 'Die Fläche muss in beiden unmittelbar vor dem ersten Verpflichtungsjahr liegenden Jahren als Acker-Hauptnutzung bewirtschaftet worden sein; mindestens diese zwei Vorjahre sind notwendig, eine längere Ackervornutzung wird nicht ausgeschlossen.')
        r.fact(n, 'Vornutzung als Ackerfläche', kind='duration', op='gte', value=2, unit='year', dimension='duration', modality='condition', temporal={'relative_to': 'erstes Verpflichtungsjahr', 'direction': 'before', 'period_reference': 'beide unmittelbar vorangehenden Kalenderjahre'}, quote='in den beiden Vorjahren des ersten Verpflichtungsjahrs in der Hauptnutzung als Ackerflächen')
    r.structured(56, 'Das Verbot wendender oder lockernder Bearbeitung gilt bei einer Grünlanderneuerung ab dem zweiten Verpflichtungsjahr; weder die Erneuerung noch eine jährliche Bodenbearbeitung wird verlangt.')
    renewal = condition(56, 'Grünlanderneuerung ab dem zweiten Verpflichtungsjahr')
    till = r.action(56, 'Wendende oder lockernde Bodenbearbeitung durchführen', 'prohibited')
    if_then(56, [renewal], [till])
    for n in [57, 63, 108]:
        location(n, context='Gebietskulissen gemäß Abschnitt B Nummer 2a; räumliche Abgrenzung bleibt im Verweis.')
    codes(59, ['441'], quote='Förderfähig ist Grünlandeinsaat (NC: 441).')
    r.action(64, 'Geförderte Grünlandflächen umbrechen', 'prohibited', scope={'entity': 'funded_area'})
    r.cat(65, 'Förderfähige Grünlandnutzungen', ['Wiesen', 'Weiden', 'Mähweiden einschließlich Neuansaat (NC 441, 451–453)'], modality='definition')
    r.action(68, 'Grünstreifen düngen, außer Kalkung', 'prohibited', scope={'entity': 'measure_area', 'basis': 'Eingesäter oder beibehaltener Grünstreifen'})
    r.structured(69, 'Jährlich ist mindestens eine Pflege durch Mahd, Beweidung oder Mulchen erforderlich. Die drei genannten Pflegearten sind Alternativen und werden nicht als drei kumulative Pflichten modelliert.')
    methods = []
    for label in ['Grünstreifen mähen', 'Grünstreifen beweiden', 'Grünstreifen mulchen']:
        methods.append(r.fact(69, label, kind='frequency', op='gte', value=1, unit='event', dimension='frequency', modality='condition', temporal={'recurrence': 'annual'}))
    r.rule(69, 'require', body=any_of(*methods))
    r.structured(70, 'Eine Zahlung setzt Ackernutzung des umgebenden Feldstücks im betreffenden Verpflichtungsjahr voraus. Ausschlusscodes bleiben kategorische Nutzungsmerkmale, keine Zahlenfilter für Flächengrößen.')
    r.cat(70, 'Nutzung des Feldstücks im Förderjahr', 'Ackerfläche', temporal={'anchor': 'jeweiliges Verpflichtungsjahr'}, quote='Eine Zuwendung für die Grünstreifen ist nur in den Verpflichtungsjahren möglich, in denen das Feldstück, auf dem die Grünstreifen angelegt sind, als Ackerfläche genutzt wird.')
    codes(70, ['062', '545', '560', '591', '421–428', '801', '802', '804', '821–857', '912–999'], excluded=True, context='Keine Zuwendung im Jahr dieser Nutzung des Feldstücks')
    codes(72, ['054', '056', '058', '062', '421–424', '428', '441', '591'])
    r.structured(77, 'Zwischenfrucht oder Untersaat bilden die Grundalternativen. Auf Acker folgt grundsätzlich Sommerung oder Stilllegung; ausschließlich die genannten Futterkulturen dürfen stattdessen als Hauptfrucht fortgeführt werden.')
    cover = r.action(77, 'Zwischenfrucht anbauen', modality='condition', temporal={'relative_to': 'Ernte der Hauptfrucht', 'direction': 'after'})
    undersow = r.action(77, 'Untersaat ansäen oder beibehalten', modality='condition')
    r.rule(77, 'require', body=any_of(cover, undersow))
    arable = r.cat(77, 'Ort der Winterbegrünung', 'Ackerfläche')
    summer = r.action(77, 'Sommerung als folgende Hauptfrucht anbauen', modality='condition')
    fallow = r.action(77, 'Folgefläche stilllegen', 'permitted', action={'target': 'NC 062, 545, 560 oder 591'})
    retain = r.action(77, 'Genannte Futter-Zwischenfrucht als Hauptfrucht belassen', 'permitted', temporal={'year_offset': 1}, action={'target': 'Klee, Kleegras, Luzerne, Gras oder Klee-Luzerne-Gemisch (NC 421–428, 941)'})
    r.rule(77, 'if', condition=ref(arable), then=any_of(summer, fallow, retain))
    r.cat(78, 'Begrünung der Dauerkulturfläche', ['Dauerhafte Grassamenmischung', 'Zwischenfrucht'], modality='obligation', scope={'basis': 'Dauerkulturflächen'}, context='Eine Neuansaat der dauerhaften Grassamenmischung ist ausdrücklich nicht zwingend.')
    for n in [79, 89]:
        r.action(n, 'Erosions- und nitratmindernden Pflanzenbestand herstellen', temporal={'end_event': 'Vegetationsende'}, context='Ausreichende Bestandswirkung ist qualitativ vorgegeben; keine unbelegte Deckungsquote oder Pflanzenzahl.')
    for n in [80, 90]:
        r.action(n, 'Zwischenfrucht chemisch mit Pflanzenschutzmitteln behandeln', 'prohibited', temporal={'start_event': 'Aussaat der Zwischenfrucht bzw. Untersaat'}, scope={'basis': 'Zwischenfruchtbestand'})
    for n in [81, 91]:
        r.action(n, 'Aufwuchs der Zwischenfrucht oder Untersaat nichtmechanisch beseitigen', 'prohibited', context='Nur mechanische Beseitigung ist zulässig; kein selbständiges Gebot, den Aufwuchs zu beseitigen.')
    sowing_combination(82, 'Winterbegrünung und Mulch-/Streifen-/Direktsaatverfahren')
    condition(83, 'Begrünungsfläche im aktuellen FNN des Antragstellers erfasst')
    r.action(88, 'Wildtiergerechte Zwischenfrucht mit QBB-Äsungs- und Deckungsmischung ansäen', scope={'basis': 'Ackerflächen oder Dauerkulturen'})
    sowing_combination(92, 'Winterbegrünung mit Wildsaaten und Mulch-/Streifen-/Direktsaatverfahren')
    r.structured(93, 'Die Fläche muss im selben Jahr mit einer Hauptfrucht bestellt und im aktuellen FNN erfasst gewesen sein; zwei kumulative Eingangsvoraussetzungen.')
    main_crop = condition(93, 'Fläche im jeweiligen Jahr mit Hauptfrucht bestellt')
    recorded = condition(93, 'Fläche im aktuellen FNN des Antragstellers erfasst')
    r.rule(93, 'require', body=all_of(main_crop, recorded))
    r.structured(99, 'Die Vorjahresteilnahme an B35/B36 oder B47 sperrt diese Folgeförderung; der Ausschluss bezieht sich auf die identische Fläche und das unmittelbar vorherige Verpflichtungsjahr.')
    prior = r.cat(99, 'Vorjahresmaßnahme derselben Fläche', ['B35', 'B36', 'B47'], temporal={'year_offset': -1, 'anchor': 'commitment_year'})
    current = r.action(99, 'Fläche in B37/B38 einbeziehen', 'prohibited', applies_to={'measure_codes': ['B37', 'B38']})
    if_then(99, [prior], [current])
    r.action(101, 'Zwischenfruchtaufwuchs nutzen', 'prohibited', action={'target': 'Zum Beispiel Futternutzung oder Verwertung in Biogasanlagen'})
    r.action(102, 'Winterzwischenfrucht im Frühjahr chemisch abspritzen', 'prohibited', temporal={'within': 'Frühjahr'})
    r.action(106, 'Ausgeschlossene Intensivfrüchte anbauen', 'prohibited', action={'target': 'Winterweizen, Raps, Mais, Kartoffeln, Körnerleguminosen und Feldgemüse'})
    r.structured(107, 'Der Rübenanbau ist ausdrücklich erlaubt. Die Nichtzahlung im Rübenjahr wird im Kontext erhalten, aber nicht als Anbauverbot oder Mengenwert modelliert.')
    r.action(107, 'Rüben anbauen', 'permitted', quote='Der Anbau von Rüben ist zulässig.', context='Keine Prämie für die betroffenen Flächen im Rübenanbaujahr.')
    r.cat(111, 'Förderfähige Grünlandnutzungen', ['Wiesen', 'Mähweiden', 'Weiden', 'Hutungen', 'Sommerweiden für Wanderschafe (NC 451–454, 460)'], modality='definition')
    r.structured(114, 'Zulässige Grünlandnutzung und unmittelbare Waldnachbarschaft sind getrennte Kriterien. Eine AELF-Genehmigung kann nur die Waldnachbarschaft ersetzen.')
    land = r.cat(114, 'Förderfähige Flächenart', 'Wechselgrünland, Wiese oder Mähweide einschließlich Neuansaat (NC 428, 441, 451, 452)')
    forest = location(114, 'Unmittelbares Angrenzen der Fläche an Wald')
    approval = condition(114, 'AELF-Ausnahmegenehmigung von unmittelbarer Waldnachbarschaft')
    r.rule(114, 'require', body=all_of(land, any_of(forest, approval)))
    r.fact(117, 'Verschiedene Hauptfruchtarten', kind='quantity', op='gte', value=5, unit='count', dimension='crop_species_count', temporal={'recurrence': 'annual', 'anchor': 'commitment_year'}, scope={'entity': 'holding'}, quote='mind. fünf verschiedenen Hauptfruchtarten im Betrieb in jedem Verpflichtungsjahr')
    r.cat(118, 'Definition einer Hauptfruchtart', 'Grundsätzlich jede einzelne Nutzungsart der jährlich gültigen NC-Liste', modality='definition')
    r.cat(119, 'Gemeinsame Hauptfruchtart Mais', ['NC 171', 'NC 411'], modality='definition')
    r.cat(119, 'Gemeinsame Hauptfruchtart Kartoffeln', ['NC 601', 'NC 602'], modality='definition')
    r.cat(120, 'Leguminosen und leguminosenhaltige Gemenge', ['Klee (421)', 'Kleegras (422)', 'Luzerne (423)', 'Klee-/Luzerne-Gemisch (425)', 'Klee-/Luzernesamenvermehrung (913)', 'Sonstige Hülsenfrüchte (240, 290)'], modality='definition', quote='Leguminosen oder ein Gemenge, das Leguminosen enthält, sind: – Klee (NC: 421) – Kleegras (NC: 422) – Luzerne (NC: 423) – Klee-/Luzerne-Gemisch (NC: 425) – Klee-/Luzernesamenvermehrung für (NC: 913) – Sonstige Hülsenfrüchte (NC: 240, 290)')
    r.cat(120, 'Großkörnige Leguminosen für B45/B46', ['Erbsen (210, GPS 486)', 'Bohnen (220, GPS 487)', 'Lupinen (230, GPS 488)', 'Erbsen/Bohnen-Gemenge (240)', 'Körnerleguminosen/Getreide-Gemenge (250, GPS 485)', 'Linsen (292)', 'Sojabohnen (330)'], modality='definition', applies_to={'measure_codes': ['B45', 'B46']})
    r.cat(121, 'Nicht als Hauptfrucht zählende Ackerflächen', 'Aus der landwirtschaftlichen Produktion genommene Flächen (NC 054, 056, 058, 062, 545, 560, 564, 591, 941, 996)', modality='definition')

    # B47 bis B58 und VNP-Acker.
    r.action(129, 'Blütenreichen Bestand als Wirts-, Nahrungs- oder Schutzpflanzen etablieren', modality='condition', scope={'basis': 'In der Regel wechselnde Ackerflächen'}, action={'target': 'Wildtiere, Bienen oder Nützlinge'})
    r.action(130, 'Förderfläche mit QBB-Saatgut neu einsäen', temporal={'recurrence': 'annual'}, scope={'entity': 'funded_area'})
    codes(131, ['054', '056', '058', '062', '560'])
    r.action(136, 'Lage der Blüh-Ackerflächen im Verpflichtungszeitraum wechseln', 'prohibited', temporal={'anchor': 'commitment_period'}, scope={'entity': 'funded_area'})
    r.structured(137, 'Nur bei misslungener Etablierung im Ansaatjahr sind eine AELF-Meldung und Neubestellung bis zum Frühjahr des Folgejahrs vorgeschrieben; kein erfundenes kalendertägliches Fristdatum.')
    failed = condition(137, 'Geeigneter Bestand im Aussaatjahr nicht etabliert')
    notice = r.action(137, 'AELF über misslungene Etablierung informieren', action={'recipient': 'AELF'})
    resow = r.action(137, 'Fläche neu bestellen', temporal={'year_offset': 1, 'within': 'spätestens im Frühjahr'})
    if_then(137, [failed], [notice, resow])
    codes(138, ['054', '056', '058', '062', '560'])
    r.structured(143, 'PDF Seite 34 bestätigt, dass dieser Satz den zuvor abgetrennten B50-Vorspann fortsetzt: B20, B21 oder B10 sind alternative notwendige Kombinationsmaßnahmen.')
    combo(143, ['B20', 'B21', 'B10'], context='Notwendige Kombination für B50; Alternativen, keine gemeinsame Pflicht zu allen drei Maßnahmen.')
    codes(144, ['451–453', '421–428', '441'])
    r.structured(145, 'Nur Milcherzeuger sind antragsberechtigt. Der Text nennt alternativ Milchgeldabrechnung oder behördlich registrierte Direktvermarktung samt Milchgütenachweis.')
    milk = r.cat(145, 'Antragsberechtigter Betriebszweig', 'Milcherzeuger')
    receipt = condition(145, 'Milchgeldabrechnung als Nachweis')
    registered = condition(145, 'Registrierung als direktvermarktender Milcherzeuger')
    quality = condition(145, 'Nachweis der Einhaltung der Milchgüteverordnung')
    r.rule(145, 'require', body=all_of(milk, any_of(receipt, all_of(registered, quality))))
    codes(149, ['451', '452'])
    r.action(152, 'Ständige Behirtung durch Personal sicherstellen', modality='condition', scope={'basis': 'Staatlich anerkannte Alm/Alpe'})
    r.cat(156, 'Förderfähige Rebflächen', 'Bestockte Steil- und Terrassenlagen mit erschwerter Bewirtschaftung durch Hangneigung oder Stützmauern')
    location(156, 'Lage innerhalb der LWG-Kartierung der Steil- und Terrassenlagen im Regelfall', quote='Zu fördernde Rebflächen müssen grundsätzlich innerhalb der von der Bayerischen Landesanstalt für Weinbau und Gartenbau (LWG) durchgeführten Kartierung der Steil- und Terrassenlagen liegen.')
    r.action(157, 'Weinbau-Förderung zur Umstrukturierung oder Sortenumstellung beantragen', 'prohibited', temporal={'anchor': 'commitment_period'}, action={'target': 'Bayerisches Programm zur Stärkung des Weinbaus, Teil A'})
    r.action(163, 'Bestehende oder neu gepflanzte Streuobstbäume erhalten', modality='condition', quote='Förderfähig ist der Erhalt von bestehenden oder neu gepflanzten Streuobstbäumen.')
    r.cat(163, 'Streuobstdefinition', 'Hochstamm-Kernobst, Steinobst oder Nussbäume auf landwirtschaftlich genutzter Fläche; Einzelbäume, Gruppen, Reihen oder extensiver Bestand', modality='definition')
    r.structured(164, 'Eine bestehende Zweckbindungsfrist aus der Naturschutz-/Landschaftspflegeförderung sperrt die zusätzliche Aufnahme der betroffenen Bäume in KULAP; keine feste Fristlänge wird ergänzt.')
    binding = condition(164, 'Zweckbindungsfrist einer Streuobstförderung aus Naturschutz/Landschaftspflege läuft')
    enrolled = r.action(164, 'Bereits geförderte Streuobstbäume in KULAP einbeziehen', 'prohibited')
    if_then(164, [binding], [enrolled])
    codes(165, ['821', '833', '834', '838'], excluded=True)
    r.structured(169, 'Empfängerkreis für B58 und VNP-Teiche wird getrennt nach Einzelbewirtschaftenden und erlaubten Zusammenschlüssen erfasst; KMU-Beschränkung und Unternehmensausschlüsse sind kategoriale Förderbedingungen.')
    r.cat(169, 'Zuwendungsempfänger B58', 'Bewirtschafter von Teichen unabhängig von der Teichflächengröße', applies_to={'measure_codes': ['B58']})
    r.cat(169, 'Zuwendungsempfänger VNP-Teiche', 'Teichbewirtschafter einschließlich der genannten Zusammenschlüsse, Jagdgenossenschaften, Naturschutzvereine und Landschaftspflegeverbände', scope={'basis': 'VNP-Biotoptyp Teiche'})
    r.cat(169, 'Unternehmensgröße der Zuwendungsempfänger', 'Kleine und mittlere Unternehmen gemäß Anhang I VO (EU) Nr. 1388/2014')
    r.cat(169, 'Ausgeschlossene Unternehmen', ['Unternehmen in Schwierigkeiten', 'Unternehmen mit offenen EU-Rückforderungsanordnungen'], modality='definition')
    r.structured(171, 'Die Passage kombiniert einen klaren Ausschluss bestimmter Ackerkulturen mit mindestens zwei Wintergetreideanbauten im Verpflichtungszeitraum. Kein jährlicher Zweifachanbau und keine Zahl aus Nutzungscodes.')
    r.action(171, 'Ausgeschlossene Kulturen auf H11-Flächen anbauen', 'prohibited', action={'target': 'Mais, Zuckerrüben, Kartoffeln, Klee, Kleegras, Luzerne, Ackergras, Klee-Luzerne-Gemisch'})
    r.fact(171, 'Anbau von Wintergetreide', kind='frequency', op='gte', value=2, unit='event', dimension='frequency', temporal={'anchor': 'commitment_period'}, quote='mind. 2 Winterungen (Getreide) innerhalb des Verpflichtungszeitraums')
    r.action(172, 'Untersaat einbringen', 'prohibited')
    codes(173, ['560'], excluded=True)
    r.structured(175, 'Im einen Brachejahr ist die Beantragung als ökologische Vorrangfläche erlaubt; bei dieser Beantragung bleiben die VNP-Pflichten trotz Nichtauszahlung verbindlich.')
    brache = condition(175, 'Brachejahr im Verpflichtungszeitraum')
    claim = r.action(175, 'Brache als ökologische Vorrangfläche beantragen', 'permitted', action={'target': 'Brachliegende Flächen, NC 062'}, temporal={'recurrence': 'once', 'anchor': 'commitment_period'})
    duties = r.action(175, 'VNP-Verpflichtungen und Auflagen im Vorrangflächenjahr einhalten')
    if_then(175, [brache], [claim])
    claimed = condition(175, 'Brache wird als ökologische Vorrangfläche beantragt')
    if_then(175, [claimed], [duties])
    advised = condition(179, 'Naturschutzfachliches Beratungsgespräch durchgeführt')
    consent = condition(179, 'Zustimmung der unteren Naturschutzbehörde zur Zuwendung')
    r.rule(179, 'require', body=all_of(advised, consent))
    r.cat(180, 'Zulässige VNP-Gebietskulissen', ['Gesetzlich geschützte Biotope nach den genannten BNatSchG-/BayNatSchG-Tatbeständen', 'Genannte Nationalparke, Schutzgebiete, kartierte Biotope oder gleichwertige Flächen', 'Flächen mit FFH-Lebensraumtypen/-Arten, Vogelschutzbezug oder BayernNetzNatur', 'Für Natur-/Artenschutz bereitgestellte Einzelflächen naturschutzfachlicher Programme und Pläne'], context='Eine der aufgezählten Gebietskulissen genügt; Paragraphen-, Artikel- und Nummernangaben sind Rechtsverweise.')

    r.cat(182, 'Vornutzung der Förderfläche', 'Ackerfläche', temporal={'relative_to': 'erstes Verpflichtungsjahr', 'direction': 'before', 'period_reference': 'unmittelbares Vorjahr'})
    r.action(183, 'Fläche brachlegen und anschließend selbst begrünen lassen')
    codes(184, ['560'])
    r.action(187, 'Maßnahmenfläche als ökologische Vorrangfläche beantragen', 'permitted', action={'target': 'Brachliegende Flächen, NC 062'})
    r.structured(188, 'Bei Beantragung als ökologische Vorrangfläche bleiben die VNP-Auflagen verbindlich; fehlende Auszahlung begründet keine Ausnahme von der Bewirtschaftung.')
    e = condition(188, 'Fläche im betreffenden Jahr als ökologische Vorrangfläche beantragt')
    duty = r.action(188, 'VNP-Verpflichtungen und Auflagen einhalten', temporal={'anchor': 'Jahr der Vorrangflächenbeantragung'})
    if_then(188, [e], [duty])
    for n in [190, 193, 196, 199, 203, 206, 220]:
        combo(n, ['H11'], context='Nur mit der Grundleistung H11 kombinierbar; keine selbständige Einzelleistung.')
    for n in [198, 201]:
        r.structured(n, 'Die W02-Überschrift enthält ein eigenständiges qualifizierendes Förderkriterium: mindestens 5 km einfache Anfahrt. Keine Verdoppelung zur Hin- und Rückfahrstrecke.')
        r.fact(n, 'Einfache Anfahrt zur Bewirtschaftungsfläche', kind='quantity', op='gte', value=5, unit='km', dimension='distance', modality='condition', applies_to={'measure_codes': ['W02']})
    r.cat(211, 'Förderfähige Stoppelfrüchte', ['Getreide (NC 112–157, 470–482) außer Mais', 'Körnerleguminosen (NC 210–292, 330)', 'Ölsaaten (NC 311–393)'], modality='definition')
    combo(212, ['H11'], context='W05 als Zusatzleistung, nur mit H11.')
    r.action(214, 'Einzelleistung mit Grund- oder Zusatzleistungen kombinieren', 'prohibited', scope={'basis': 'Als Einzelleistung beantragte Stoppelbrache H15'})
    combo(216, ['H12', 'H13', 'H14'])
    r.action(219, 'Streuobstbäume erhalten')
    r.action(223, 'Streuobstbäume erhalten')
    r.structured(224, 'W07 ist als Zusatzleistung nur mit H21–H26 und in Lebensraum B, D oder F kombinierbar; in Lebensraum F ist diese Kombination ausdrücklich verpflichtend.')
    base = combo(224, ['H21', 'H22', 'H23', 'H24', 'H25', 'H26'])
    habitat = r.cat(224, 'Zulässiger Wiesenlebensraum für W07', ['B', 'D', 'F'])
    r.rule(224, 'require', body=all_of(base, habitat))
    orchard = r.cat(224, 'Wiesenlebensraum', 'F')
    required_w07 = r.action(224, 'Grundleistung mit W07-Streuobsterhalt kombinieren')
    if_then(224, [orchard], [required_w07])
    r.action(227, 'Unkraut mechanisch oder thermisch bekämpfen', 'prohibited', quote='U01 – Verzicht auf mechanische und thermische Unkrautbekämpfung.')
    combo(227, ['H11'], context='U01 ist nur mit H11 kombinierbar.')
    r.action(230, 'Dauergrünland umbrechen', 'prohibited', scope={'entity': 'holding', 'holding': 'entire_farm', 'area': 'permanent_grassland'})
    r.structured(232, 'Die Kombination mit H21–H26 ist erlaubt, bei Wiesen im Erschwernisausgleich jedoch ausgeschlossen; kein pauschales Gebot zur Kombination.')
    allowed_partners = combo(232, ['H21', 'H22', 'H23', 'H24', 'H25', 'H26'], required=False)
    ea = condition(232, 'Wiese im Erschwernisausgleich')
    combined = r.action(232, 'Umwandlungsmaßnahme mit H21–H26 kombinieren', 'prohibited')
    if_then(232, [ea], [combined])
    r.rule(232, 'if', condition=neg(ea), then=ref(allowed_partners))
    codes(233, ['441'])
    r.action(239, 'Wiesenfläche brachlegen')
    codes(240, ['567'])
    r.action(241, 'H29 mit anderen Leistungen kombinieren', 'prohibited', applies_to={'measure_codes': ['H29']})
    r.action(244, 'H30 mit Zusatzleistungen kombinieren', 'prohibited', applies_to={'measure_codes': ['H30']})
    codes(245, ['451'])
    for n in [247, 252]:
        r.structured(n, 'Die genannten H-/F-Codes sind die zulässigen Kombinationspartner. Das Wort „sowie“ wird nicht zu einer Pflicht zur gleichzeitigen Teilnahme an allen Grundleistungen umgedeutet.')
        combo(n, ['H20', 'H21', 'H22', 'H23', 'H26', 'F22', 'F23', 'F26'], required=False, context='Ausschließlich diese Grundleistungen sind als Kombinationspartner genannt; konkrete Mehrfachkombination folgt dem Maßnahmenkontext.')
    r.structured(250, 'H27 darf in Lebensraum F mit H28 kombiniert werden; in A und G ist jede Kombination mit anderen Leistungen ausgeschlossen. Die unterschiedlichen Habitatfälle bleiben getrennt.')
    f = r.cat(250, 'Wiesenlebensraum', 'F')
    allowed = r.action(250, 'H27 mit H28 zum Streuobsterhalt kombinieren', 'permitted')
    if_then(250, [f], [allowed])
    ag = r.cat(250, 'Wiesenlebensraum', ['A', 'G'])
    ban = r.action(250, 'H27 mit anderen Leistungen kombinieren', 'prohibited')
    if_then(250, [ag], [ban])
    combo(255, ['W09'], required=False, context='Zusätzliche erlaubte Kombination W08 mit Spezialmaschinen W09.')
    r.cat(260, 'Förderfähiger Motormäher', 'Handgeführter, selbstfahrender Einachsmäher mit Mähbalken (Balkenmäher)')
    r.cat(270, 'Wiesenlebensraum für den Feuchtezuschlag', ['C', 'E'], context='Einstufung der Antragsfläche in C oder E ist notwendige Bedingung.')
    r.structured(273, 'Nur H/F22 oder H/F23 in bestimmten Wiesenbrütergebieten sind zulässige Kombinationen; W10 und W11 sind ausgeschlossen. Die konkrete Gebietsauswahl wird nicht ergänzt.')
    base = combo(273, ['H22', 'F22', 'H23', 'F23'])
    territory = location(273, 'Lage in einem für die Kombination bestimmten Wiesenbrütergebiet')
    r.rule(273, 'require', body=all_of(base, territory))
    r.action(273, 'W16 mit W10 oder W11 kombinieren', 'prohibited')
    r.structured(276, 'U02 enthält trotz knapper Überschriftsform ein konkretes Vorweideverbot bis einschließlich Ende April. Das Datum ist das Ende des Verbots, kein Mähtermin.')
    ban = r.action(276, 'Vorweide der Fläche durchführen', 'prohibited', temporal={'within': 'bis Ende April'}, applies_to={'measure_codes': ['U02']})
    r.fact(276, 'Ende des Vorweideverbots', kind='date', op='eq', value='04-30', unit='date', dimension='date', modality='definition', quote='bis Ende April', temporal={'related_action_ids': [ban['id']]})
    combo(277, ['H21', 'H22', 'H23', 'H24', 'H25', 'H26', 'F22', 'F23', 'F24', 'F25', 'F26'], required=False, context='Zulässige Kombinationen der Nebenbestimmung U02.')
    r.structured(278, 'U02 ist in Wiesenbrüterlebensräumen verbindlich und außerhalb dieser Kulisse optional. A sowie nur die einschlägigen Teilflächen von C/E werden nicht zu einem vollständigen C-/E-Gebot erweitert.')
    bird = condition(278, 'Wiesenbrüterlebensraum (A oder einschlägige Teile von C/E)')
    required = r.action(278, 'U02-Vorweideverbot vereinbaren und einhalten')
    optional = r.action(278, 'U02-Vorweideverbot freiwillig vereinbaren', 'permitted')
    if_then(278, [bird], [required])
    r.rule(278, 'if', condition=neg(bird), then=ref(optional))
    combo(279, ['H21', 'H22', 'H23', 'H24', 'H25', 'F22', 'F23', 'F24', 'F25'], required=False)
    for n in [281, 286, 290]:
        r.action(n, 'Andere Tierarten in geringer Zahl oder untergeordneter Bedeutung mitführen', 'permitted', context='Qualitativ begrenzte Erlaubnis; aus geringer Anzahl wird keine bestimmte Tierzahl abgeleitet.')
    for n in [282, 291]:
        codes(n, ['441', '452–454', '460', '958'])
    location(285, 'Lage in der speziellen naturschutzfachlichen Alm-/Alpkulisse')
    codes(287, ['455'])
    combo(294, ['H31', 'F31'])
    combo(296, ['H31', 'F31', 'H33', 'F33'], required=False, context='Nur die genannten Beweidungs-Grundleistungen sind als Kombinationspartner zugelassen.')

    # VNP-Teiche und BY 2018/2022.
    r.structured(299, 'Fischbesatz ist nur naturschutzzieldienlich zulässig; keine allgemeine Besatzfreiheit und kein numerischer Mindest- oder Höchstbestand.')
    stock = r.action(299, 'Fische besetzen', 'permitted')
    suitable = condition(299, 'Fischbesatz ist zur Erreichung der Naturschutzziele sinnvoll')
    r.rule(299, 'if', implication='necessary_condition', condition=ref(stock), then=ref(suitable))
    r.structured(300, 'Die Verlandungszone ist zu erhalten. Nur der Erhalt der Schwimmblatt-/Submersvegetation ist im vereinbarten W20-Sömmerungsjahr ausgenommen, nicht der gesamte Zonenerhalt.')
    r.action(300, 'Verlandungszone erhalten', quote='Die Verlandungszone einschl. der Schwimmblatt- und Submersvegetation ist zu erhalten')
    vegetation = r.action(300, 'Schwimmblatt- und Submersvegetation erhalten')
    summering = condition(300, 'Vereinbarte W20-Sömmerung wird im betreffenden Jahr durchgeführt')
    r.rule(300, 'unless', body=ref(vegetation), exception=ref(summering))
    for n in [302, 319]:
        r.structured(n, 'Kalkung setzt eine vorherige uNB-Zustimmung voraus. Frühjahrskalkung mit Branntkalk bleibt als eigenständiges Verbot erfasst und wird nicht durch die allgemeine Zustimmungsklausel aufgehoben.')
        r.action(n, 'Kalkung ohne vorherige Zustimmung der uNB durchführen', 'prohibited', quote='Die Kalkung bedarf der vorherigen Zustimmung der uNB.')
        r.action(n, 'Im Frühjahr mit Branntkalk kalken', 'prohibited', quote='Die Frühjahrskalkung mit Branntkalk ist nicht gestattet.', temporal={'within': 'Frühjahr'})
    r.action(303, 'Vor Teicheingriffen Zustimmung der uNB einholen', action={'recipient': 'Untere Naturschutzbehörde', 'target': 'Grabungen, Baggerungen, Entschlammung, Entlandung, Teichüberspannung oder Mahd von Wasserpflanzen'}, temporal={'relative_to': 'jeweiliger Eingriff', 'direction': 'before'}, scope={'basis': 'Bei geplanter Durchführung eines der aufgezählten Eingriffe'})
    r.cat(306, 'Ausschließlich zulässige Futtermittel', ['Getreide', 'Leguminosen'], modality='permission', context='Beschränkung einer möglichen Fütterung; die Fütterung selbst ist keine Pflicht.')
    for n in [307, 314]:
        codes(n, ['930', '940'], context='Bewirtschaftete oder unbewirtschaftete Teichflächen')
    r.structured(309, 'Förderteiche müssen ablassbar und teichwirtschaftlich nutzbar sein sowie Verlandung oder einschlägige Artenvorkommen aufweisen; die ökologische Voraussetzung enthält Alternativen.')
    drainable = condition(309, 'Teich ist ablassbar')
    usable = condition(309, 'Teich ist teichwirtschaftlich nutzbar')
    reeds = condition(309, 'Verlandungszone vorhanden')
    species = condition(309, 'Endemische oder gefährdete Tier- oder Pflanzenarten vorhanden')
    r.rule(309, 'require', body=all_of(drainable, usable, any_of(reeds, species)))
    r.cat(310, 'Förderfähiger Anteil der Verlandungszone', 'Wasserschwankungsbereich außer zusammenhängenden Gehölz- und Waldbeständen', modality='definition', context='Listenfortsetzung zur förderfähigen Teichfläche; keine Pflicht zur Entfernung von Gehölzen.')
    r.structured(313, 'Zufütterung ist verboten; nur notwendige Medikamentengabe über Futtermittel fällt ausdrücklich nicht unter dieses Verbot.')
    feed = r.action(313, 'Fische zufüttern', 'prohibited', quote='Zufütterung ist nicht erlaubt.')
    medication = condition(313, 'Verabreichung notwendiger Medikamente mittels Futtermitteln')
    r.rule(313, 'unless', body=ref(feed), exception=ref(medication))
    r.action(317, 'Teich düngen', 'prohibited')
    r.action(317, 'Stroh oder Heu in den Teich einbringen', 'prohibited')
    r.action(317, 'Fische füttern', 'prohibited')
    codes(320, ['940'], context='Nur unbewirtschaftete Teichflächen')
    r.structured(323, 'Im ersten Verpflichtungsjahr ist Sömmerung gefordert. Vom 1. Mai bis 1. September dürfen höchstens 50 Prozent der Teichfläche bespannt sein; Hälfte ist exakt 50 Prozent und kein Mindestwasseranteil.')
    summer = r.action(323, 'Teich sömmern', temporal={'anchor': 'erstes Verpflichtungsjahr'}, quote='Im ersten Verpflichtungsjahr ist der Teich zu sömmern')
    share = r.fact(323, 'Bespannter Anteil der Teichfläche', kind='quantity', op='lte', value=50, unit='percent', dimension='percentage', temporal={'anchor': 'erstes Verpflichtungsjahr', 'within': 'vom 1. Mai bis 1. September'}, scope={'entity': 'area', 'numerator': 'bespannte Fläche', 'denominator': 'gesamte Teichfläche'}, quote='höchstens die Hälfte der Teichfläche bespannt sein')
    r.fact(323, 'Zeitraum der Bespannungsbegrenzung', kind='date', op='between', value='05-01', max_value='09-01', unit='date', dimension='date', modality='definition', temporal={'anchor': 'erstes Verpflichtungsjahr', 'related_action_ids': [summer['id'], share['id']]}, quote='vom 01.05. – 01.09.')
    for n in [324, 326]:
        combo(n, ['H41', 'H42', 'H43', 'H44'])
    r.action(328, 'Angelfischerei ausüben', 'prohibited', applies_to={'measure_codes': ['U05']})
    r.structured(329, 'U06 enthält eine konkrete Abfischfrist bis 31. Dezember und begrenzt die möglichen Grundleistungen auf H41/H43; Nutzungscodes werden nicht mit der Datumszahl vermischt.')
    r.fact(329, 'Abfischen', kind='date', op='lte', value='12-31', unit='date', dimension='date', quote='Abfischen bis 31.12.', applies_to={'measure_codes': ['U06']})
    combo(329, ['H41', 'H43'])
    r.structured(333, 'Die Tabellenzeile enthält neben Vergütungen ein eigenständiges Erhaltungsgebot bis einschließlich 15. September; nur dieses fachliche Datum wird strukturiert.')
    r.action(333, 'Stoppelbrache erhalten', temporal={'within': 'bis einschließlich 15. September'}, quote='Erhalt der Stoppelbrache bis einschließlich 15.09.', applies_to={'measure_codes': ['Z16', 'G16']})
    r.fact(333, 'Ende der Erhaltung der Stoppelbrache', kind='date', op='gte', value='09-15', unit='date', dimension='date', quote='bis einschließlich 15.09.', temporal={'end_event': 'einschließlich des genannten Kalendertags'}, applies_to={'measure_codes': ['Z16', 'G16']})
    r.structured(338, 'Neben Rechtsgrundlagen und Anpassungsvorbehalt enthält die B60-Passage klare Empfängerkriterien: KMU, aktiver Betriebsinhaber und drei ausgeschlossene Gruppen. Zitationsjahre werden nicht als Verpflichtungsdauer ausgegeben.')
    r.cat(338, 'Zulässige Unternehmensgröße', 'Kleine und mittlere Unternehmen gemäß der genannten Rahmenregelung/Anhang I VO (EU) Nr. 702/2014')
    r.cat(338, 'Erforderlicher Betriebsinhaberstatus', 'Aktiver Betriebsinhaber nach Artikel 9 Absatz 1 VO (EU) Nr. 1307/2013')
    r.cat(338, 'Von B60 ausgeschlossene Empfänger', ['Alm- und Weidegenossenschaften', 'Unternehmen in Schwierigkeiten', 'Unternehmen mit nicht erfüllter EU-Rückforderungsanordnung'], modality='definition', applies_to={'measure_codes': ['B60']})

    # NRW 2014/2023: administrative commitments, area restrictions and management.
    def applications(n, initial):
        r.structured(n, 'Zwei Antragspflichten werden getrennt: Erstantrag vor Verpflichtungsbeginn und jährlicher Zahlungs-/Auszahlungsantrag. Nummern von Verfahrensvorschriften sind keine Fristwerte.')
        r.action(n, initial, temporal={'relative_to': 'Beginn des Verpflichtungszeitraums', 'direction': 'before'}, action={'recipient': 'Zuständige Bewilligungsbehörde'})
        r.action(n, 'Jährlichen Zahlungs- oder Auszahlungsantrag stellen', temporal={'recurrence': 'annual'}, action={'recipient': 'Zuständige Bewilligungsbehörde'})

    def inspections(n):
        r.structured(n, 'Kontrollierbarkeit, Auskünfte, Zugang und Unterlageneinsicht sind vier klar benannte Mitwirkungspflichten. „Jederzeit“/„unbegrenzt“ wird nicht in erfundene Stunden- oder Mengenwerte übersetzt.')
        r.action(n, 'Kontrollen der Verpflichtungen und Antragsangaben vor Ort ermöglichen', action={'recipient': 'Zuständige Prüfungsorgane'}, temporal={'within': 'jederzeit'})
        r.action(n, 'Erforderliche Auskünfte bei Kontrollen erteilen', action={'recipient': 'Beauftragtes Kontrollpersonal'})
        r.action(n, 'Zugang zu Flächen und Wirtschaftsgebäuden ermöglichen', action={'recipient': 'Beauftragtes Kontrollpersonal'})
        r.action(n, 'Einsicht in erforderliche betriebliche Unterlagen gewähren', action={'recipient': 'Beauftragtes Kontrollpersonal'}, context='Unbegrenzte Einsicht in die für die Beurteilung der Zuwendungsbestimmungen erforderlichen Unterlagen.')

    def evaluation(n):
        r.action(n, 'An der fachlichen Bewertung geförderter Maßnahmen mitwirken')
        r.action(n, 'Erforderliche Auskünfte für die Evaluierung erteilen', action={'recipient': 'Vom Land bzw. zuständig beauftragte Stellen'})

    def area_growth(n, area):
        r.structured(n, 'Nur bei Vergrößerung der im Absatz bezeichneten Betriebsfläche während der Verpflichtung müssen die Zusatzflächen nach denselben Verpflichtungen bewirtschaftet werden.')
        added = condition(n, 'Vergrößerung der maßgeblichen Betriebsfläche während der Verpflichtung')
        duty = r.action(n, 'Zusatzfläche nach bestehenden Verpflichtungen bewirtschaften', scope={'basis': area}, temporal={'anchor': 'commitment_period'})
        if_then(n, [added], [duty])

    def fertilizer_ban(n, area):
        r.action(n, 'Düngemittel und Stoffe nach § 2 Nummern 1–8 Düngegesetz aufbringen', 'prohibited', scope={'basis': area})

    def plant_protection_exception(n, area, authorities, purpose):
        r.structured(n, 'Pflanzenschutz ist grundsätzlich verboten. Die ausdrücklich begrenzte Einzelpflanzenbehandlung verlangt den genannten Ausnahmezweck und die für diese Fassung zuständigen Genehmigungen; kein allgemeiner flächiger Einsatz wird erlaubt.')
        banned = r.action(n, 'Pflanzenschutzmittel einsetzen', 'prohibited', scope={'basis': area})
        individual = condition(n, 'Behandlung einzelner Pflanzen')
        aim = condition(n, purpose)
        approvals = [condition(n, authority) for authority in authorities]
        r.rule(n, 'unless', body=ref(banned), exception=all_of(individual, aim, *approvals))

    def seed_and_receipts(n, label, reference):
        r.structured(n, f'Für {label} werden standortangepasste Saatmischungen gemäß {reference} verlangt; zusätzlich sind die zugehörigen Belege vorzuhalten. Die Artenzahl wird nicht aus dem Wort „verschiedene“ geraten.')
        r.action(n, 'Ausschließlich die vorgegebene standortangepasste Saatmischung verwenden', action={'target': label, 'method': reference})
        r.action(n, 'Belege für die Saatmischung vorhalten', action={'target': 'Überprüfung der verwendeten Saatmischung'})

    r.structured(340, 'Der Empfängerkreis ist auf selbst bewirtschaftende landwirtschaftlich tätige Betriebsinhaber begrenzt; Verordnungsnummern bleiben Rechtsverweise.')
    r.cat(340, 'Antragsberechtigter Personenkreis', 'Betriebsinhaberinnen und Betriebsinhaber nach Artikel 4 Absatz 1 Buchstabe a VO (EU) Nr. 1307/2013')
    condition(340, 'Landwirtschaftliche Tätigkeit auf überwiegend landwirtschaftlich genutzten Flächen')
    condition(340, 'Betrieb wird selbst bewirtschaftet')
    applications(341, 'Antrag auf Zuwendung stellen')
    inspections(343)
    r.action(344, 'Einverständnis zur gesetzlich vorgesehenen Veröffentlichung der Förderdaten erteilen', modality='condition', action={'target': 'Name, Gemeinde, Maßnahme und Zuwendungshöhe'}, context='Die im Gesetzeszitat genannte Jahreszahl 2008 ist keine Frist.')
    r.structured(345, 'Zuwendungsflächen müssen landwirtschaftliche Produktionsflächen in NRW sein; Landschaftselemente sind ausgeschlossen. Keine darüber hinausgehende Mindestfläche genannt.')
    a = r.cat(345, 'Flächenlage', 'Nordrhein-Westfalen')
    b = r.cat(345, 'Flächenart', 'Landwirtschaftliche Produktionsfläche')
    c = r.cat(345, 'Ausgeschlossene Flächenart', 'Landschaftselemente', modality='definition')
    r.rule(345, 'require', body=all_of(a, b))
    r.action(346, 'Antragsabweichungen und fördererhebliche Änderungen mitteilen', temporal={'within': 'unverzüglich während der Verpflichtung'}, action={'method': 'written', 'target': 'Insbesondere Nutzungsänderung, Flächengröße, Nutzungsberechtigung und rückforderungsrelevante Tatsachen'})
    r.action(347, 'Informations- und Publizitätsvorgaben einhalten', context='Nummer 2 des Anhangs III der Durchführungsverordnung (EU) Nr. 808/2014; keine inhaltlich ungenannten Publikationsformen ergänzt.')
    evaluation(348)
    area_growth(350, 'Ackerfläche bei Förderung nach Nummer 7; Dauergrünlandfläche bei Förderung nach Nummer 8')
    r.action(356, 'Organische oder organisch-mineralische Dünger außer Wirtschaftsdünger ausbringen', 'prohibited', scope={'area': 'permanent_grassland'}, context='Wirtschaftsdünger gemäß § 2 Nummer 2 Düngegesetz ist von diesem konkreten Verbot ausgenommen; keine pauschale Pflicht zur organischen Düngung.')
    r.structured(360, 'Uferrandstreifen auf Grünland sind eine Ausnahme für anerkannte Gewässer-/Naturschutzprojekte nach Maßgabe der Gewässerschutzberatung; kein genereller Förderanspruch für jedes Grünland.')
    project = condition(360, 'Fläche in ministeriell anerkanntes Gewässer- oder Naturschutzprojekt eingebunden')
    advice = condition(360, 'Vorgaben der zuständigen Gewässerschutzberatung erfüllt')
    green_strip = r.action(360, 'Uferrandstreifen auf Grünland anlegen', 'permitted')
    if_then(360, [project, advice], [green_strip])
    r.structured(362, 'Die lagegenaue Luftbildskizze gehört jedem Grundantrag für die Streifen bei; eine fachliche Bestätigung ist zusätzlich nur in den Fällen 9.2.2/9.2.3 nachzureichen.')
    r.action(362, 'Lagegenaue Streifenskizze dem Grundantrag beifügen', action={'method': 'Relevante Luftbildkarten', 'target': 'Geplante Uferrand- und Erosionsschutzstreifen'})
    case = r.cat(362, 'Antragsfall', ['Nummer 9.2.2', 'Nummer 9.2.3'])
    confirmation = r.action(362, 'Fachliche Bestätigung der zuständigen Stelle nachreichen')
    if_then(362, [case], [confirmation])
    fertilizer_ban(363, 'Uferrand- und Erosionsschutzstreifen')
    plant_protection_exception(364, 'Uferrand- und Erosionsschutzstreifen', ['Genehmigung der Bewilligungsbehörde', 'Einvernehmen der für Gewässerschutz zuständigen Behörde'], 'Im Text genannter Zweck: Gefahrenabwehr und Bekämpfung invasiver Arten')
    r.action(365, 'Meliorationsmaßnahmen durchführen', 'prohibited')
    r.action(366, 'Fläche über die Abfuhr des Mähguts hinaus nutzen', 'prohibited', context='Mähgutabfuhr ist vom weiteren Nutzungsverbot ausgenommen; dieser Absatz allein setzt keine zusätzliche Abfuhrfrequenz.')
    r.structured(369, 'Der erstmalig angelegte Flächenumfang ist über die Verpflichtung beizubehalten. Jährliche Verlegung in gleichem Umfang sowie Neuansaat am selben Ort sind erlaubt, nicht vorgeschrieben.')
    r.action(369, 'Erstmaligen Umfang der Blüh- und Schonstreifen/-flächen beibehalten', temporal={'anchor': 'commitment_period'})
    r.action(369, 'Blüh- und Schonflächen in gleichem Umfang verlegen', 'permitted', temporal={'recurrence': 'annual'})
    r.action(369, 'Blüh- und Schonflächen an gleicher Stelle neu ansäen', 'permitted')
    seed_and_receipts(370, 'Blüh- und Schonstreifen/-flächen', 'Anlage 2')
    r.action(371, 'Aufwuchs der Blüh- und Schonstreifen/-flächen nutzen', 'prohibited')
    location(375, 'Lage in der veröffentlichten Förderkulisse nach Nummer 11.1', context='Digitale Karte der Bewilligungsbehörde ist maßgeblich; keine erfundenen Gemeinde- oder Flächengrenzen.')
    r.structured(376, 'Winterhärte oder ausreichende Kältetoleranz ist der Grundsatz. Bei nachfolgender Mulch-/Direktsaat dürfen nach Behördemaßgabe abfrierende Zwischenfrüchte verwendet werden. Das Leguminosenverbot gilt unabhängig von dieser Ausnahme.')
    hardy = r.cat(376, 'Kältetoleranz der Zwischenfrucht oder Untersaat', 'Winterhart oder ausreichend kältetolerant', modality='obligation')
    direct = condition(376, 'Nachfolgende Hauptkultur wird im Mulch- oder Direktsaatverfahren ausgesät')
    authority = condition(376, 'Vorgaben der Bewilligungsbehörde für abfrierende Zwischenfrüchte eingehalten')
    allowed = r.action(376, 'Abfrierende Zwischenfrüchte anbauen', 'permitted')
    r.rule(376, 'unless', body=ref(hardy), exception=all_of(direct, authority))
    if_then(376, [direct, authority], [allowed])
    r.action(376, 'Leguminosen auch in Gemengen anbauen', 'prohibited', quote='Der Anbau von Leguminosen, auch in Gemengen, ist nicht zulässig.')
    r.action(377, 'Zwischenfrüchte aktiv einsäen und ortsübliche Bestellung sicherstellen', context='Selbstbegrünung erfüllt die Einsaatpflicht nicht; die ortsübliche Bestellung gilt auch für Untersaaten.')
    r.structured(378, 'Pflanzenschutz und Stickstoffdüngung sind getrennte Verbote. Nur das Stickstoffverbot hat eine eng bezeichnete Ausnahme für bedarfsgerechte Startdüngung nach Getreide.')
    r.action(378, 'Zwischenfrucht oder beibehaltene Untersaat mit Pflanzenschutzmitteln behandeln', 'prohibited')
    nitrogen = r.action(378, 'Zwischenfrucht oder beibehaltene Untersaat mit Stickstoff düngen', 'prohibited')
    cereal = condition(378, 'Vorfrucht ist Getreide')
    need = condition(378, 'Bedarf für eine Startdüngung besteht')
    starter = condition(378, 'Düngung beschränkt sich auf Startdüngung')
    r.rule(378, 'unless', body=ref(nitrogen), exception=all_of(cereal, need, starter))
    r.structured(379, 'Auch nach dem 15. Februar bleibt ausschließlich mechanische Beseitigung zulässig. Das Datum begründet hier keine neue Räumungsfrist und keine Lockerung des Methodenverbots.')
    r.action(379, 'Aufwuchs aus Zwischenfrucht oder Untersaat nichtmechanisch beseitigen', 'prohibited')
    r.action(380, 'Eigenständige Hauptkultur nach Zwischenfrucht oder Untersaat anbauen', context='Die folgende Hauptkultur darf nicht durch Überführung des bestehenden Zwischenfrucht-/Untersaatbestands entstehen.')
    r.structured(382, 'Die ausdrücklich genannten anerkannten winterharten und kältetoleranten Arten werden als Kataloge erfasst. Andere Nichtleguminosen sind nur bei nachfolgender Mulch-/Direktsaat und behördlicher Anerkennung zulässig.')
    r.cat(382, 'Anerkannte winterharte Zwischenfrüchte und Untersaaten', ['Grünroggen', 'Winterraps', 'Winterrübsen', 'Deutsches Weidelgras', 'Welsches Weidelgras', 'Bastard-Weidelgras', 'Einjähriges Weidelgras', 'Ausdauernde Gräser'], modality='definition')
    r.cat(382, 'Anerkannte ausreichend kältetolerante Arten', ['Ölrettich', 'Markstammkohl'], modality='definition')
    method = condition(382, 'Nachfolgende Hauptkultur in Mulch- oder Direktsaat')
    approved = condition(382, 'Andere Art ist im veröffentlichten behördlichen Anerkennungskatalog enthalten')
    no_legume = condition(382, 'Andere Art ist keine Leguminose')
    other = r.action(382, 'Andere anerkannte Nichtleguminosen als Zwischenfrucht anbauen', 'permitted')
    if_then(382, [method, approved, no_legume], [other])
    r.cat(384, 'Zuwendungsempfänger', 'Landwirtinnen und Landwirte nach Artikel 3 Absatz 1 VO (EU) 2021/2115')
    condition(384, 'Landwirtschaftliche Tätigkeit nach § 3 GAP-Direktzahlungen-Verordnung')
    applications(385, 'Grundantrag stellen')
    r.action(387, 'Bewilligte Agrarumweltmaßnahme durchführen', temporal={'anchor': 'im Zuwendungsbescheid festgelegte Dauer'}, context='Eine Maßnahme nach Nummer 2; keine feste Jahreszahl im Absatz.')
    r.action(388, 'Bei Kontrollen nach § 20 Absatz 2 GAP-Förderverordnung NRW mitwirken')
    r.structured(389, 'Flächenlage NRW und gesetzliche Flächenförderfähigkeit sind notwendig. Landschaftselemente sind grundsätzlich ausgeschlossen; der ausdrückliche Vorbehalt für Nummer 7 verhindert einen pauschalen Ausschluss über alle Maßnahmen.')
    r.cat(389, 'Flächenlage', 'Nordrhein-Westfalen')
    condition(389, 'Flächenförderfähigkeit nach § 7 GAP-Förderverordnung NRW Fläche und Tier')
    landscape = r.action(389, 'Landschaftselemente in die Zuwendung einbeziehen', 'prohibited', scope={'basis': 'Landschaftselemente nach § 11 Absatz 1 Nummer 2 Buchstabe a GAP-Direktzahlungen-Verordnung'})
    exception = r.cat(389, 'Fördertatbestand', 'Nummer 7')
    r.rule(389, 'unless', body=ref(landscape), exception=ref(exception))
    r.action(390, 'Grundanforderungen an die Betriebsführung einhalten', context='Konditionalität nach Titel III Kapitel I Abschnitt 2 VO (EU) 2021/2115')
    r.action(390, 'GLÖZ-Standards einhalten', context='Konditionalität nach Titel III Kapitel I Abschnitt 2 VO (EU) 2021/2115')
    r.action(391, 'Mindestanforderungen für Düngemittel und Pflanzenschutzmittel erfüllen')
    r.action(393, 'Gesetzlicher Anzeigepflicht nachkommen', context='§ 5 GAP-Fördergesetz NRW in Verbindung mit § 20 Absatz 1 GAP-Förderverordnung NRW Fläche und Tier; keine ungenannte Tagesfrist.')
    evaluation(394)
    area_growth(396, 'Ackerfläche bei Förderung nach Nummer 7 oder Nummer 8')
    fertilizer_ban(404, 'Uferrandstreifen')
    plant_protection_exception(405, 'Uferrandstreifen', ['Genehmigung der für Gewässerschutz zuständigen Behörde', 'Genehmigung der Bewilligungsbehörde'], 'Behandlung dient dem Schutz der heimischen Tier- und Pflanzenwelt')
    r.action(406, 'Meliorationsmaßnahmen durchführen', 'prohibited')
    r.structured(409, 'Ackerflächen der Klassen K-Wasser1 oder K-Wasser2 sind zulässig und müssen nach Fachberatung belegt werden. Die Ziffern sind Teile der Klassennamen, keine quantitativen Erosionsgrenzen.')
    r.cat(409, 'Flächenart für Erosionsschutzstreifen', 'Ackerfläche')
    r.cat(409, 'Erosionsgefährdungsklasse des Feldblocks', ['K-Wasser1', 'K-Wasser2'])
    condition(409, 'Anlage nach Maßgabe der zuständigen Boden- oder Gewässerschutzberatung')
    fertilizer_ban(410, 'Erosionsschutzstreifen')
    plant_protection_exception(411, 'Erosionsschutzstreifen', ['Genehmigung der Bewilligungsbehörde'], 'Im Text genannter Zweck: Gefahrenabwehr und Bekämpfung invasiver Arten')
    r.action(412, 'Meliorationsmaßnahmen durchführen', 'prohibited')
    r.action(415, 'Mehrjährige Buntbrachen neu anlegen', scope={'basis': 'Acker- oder Dauerkulturfläche des Betriebs'})
    seed_and_receipts(416, 'Mehrjährige Buntbrachen', 'Anlage 1')
    r.structured(417, 'Buntbrache und Aufwuchs dürfen nicht genutzt werden. Gelegentliches Befahren ist nur bei ungeschädigtem Pflanzenbestand erlaubt und begründet keine Fahrpflicht.')
    r.action(417, 'Buntbrache oder ihren Aufwuchs nutzen', 'prohibited', quote='Die Buntbrachen und ihr Aufwuchs werden nicht genutzt.')
    unhurt = condition(417, 'Pflanzenbestand wird durch das Befahren nicht geschädigt')
    drive = r.action(417, 'Buntbrache gelegentlich befahren', 'permitted')
    if_then(417, [unhurt], [drive])
    r.action(420, 'Mischungen mehrjähriger Wildpflanzen anbauen', scope={'basis': 'Ackerland'})
    seed_and_receipts(421, 'Flächen mit mehrjährigen Wildpflanzenmischungen', 'Artenliste der Anlage 2')
    r.cat(423, 'Zulässige Arten der Wildpflanzenmischung', ['Echter Eibisch', 'Dill', 'Färberkamille', 'Große Klette', 'Gemeiner Beifuß', 'Wilde Möhre', 'Wilde Karde', 'Gewöhnlicher Natternkopf', 'Buchweizen', 'Fenchel', 'Sonnenblume', 'Wiesen-Bärenklau', 'Öllein', 'Wilde Malve', 'Blaue Luzerne', 'Weißer Steinklee', 'Gewöhnlicher Steinklee', 'Esparsette', 'Rote Lichtnelke', 'Rainfarn', 'Schwarze Königskerze', 'Kleinblütige Königskerze'], modality='definition', context='Sternmarkierung kennzeichnet Kulturpflanzenarten in der Quelle; die Anzahl der Tabelleneinträge ist keine Mischungsvorgabe.')
    r.action(425, 'Erstmaligen Getreideumfang mit weiter Reihe beibehalten', temporal={'recurrence': 'annual', 'anchor': 'commitment_period'})
    r.cat(426, 'Ausschließlich zulässige Düngemittel der geförderten Getreidefläche', ['Stallmist', 'Kompost', 'Champost'], modality='permission', context='Beschränkt eine etwaige Düngung; kein Gebot, die Fläche tatsächlich zu düngen.')
    r.action(427, 'Untersaaten auf geförderten Getreideanbauflächen einbringen', 'prohibited')
    r.action(428, 'Maßnahmenfläche nach Nummer 13 in einzelnen Jahren vergrößern', 'permitted', temporal={'anchor': 'commitment_period'}, scope={'basis': 'Förderung nach Nummer 13'})
    r.cat(431, 'Zulässige Lage der Stoppelbrache', 'Ackerfläche außerhalb der als mit Nitrat belastet ausgewiesenen roten Gebiete', context='Die Datumsangabe zur Düngeverordnung ist ein Gesetzeszitat, kein Anlagetag.')
    r.cat(432, 'Zuwendungsempfänger', ['Landwirtinnen und Landwirte', 'Andere Landbewirtschaftende'])
    r.structured(433, 'NRW-Lage, fristgemäßer Förderantrag, jährlicher Auszahlungsantrag und Einverständnis zur Förderdatenveröffentlichung sind getrennte kumulative Voraussetzungen; kein Datum aus dem Gesetzeszitat übernommen.')
    a = r.cat(433, 'Lage der Förderfläche', 'Nordrhein-Westfalen')
    b = r.action(433, 'Zuwendungsantrag fristgerecht stellen', modality='condition', temporal={'within': 'Frist nach Nummer 9.1'})
    c = r.action(433, 'Auszahlungsantrag fristgerecht stellen', modality='condition', temporal={'recurrence': 'annual', 'within': 'Frist nach Nummer 9.3'})
    d = r.action(433, 'Einverständnis zur Veröffentlichung der Förderdaten erteilen', modality='condition', action={'target': 'Name, Gemeinde, Maßnahme und Zuwendungshöhe'})
    r.rule(433, 'require', body=all_of(a, b, c, d))
    r.structured(434, 'Die vier Ausschlusstatbestände werden qualifiziert erfasst. Öffentliches Eigentum allein wird nicht zum Förderverbot; bei den Fällen c/d ist eine behördliche Einzelfallausnahme für selbst pachtzinsfrei unverpachtbare Flächen möglich.')
    r.cat(434, 'Ausgeschlossene Landschaftselemente', 'Landschaftselemente auf Acker-/Dauergrünlandflächen, soweit sie nicht selbst als Hecken gefördert werden', modality='definition')
    r.cat(434, 'Ausgeschlossene rechtlich gebotene Maßnahmen', 'Verpflichtende Ausgleichs- und Ersatzmaßnahmen nach § 15 Absatz 2 BNatSchG', modality='definition')
    r.cat(434, 'Ausschlusskonstellationen bei öffentlichem Eigentum', ['Bereits vertraglich gleichartige oder strengere Bewirtschaftungsauflagen', 'Erwerb mit öffentlichen Mitteln für Umwelt- oder Naturschutzzwecke'], modality='definition', scope={'basis': 'Eigentum von NRW, Gemeinden/Gemeindeverbänden oder Bund'})
    unlettable = condition(434, 'Öffentliche Fläche ist auch pachtzinsfrei nicht verpachtbar')
    case = condition(434, 'Behördliche Einzelfallentscheidung für Ausnahme von c/d')
    support = r.action(434, 'Zuwendung trotz öffentlicher Ausschlusskonstellation c/d gewähren', 'permitted', action={'actor': 'Bewilligungsbehörde'})
    r.rule(434, 'if', implication='necessary_condition', condition=ref(support), then=all_of(unlettable, case))
    inspections(436)

    # NRW Vertragsnaturschutz: every repeated short clause was read individually.
    for n in [437, 444, 451]:
        r.action(n, 'Beikraut auf irgendeine Weise regulieren', 'prohibited', context='Umfasst mechanische und andere Beikrautregulierung; keine Beschränkung auf chemischen Pflanzenschutz.')
    r.action(438, 'Wachstumsregulatoren einsetzen', 'prohibited')
    r.action(439, 'Mineralische Stickstoffdünger einsetzen', 'prohibited')
    r.action(440, 'Untersaaten einbringen', 'prohibited')
    r.action(441, 'Materialien jeglicher Art ablagern', 'prohibited')
    for n in [442, 453, 456]:
        r.action(n, 'Maßnahme auf andere Flächen verlegen', 'prohibited', context='Keine Rotation der Maßnahmenfläche; kein allgemeines Fruchtfolgeverbot.')
    r.cat(443, 'Als ätzend bezeichnete Düngemittel', ['Branntkalk', 'Mischkalk', 'Kali-Rohsalz bzw. Kainit', 'AHL', 'ASL'], modality='definition', context='Die Liste definiert die Stoffgruppe; ein selbständiges zusätzliches Ausbringungsverbot wird daraus nicht abgeleitet.')
    for n in [446, 449, 459]:
        r.action(n, 'Aufwuchs nutzen', 'prohibited')
    r.action(448, 'Bei der Einsaat landesweite Rahmenmischungen beachten')
    r.cat(452, 'Ausdrücklich zulässige Düngemittel', ['Festmist', 'Kompost', 'Champost'], modality='permission', context='Die Erlaubnis begründet keine Pflicht zur Düngung und erklärt allein noch keine nicht genannten Stoffe für unzulässig.')
    r.cat(454, 'Notwendige Verbindung mit anderen Maßnahmen', 'Weitere den Feldhamster fördernde Maßnahmen', context='Die konkreten Partnermaßnahmen sind nicht einzeln benannt.')
    r.action(455, 'Aufwuchs nutzen', 'permitted')
    r.action(457, 'Mehrjährige Einsaat mit Klee, Kleegras oder Luzerne anlegen', action={'target': 'Klee, Kleegras oder Luzerne'}, context='Die Kulturarten sind Alternativen. „Mehrjährig“ wird ohne präzise Quellenangabe nicht zu einer erfundenen Vertragsdauer.')
    r.structured(460, 'Ein Paketwechsel innerhalb Maßnahmengruppe 2 ist unter begründeter Zielvereinbarkeit und gleichzeitiger Prämienanpassung erlaubt; keine Pflicht zum Wechsel und keine neue Vertragsdauer.')
    justified = condition(460, 'Anpassung ist im Hinblick auf die ursprünglichen Verpflichtungsziele hinreichend begründet')
    adjusted = condition(460, 'Prämienhöhe wird gleichzeitig angepasst')
    switch = r.action(460, 'Innerhalb der Maßnahmengruppe 2 das Paket wechseln', 'permitted', temporal={'anchor': 'commitment_period'})
    if_then(460, [justified, adjusted], [switch])
    r.action(461, 'Acker nach fachlichen Vorgaben und Verfahren in Grünland umwandeln')
    r.cat(462, 'Beispiele zulässiger Umwandlungsverfahren', ['Selbstbegrünung', 'Mähgutübertragung', 'Druschgutübertragung', 'Landesweit zugelassene Rahmenmischungen'], modality='permission', context='Die Aufzählung ist durch „unter anderem“ ausdrücklich nicht abschließend; kein Ausschluss weiterer fachlich zulässiger Verfahren.')
    r.structured(463, 'Winterbeweidung ist nur als Regelfall untersagt. Die im Absatz nicht beschriebenen Ausnahmen bleiben offen, statt aus „i.d.R.“ ein absolutes Verbot zu machen.')
    default = r.action(463, 'Winterbeweidung im Regelfall durchführen', 'prohibited', temporal={'within': 'Winter'}, confidence='medium')
    r.rule(463, 'require', body=ref(default), status='partial', evaluation='requires_context', unresolved_context=['Die Ausnahmen vom ausdrücklich genannten Regelfall sind hier nicht bestimmt'])
    r.action(464, 'Fläche beweiden')

    def management_deadline(n, reference):
        r.structured(n, 'Pflege- und Düngemaßnahmen sind vor dem maßgeblichen Tabellentermin abzuschließen. Eine spätere Durchführung verlangt passenden Witterungsverlauf, fehlende naturschutzfachliche Einwände und behördliche Einzelfallzustimmung; kein ungenanntes Kalenderdatum ergänzt.')
        duty = r.action(n, 'Zulässige Pflege- und Düngemaßnahmen fristgerecht abschließen', temporal={'relative_to': reference, 'direction': 'before'})
        weather = condition(n, 'Witterungsverlauf rechtfertigt spätere Pflege- oder Düngemaßnahme')
        conservation = condition(n, 'Keine entgegenstehenden naturschutzfachlichen Gründe')
        authority = condition(n, 'Einzelfallzustimmung der Bewilligungsbehörde zur späteren Maßnahme')
        r.rule(n, 'unless', body=ref(duty), exception=all_of(weather, conservation, authority))

    management_deadline(465, 'je Höhenlage erster Termin in Tabelle 1')
    r.structured(466, 'Nach Ende der genannten Schutzzeiträume sind Beweidung, Nachmahd und sonstige zulässige Weidepflege im Regelfall erlaubt. Die nicht im Absatz wiederholten Zeiträume werden nicht erfunden.')
    for label in ['Beweidung im Regelfall durchführen', 'Nachmahd im Regelfall durchführen', 'Sonstige zulässige Weidepflege im Regelfall durchführen']:
        r.action(466, label, 'permitted', temporal={'relative_to': 'maßgeblicher genannter Schutzzeitraum', 'direction': 'after'})

    def later_growth_removal(n):
        r.structured(n, 'Spätere mechanische Beseitigung unerwünschten Aufwuchses ist nur auf ornithologisch nicht bedeutsamen Flächen und in Abstimmung mit der Bewilligungsbehörde erlaubt; kein allgemeiner später Pflegetermin.')
        land = condition(n, 'Fläche ist ornithologisch nicht bedeutsam')
        agreement = condition(n, 'Abstimmung mit der Bewilligungsbehörde zur späteren Beseitigung')
        remove = r.action(n, 'Unerwünschten Aufwuchs nach dem maßgeblichen Termin mechanisch beseitigen', 'permitted', temporal={'relative_to': 'sonst geltender Pflegetermin', 'direction': 'after'})
        if_then(n, [land, agreement], [remove])

    later_growth_removal(468)
    r.action(470, 'Fläche mähen')
    r.structured(471, 'Die erste Mahd ist regulär ab dem höhenabhängigen Tabellen-Termin erlaubt. Eine frühere Nutzung darf nur im witterungsbedingt begründeten, naturschutzverträglichen Genehmigungsfall um höchstens fünf Werktage vorgezogen werden; Werktage bleiben von Kalendertagen unterschieden.')
    r.action(471, 'Erste Mahd ab dem höhenabhängigen Tabellentermin durchführen', 'permitted', temporal={'within': 'ab dem für die Höhenlage genannten Zeitpunkt in Tabelle 2'})
    weather = condition(471, 'Frühere Nutzung ist witterungsbedingt angezeigt')
    conservation = condition(471, 'Keine entgegenstehenden naturschutzfachlichen Gründe')
    authority = condition(471, 'Einzelfallzustimmung der Bewilligungsbehörde zur früheren Nutzung')
    advance = r.fact(471, 'Vorverlegung der ersten Mahd', kind='duration', op='lte', value=5, unit='working_day', dimension='duration', modality='permission', quote='bis zu 5 Werktage', temporal={'relative_to': 'höhenabhängiger Termin in Tabelle 2', 'direction': 'before', 'anchor': 'betreffendes Jahr'})
    early = r.action(471, 'Erste Mahd vor dem höhenabhängigen Tabellentermin durchführen', 'permitted', temporal={'anchor': 'betreffendes Jahr'})
    r.rule(471, 'if', implication='necessary_condition', condition=ref(early), then=all_of(weather, conservation, authority, advance))
    r.structured(472, 'Nachbeweidung, Nachmahd und sonstige erlaubte Weidepflege sind nach der ersten Mahd im Regelfall zulässig; diese Folgearbeiten werden nicht zu obligatorischen zusätzlichen Nutzungen.')
    for label in ['Nachbeweidung im Regelfall durchführen', 'Nachmahd im Regelfall durchführen', 'Sonstige zulässige Weidepflege im Regelfall durchführen']:
        r.action(472, label, 'permitted', temporal={'relative_to': 'erste Mahd', 'direction': 'after'})
    management_deadline(474, 'in der Tabelle in Klammern genannter Pflege-/Düngetermin')
    later_growth_removal(475)
    r.structured(476, 'Zufütterung ist nur bei Futtermangel und in der Vegetationsruhe erlaubt. Beide Voraussetzungen bleiben kumulativ; der Hinweis zum Tierschutz setzt keine zusätzliche Futtermenge fest.')
    shortage = condition(476, 'Futtermangel besteht')
    dormant = condition(476, 'Vegetationsruhe liegt vor')
    feed = r.action(476, 'Tiere zufüttern', 'permitted')
    r.rule(476, 'if', implication='necessary_condition', condition=ref(feed), then=all_of(shortage, dormant))
    r.structured(477, 'Die Beweidungspflicht entfällt ausschließlich bei klimatisch bedingter Einstallung in Wintermonaten; das ist eine bedingte Ausnahme, kein Winterbeweidungsverbot.')
    housing = condition(477, 'Klimatisch bedingte Einstallung in den Wintermonaten')
    waived = r.action(477, 'Beweidung während der klimatischen Wintereinstallung aussetzen', 'permitted')
    if_then(477, [housing], [waived])
    r.structured(479, 'Winterbeweidung ist auf trittempfindlichen Standorten verboten; der Standortvorbehalt wird nicht auf jedes Fördergrünland erweitert.')
    sensitive = condition(479, 'Standort ist trittempfindlich')
    winter = r.action(479, 'Im Winter beweiden', 'prohibited', temporal={'within': 'Winter'})
    if_then(479, [sensitive], [winter])
    r.structured(480, 'Biotoppflegepakete dürfen angewandt werden, wenn die extensive Weide-/Wiesennutzung für die Fläche ungeeignet ist. Grünlandstatus und Biotoppflegebedarf sind nur Beispiele für diese Ungeeignetheit.')
    unsuitable = condition(480, 'Extensive Weide- oder Wiesennutzung ist für die Fläche nicht geeignet')
    packages = r.action(480, 'Biotoppflegepakete anwenden', 'permitted', applies_to={'measure_codes': ['5200', '5210']})
    if_then(480, [unsuitable], [packages])
    r.structured(482, 'Mähgut ist ausdrücklich nur im Regelfall zu entfernen. Fußnote 21 mit dem uNB-Ausnahmevorbehalt ist separat überliefert; hier wird kein absolutes ausnahmsloses Abräumgebot behauptet.')
    removal = r.action(482, 'Mähgut im Regelfall entfernen', confidence='medium')
    r.rule(482, 'require', body=ref(removal), status='partial', evaluation='requires_context', unresolved_context=['Einzelfallausnahmen gemäß der zugehörigen Fußnote 21'])
    r.action(498, 'Vorhandenen Obstbaumbestand fachgerecht ergänzen', action={'target': 'Geeignete, den Gütebestimmungen entsprechende Obstbaumsorten'}, context='Ergänzung nach fachlichen Vorgaben; keine jährliche Nachpflanzzahl genannt.')
    r.action(499, 'Obstbäume nach fachlichen Vorgaben schneiden', action={'method': 'Erziehungs-, Erhaltungs- und Verjüngungsschnitt'}, context='Keine Pflicht zu allen Schnittarten an jedem Baum oder in jedem Jahr abgeleitet.')
    r.action(500, 'Obstbäume chemisch-synthetisch behandeln', 'prohibited', scope={'basis': 'Obstbäume'})
    r.action(501, 'Im Ökolandbau zugelassene Mittel zur Pflanzenbehandlung einsetzen', 'permitted')
    combo(502, ['5301'], context='Paket 5302 ist nur in Verbindung mit Paket 5301 förderfähig.')
    r.structured(505, 'Nachpflanzung ist optional nach Einzelfallbedarf. Wird sie verlangt, sind standortgerechte Arten gebietseigener Herkunft zu verwenden; Verbissschutz ist nur bei eigenständigem Bedarf vorgeschrieben.')
    replant = condition(505, 'Nachpflanzung ist im Einzelfall erforderlich')
    plant = r.action(505, 'Standortgerechte Arten gebietseigener Herkunft nachpflanzen')
    if_then(505, [replant], [plant])
    protection_need = condition(505, 'Verbissschutz ist im Einzelfall erforderlich')
    protect = r.action(505, 'Erforderlichen Verbissschutz herstellen')
    if_then(505, [replant, protection_need], [protect])

    return r.done()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inventory', type=Path, default=INVENTORY)
    parser.add_argument('--output', type=Path, default=OUTPUT)
    parser.add_argument('--check', action='store_true', help='Verify existing output exactly matches the authored audit patch.')
    args = parser.parse_args()
    inventory = json.loads(args.inventory.read_text(encoding='utf-8'))
    patch = build(inventory)
    text = json.dumps(patch, ensure_ascii=False, indent=2) + '\n'
    if args.check:
        assert args.output.read_text(encoding='utf-8') == text, 'Audit patch is stale or differs from the individually authored decisions.'
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text)
    print(json.dumps({'requirements': len(patch),
                      'statuses': dict(collections.Counter(p['review']['status'] for p in patch)),
                      'facts': sum(len(p['facts']) for p in patch),
                      'rules': sum(len(p['rules']) for p in patch),
                      'sha256': digest(text)}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()




