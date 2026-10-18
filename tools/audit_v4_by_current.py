#!/usr/bin/env python3
"""Reproducible, individually authored doc-01 corrections from the V4 PDF audit.

The source is the supplied 98-page historical compilation, not current law.
Default is a dry run. Pass --apply to write the canonical data. Every changed
record is retained verbatim in the patch report; source PDFs are never edited.
Run anchor_semantic_facts.py and build_catalog.py after all V4 audit patches.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
METHOD = 'pdf_source_audit_v4'
DAY = '2026-10-07'
PDF_SHA = '43836954fb254c0ab40324a41b4143424375b273fe6aef415e760eaf326c1c8d'


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


def write(p, v):
    p.parent.mkdir(parents=True, exist_ok=True)
    q = p.with_suffix(p.suffix + '.tmp')
    q.write_text(json.dumps(v, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    q.replace(p)


def digest(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()[:16]


def unique(xs):
    return list(dict.fromkeys(xs))


def node(f):
    return {'op': 'fact', 'fact_id': f['id']}


def allof(*fs):
    return {'op': 'all', 'args': [node(f) if 'id' in f else f for f in fs]}


def anyof(*fs):
    return {'op': 'any', 'args': [node(f) if 'id' in f else f for f in fs]}


class Author:
    def __init__(self, req):
        self.r = req
        self.facts = []
        self.rules = []

    def evidence(self, quote=None):
        text = self.r['text']
        quote = text if quote is None else quote
        assert quote in text, (self.r['id'], 'Missing literal evidence', quote)
        start = text.index(quote)
        end = start + len(quote)
        refs = unique(ref for s in self.r.get('source_segments', [])
                      if s['start'] < end and s['end'] > start
                      for ref in s['source_refs']) or self.r['source_refs']
        return {'source_refs': refs, 'source_span': {'start': start, 'end': end}, 'quote': quote}

    def f(self, sid, label, kind, op, value=None, unit=None, quote=None,
          modality='obligation', **kw):
        if modality == 'obligation' and kind == 'action' and op in ['permitted', 'prohibited']:
            modality = 'permission' if op == 'permitted' else 'prohibition'
        v = {'id': 'fact-v4-' + digest(self.r['id'] + sid + str(len(self.facts))),
             'kind': kind, 'subject': {'id': sid, 'label': label},
             'operator': op, 'modality': modality,
             'evidence': self.evidence(quote),
             'extraction': {'method': METHOD, 'confidence': 'high'}, **kw}
        if value is not None:
            v['value'] = value
        if unit:
            v['unit'] = unit
        if kind in ['quantity', 'date', 'duration', 'frequency']:
            v.setdefault('dimension', kind)
        self.facts.append(v)
        return v

    def rule(self, kind, *, condition=None, then=None, body=None, quote=None):
        v = {'id': 'rule-v4-' + digest(self.r['id'] + str(len(self.rules))),
             'kind': kind, 'evidence': self.evidence(quote), 'status': 'curated'}
        for key, val in [('condition', condition), ('then', then), ('body', body)]:
            if val is not None:
                v[key] = val
        self.rules.append(v)
        return v

    def constraints(self):
        linked = {}

        def visit(n, rid):
            if not isinstance(n, dict):
                return
            if n.get('op') == 'fact':
                linked.setdefault(n['fact_id'], []).append(rid)
            for c in n.get('args', []):
                visit(c, rid)
            visit(n.get('arg'), rid)

        for r in self.rules:
            for k in ['condition', 'then', 'body']:
                visit(r.get(k), r['id'])
        out = []
        for f in self.facts:
            if f['kind'] not in ['quantity', 'date', 'duration', 'frequency']:
                continue
            if f['operator'] not in ['gte', 'gt', 'lte', 'lt', 'eq', 'between']:
                continue
            c = {'dimension': f.get('dimension', f['kind']), 'subject': f['subject']['label'],
                 'operator': f['operator'], 'value': f['value'], 'unit': f['unit'],
                 'context': f['subject']['label'], 'origin': METHOD,
                 'fact_id': f['id'], 'modality': f['modality'],
                 'source_refs': f['evidence']['source_refs']}
            for k in ['max_value', 'animal_types', 'animal_labels', 'scope', 'temporal', 'applies_to', 'predicate_role']:
                if k in f:
                    c[k] = copy.deepcopy(f[k])
            if f['id'] in linked:
                c['condition_rule_ids'] = unique(linked[f['id']])
            out.append(c)
        return out


class Patch:
    def __init__(self, root):
        self.root = root
        self.reqs = read(root / 'data/requirements.json')
        self.byid = {r['id']: r for r in self.reqs}
        self.annotations = read(root / 'data/annotations.json')
        self.ann = {a['id']: a for a in self.annotations}
        self.rels = read(root / 'data/relations.json')
        self.measures = {m['id']: m for p in (root / 'data/measures').glob('*.json') if (m := read(p))}
        self.report = {'release': '4.0.0', 'method': METHOD, 'reviewed_at': DAY,
                       'document': 'doc-01', 'pdf_sha256': PDF_SHA,
                       'requirements': [], 'relations': [], 'measures': [],
                       'new_requirements': [], 'new_annotations': []}
        self.touched_measures = set()

    def req(self, rid, fn, reason, complete=False, review_status='reviewed_structured'):
        r = self.byid[rid]
        assert any(self.ann[a]['doc'] == 'doc-01' for a in r['source_refs']), rid
        if any(x.get('method') == METHOD for x in r.get('source_revisions', [])):
            return
        before = copy.deepcopy(r)
        a = Author(r)
        fn(a)
        assert a.facts, rid
        r['structured'] = {'schema_version': '2.0', 'status': 'curated' if complete else 'partial',
                           'facts': a.facts, 'rules': a.rules,
                           'residual_spans': [] if complete else [
                               {'start': 0, 'end': len(r['text']),
                                'reason': 'Gezielte Korrektur der in der Prüfbegründung genannten Aussagen; weitere Verweise und Nebenbedingungen bleiben im Quelltext maßgeblich.'}],
                           'coverage_note': reason + (' Die ausdrücklich benannten logischen Alternativen sind modelliert.' if a.rules else '')}
        r['constraints'] = a.constraints()
        r['review'] = {'status': review_status, 'method': METHOD,
                       'reviewed_at': DAY, 'reviewer': 'ChatGPT', 'reason': reason,
                       'input_sha256': hashlib.sha256(r['text'].encode()).hexdigest(),
                       'scope': 'Gezielte Einzelprüfung; keine vollständige fachliche Freigabe sämtlicher Quellverweise.'}
        r.setdefault('source_revisions', []).append({
            'version': '4.0.0', 'method': METHOD, 'reviewed_at': DAY, 'reason': reason,
            'original_text': before['text'], 'original_sha256': hashlib.sha256(before['text'].encode('utf-8')).hexdigest(),
            'original_source_refs': before['source_refs'],
            'source_refs': copy.deepcopy(before['source_refs']),
            'source_segments': copy.deepcopy(before.get('source_segments', [])),
            'previous_structured': before.get('structured'),
            'previous_constraints': before.get('constraints'), 'previous_review': before.get('review')})
        self.report['requirements'].append({'id': rid, 'reason': reason,
                                           'pages': sorted({self.ann[x]['page'] for x in r['source_refs'] if self.ann[x]['doc'] == 'doc-01'}),
                                           'before': before, 'after_fact_count': len(a.facts), 'after_rule_count': len(a.rules)})

    def measure(self, mid, fn, reason):
        m = self.measures[mid]
        before = copy.deepcopy(m)
        fn(m)
        if m != before:
            self.report['measures'].append({'id': mid, 'reason': reason, 'before': before})
            self.touched_measures.add(mid)


def corrections(p):
    def contract(a):
        a.f('control_contract_conclusion', 'Kontrollvertrag rechtswirksam abschließen', 'date', 'lte', '2023-02-23', 'date',
            quote='Bis spätestens 23.02.2023', temporal={'recurrence': 'once'},
            scope={'contracting_party': 'in Bayern zugelassene Kontrollstelle'})
    p.req('req-039739de4a89edb4', contract, 'S. 63: 23.02.2023 bezeichnet den rechtswirksamen Kontrollvertrag, nicht die Einreichung eines Förderantrags.', True)

    def density(a):
        a.f('livestock_density', 'Maximaler Viehbesatz je ha Hauptfutterfläche', 'quantity', 'lte', 1, 'gv/ha',
            quote='Maximaler Viehbesatz von 1,00 GV/ha HFF im gesamten Betrieb.', scope={'area_basis': 'main_fodder_area', 'extent': 'entire_farm'}, dimension='stocking_density')
        a.f('manure_intake_equivalent_density', 'Wirtschaftsdüngeraufnahme: GV-Äquivalent je ha LF', 'quantity', 'lte', 1, 'gv/ha',
            quote='Dabei darf insgesamt nur der Wirtschaftsdünger aufgenommen werden, der einem Viehbesatz von max. 1,00 GV/ha LF entspricht.',
            scope={'area_basis': 'agricultural_area', 'applies_to': 'aufgenommener Wirtschaftsdünger'}, dimension='manure_equivalent_density')
    p.req('req-9694dc80b4bd3945', density, 'S. 64: Zwei unterschiedliche Bezugsflächen erhalten eigene Fakten: Tierbesatz je HFF und aufgenommener Wirtschaftsdünger als GV-Äquivalent je LF.', True)

    def mow_or_graze(a):
        mow = a.f('mowing', 'Grünland mähen', 'action', 'required', quote='zu mähen', modality='condition')
        graze = a.f('herded_sheep_grazing', 'Durch Hüteschafhaltung beweiden', 'action', 'required', quote='durch Hüteschafhaltung zu beweiden', modality='condition', animal_types=['sheep'], animal_labels=['Schaf'])
        a.rule('require', body=anyof(mow, graze))
        a.f('grassland_maintenance_frequency', 'Mahd oder Hüteschafhaltung je Jahr', 'frequency', 'gte', 1, 'event', quote='jährlich mind. einmal während der Vegetationsperiode', temporal={'recurrence': 'annual', 'within': 'Vegetationsperiode'})
    p.req('req-7c4890de95aa7346', mow_or_graze, 'S. 65: Mindestens eine jährliche Pflege ist durch Mahd ODER Hüteschafhaltung möglich; ein unbedingter Mahdzwang wurde entfernt.', True)

    for rid, page in [('req-6e1a9b7d9841bbf3', 41), ('req-d39111b5514cc3e4', 45), ('req-be61ba31b1373c76', 48)]:
        def claim(a):
            a.f('payment_claim_deadline_after_approval', 'Zahlungsantrag nach Bewilligung einreichen', 'duration', 'lte', 2, 'year',
                quote='spätestens zwei Jahre nach Bewilligung einzureichen', temporal={'relative_to': 'Bewilligung', 'direction': 'after'})
            a.f('payment_claim_after_completion', 'Nach Maßnahmenabschluss Zahlungsantrag / Verwendungsnachweis stellen', 'action', 'required',
                quote='nach Abschluss der Maßnahme ein Zahlungsantrag (Verwendungsnachweis) zu stellen', temporal={'relative_to': 'Abschluss der Maßnahme', 'direction': 'after'})
        p.req(rid, claim, f'S. {page}: „Spätestens zwei Jahre“ ist eine Höchstfrist (≤), keine Mindestdauer (≥); Fristbeginn ist die Bewilligung.')

    def investment_cap(a):
        a.f('minimum_grant_per_application', 'Mindestförderbetrag je Empfänger und Antrag', 'quantity', 'gte', 2500, 'EUR', quote='pro Zuwendungsempfänger und Antrag mindestens ein Förderbetrag von 2.500 Euro', dimension='grant_amount', scope={'basis': 'recipient_and_application'})
        a.f('maximum_grant', 'Maximalzuschuss', 'quantity', 'lte', 50000, 'EUR', quote='Maximalzuschuss von 50.000 Euro', dimension='grant_amount')
        a.f('maximum_cap_exhaustion_frequency', 'Ausschöpfung der Obergrenze je Empfänger in fünf Jahren', 'frequency', 'lte', 1, 'event', quote='höchstens einmal pro Zuwendungsempfänger innerhalb von fünf Jahren', temporal={'period': {'value': 5, 'unit': 'year'}}, scope={'basis': 'recipient'})
    p.req('req-de657490bc312dd2', investment_cap, 'S. 40: 2.500 EUR Mindestbetrag, 50.000 EUR Zuschussobergrenze und höchstens eine Ausschöpfung je fünf Jahre ersetzt die sachfremde maximale Verpflichtungsdauer von fünf Jahren.', True)

    def prior_wall(a):
        prior = a.f('prior_vineyard_restructuring_grant', 'Frühere Förderung der Mauer durch Rebflächenumstrukturierung', 'category', 'eq', True, quote='im Rahmen der Umstrukturierung und Umstellung von Rebflächen in den letzten fünf Jahren gefördert', modality='condition')
        lookback = a.f('prior_grant_lookback', 'Rückblick auf frühere Förderung', 'duration', 'lte', 5, 'year', quote='in den letzten fünf Jahren', modality='condition', temporal={'relative_to': 'aktueller Förderantrag', 'direction': 'before'}, scope={'applies_to': 'Förderung durch Umstrukturierung und Umstellung von Rebflächen'})
        excluded = a.f('wall_funding_eligibility', 'Förderung bereits geförderter Mauer ausgeschlossen', 'action', 'prohibited', quote='Von der Förderung ausgeschlossen sind Mauern,', modality='consequence')
        a.rule('if', condition=allof(prior, lookback), then=node(excluded))
        a.f('lwg_renovation_plan', 'Sanierungskonzept der LWG erforderlich', 'action', 'required', quote='ein von der LWG erstelltes Sanierungskonzept erforderlich')
        a.f('mapped_vineyard_location', 'Mauer innerhalb oder an genutzter, kartierter Steil- oder Terrassenrebfläche', 'category', 'required', quote='Die wiederaufzubauende Mauer muss innerhalb oder an einer vom Zuwendungsempfänger genutzten Rebfläche liegen, die als Steil- oder Terrassenlage bei der Bayerischen Landesanstalt für Weinbau und Gartenbau (LWG) kartiert ist.')
    p.req('req-2aa315fc91bac23d', prior_wall, 'S. 43–44: Die fünf Jahre sind ein Rückblick auf frühere Förderung, keine neue Zweckbindung. Kartierung und LWG-Konzept sind ausdrücklich erfasst; die weiteren Ausschlussgründe bleiben im vollständigen Quelltext.')

    def pond_area(a):
        a.f('island_share', 'Inselanteil an der förderfähigen Teichfläche', 'quantity', 'lte', 20, 'percent', quote='Inseln bis höchstens 20 %', scope={'area_basis': 'eligible_pond_area'}, dimension='area_share')
        a.f('dam_crown_width', 'Kronenbreite der förderfähigen Dämme', 'quantity', 'lte', 4, 'm', quote='Dämme mit Kronenbreite bis 4 m', dimension='length')
        a.f('drainable_pond', 'Ablassbarer, teichwirtschaftlich nutzbarer Teich', 'category', 'required', quote='Nur ablassbare, teichwirtschaftlich nutzbare Teiche')
    p.req('req-43663d955f59c2a8', pond_area, 'S. 83: Die 20-%-Grenze betrifft Inseln, nicht Verlandungszonen. Kronenbreite der Dämme ist ein eigener Längenfakt; falsche Verlandungs- und unspezifische Doppelfakten wurden entfernt.')

    def reed(a):
        early = a.f('reed_mowing_before_protection', 'Röhrichtmahd vor Schutzzeit', 'date', 'lt', '03-01', 'date', quote='vor dem 01.03.', modality='condition', temporal={'recurrence': 'annual'})
        late = a.f('reed_mowing_after_protection', 'Röhrichtmahd nach Schutzzeit', 'date', 'gt', '09-30', 'date', quote='nach dem 30.09.', modality='condition', temporal={'recurrence': 'annual'})
        action = a.f('sectional_reed_mowing', 'Röhricht abschnittweise mähen', 'action', 'permitted', quote='abschnittweise zulässig', modality='permission')
        a.rule('if', condition=anyof(early, late), then=node(action))
    for rid in ['req-afef3624cc0bf17f', 'req-43bfcf129563c969']:
        p.req(rid, reed, 'S. 83–84: Röhrichtmahd ist abschnittweise vor dem 1. März ODER nach dem 30. September erlaubt. Alternative saisonale Erlaubnis ersetzt zwei scheinbar kumulative Mahdpflichten.', True)

    def refill(a):
        consent = a.f('prior_unb_consent', 'Vorherige Zustimmung der uNB zum Ablassen', 'category', 'eq', True, quote='mit vorheriger Zustimmung der uNB', modality='condition')
        drain = a.f('pond_draining', 'Teich ablassen', 'action', 'permitted', quote='Das Ablassen des Teiches', modality='permission')
        a.rule('if', condition=node(consent), then=node(drain))
        a.f('pond_refilling_delay', 'Einstau nach Ablassen beginnen', 'duration', 'lte', 7, 'day', quote='innerhalb von 7 Tagen nach dem Ablassen', temporal={'relative_to': 'Ablassen', 'direction': 'after'}, scope={'applies_when': 'Teich wurde abgelassen'})
        a.f('immediate_refilling', 'Teich nach Ablassen umgehend wieder bespannen', 'action', 'required', quote='Nach dem Ablassen ist der Teich umgehend wieder zu bespannen', temporal={'relative_to': 'Ablassen', 'direction': 'after'})
    p.req('req-57b3141eac6d682c', refill, 'S. 84: Beginn des Einstaus innerhalb von sieben Tagen bedeutet ≤ 7 Tage nach Ablassen. Ablassen ist nur mit vorheriger uNB-Zustimmung erlaubt; umgehendes Wiederbespannen bleibt eigene Pflicht.', True)

    def q21(a):
        a.f('pond_filling_start', 'Einstau spätestens beginnen', 'date', 'lte', '03-01', 'date', quote='Beginn des Einstaus spätestens ab 01.03.', temporal={'recurrence': 'annual'})
        a.f('permanent_pond_filling_end', 'Permanente Bespannung mindestens erhalten bis', 'date', 'gte', '09-15', 'date', quote='anschließend permanente Bespannung bis 15.09.', temporal={'recurrence': 'annual', 'relative_to': 'Beginn des Einstaus'}, scope={'action': 'Bespannung erhalten'})
        a.f('pond_refilling_delay', 'Einstau nach Ablassen beginnen', 'duration', 'lte', 7, 'day', quote='innerhalb von 7 Tagen nach dem Ablassen', temporal={'relative_to': 'Ablassen', 'direction': 'after'})
        a.f('draining_notification_lead', 'Ablassen dem AELF vorher anzeigen', 'duration', 'gte', 5, 'day', quote='mind. 5 Tage vorher', temporal={'relative_to': 'Ablassen', 'direction': 'before'})
    p.req('req-7e8495d41dc5af6e', q21, 'S. 84: Einstau beginnt spätestens am 1. März, Bespannung bleibt bis einschließlich 15. September bestehen, Wiedereinstau beginnt innerhalb von sieben Tagen. Die Datumsrichtungen wurden den jeweiligen Handlungen zugeordnet.', True)

    def first_cut(a):
        a.f('first_cut_delay', 'Erster Schnitt nach vereinbartem Schnittzeitpunkt', 'duration', 'lte', 30, 'day', temporal={'relative_to': 'vereinbarter Schnittzeitpunkt', 'direction': 'after'})
    p.req('req-b8c4e68de65b5e3b', first_cut, 'S. 82: „Spätester 1. Schnitt 30 Tage nach …“ ist eine Höchstfrist; der zusätzliche Fakt „genau 30 Tage“ wurde entfernt.', True)

    def fish(a):
        a.f('fishing_deadline', 'Teich bis zum 30. April des Folgejahres abfischen', 'date', 'lte', '04-30', 'date', quote='jährlich bis zum 30.04. des Folgejahres abzufischen', temporal={'recurrence': 'annual', 'year_offset': 1})
        a.f('fishing_notification_lead', 'Abfischen dem AELF vorher anzeigen', 'duration', 'gte', 5, 'day', quote='mind. 5 Tage vorher', temporal={'relative_to': 'Abfischtermin', 'direction': 'before'})
    p.req('req-590e4907d0a3262b', fish, 'S. 83: Abfischfrist ausdrücklich auf das Folgejahr bezogen; fünf Tage sind der Vorlauf der AELF-Anzeige und keine allgemeine Zeitspanne.', True)

    def ea(a):
        a.f('full_mowing_years', 'Vollständige Mahd und Abfuhr in fünf Verpflichtungsjahren', 'frequency', 'gte', 2, 'year', quote='In zwei der fünf Verpflichtungsjahre hat die Mahd daher auf der kompletten Fläche zu erfolgen', temporal={'period': {'value': 5, 'unit': 'year'}})
        a.f('mowing_exception_years', 'Ausnahmejahre von vollständiger Mahd in fünf Verpflichtungsjahren', 'frequency', 'lte', 3, 'year', quote='in max. 3 Jahren des fünfjährigen Verpflichtungszeitraums möglich', temporal={'period': {'value': 5, 'unit': 'year'}}, modality='permission')
        q = a.f('combined_q34', 'Kombination mit Q34', 'category', 'eq', True, quote='bei Kombination mit Q 34', modality='condition')
        partial = a.f('q34_mowed_share', 'Vollständige Erfüllung mit Q34: gemähter Flächenanteil', 'quantity', 'between', 80, 'percent', max_value=95, quote='auf mind. 80 % und max. 95 % des Nutzungsschlages', modality='condition', dimension='area_share', scope={'area_basis': 'Nutzungsschlag'})
        full = a.f('mowed_share_without_q34', 'Vollständige Erfüllung ohne Q34: gemähter Flächenanteil', 'quantity', 'eq', 100, 'percent', quote='auf 100 % des Nutzungsschlages', modality='condition', dimension='area_share', scope={'area_basis': 'Nutzungsschlag'})
        a.rule('if', condition=node(q), then=node(partial))
        a.rule('if', condition={'op': 'not', 'arg': node(q)}, then=node(full))
    p.req('req-99e9558d22cfd969', ea, 'S. 78: Maximal drei Ausnahmejahre innerhalb von fünf Jahren sind keine dreijährige Verpflichtungsdauer. Mindestens zwei vollständige Mahdjahre sowie 100 % ohne bzw. 80–95 % mit Q34 sind getrennt und bedingt modelliert.', True)

    def report_mow(a):
        a.f('mowing_report_deadline', 'Mahd und Abfuhr online an AELF melden', 'date', 'lte', '03-14', 'date', quote='bis 14.03. des Folgejahres online an das AELF zu melden', temporal={'recurrence': 'annual', 'year_offset': 1})
        consent = a.f('unb_deadline_extension_on_request', 'uNB verschiebt Mahderfüllungstermin auf Antrag', 'category', 'eq', True, quote='Auf Antrag kann der Mahderfüllungstermin von der uNB nach hinten verschoben werden.', modality='permission')
        unmown = a.f('unmown_area', 'Nicht gemähte Teilfläche im jeweiligen Jahr', 'category', 'eq', True, quote='nicht gemähte (Teil-) Förderflächen', modality='condition')
        no_pay = a.f('payment_for_unmown_area', 'Keine Auszahlung für nicht gemähte Teilfläche', 'action', 'prohibited', quote='wird die Zuwendung im jeweiligen Jahr nicht ausgezahlt', modality='consequence')
        a.rule('if', condition=node(unmown), then=node(no_pay))
    p.req('req-a8f37ba7354294a4', report_mow, 'S. 78: Die zitierte 14.-März-Angabe ist hier eine Mahdmeldung an das AELF im Folgejahr; Antrag auf Terminverschiebung und Nichtzahlung für ungemähte Flächen sind ausdrücklich getrennt.')

    def care(a):
        text = a.r['text']
        entitled = a.f('income_support_claim', 'Erhalt der Einkommensgrundstützung', 'category', 'eq', True, quote='Zum Erhalt der Einkommensgrundstützung', modality='condition')
        interval_quote = 'in mind. jedem zweiten der fünf Verpflichtungsjahre' if 'in mind. jedem zweiten der fünf Verpflichtungsjahre' in text else 'in mind. jedem zweiten der 5 Verpflichtungsjahre'
        interval = a.f('minimum_care_interval', 'Abstand zwischen Mindestpflegejahren je Teilfläche', 'frequency', 'lte', 2, 'year', quote=interval_quote, modality='condition', scope={'area_basis': 'jede Teilfläche', 'within': 'fünfjähriger Verpflichtungszeitraum'})
        day = '12-31' if '31.12.' in text else '11-15'
        deadline = a.f('minimum_care_deadline', 'Mindestpflege spätestens im erforderlichen Pflegejahr', 'date', 'lte', day, 'date', quote='spätestens am ' + ('31.12.' if day == '12-31' else '15.11.'), modality='condition', temporal={'within': 'Jahr, in dem Mindestpflege zur Einkommensgrundstützung erforderlich ist'})
        if 'Mulchen' in text:
            mulch = a.f('mulch_and_distribute', 'Mulchen mit Zerkleinerung und ganzflächiger Verteilung', 'action', 'required', quote='Mulchen mit Zerkleinerung und ganzflächiger Verteilung des Aufwuchses', modality='condition')
            mow = a.f('mow_remove_without_agricultural_use', 'Mähen und Abfahren ohne landwirtschaftliche Aufwuchsverwertung', 'action', 'required', quote='Mähen und Abfahren ohne landwirtschaftliche Aufwuchsverwertung', modality='condition')
            body = allof(interval, deadline, anyof(mulch, mow))
        else:
            mow = a.f('mowing', 'Jede Teilfläche mähen', 'action', 'required', quote='Mahd auf jeder (Teil-) Fläche', modality='condition')
            body = allof(interval, deadline, mow)
        cond = node(entitled)
        if 'NC 583' in text:
            exempt = a.f('nc583_exemption', 'NC 583: Mindestpflege entfällt', 'category', 'eq', True, quote='Bei NC 583 (nicht landwirtschaftl. Fläche auf Grund von Maßnahme gem. N2000 oder WRRL) entfällt die Verpflichtung zur Mindestpflege.', modality='exception')
            cond = allof(entitled, {'op': 'not', 'arg': node(exempt)})
        a.rule('if', condition=cond, then=body)
        if 'kein erntefähiger Aufwuchs' in text:
            failed = a.f('no_harvestable_growth_and_unproven_cultivation', 'Kein erntefähiger Aufwuchs und Anbau nicht zweifelsfrei nachweisbar', 'category', 'eq', True, quote='Sofern sich kein erntefähiger Aufwuchs entwickelt hat und ein Anbau nicht zweifelsfrei nachweisbar ist', modality='condition')
            report = a.f('notify_force_majeure', 'Fall höherer Gewalt anzeigen', 'action', 'required', quote='ist ein Fall höherer Gewalt anzuzeigen')
            a.rule('if', condition=node(failed), then=node(report))
    for rid in ['req-9e8b6096ba377c9e', 'req-9329de9a5aac1814', 'req-c607f023e0becebc', 'req-52b19d7bfe38d076']:
        p.req(rid, care, 'S. 75/78: Mindestpflege betrifft mindestens jedes zweite Verpflichtungsjahr je Teilfläche zur Einkommensgrundstützung. Mulchen und Mähen/Abfahren sind Alternativen; Datumsgrenze gilt im erforderlichen Pflegejahr und NC-583-Ausnahme bleibt ausdrücklich bedingt.', True)

    def crop_years(a):
        for sid, label, quote in [
            ('grain_legume_years', 'Körnerleguminosen in fünf Verpflichtungsjahren', 'Körnerleguminosen (NC 210 – 292, 330)'),
            ('clover_small_legume_years', 'Kleegras/kleinkörnige Leguminosen in fünf Verpflichtungsjahren', 'Kleegras bzw. kleinkörnigen Leguminosen (NC 421 – 423, 425, 430)'),
            ('fallow_years', 'Brachlegung in fünf Verpflichtungsjahren', 'eine Brachlegung (z. B. NC 591)')]:
            a.f(sid, label, 'frequency', 'lte', 1, 'year', temporal={'period': {'value': 5, 'unit': 'year'}}, scope={'crop_group': quote})
    p.req('req-de98f0dcad5d3fde', crop_years, 'S. 74: „Jeweils nur in einem Jahr“ beschränkt drei getrennte Anbaugruppen innerhalb einer fünfjährigen Verpflichtung; es verkürzt die Verpflichtung nicht auf ein Jahr.', True)

    def extra_clover(a):
        cond = a.f('no_grain_legumes', 'Fruchtfolge ohne Körnerleguminosen in fünf Jahren', 'category', 'eq', True, quote='Bei Fruchtfolgen ohne Körnerleguminosen während des fünfjährigen Verpflichtungszeitraums', modality='condition')
        years = a.f('clover_small_legume_years', 'Kleegras/kleinkörnige Leguminosen ohne Körnerleguminosen in fünf Jahren', 'frequency', 'lte', 2, 'year', quote='in zwei Jahren während des fünfjährigen Verpflichtungszeitraums zulässig', temporal={'period': {'value': 5, 'unit': 'year'}}, modality='permission')
        a.rule('if', condition=node(cond), then=node(years))
    p.req('req-3ed48fc3bd8e2084', extra_clover, 'S. 74: Zwei erlaubte Kleegras-/Leguminosenjahre gelten bei Fruchtfolgen ohne Körnerleguminosen; dies ist keine zweijährige Verpflichtungsdauer. Die ungeschlossene Klammer steht bereits im Original-PDF.', True)

    def trees(a):
        regular = a.f('tree_trunk_height_regular', 'Streuobst-Stammhöhe regulär', 'quantity', 'gte', 1.6, 'm', quote='Stammhöhe von mind. 1,6 m', modality='condition', dimension='length')
        mapped = a.f('biotope_mapped_tree', 'Baum biotopkartiert', 'category', 'eq', True, quote='bei biotopkartierten Bäumen', modality='condition')
        shorter = a.f('tree_trunk_height_mapped', 'Stammhöhe biotopkartierter Bäume', 'quantity', 'gte', 1.4, 'm', quote='1,40 m bei biotopkartierten Bäumen', modality='condition', dimension='length')
        circumference = a.f('mapped_tree_trunk_circumference', 'Stammumfang biotopkartierter Bäume in 1 m Höhe', 'quantity', 'gte', 30, 'cm', quote='in 1,00 m Höhe einen Stammumfang von mind. 30 cm', modality='condition', dimension='length', scope={'measurement_height': {'value': 1, 'unit': 'm'}})
        a.rule('require', body=anyof(regular, allof(mapped, shorter, circumference)))
        a.f('ordinary_eligible_tree_types', 'Regulär förderfähige Streuobstarten', 'category', 'in', ['Kernobst', 'Steinobst', 'Nussbäume'], quote='Hochstämme von Kernobst, Steinobst oder Nussbäumen', modality='definition')
        other = a.f('additional_tree_types', 'Einbeziehung weiterer Baumarten', 'category', 'eq', True, quote='Einbeziehung weiterer Baumarten', modality='condition')
        consent = a.f('stmuv_tree_consent', 'Zustimmung des StMUV für weitere Baumarten', 'action', 'required', quote='bedarf der Zustimmung des StMUV')
        a.rule('if', condition=node(other), then=node(consent))
    for rid in ['req-e95fabf67c7a5877', 'req-49daef808928cbf9', 'req-0676201099147813', 'req-7b8aa7f669ea8ff0']:
        p.req(rid, trees, 'S. 76/79/83: Stammhöhe 1,6 m ODER biotopkartierter Baum mit 1,4 m Stammhöhe und ≥ 30 cm Stammumfang in 1 m Höhe. Der Umfang ist kein unbedingtes Kriterium für alle Bäume.', True)

    def q19(a):
        size = a.f('grazing_unit_area', 'Bewirtschaftungseinheit', 'quantity', 'lte', 2, 'ha', quote='Bewirtschaftungseinheit max. 2,0000 ha', modality='condition', dimension='area')
        difficult = a.f('difficult_grazing', 'Erschwerte Beweidung', 'category', 'eq', True, quote='erschwerte Beweidung', modality='condition')
        a.rule('require', body=anyof(size, difficult))
    p.req('req-674ce378f1fbfd03', q19, 'S. 83: Q19 ist für Bewirtschaftungseinheiten ≤ 2 ha ODER erschwerte Beweidung vorgesehen; die Größenbegrenzung ist daher keine unbedingte Gesamtanforderung.', True)

    def windows(a):
        count = a.f('skylark_windows_per_ha', 'Lerchenfenster je Hektar', 'quantity', 'gte', 3, 'count', quote='mind. 3 Lerchenfenstern', dimension='density', scope={'basis': 'per_ha'}, modality='condition')
        size = a.f('skylark_window_area', 'Fläche je Lerchenfenster', 'quantity', 'gte', 100, 'm2', quote='je mind. 100 m2', dimension='area', scope={'basis': 'per_window'}, modality='condition')
        late = a.f('excluded_crop_late_tillage', 'Ausnahme: Kultur mit Bodenbearbeitung nach dem 10. April', 'date', 'gt', '04-10', 'date', quote='Kulturen mit Bodenbearbeitung nach dem 10.04.', modality='exception', temporal={'recurrence': 'annual'})
        other = a.f('excluded_clover_or_fallow', 'Ausnahme: Kleegras, kleinkörnige Leguminosen oder Brachejahr', 'category', 'in', ['NC 421–423', 'NC 425', 'NC 430', 'Brachejahr'], quote='mit Ausnahme von Kleegras bzw. kleinkörnigen Leguminosen (NC 421-423, 425, 430), Kulturen mit Bodenbearbeitung nach dem 10.04. (z. B. Soja) sowie im Falle eines Brachejahres (z. B. NC 591)', modality='exception')
        exempt = a.f('skylark_window_exception', 'Lerchenfensterpflicht für ausgenommene Kultur entfällt', 'action', 'permitted', modality='consequence')
        a.rule('if', condition=anyof(late, other), then=node(exempt))
        a.rule('if', condition={'op': 'not', 'arg': anyof(late, other)}, then=allof(count, size))
    p.req('req-e0b361251dcc1a1b', windows, 'S. 76: Drei Fenster je ha und mindestens 100 m² je Fenster sind verschiedene Bezugsgrößen. Bodenbearbeitung nach 10.04. bezeichnet eine ausgeschlossene Kultur, keine verlangte späte Bodenbearbeitung.')

    def retained_crop(a):
        text = a.r['text']
        red = 'Roten Gebieten' in text
        condition = a.f('following_winter_crop_or_red_area' if red else 'following_winter_crop',
                        'Nachfolgende Winterung oder Rotes Gebiet' if red else 'Nachfolgende Winterung',
                        'category', 'eq', True,
                        quote='bei nachfolgender Winterung oder in Roten Gebieten' if red else 'bei nachfolgender Winterung', modality='condition')
        early = a.f('retention_until_september', 'Stoppeln/Feldfrüchte erhalten mindestens bis 14. September des laufenden Jahres', 'date', 'gte', '09-14', 'date', quote='14.09.', modality='condition', temporal={'recurrence': 'annual', 'year_offset': 0}, scope={'action': 'Erhalt bis einschließlich Datum'})
        winter = a.f('retention_until_february', 'Stoppeln/Feldfrüchte erhalten mindestens bis 15. Februar des Folgejahres', 'date', 'gte', '02-15', 'date', quote='15.02. des Folgejahres', modality='condition', temporal={'recurrence': 'annual', 'year_offset': 1}, scope={'action': 'Erhalt bis einschließlich Datum'})
        a.rule('if', condition=node(condition), then=node(early))
        a.rule('if', condition={'op': 'not', 'arg': node(condition)}, then=node(winter))
        if 'mind. 10 %' in text:
            a.f('standing_crop_share', 'Stehenzulassender Anteil am Nutzungsschlag', 'quantity', 'gte', 10, 'percent', quote='mind. 10 % des Nutzungsschlags', dimension='area_share')
    for rid in ['req-37a64902adbd49aa', 'req-0d7e9dd9d4145deb']:
        p.req(rid, retained_crop, 'S. 76: Stoppel-/Feldfruchterhalt ist eine Mindest-Erhaltedauer. Bei der genannten Winterungs-/Gebietsausnahme gilt 14.09. desselben Jahres, sonst 15.02. des Folgejahres; alternative Zweige ersetzen widersprüchliche Einzeltermine.', True)

    def feeding(a):
        window = a.f('main_season_feeding_ban_window', 'Zeitraum des Zufütterungsverbots', 'date', 'between', '05-01', 'date', max_value='09-30', quote='Hauptweidezeit vom 01.05. bis 30.09.', modality='condition', temporal={'recurrence': 'annual'})
        consent = a.f('unb_feeding_consent', 'Zustimmung der uNB zur Zufütterung', 'category', 'eq', True, quote='Zustimmung der uNB', modality='condition')
        emergency = a.f('feeding_emergency', 'Notzeit, etwa extreme Trockenheit', 'category', 'eq', True, quote='in Notzeiten wie z. B. bei extremer Trockenheit', modality='condition')
        ban = a.f('supplemental_base_and_concentrate_feeding', 'Grund- und Kraftfutter zufüttern', 'action', 'prohibited', quote='weder Grund- noch Kraftfutter zugefüttert werden', modality='prohibition')
        permit = a.f('authorized_supplemental_feeding', 'Zufütterung mit erforderlicher uNB-Zustimmung', 'action', 'permitted', modality='permission')
        a.rule('if', condition=allof(window, {'op': 'not', 'arg': allof(emergency, consent)}), then=node(ban))
        a.rule('if', condition=allof(window, emergency, consent), then=node(permit))
        a.rule('if', condition=allof({'op': 'not', 'arg': node(window)}, consent), then=node(permit))
        a.rule('if', condition=allof({'op': 'not', 'arg': node(window)}, {'op': 'not', 'arg': node(consent)}), then=node(ban))
        a.f('hay_storage', 'Heu für Notzeiten ohne Zustimmung einlagern', 'action', 'permitted', quote='Die Einlagerung von Heu für Notzeiten ist ohne Zustimmung möglich.', modality='permission')
        a.f('feeding_ban_exemptions', 'Nicht vom Zufütterungsverbot erfasst', 'category', 'in', ['geringe Futtermengen zum Anlocken', 'notwendige Mineralien'], quote=a.r['text'][a.r['text'].index('Das Anlocken'):], modality='exception')
    for rid in ['req-6ad9b31b414f6fe6', 'req-64c556517dc79def']:
        p.req(rid, feeding, 'S. 82: 01.05.–30.09. begrenzt das Zufütterungsverbot und ist keine vorgeschriebene Beweidungsdauer oder späteste Beweidung. Notzeit plus uNB-Zustimmung, Zustimmung außerhalb des Fensters und ausdrücklich ausgenommene Fütterungen bleiben getrennt.')

    def cover(a):
        a.f('winter_cover_retention_end', 'Begrünung erhalten mindestens bis 15. Februar des Folgejahres', 'date', 'gte', '02-15', 'date', quote='über den Winter bis 15.02. des Folgejahres', temporal={'recurrence': 'annual', 'year_offset': 1}, scope={'action': 'Begrünung erhalten'})
    p.req('req-685477d116bba18b', cover, 'S. 69: Winterbegrünung muss bis einschließlich 15.02. des Folgejahres erhalten bleiben. ≤ hätte einen vorzeitigen Endtermin als ausreichend erscheinen lassen.', True)

    def sixth_year(a):
        a.f('commitment_calendar_years', 'Fünf Kalenderjahre mit besonderem Endtermin', 'duration', 'eq', 5, 'year', quote='fünf Kalenderjahre', scope={'extension': 'Ende am 15.02. des sechsten Kalenderjahres'})
        a.f('commitment_end', 'Verpflichtungsende am 15. Februar des sechsten Kalenderjahres', 'date', 'eq', '02-15', 'date', quote='Ende am 15.02. des sechsten Kalenderjahres.', temporal={'recurrence': 'once', 'relative_to': 'erstes Verpflichtungskalenderjahr', 'year_offset': 5})
    p.req('req-31a1022aa346f268', sixth_year, 'S. 22: Sonderende von K44/K48 ist der 15. Februar des sechsten Kalenderjahres und kein jährlich wiederkehrender Auflagentermin.', True)

    def weed_permission(a):
        a.f('agreed_mowing_start', 'Vereinbarten naturschutzfachlichen Schnittzeitpunkt einhalten', 'action', 'required', quote='Ein naturschutzfachlich erforderlicher Schnittzeitpunkt ist einzuhalten.')
        consent = a.f('unb_problem_plant_consent', 'uNB-Zustimmung zur Problempflanzenbekämpfung', 'category', 'eq', True, quote='nach Zustimmung der uNB', modality='condition')
        action = a.f('problem_plant_control', 'Problempflanzen vor Schnittzeitpunkt bzw. während G/D26-Ruhe bekämpfen', 'action', 'permitted', quote='vor dem vereinbarten Schnittzeitpunkt bzw. bei G/D26 während der Bewirtschaftungsruhe vom 15.06. bis 31.08. möglich', modality='permission')
        a.rule('if', condition=node(consent), then=node(action))
        a.f('gd26_rest_window', 'G/D26: Ruhefenster mit genehmigter Bekämpfungsausnahme', 'date', 'between', '06-15', 'date', max_value='08-31', quote='bei G/D26 während der Bewirtschaftungsruhe vom 15.06. bis 31.08.', modality='definition', temporal={'recurrence': 'annual'}, scope={'measure_codes': ['G26', 'D26']})
    p.req('req-70cc3c347b98ab6d', weed_permission, 'S. 77: 31.08. ist das Ende des G/D26-Ruhefensters in einer genehmigungspflichtigen Problempflanzenausnahme, kein allgemeiner spätester Schnittzeitpunkt.', True)

    def stable_strip(a):
        a.f('grass_strip_location_change', 'Lage des Altgrasstreifens zwischen Schnitten wechseln', 'action', 'prohibited', temporal={'within': 'ein Verpflichtungsjahr'}, scope={'object': 'Altgrasstreifen'})
    for rid in ['req-ad61268c00cd2923', 'req-bc0d894a0f7676f3']:
        p.req(rid, stable_strip, 'S. 81: „In einem Verpflichtungsjahr“ bestimmt die räumliche Konstanz des Streifens zwischen Schnitten; daraus folgt keine einjährige Verpflichtungsdauer.', True)

    def tricho(a):
        a.f('trichogramma_dose', 'Mindestmenge Trichogramma-Nützlinge je Hektar', 'quantity', 'gte', 200000, 'count', quote='Mindest-Aufwandmenge beträgt 200.000 Nützlinge pro ha', dimension='organism_density', scope={'basis': 'per_ha', 'organism': 'Trichogramma'})
        frames = a.f('trichogramma_frames_per_ha', 'Trichogramma-Rähmchen je Hektar', 'quantity', 'eq', 50, 'count', quote='50 Trichogramma-Rähmchen/ha', modality='condition', scope={'basis': 'per_ha', 'delivery_form': 'Rähmchen'})
        capsules = a.f('trichogramma_capsules_per_ha', 'Trichogramma-Kugeln/Kapseln je Hektar', 'quantity', 'eq', 100, 'count', quote='100 Trichogramma Kugeln/Kapseln pro ha', modality='condition', scope={'basis': 'per_ha', 'delivery_form': 'Kugeln/Kapseln'})
        a.rule('require', body=anyof(frames, capsules))
        a.f('all_farm_maize_area', 'Anwendung auf sämtlichen betrieblichen Maisflächen', 'action', 'required', quote='auf allen jährlich im gesamten Betrieb mit Mais angebauten Flächen', temporal={'recurrence': 'annual'})
    p.req('req-53aabefe04c7bf80', tricho, 'S. 70: 200.000 Nützlinge pro ha; zwei alternative Lieferformen mit 50 Rähmchen ODER 100 Kugeln/Kapseln pro ha. Bezugsflächen und betriebsweite Maisanwendung sind ausdrücklich erhalten.', True)

    def sludge(a):
        a.f('sewage_sludge', 'Klärschlamm ausbringen', 'action', 'prohibited', quote='kein Klärschlamm', scope={'extent': 'entire_farm'}, temporal={'within': 'gesamter Verpflichtungszeitraum'})
        a.f('feces', 'Fäkalien ausbringen', 'action', 'prohibited', quote='keine Fäkalien ausgebracht werden', scope={'extent': 'entire_farm'}, temporal={'within': 'gesamter Verpflichtungszeitraum'})
    p.req('req-4ff34d2f360363c2', sludge, 'S. 63: Das betriebsweite Verbot umfasst sowohl Klärschlamm als auch Fäkalien während der ganzen Verpflichtung; der zweite Stoff fehlte im strukturierten Modell.', True)

    def indicator(a):
        a.f('approved_indicator_list', 'Angerechnete Kennarten aus LfL-Liste Artenreiches Grünland', 'category', 'required', quote='müssen in der von der Landesanstalt für Landwirtschaft (LfL) erstellten Informationsschrift „Artenreiches Grünland“ enthalten sein')
    p.req('req-271b8a4ef01fb8ba', indicator, 'S. 78: Diese Aussage legt die maßgebliche Kennartenliste fest und begrenzt das Vorkommen nicht auf genau sechs Arten. Der bestehende Mindestsechs-Arten-Fakt steht in der zugehörigen eigenen Auflage.', True)

    def small_fields(a):
        v1 = a.f('variant1_field_area', 'Feldstückfläche Variante 1', 'quantity', 'between', 0.01, 'ha', max_value=0.5, quote='0,0100 – 0,5000 ha (Variante 1)', modality='condition', dimension='area')
        v2 = a.f('variant2_field_area', 'Feldstückfläche Variante 2', 'quantity', 'between', 0.5001, 'ha', max_value=1, quote='0,5001 -1,0000 ha (Variante 2)', modality='condition', dimension='area')
        a.rule('require', body=anyof(v1, v2))
    p.req('req-e3e81272f0d35918', small_fields, 'S. 73: Zwei alternative K99-Größenkategorien mit den ausdrücklich angegebenen inklusiven Grenzen ersetzt vier unverbundene Doppelfakten.', True)

    def machinery(a):
        a.f('special_mower_machine_types', 'Mögliche Spezialmaschinenbauarten', 'category', 'in', ['Hang-Geräteträger', 'Spezialschlepper', 'Raupen-Mähgeräte', 'sonstige vorwiegende Landschaftspflegemaschinen nach StMUV-Rücksprache'], modality='definition')
        tractor = a.f('special_tractor_selected', 'Bauart Spezialschlepper', 'category', 'eq', True, quote='Spezialschlepper mit tiefem Schwerpunkt und vier gleich großen Reifen', modality='condition')
        slope = a.f('special_tractor_slope_capability', 'Nachgewiesene Hangtauglichkeit des Spezialschleppers', 'quantity', 'gte', 40, 'percent', quote='bei einer Hangneigung von mind. 40 % eingesetzt werden können', modality='condition', dimension='machine_capability', scope={'object': 'Spezialschlepper', 'not_field_minimum': True})
        proof = a.f('machine_capability_attestation', 'Hangtauglichkeit durch TÜV, DLG oder Hersteller attestieren', 'action', 'required', quote='Dies muss durch TÜV, DLG-Prüfbericht oder Herstellerbescheinigung attestiert werden.')
        a.rule('if', condition=node(tractor), then=allof(slope, proof))
        a.f('ordinary_machine_exclusion', 'Übliche Maschinen mit Anbauten oder nur verbesserter Berggängigkeit ausgeschlossen', 'category', 'not_in', ['Maschinen üblicher Bauweise mit demontierbaren Anbauten', 'Maschinen mit lediglich verbesserter Berggängigkeit'], quote='Maschinen üblicher Bauweise mit demontierbaren Anbauten (Breitreifen, Gitterräder o. ä.) oder mit lediglich verbesserter Berggängigkeit zählen nicht zu den Spezialmaschinen.', modality='definition')
    p.req('req-c780adb056005fbd', machinery, 'S. 80: 40 % bezeichnet die nachgewiesene Einsatzfähigkeit eines Spezialschleppers, nicht eine Mindestneigung der Förderfläche oder sämtlicher anderer zulässiger Maschinenbauarten.')

    def fishing_exception(a):
        a.f('permitted_fishing_skip_years', 'Erlaubtes Aussetzen des Abfischens in fünf Jahren', 'frequency', 'lte', 2, 'year',
            modality='permission', temporal={'period': {'value': 5, 'unit': 'year'}},
            scope={'interpretation': 'unentgeltliche Nebenbestimmung als Ausnahme von jährlicher Abfischpflicht'})
    p.req('req-60ca18a899a261dc', fishing_exception, 'S. 84, Kontext „Kombination mit folgenden unentgeltlichen Nebenbestimmungen möglich“: R04 erlaubt zwei Aussetzjahre von fünf. Eine unspezifische Dauer von fünf Jahren gab die eigentliche Ausnahme nicht wieder.', True)

    def crown(a):
        a.f('achievable_tree_crown_diameter', 'Erreichbarer Kronendurchmesser der geförderten Hochstamm-Baumart', 'quantity', 'gte', 3, 'm',
            dimension='species_growth_capability', scope={'object': 'Baumart', 'property': 'erreichbarer Kronendurchmesser'})
    p.req('req-9b903e460fa13827', crown, 'S. 73: Die Drei-Meter-Angabe beschreibt die zu erreichende Kronengröße der geförderten Baumart. Ein generischer Doppelfakt ohne diesen Bezugsgegenstand wurde entfernt.', True)

    def conversion(a):
        entrant = a.f('new_organic_entrant', 'Neueinstieg in Öko-Förderung', 'category', 'eq', True, quote='Bei Neueinsteigern', modality='condition')
        share = a.f('organic_conversion_share', 'Umstellungsflächenanteil an betrieblicher LF', 'quantity', 'gt', 50, 'percent', quote='bei über 50,00 % der LF des Betriebes', modality='condition', dimension='area_share', scope={'area_basis': 'agricultural_area'})
        a.rule('if', condition=node(entrant), then=node(share))
        a.f('conversion_area_definition', 'Umstellungsfläche: in beiden Vorjahren keine KULAP-Öko-Förderung', 'category', 'eq', True,
            quote='Flächen, die in den beiden Vorjahren nicht in die KULAP-Öko-Förderung einbezogen waren (Umstellungsflächen)', modality='definition',
            temporal={'relative_to': 'Neueinstieg', 'direction': 'before', 'period': {'value': 2, 'unit': 'year'}})
    p.req('req-3d342b5b6a8149b3', conversion, 'S. 64: Die >50-%-Bedingung gilt für Neueinsteiger; Umstellungsflächen sind nach den beiden nicht geförderten Vorjahren definiert. Keine unbedingte Flächenanforderung an jeden fortgeführten Ökobetrieb.', True)

    def flower_area(a):
        a.f('regular_flower_area', 'Regelfläche vor zulässiger Erweiterung', 'quantity', 'lte', 3, 'ha',
            quote='Die Förderfläche beträgt grundsätzlich bis zu 3,0000 ha pro Maßnahme und Betrieb.', modality='definition', dimension='area', scope={'basis': 'measure_and_farm', 'role': 'Regelfall; Erweiterung ist ausdrücklich möglich'})
        a.f('flower_area_share', 'Flächenanteilsgrenze im Absatz zur Erweiterung', 'quantity', 'lte', 10, 'percent',
            quote='Die in die Maßnahme einbezogene Fläche darf 10,00 % der Ackerfläche des Betriebs nicht überschreiten.', modality='condition',
            dimension='area_share', scope={'area_basis': 'arable_area', 'unresolved': 'Reichweite der Grenze für den Regelfall wird nicht durch eine erfundene Ausnahme entschieden'})
        a.f('flower_area_extension', 'Erweiterung abhängig von betrieblicher Ackerfläche möglich', 'action', 'permitted',
            quote='Eine Erweiterung der Förderfläche ist in Abhängigkeit von der Ackerfläche des Betriebs zulässig.')
    p.req('req-88400fc3210a790a', flower_area, 'S. 71: Regelfläche ≤3 ha, ausdrücklich mögliche Erweiterung und 10-%-Ackerflächenbezug getrennt erfasst; generische Doppelfakten entfernt. Die grammatische Reichweite der 10-%-Grenze auf den Regelfall ist nicht vollständig eindeutig. Der absolute Deckel von 10 ha bleibt in der separaten Auflage; keine unbedingte Drei-Hektar-Höchstgrenze behauptet.', review_status='reviewed_ambiguous')


def relation_corrections(p):
    groups = [
        ('Q14', ['E19', 'E22', 'E23', 'E24', 'E25'], 'a-b86356a845a649e0', 'Fußnote 4 beschränkt Q14 auf die genannten G/D-Grundleistungen und umfasst kein E.'),
        ('R07', ['E19', 'E22', 'E23', 'E24', 'E25'], 'a-ba5b325481d94f55', 'Fußnote 8 beschränkt R07 auf die genannten G/D-Grundleistungen und umfasst kein E.'),
        ('Q34', ['G19', 'D19', 'G22', 'D22', 'G23', 'D23', 'G24', 'G25'], 'a-ee982cff79f9ab25', 'Fußnote 5 erlaubt Q34 nur mit E22/E23/E19/E24/E25, gegebenenfalls mit G18.'),
        ('G20', ['D19', 'D21', 'D22', 'D23', 'D26', 'E19', 'E22', 'E23', 'E24', 'E25'], 'a-24874249d472571d', 'Fußnote 1 nennt für G20 nur G19/G21–G26/G27 als Grundleistungen.')]
    for code, others, aid, reason in groups:
        assert p.ann[aid]['doc'] == 'doc-01' and p.ann[aid]['page'] == 56
        for other in others:
            pair = {'by-2023-' + code.lower(), 'by-2023-' + other.lower()}
            matches = [r for r in p.rels if {r['from'], r['to']} == pair and r.get('edition') == 'VNP-Antragstellung 2025–2029'
                       and any(p.ann[x]['doc'] == 'doc-01' and p.ann[x]['page'] == 56 for x in r.get('source_refs', []))]
            assert len(matches) == 1, (code, other, len(matches))
            r = matches[0]
            if r.get('audit', {}).get('method') == METHOD:
                continue
            before = copy.deepcopy(r)
            assert r['type'] == 'combinable', (code, other, r['type'])
            r['type'] = 'incompatible'
            r['description'] = f'{code} und {other}: nicht kombinierbar gemäß einschränkender Fußnote der VNP-Tabelle 2025–2029. ' + reason
            r.pop('combination', None)
            r['source_refs'] = unique(r['source_refs'] + [aid])
            r['audit'] = {'method': METHOD, 'reviewed_at': DAY, 'reason': reason,
                          'scope': 'Explizite Fußnote schränkt die zusammengefasste Tabellenzeile ein.'}
            for mid in pair:
                owner = {'measure_id': mid, 'field_id': r['id'], 'kind': 'relation', 'label': f'{code} / {other}: Einschränkung der Kombination'}
                if owner not in p.ann[aid]['owners']:
                    p.ann[aid]['owners'].append(owner)
            p.report['relations'].append({'id': r['id'], 'reason': reason, 'before': before, 'after': copy.deepcopy(r)})
    # These two source anchors are in the 2025–2029 annex, not the 2023 leaflet.
    for r in p.rels:
        if r.get('edition') != 'Merkblatt Februar 2023' or {r['from'], r['to']} not in [
                {'by-2023-g32', 'by-2023-k10'}, {'by-2023-d32', 'by-2023-k10'}]:
            continue
        assert all(p.ann[x]['doc'] == 'doc-01' and p.ann[x]['page'] == 57 for x in r['source_refs'])
        before = copy.deepcopy(r)
        r['edition'] = 'VNP-Antragstellung 2025–2029'
        r['valid_from'] = '2025-01-01'
        r['audit'] = {'method': METHOD, 'reviewed_at': DAY,
                      'reason': 'Alle Fundstellen liegen auf S. 57 mit dem Titel VNP-Antragstellung 2025–2029; bisherige Datierung Februar 2023 war unbelegt.'}
        p.report['relations'].append({'id': r['id'], 'reason': r['audit']['reason'], 'before': before, 'after': copy.deepcopy(r)})
    # Preserve a real source conflict instead of deciding a missing policy rule.
    for codes in [('Q13', 'Q34'), ('R07', 'Q34')]:
        pair = {'by-2023-' + c.lower() for c in codes}
        for r in p.rels:
            if {r['from'], r['to']} != pair or r.get('edition') != 'VNP-Antragstellung 2025–2029':
                continue
            note = ('Quellenkonflikt S. 56: Das Tabellenfeld ist „+“, die zulässigen Grundleistungen der beiden Zusatzleistungen überschneiden sich nach den Fußnoten jedoch nicht. '
                    'Die Pluszelle wird dokumentiert, eine tatsächlich anwendbare Kombination ist damit nicht fachlich bestätigt.')
            if note in r.get('quality_notes', []):
                continue
            before = copy.deepcopy(r)
            r.setdefault('quality_notes', []).append(note)
            r['description'] += ' ' + note
            r['status'] = 'unresolved'
            r['audit'] = {'method': METHOD, 'reviewed_at': DAY, 'reason': note, 'unresolved_source_conflict': True}
            p.report['relations'].append({'id': r['id'], 'reason': note, 'before': before, 'after': copy.deepcopy(r)})
    # Footnotes 6/7 already existed as references. Make their actual restrictive
    # meaning visible beside every positive pair, rather than a generic warning.
    for code, aid, note, conditions in [
        ('Q15', 'a-d17b655c1f5e2dbf',
         'Bedingte Erlaubnis nach Fußnote 6: Q15 nur in den bezeichneten Wiesenlebensräumen C oder E (einschließlich Wiedervernässung) und mit einer passenden Grundleistung G/D21, G/D/E22, G/D/E23, G/D/E19, G/E24, G/E25 oder G/D26; G18/G20 nur zusätzlich zu einer solchen Grundleistung.',
         {'habitats': ['C', 'E'], 'includes': 'Wiedervernässung', 'required_base_groups': ['G/D21', 'G/D/E22', 'G/D/E23', 'G/D/E19', 'G/E24', 'G/E25', 'G/D26']}),
        ('Q26', 'a-f2f3e0d21db48c60',
         'Bedingte Erlaubnis nach Fußnote 7: EMZ größer/gleich 4.000. Im Wiesenlebensraum B nur mit G/D21, G/D/E22 oder G/D26; in den anderen Wiesenlebensräumen zusätzlich mit G/D/E23. G18/G20 sind gegebenenfalls weitere Grundleistungen, ersetzen diese Voraussetzung aber nicht.',
         {'emz': {'operator': 'gte', 'value': 4000}, 'base_groups_in_habitat_B': ['G/D21', 'G/D/E22', 'G/D26'], 'additional_base_groups_in_other_habitats': ['G/D/E23']})]:
        for r in p.rels:
            if ('by-2023-' + code.lower()) not in [r['from'], r['to']] or r.get('edition') != 'VNP-Antragstellung 2025–2029' or r['type'] != 'combinable':
                continue
            if not any(p.ann[x]['doc'] == 'doc-01' and p.ann[x]['page'] == 56 for x in r.get('source_refs', [])):
                continue
            if note in r['description']:
                continue
            before = copy.deepcopy(r)
            r['description'] += ' ' + note
            r.setdefault('eligibility_conditions', []).append({'applies_to': code, **conditions, 'source_refs': [aid], 'method': METHOD})
            r['source_refs'] = unique(r['source_refs'] + [aid])
            r['audit'] = {'method': METHOD, 'reviewed_at': DAY, 'reason': note, 'scope': 'Bedingungen des Plusfelds ausdrücklich sichtbar gemacht.'}
            for mid in [r['from'], r['to']]:
                if not any(o['measure_id'] == mid and o['field_id'] == r['id'] for o in p.ann[aid]['owners']):
                    p.ann[aid]['owners'].append({'measure_id': mid, 'field_id': r['id'], 'kind': 'relation', 'label': code + ': bedingte Kombination'})
            p.report['relations'].append({'id': r['id'], 'reason': note, 'before': before, 'after': copy.deepcopy(r)})


def measure_corrections(p):
    def cap(m):
        payment = m['payments'][0]
        assert payment.get('amount_max') == 75 and payment.get('amount') in [None, 75]
        # An explicit cap is searchable without pretending the variable rate is fixed.
        payment['amount'] = 75
        payment['kind'] = 'cap'
        payment['label'] = 'Obergrenze Sommerweideprämie'
        payment['conditions'] = 'Höchstens 75 EUR/GV im Förderjahr; tatsächliche Prämie abhängig von der Dauer der Weidezeit. Das referenzierte Detailmerkblatt ist nicht beigefügt.'
    p.measure('by-2023-t10', cap, 'S. 51 und 87: Bereits als amount_max gespeicherte 75 EUR/GV als explizite Förderobergrenze (kind=cap) modelliert; keine feste tatsächliche Prämie behauptet. Anzeige und Suchverhalten werden in der V4-Integration gesondert geprüft.')
    for code, note in [
        ('K56', 'Quellenlücke: Sowohl Merkblatt S. 71 als auch Übersicht S. 88 nennen unter 3.500 EMZ und anschließend 3.501–4.500 EMZ. Genau 3.500 EMZ ist in der gelieferten Quelle damit keiner Prämienstufe ausdrücklich zugeordnet; keine Grenze wurde stillschweigend ergänzt.'),
        ('G12', 'Editionskonflikt: Merkblatt Februar 2023, S. 75, nennt EMZ ≤ 6.500; die spätere Kombinationstabelle 2025–2029 auf S. 55 schreibt < 6.500. Die aktuelle Detailregel bleibt an der Fassung Februar 2023 belegt.'),
        ('G13', 'Editionskonflikt: Merkblatt Februar 2023, S. 75, nennt EMZ ≥ 6.501; die spätere Kombinationstabelle 2025–2029 auf S. 55 schreibt > 6.501. Die aktuelle Detailregel bleibt an der Fassung Februar 2023 belegt.')]:
        p.measure('by-2023-' + code.lower(), lambda m: m.setdefault('quality_notes', []).append(note) if note not in m.get('quality_notes', []) else None,
                  note)


def missing_source_clauses(p):
    """Two absent substantive clauses; every new rectangle is actual PDF ink."""
    import fitz
    from refine_sources import ink_trim

    def add(key, page_no, first, last, mids, build, reason, kind='general'):
        rid = 'req-v4-' + digest('doc-01-' + key)
        if rid in p.byid:
            return
        aid = 'a-v4-' + digest('doc-01-' + key)
        with fitz.open(p.root / 'web/pdf/doc-01.pdf') as pdf:
            page = pdf[page_no - 1]
            lines = [line for block in page.get_text('rawdict')['blocks']
                     for line in block.get('lines', []) if line['bbox'][0] < page.rect.width / 2]
            lines.sort(key=lambda l: (round(l['bbox'][1], 1), l['bbox'][0]))
            raw = lambda l: ''.join(c['c'] for s in l['spans'] for c in s['chars'])
            starts = [i for i, l in enumerate(lines) if first in raw(l)]
            ends = [i for i, l in enumerate(lines) if last in raw(l)]
            assert len(starts) == len(ends) == 1, (key, starts, ends)
            start, end = starts[0], ends[0]
            assert start <= end
            chosen = lines[start:end + 1]
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), colorspace=fitz.csGRAY, alpha=False)
            boxes, runs, plain = [], [], ''
            for index, line in enumerate(chosen):
                chars = [c for s in line['spans'] for c in s['chars']]
                text = ''.join(c['c'] for c in chars)
                lo = text.index(first) if index == 0 else 0
                hi = text.index(last) + len(last) if index == len(chosen) - 1 else len(chars)
                chars = chars[lo:hi]
                while chars and chars[0]['c'].isspace():
                    chars.pop(0)
                while chars and chars[-1]['c'].isspace():
                    chars.pop()
                text = ''.join(c['c'] for c in chars)
                if not text or text == '•':
                    continue
                bbox = (min(c['bbox'][0] for c in chars), min(c['bbox'][1] for c in chars),
                        max(c['bbox'][2] for c in chars), max(c['bbox'][3] for c in chars))
                box = [round(v, 3) for v in ink_trim(bbox, pix, 2, page.rect)]
                boxes.append(box)
                runs.append({'text': text, 'box': box})
                if plain.endswith('\u00ad'):
                    plain = plain[:-1] + text
                elif plain.endswith('-'):
                    plain += text
                else:
                    plain += (' ' if plain else '') + text
            plain = plain.replace('\u00ad', '')
        assert len(boxes) >= 2
        ann = {'id': aid, 'doc': 'doc-01', 'page': page_no, 'boxes': boxes, 'quote': plain,
               'owners': [{'measure_id': m, 'field_id': rid, 'kind': 'requirement', 'label': reason.split(':', 1)[0]} for m in mids],
               'text_runs': runs, 'origin': METHOD, 'locator_status': 'verified_original_pdf_lines',
               'geometry_refinement': {'method': 'actual_pdf_char_bounds_then_ink_trim', 'render_scale': 2, 'reviewed_at': DAY}}
        req = {'id': rid, 'text': plain, 'kind': kind, 'source_refs': [aid],
               'source_segments': [{'start': 0, 'end': len(plain), 'source_refs': [aid]}],
               'constraints': []}
        p.reqs.append(req)
        p.byid[rid] = req
        p.annotations.append(ann)
        p.ann[aid] = ann
        for mid in mids:
            p.measure(mid, lambda m: m['requirement_ids'].append(rid) if rid not in m['requirement_ids'] else None,
                      reason)
        p.req(rid, build, reason, complete=True)
        p.report['new_requirements'].append({'id': rid, 'page': page_no, 'reason': reason, 'measure_ids': mids})
        p.report['new_annotations'].append({'id': aid, 'page': page_no, 'box_count': len(boxes),
                                            'method': ann['geometry_refinement']['method']})

    def water(a):
        location = a.f('water_protection_zone', 'Fläche in Wasserschutzgebietszone I oder II', 'category', 'in', ['I', 'II', '1', '2', '2a', '2b'],
                       quote='Wasserschutzgebieten (WSG) Zonen I. und II. (1, 2, 2a, 2b)', modality='condition')
        grant = a.f('funding_in_water_protection_zone', 'Förderung in WSG-Zone I/II ausgeschlossen', 'action', 'prohibited',
                    quote='entfällt eine Förderung', modality='consequence')
        a.rule('if', condition=node(location), then=node(grant))
    add('wsg-zones-i-ii-kulap', 62, 'Für Flächen in Wasserschutzgebieten (WSG)',
        'im Hopfenbau“, K72 „Herbizidverzicht im Weinbau“.',
        ['by-2023-' + c.lower() for c in ['K10', 'K18', 'K40', 'K42', 'K44', 'K50', 'K51', 'K70', 'K72']],
        water, 'Wasserschutzgebiete: S. 62 schließt genau neun genannte KULAP-Maßnahmen auf Flächen der WSG-Zonen I/II aus. Diese konkrete Quellregel fehlte bislang; nur den ausdrücklich genannten Maßnahmen zugeordnet.', kind='eligibility')

    def notification(a):
        change = a.f('funding_relevant_change', 'Änderung mit Auswirkung auf Fördervoraussetzungen, Prämienauflagen oder sonstige Auflagen', 'category', 'eq', True,
                     quote='Jede Änderung, die Auswirkungen auf die Fördervoraussetzungen, die prämienrelevanten Förderverpflichtungen und/oder die sonstigen Auflagen hat', modality='condition')
        report = a.f('immediate_written_change_notification', 'Änderung unverzüglich schriftlich dem AELF mitteilen', 'action', 'required',
                     scope={'recipient': 'AELF', 'form': 'schriftlich', 'timing': 'unverzüglich'})
        a.rule('if', condition=node(change), then=node(report))
        force = a.f('force_majeure', 'Fall höherer Gewalt', 'category', 'eq', True, quote='Fälle höherer Gewalt', modality='condition')
        deadline = a.f('force_majeure_notification_deadline', 'Höhere Gewalt schriftlich an AELF melden, sobald Antragsteller hierzu in der Lage ist', 'duration', 'lte', 15, 'working_day',
                       quote='spätestens innerhalb von 15 Arbeitstagen nach dem Zeitpunkt, ab dem der Antragsteller hierzu in der Lage ist', modality='condition',
                       temporal={'relative_to': 'Zeitpunkt, ab dem Antragsteller zur Mitteilung in der Lage ist', 'direction': 'after'},
                       scope={'recipient': 'AELF', 'form': 'schriftlich'})
        a.rule('if', condition=node(force), then=node(deadline))
    mids = sorted(mid for mid, m in p.measures.items() if mid.startswith('by-2023-')
                  and m.get('status') != 'placeholder' and m['program'] != 'Tierwohl'
                  and not m['code'].startswith('I'))
    add('aukmaßnahmen-mitteilungspflicht', 63, 'Jede Änderung, die Auswirkungen auf die Fördervorausset',
        'Lage ist, dem AELF schriftlich mitzuteilen.', mids, notification,
        'Mitteilungspflicht: S. 63 verlangt unverzügliche Änderungsmitteilung und Meldung höherer Gewalt innerhalb von 15 Arbeitstagen ab möglicher Mitteilung. Die fehlende Klausel ist den im Merkblatt enthaltenen laufenden AUKM zugeordnet, nicht den separat geregelten Investitionen/T10 oder Platzhaltern.')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root', type=Path, default=ROOT)
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--report', type=Path)
    args = ap.parse_args()
    root = args.root.resolve()
    assert hashlib.sha256((root / 'web/pdf/doc-01.pdf').read_bytes()).hexdigest() == PDF_SHA, 'Original-PDF changed'
    applied_report = root / 'docs/audit_v4/by_current_patch.json'
    report = args.report or (applied_report if args.apply else root / 'docs/audit_v4/by_current_patch_preview.json')
    if applied_report.exists() and read(applied_report).get('summary', {}).get('applied'):
        previous = read(applied_report)
        reqs = {r['id']: r for r in read(root / 'data/requirements.json')}
        assert all(any(h.get('method') == METHOD for h in reqs[x['id']].get('source_revisions', []))
                   for x in previous['requirements']), 'Applied audit report exists, but canonical requirement markers disagree; refusing to destroy prior states.'
        print(json.dumps({'already_applied': True, 'preserved_report': str(applied_report), 'original_summary': previous['summary']}, ensure_ascii=False, indent=2))
        return
    if report.exists() and read(report).get('summary', {}).get('applied'):
        raise RuntimeError('Refusing to overwrite an applied audit report: ' + str(report))
    p = Patch(root)
    corrections(p)
    relation_corrections(p)
    measure_corrections(p)
    missing_source_clauses(p)
    p.report['summary'] = {'changed_requirements': len(p.report['requirements']),
                           'changed_existing_requirements': len(p.report['requirements']) - len(p.report['new_requirements']),
                           'changed_relations': len(p.report['relations']),
                           'unique_changed_relations': len({r['id'] for r in p.report['relations']}),
                           'changed_measures': len(p.report['measures']),
                           'unique_changed_measures': len(p.touched_measures),
                           'new_requirements': len(p.report['new_requirements']),
                           'new_annotations': len(p.report['new_annotations']),
                           'facts_in_changed_requirements': sum(x['after_fact_count'] for x in p.report['requirements']),
                           'rules_in_changed_requirements': sum(x['after_rule_count'] for x in p.report['requirements']),
                           'applied': args.apply}
    if args.apply:
        write(root / 'data/requirements.json', p.reqs)
        write(root / 'data/annotations.json', p.annotations)
        write(root / 'data/relations.json', p.rels)
        for mid in p.touched_measures:
            write(root / 'data/measures' / (mid + '.json'), p.measures[mid])
    write(report, p.report)
    print(json.dumps(p.report['summary'], ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
