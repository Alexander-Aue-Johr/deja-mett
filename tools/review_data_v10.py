"""Apply the explicitly source-reviewed V10 fact corrections.

This is a finite review, not a new text classifier. Only the IDs listed here are
changed; the generated proposal contains every old/new requirement and measure.
Use --propose on the supplied V9 baseline, inspect data_review_proposal.json,
then --apply. --check verifies an already applied proposal without rebuilding it.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path

BASELINE_REQUIREMENTS_SHA256 = 'a692c0a98c5b5b2d76b7f5084c9590192fe426340688adbb4ddaf3cf3ad25481'
REVIEW_METHOD = 'source_review_v10'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def sha(value):
    return hashlib.sha256(value).hexdigest()


def normalized(topic, action=None):
    value = {'version': '1', 'status': 'decomposed' if action else 'grouped', 'topic': topic}
    if action:
        value['action'] = action
    return value


def subject(id_, label, topic, action=None):
    return {'id': id_, 'label': label, 'normalized': normalized(topic, action)}


def evidence(req, quote=None, refs=None):
    text = req['text']
    quote = quote or text
    out = {'source_refs': list(refs or req['source_refs']), 'quote': quote}
    if quote in text:
        start = text.index(quote)
        out['source_span'] = {'start': start, 'end': start + len(quote)}
    return out


def exception(req, id_, label, applies_to, *, qualifier=None, conditional=False, quote=None, refs=None):
    # Qualifiers change the meaning (e.g. own alpine manure versus all manure).
    # Keep their identity stable across sources without merging unlike labels.
    if qualifier:
        id_ += '_' + sha(qualifier.encode('utf-8'))[:8]
    out = {'id': id_, 'label': label}
    if qualifier:
        out['qualifier'] = qualifier
    out.update({'applies_to': list(applies_to), 'conditional': conditional,
                'evidence': evidence(req, quote, refs)})
    return out


def new_action(req, id_, label, topic, action, modality='prohibition', *, quote=None):
    fact_id = 'fact-v10-' + sha((req['id'] + ':' + id_).encode())[:16]
    return {'id': fact_id, 'kind': 'action',
            'subject': subject(id_, label, topic, action),
            'operator': {'prohibition': 'prohibited', 'permission': 'permitted',
                         'obligation': 'required'}[modality],
            'modality': modality, 'context': label,
            'evidence': evidence(req, quote),
            'extraction': {'method': REVIEW_METHOD, 'confidence': 'high'}}


def mark(fact, exceptions=None, *, conditional=None):
    if exceptions is not None:
        fact['exception_status'] = 'documented' if exceptions else 'reviewed_none'
        if exceptions:
            fact['exceptions'] = exceptions
        else:
            fact.pop('exceptions', None)
    if conditional is not None:
        fact['conditional'] = bool(conditional)
    fact['extraction'] = {'method': REVIEW_METHOD, 'confidence': 'high'}


def ban(fact):
    fact['operator'] = 'prohibited'
    fact['modality'] = 'prohibition'


def group_fertiliser(fact, req, exceptions):
    fact['subject'] = subject('fertiliser_application', 'Düngemittel ausbringen', 'fertilisation', 'fertilise')
    fact['subject']['items'] = [
        subject('mineral_fertilizer', 'Mineraldünger ausbringen', 'fertilisation', 'fertilise'),
        subject('organic_fertilizer', 'Organische Düngemittel ausbringen', 'fertilisation', 'fertilise'),
    ]
    fact['context'] = 'Mineralische und organische Düngemittel ausbringen'
    ban(fact)
    fact['evidence'] = evidence(req)
    mark(fact, exceptions)


def build_proposal(root):
    path = root / 'data/requirements.json'
    if sha(path.read_bytes()) != BASELINE_REQUIREMENTS_SHA256:
        raise ValueError('Proposal generation requires the exact supplied V9 requirements baseline.')
    original = read(path)
    requirements = copy.deepcopy(original)
    by_id = {q['id']: q for q in requirements}
    old_by_id = {q['id']: q for q in original}
    annotations = {a['id']: a for a in read(root / 'data/annotations.json')}
    measures = {m['id']: (p, m) for p in sorted((root / 'data/measures').glob('*.json')) for m in [read(p)]}
    reasons = {}
    class_changes = []

    def changed(rid, reason):
        reasons.setdefault(rid, []).append(reason)
        return by_id[rid]

    def facts(req):
        return req['structured']['facts']

    def add_exception_profile(req, fact, values, *, preserve_residual=True):
        mark(fact, values)
        if values:
            fact['evidence'] = evidence(req)
        req['structured']['coverage_note'] = (
            'V10: Hauptaussage, gemeinsam geregelte Gegenstände und dokumentierte Ausnahmen '
            'wurden am zugehörigen PDF-Abschnitt geprüft. conditional=true kennzeichnet '
            'weitere Voraussetzungen im Quelltext; deren Inhalt wird bewusst nicht '
            'zusätzlich formalisiert. Andere verbleibende Reststellen bleiben ausdrücklich offen.'
        )
        for span in req['structured'].get('residual_spans', []):
            span['reason'] = ('Geprüft: Ausnahmen sind als benannte Teilangaben erfasst; '
                              'weitergehende Bedingungen, Beratungshinweise und Verweise '
                              'bleiben bewusst im Quelltext.')

    # Mineral fertiliser prohibitions with two materially different exceptions.
    for rid in ['req-5414312b81374f91', 'req-e0897b8fcc09d1ef',
                'req-8547d81a9df80c3a', 'req-44afd10221c09f8b']:
        q = changed(rid, 'Mineraldüngerverbot: Kalkung und bedarfsabhängige, im Ökolandbau zugelassene mineralische Ergänzungsdünger als getrennte Ausnahmen ergänzt.')
        f = next(f for f in facts(q) if f['subject']['id'] == 'mineral_fertilizer')
        values = [exception(q, 'liming', 'Kalkung', ['mineral_fertilizer']),
                  exception(q, 'organic_approved_mineral_supplements', 'Mineralische Ergänzungsdünger',
                            ['mineral_fertilizer'], qualifier='im ökologischen Landbau zugelassen', conditional=True)]
        add_exception_profile(q, f, values)

    # The source explicitly prohibits mineral AND organic fertilisers.
    group_ids = [
        'req-9020741d4d3e7da7', 'req-5b9661e2cce1a9fc', 'req-14a8fd200b8e8a42',
        'req-f02417514a4bc30e', 'req-d02aaf1cdb97d626',
        'req-0d6507a56ac72d23', 'req-7d9360599a140e7a',
        'req-bc3b300aafd72581', 'req-3142a179c4600f99',
        'req-v5-byh-overview-43-z12', 'req-v5-byh-overview-43-z22',
    ]
    for rid in group_ids:
        q = changed(rid, 'Gemeinsames Verbot vollständig als mineralische UND organische Düngemittel modelliert; Festmist-, Pferchungs- und Kalkungsausnahmen nur entsprechend dieser Dokumentfassung ergänzt.')
        f = next(f for f in facts(q) if f['subject']['normalized']['topic'] == 'fertilisation')
        ex = []
        if 'Festmist' in q['text']:
            ex.append(exception(q, 'solid_manure_hoof_cloven' if 'Huf-' in q['text'] else 'solid_manure',
                                'Festmist', ['organic_fertilizer'],
                                qualifier='von Huf- und Klauentieren' if 'Huf-' in q['text'] else None))
        if 'Pferchung' in q['text']:
            ex.append(exception(q, 'folding', 'Pferchung', ['organic_fertilizer'],
                                qualifier='auf dem Nutzungsschlag' if 'Nutzungsschlag' in q['text'] else 'auf dem Feldstück'))
        if 'Kalkung' in q['text']:
            ex.append(exception(q, 'liming', 'Kalkung', ['mineral_fertilizer', 'organic_fertilizer'], conditional=True))
        if rid == 'req-5b9661e2cce1a9fc':
            other = by_id['req-d41c45869dfe0bfe']
            ex.append(exception(q, 'sulphur_supplement', 'Schwefeldüngung', ['mineral_fertilizer'],
                                qualifier='mit im Ökolandbau zugelassenem mineralischem Ergänzungsdünger',
                                conditional=True, quote=other['text'], refs=other['source_refs']))
            ex[-1]['evidence']['requirement_id'] = other['id']
            ex[-1]['evidence']['source_span'] = {'start': 0, 'end': len(other['text'])}
        group_fertiliser(f, q, ex)
        add_exception_profile(q, f, ex)
        if rid == 'req-5b9661e2cce1a9fc':
            f['evidence']['context_source_refs'] = list(other['source_refs'])
        if rid == 'req-d02aaf1cdb97d626':
            f['temporal'] = {'within': 'Verpflichtungsjahre 2–5', 'reference_period': 'Verpflichtungszeitraum'}
        # Headings/overview rows intentionally retain partial status: they do not
        # provide every exception from the separate leaflet edition.

    # Two older passages already contain two facts. Preserve their IDs and
    # positions, but repair the overlapping generic fact to the organic branch.
    for rid in ['req-1e68a141b0a25bba', 'req-1bebfef624d66b3a']:
        q = changed(rid, 'Zwei vorhandene Fakten erhalten: das überlappende allgemeine Düngeverbot auf organische Düngemittel präzisiert; Festmist nur dieser Teilregel zugeordnet.')
        for f in facts(q):
            if f['subject']['id'] == 'fertilizer':
                f['subject'] = subject('organic_fertilizer', 'Organische Düngemittel ausbringen', 'fertilisation', 'fertilise')
                f['context'] = f['subject']['label']
                add_exception_profile(q, f, [exception(q, 'solid_manure', 'Festmist', ['organic_fertilizer'])])
            elif f['subject']['id'] == 'mineral_fertilizer':
                mark(f, [])

    # General fertilisation prohibitions with explicit liming exceptions.
    for rid in ['req-37c05a03ffdec788', 'req-85dad8f92ed95b86', 'req-36e736995f369c25',
                'req-4895e13438267f93', 'req-fff9d3813227e657',
                'req-51deece30c6b6a28', 'req-b8655a7606b40f42']:
        q = changed(rid, 'Kalkungsausnahme am tatsächlichen Düngeverbot dokumentiert; Zustimmungspflicht nur als conditional markiert.')
        f = next(f for f in facts(q) if f['subject']['normalized']['topic'] == 'fertilisation')
        ex = [exception(q, 'liming', 'Kalkung', [f['subject']['id']], conditional='Zustimmung' in q['text'])]
        add_exception_profile(q, f, ex)

    q = changed('req-2eb7b4ff514c664d', 'P11: separate, unmittelbar zugehörige Schwefeldüngungs-Ausnahme verknüpft; keine Übertragung aus P12 oder einer anderen Förderperiode.')
    other = by_id['req-063a3f190cc6ac28']
    f = facts(q)[0]
    add_exception_profile(q, f, [exception(q, 'sulphur_supplement', 'Schwefeldüngung', [f['subject']['id']],
                                         qualifier='mit im Ökolandbau zugelassenem mineralischem Ergänzungsdünger',
                                         conditional=True, quote=other['text'], refs=other['source_refs'])])
    f['exceptions'][0]['evidence']['requirement_id'] = other['id']
    f['exceptions'][0]['evidence']['source_span'] = {'start': 0, 'end': len(other['text'])}
    f['evidence']['context_source_refs'] = list(other['source_refs'])
    # The conditional permission itself remains a compact fact, without an AST
    # that restates the bespoke approval and deficiency conditions.
    q = changed('req-9282de1515fa1c41', 'P23: bislang fehlende bedingte Erlaubnis zur Erhaltungsdüngung im ersten Verpflichtungsjahr ergänzt; bestehender Fünfjahresfakt bleibt erhalten.')
    f = new_action(q, 'maintenance_fertilisation', 'Erhaltungsdüngung ausbringen', 'fertilisation', 'fertilise', 'permission')
    f['conditional'] = True
    f['temporal'] = {'within': '1. Verpflichtungsjahr', 'reference_period': 'Verpflichtungszeitraum'}
    facts(q).append(f)

    # Pond-specific exclusions must not be mistaken for a land-fertiliser rule.
    for rid in ['req-bc39e45a08a01f10', 'req-fa80c07cab87612d']:
        q = changed(rid, 'Teichdüngung: mineralische und organische Düngemittel getrennt benannt; ausdrücklich ausgenommenes Einbringen von Stroh-/Heuballen dokumentiert.')
        f = facts(q)[0]
        ex = [exception(q, 'straw_hay_bales', 'Stroh- oder Heuballen', ['mineral_fertilizer', 'organic_fertilizer'])]
        group_fertiliser(f, q, ex)
        f['scope'] = {**f.get('scope', {}), 'area': 'Teichfläche'}
        add_exception_profile(q, f, ex)

    q = changed('req-634c9ea0fdcd575e', 'NW-Dauergrünland: organische und organisch-mineralische Dünger gemeinsam gegliedert; Wirtschaftsdünger als ausdrücklich gesetzlich definierte Ausnahme erhalten.')
    f = facts(q)[0]
    f['subject'] = subject('organic_fertiliser_application', 'Organische Düngemittel ausbringen', 'fertilisation', 'fertilise')
    f['subject']['items'] = [subject('organic_fertilizer', 'Organische Düngemittel ausbringen', 'fertilisation', 'fertilise'),
                             subject('organo_mineral_fertilizer', 'Organisch-mineralische Düngemittel ausbringen', 'fertilisation', 'fertilise')]
    f['context'] = f['subject']['label']
    ex = [exception(q, 'farm_manure', 'Wirtschaftsdünger', ['organic_fertilizer', 'organo_mineral_fertilizer'],
                    qualifier='gemäß § 2 Nummer 2 Düngegesetz')]
    add_exception_profile(q, f, ex)

    # Restore missing prohibitions that the old pattern discarded when a later
    # sentence permitted spot treatment. Keep the existing permission narrowly
    # scoped; never reinterpret it as permission for blanket pesticide use.
    combined = {
        'req-6add5cec4d6544d6': None, 'req-0ccd26f42de072d2': 'alm',
        'req-183ca74e213ec1c1': None, 'req-de17905b2d6abc7b': None,
        'req-6121b0d90392755e': 'alm', 'req-913adba4bfb5935b': None,
        'req-480f444f4a1b1c2d': ['G24', 'G25'],
        'req-ce22f0535b913b01': ['E24', 'E25'],
        'req-9daa9aafe5c0339d': ['H24', 'F24', 'H25', 'F25'],
    }
    for rid, spec in combined.items():
        q = changed(rid, 'Fehlendes Dünge- und Pflanzenschutzverbot wiederhergestellt. Vorhandene Erlaubnis auf bedingte Einzelpflanzenbehandlung begrenzt; spät gemähte Varianten erhalten die ausdrücklich genannten Maßnahmencodes als Geltungsbereich.')
        fertilizer = next((f for f in facts(q) if f['subject']['id'] == 'fertilizer'), None)
        if fertilizer is None:
            fertilizer = new_action(q, 'fertilizer', 'Düngemittel ausbringen', 'fertilisation', 'fertilise')
            facts(q).append(fertilizer)
        else:
            ban(fertilizer)
            fertilizer['evidence'] = evidence(q)
        ex = [exception(q, 'own_alpine_manure', 'Festmist', ['fertilizer'], qualifier='almeigen')] if spec == 'alm' else []
        add_exception_profile(q, fertilizer, ex)
        pesticide = new_action(q, 'pesticides_prohibition', 'Chemische Pflanzenschutzmittel einsetzen', 'plant_protection', 'apply_pesticides')
        ex = [exception(q, 'spot_treatment', 'Einzelpflanzenbehandlung', ['pesticides_prohibition'], conditional=True)]
        add_exception_profile(q, pesticide, ex)
        facts(q).append(pesticide)
        for f in facts(q):
            if f.get('subject', {}).get('id') == 'pesticides' and f['modality'] == 'permission':
                f['subject'] = subject('spot_treatment', 'Chemische Einzelpflanzenbehandlung durchführen', 'plant_protection', 'apply_pesticides')
                f['context'] = f['subject']['label']
                f['conditional'] = True
                mark(f)
            if isinstance(spec, list) and f.get('subject', {}).get('id') in ['fertilizer', 'pesticides_prohibition', 'spot_treatment', 'authority_approval']:
                f['applies_to'] = {'measure_codes': spec}

    # Correct two polarity errors that were caused by the word 'möglich' in a
    # subordinate clause, and complete the missing strip-management prohibitions.
    q = changed('req-7d6f2db537f04f0e', 'A35: „Einzelpflanzenbehandlung möglich“ erlaubte bisher irrtümlich Düngung. Düngung nun verboten; fehlende flächige Pflanzenschutz- und Bodenbearbeitungsverbote ergänzt.')
    f = facts(q)[0]
    ban(f); mark(f, []); f['evidence'] = evidence(q)
    pesticide = new_action(q, 'blanket_pesticide_application', 'Flächendeckenden chemischen Pflanzenschutz einsetzen', 'plant_protection', 'apply_pesticides')
    add_exception_profile(q, pesticide, [exception(q, 'spot_treatment', 'Einzelpflanzenbehandlung', ['blanket_pesticide_application'])])
    facts(q).append(pesticide)
    soil = new_action(q, 'soil_cultivation', 'Boden bearbeiten', 'soil_management', 'till')
    mark(soil, []); facts(q).append(soil)

    q = changed('req-f7e3cb8e9872d69c', 'Alm/Alpe: „tägliche Beweidung vom Talbetrieb aus ist nicht möglich“ war als allgemeine Weideerlaubnis fehlgedeutet. Fakt nun sachliche Abgrenzung des selbstständigen Weidebetriebs.')
    f = facts(q)[0]
    f['subject'] = subject('independent_alpine_grazing_holding', 'Selbstständiger Alm-/Alpweidebetrieb ohne tägliche Beweidung vom Talbetrieb', 'grazing')
    f['context'] = f['subject']['label']; f['modality'] = 'condition'; f['operator'] = 'required'
    f['evidence'] = evidence(q); mark(f)

    q = changed('req-ee69bf0907918bd5', 'K52: fehlendes Pflanzenschutzverbot mit Herbizidausnahme im Aussaatjahr ergänzt. Erntepflicht auf Folgejahre begrenzt; im Aussaatjahr besteht eine Erlaubnis.')
    f = facts(q)[0]
    f['temporal'] = {'within': 'Jahre nach dem Aussaatjahr', 'reference_period': 'Aussaatjahr'}
    mark(f)
    permitted = new_action(q, 'harvest_establishment_year', 'Aufwuchs im Aussaatjahr ernten', 'harvest_management', 'harvest', 'permission')
    permitted['temporal'] = {'within': 'Aussaatjahr'}
    facts(q).append(permitted)
    pesticide = new_action(q, 'pesticides', 'Pflanzenschutzmittel einsetzen', 'plant_protection', 'apply_pesticides')
    ex = [exception(q, 'establishment_herbicides', 'Herbizideinsatz', ['pesticides'], qualifier='zur Wildpflanzenetablierung im Aussaatjahr', conditional=True)]
    add_exception_profile(q, pesticide, ex); facts(q).append(pesticide)

    # Site-specific pesticide exceptions are useful within pesticide categories,
    # but must not become generic 'rule-context' facets in animal categories.
    pesticide_ids = [
        'req-89e9647bb4982193', 'req-bd8a4cacc7c05589', 'req-121112a93f934031',
        'req-ff11c2fb428efc28', 'req-ff89c490c39063e6', 'req-9e1f066b5ca66cc5',
        'req-d19c6d9c9857d9a2', 'req-aa127cf8f0c0be38', 'req-22205ec85b8ba58b',
        'req-64946507726f895d', 'req-d4d95e8916c6aaa8',
        'req-7698565b3bc225a4', 'req-0cfdfbad90e8ab7a', 'req-579135728c3dc04c',
        'req-9c5fd9a8b8a46eb6', 'req-d8fec88daa2d6ef8', 'req-fc3683b710c0b03c',
        'req-d2ff226cb0b331a1',
    ]
    for rid in pesticide_ids:
        q = changed(rid, 'Ausdrücklich erlaubte Einzelpflanzenbehandlung bzw. genehmigter flächiger Ausnahmefall am Pflanzenschutzverbot dokumentiert; Genehmigungsdetails bleiben im Quelltext.')
        f = next(f for f in facts(q) if f['subject']['normalized']['topic'] == 'plant_protection' and f['modality'] == 'prohibition')
        conditional = any(w in q['text'] for w in ['Zustimmung', 'Genehmigung', 'genehmigen'])
        blanket = 'flächigen Einsatz' in q['text']
        ex = [exception(q, 'approved_blanket_application' if blanket else 'spot_treatment',
                        'Genehmigter flächiger Einsatz' if blanket else 'Einzelpflanzenbehandlung',
                        [f['subject']['id']], conditional=conditional,
                        qualifier='mit Streichgerät oder Rückenspritze' if any(w in q['text'] for w in ['Streichgeräte', 'Streichgeräten']) else None)]
        add_exception_profile(q, f, ex)
        for child in facts(q):
            if child.get('subject', {}).get('id') == 'pesticides' and child['modality'] == 'permission':
                child['subject'] = subject('spot_treatment', 'Chemische Einzelpflanzenbehandlung durchführen', 'plant_protection', 'apply_pesticides')
                child['context'] = child['subject']['label']; child['conditional'] = conditional; mark(child)

    # Three repeatedly inherited mowing clauses lacked the actual management
    # operation, the frequency, or the mulching prohibition. A maximum permitted
    # fallow-grass share must not be displayed as a duty to retain that share.
    mowing_ids = ['req-3d420ad6cc069b4d', 'req-1f29bfab6b892e0e', 'req-a6f18ce66c35ebf0']
    for rid in mowing_ids:
        q = changed(rid, 'Wiederkehrende Mähauflage vervollständigt: Mahd, Abfuhr, jährliche Mindesthäufigkeit und Mulchverbot beim ersten Schnitt. Zulässiger Altgrasanteil als Erlaubnis statt Verpflichtung markiert; EA-Sonderregeln und alternative G27-Beweidung bleiben abgegrenzt.')
        for f in facts(q):
            if f['subject']['id'] == 'grass_strip_share':
                f['modality'] = 'permission'; mark(f)
                for c in q.get('constraints', []):
                    if c.get('fact_id') == f['id']:
                        c['modality'] = 'permission'
        operation = next((f for f in facts(q) if f['kind'] == 'action' and f['subject']['id'] == 'biomass_removal'), None)
        if operation is None:
            operation = new_action(q, 'mowing_and_removal', 'Mähen und Mähgut abfahren', 'mowing', 'mow', 'obligation')
            facts(q).append(operation)
        operation['subject'] = subject('mowing_and_removal', 'Mähen und Mähgut abfahren', 'mowing', 'mow')
        operation['subject']['items'] = [subject('mowing', 'Mähen', 'mowing', 'mow'),
                                         subject('biomass_removal', 'Mähgut abfahren', 'mowing', 'remove_cuttings')]
        operation['context'] = operation['subject']['label']; mark(operation)
        operation['evidence'] = evidence(q)
        frequency = next((f for f in facts(q) if f['kind'] == 'frequency'), None)
        if frequency is None:
            frequency = {'id': 'fact-v10-' + sha((rid + ':annual_mowing_frequency').encode())[:16],
                         'kind': 'frequency', 'subject': {'id': 'mowing_frequency', 'label': 'Mahd und Abfuhr je Verpflichtungsjahr',
                             'normalized': {'version': '1', 'status': 'decomposed', 'topic': 'mowing', 'property': 'frequency'}},
                         'operator': 'gte', 'value': 1, 'unit': 'count', 'dimension': 'frequency', 'modality': 'obligation',
                         'context': 'Mahd und Abfuhr je Verpflichtungsjahr', 'evidence': evidence(q),
                         'extraction': {'method': REVIEW_METHOD, 'confidence': 'high'}}
            facts(q).append(frequency)
        frequency['temporal'] = {'recurrence': 'annual', 'reference_period': 'Verpflichtungsjahr', 'related_action_ids': [operation['id']]}
        mark(frequency)
        if rid == 'req-a6f18ce66c35ebf0':
            frequency['applies_to'] = {'measure_codes': ['G21', 'G22', 'G23', 'G24', 'G25']}
            frequency['scope'] = {'basis': 'Reguläre Mähnutzung; eigene Erschwernisausgleich-Sonderregel zu E22–E25 bleibt maßgeblich.'}
        elif rid == 'req-1f29bfab6b892e0e':
            frequency['applies_to'] = {'measure_codes': ['H21', 'H22', 'H23', 'H24', 'H25', 'H26', 'F26']}
            frequency['scope'] = {'basis': 'Reguläre jährliche Mähnutzung; für F22–F25 gelten die gesondert dokumentierten EA-Erfüllungsregeln.'}
        else:
            operation['conditional'] = True; frequency['conditional'] = True
            operation['scope'] = {'basis': 'G27: bei Wahl der Mähnutzung; Beweidung ist als eigene Alternative dokumentiert.'}
            frequency['scope'] = copy.deepcopy(operation['scope'])
            for c in q.get('constraints', []):
                if c.get('fact_id') == frequency['id']:
                    c['temporal'] = copy.deepcopy(frequency['temporal'])
        mulching = new_action(q, 'first_cut_mulching', 'Fläche beim ersten Schnitt mulchen', 'mowing', 'mulch')
        mulching['temporal'] = {'within': 'erster Schnitt'}
        if rid == 'req-3d420ad6cc069b4d':
            mulching['scope'] = {'basis': 'Gilt laut Quelle auch bei NC 592.'}
        mark(mulching, []); facts(q).append(mulching)

    # Checked total prohibitions, not inferred from the mere absence of an
    # exceptions array in an old partial extraction.
    for rid in ['req-b514f2231b2d41be', 'req-7bc51d14c04c2589', 'req-822c48df15d19822',
                'req-5329966199f69c7a', 'req-f25ea74fb1a7608d']:
        q = changed(rid, 'Eigenen Maßnahmenabschnitt geprüft: beim tatsächlich formulierten Düngeverbot keine Ausnahme dokumentiert. Nicht aus fehlenden Alt-Daten abgeleitet.')
        for f in facts(q):
            if f['modality'] == 'prohibition' and f['subject']['normalized']['topic'] == 'fertilisation':
                mark(f, [])

    # Definition/example prose is not an additional substantive prohibition for
    # all the measures that share the administrative explanation.
    for rid in ['req-21aaa8f1e672eaa7']:
        q = changed(rid, 'Beispiel zur förderschädlichen Teilidentität als Definition markiert; die beispielhaft genannten Düngeverbote sind keine zusätzliche Bewirtschaftungsauflage für alle verknüpften Maßnahmen.')
        for f in facts(q):
            f['modality'] = 'definition'
            f['scope'] = {**f.get('scope', {}), 'role': 'illustrative_example'}
            mark(f)

    # Two source clauses genuinely require a total fertiliser ban. They should
    # be stored at F11X instead of pretending to explicitly specify two leaves.
    for mid in ['by-2007-z21-2012', 'by-2007-g26-2012']:
        p, old = measures[mid]
        new = copy.deepcopy(old)
        c = next(c for c in new['classifications'] if c['scheme'] == 'jrc')
        if c['class_ids'] != ['jrc:F112', 'jrc:F113']:
            raise ValueError('Unexpected baseline classification for ' + mid)
        c['class_ids'] = ['jrc:F11X']
        c['rationale'] = ('V10-Quellenprüfung: Der eigene Abschnitt verlangt ausdrücklich den Verzicht auf jegliche Düngung. '
                          'Er benennt keine differenzierte Mineral-/Wirtschaftsdüngerregel und keine Düngeausnahme. '
                          'Deshalb Zuordnung zur allgemeinen Praxis F11X; die zuvor aus dem Gesamtverbot abgeleiteten '
                          'Blattcodes F112/F113 wurden entfernt. Suchanfragen an die Oberkategorie können Unterklassen separat einschließen.')
        c['evidence_by_class'] = [{'class_id': 'jrc:F11X', 'evidence_selection': 'targeted_source_clause',
                                   'source_refs': list(c['source_refs'])}]
        c['method'] = REVIEW_METHOD
        class_changes.append({'path': str(p.relative_to(root)), 'measure_id': mid, 'before': old, 'after': new,
                              'reason': c['rationale'], 'source_refs': c['source_refs']})

    # All old IDs and source-text structure survive; only the structured data
    # and explicitly reviewed classification objects may change.
    requirement_changes = []
    reviewed_refs = set()
    for index, q in enumerate(requirements):
        old = original[index]
        if old == q:
            continue
        q['review'] = {'status': 'reviewed_structured', 'method': REVIEW_METHOD,
                       'reviewed_at': '2026-10-09', 'reviewer': 'ChatGPT',
                       'reason': ' '.join(reasons[q['id']]),
                       'input_sha256': sha(q['text'].encode('utf-8')),
                       'scope': 'Gezielte Prüfung der dokumentierten Hauptaussagen und ihrer Ausnahmen; verbliebene Bedingungen/Verweise sind keine ungeprüften Nullwerte.'}
        for key in ['id', 'text', 'source_refs', 'source_segments']:
            if q.get(key) != old.get(key):
                raise ValueError(f'Forbidden source change in {q["id"]}: {key}')
        previous_ids = [f['id'] for f in old.get('structured', {}).get('facts', [])]
        current_ids = [f['id'] for f in q.get('structured', {}).get('facts', [])]
        if current_ids[:len(previous_ids)] != previous_ids:
            raise ValueError('An existing fact ID or position changed: ' + q['id'])
        if len(current_ids) != len(set(current_ids)):
            raise ValueError('Duplicate fact IDs: ' + q['id'])
        reviewed_refs.update(q['source_refs'])
        for f in q.get('structured', {}).get('facts', []):
            for ex in f.get('exceptions', []):
                reviewed_refs.update(ex['evidence']['source_refs'])
        requirement_changes.append({'requirement_id': q['id'], 'index': index,
                                    'before': old, 'after': q, 'reasons': reasons[q['id']],
                                    'measure_ids': [mid for mid, (_, m) in measures.items() if q['id'] in m['requirement_ids']]})
    source_review = []
    for ref in sorted(reviewed_refs):
        a = annotations[ref]
        source_review.append({'source_ref': ref, 'document_id': a['doc'], 'physical_page': a['page'],
                             'quote': a['quote'], 'boxes': a['boxes']})
    return {'schema_version': '1.0.0', 'method': REVIEW_METHOD,
            'baseline_requirements_sha256': BASELINE_REQUIREMENTS_SHA256,
            'after_requirements_sha256': sha(encoded(requirements)),
            'requirements': requirement_changes, 'measures': class_changes,
            'classification_fact_bundles': [
                {'requirement_id': rid,
                 'fact_ids': [f['id'] for f in by_id[rid]['structured']['facts']],
                 'relation': 'joint_prohibition',
                 'scope': 'Gemeinsam geregeltes mineralisches und organisches Düngeverbot mit gleicher Geltung; Festmist-Ausnahme nur am organischen Teil.',
                 'source_refs': by_id[rid]['source_refs']}
                for rid in ['req-1e68a141b0a25bba', 'req-1bebfef624d66b3a']
            ],
            'source_review': source_review,
            'scope_note': 'Endliche, explizit aufgelistete Prüfung der Düngungs-/Pflanzenschutzregeln und eng verbundener Fehlzuordnungen. Kein Anspruch auf Vollrekonstruktion sämtlicher PDFs oder aller Reststellen.',
            'summary': {'changed_requirements': len(requirement_changes),
                        'changed_measure_classifications': len(class_changes),
                        'existing_fact_ids_preserved': True,
                        'source_texts_and_segments_preserved': True,
                        'reviewed_source_refs': len(source_review),
                        'reviewed_physical_pages': len({(s['document_id'], s['physical_page']) for s in source_review}),
                        'added_facts': sum(len(c['after']['structured']['facts']) - len(c['before']['structured']['facts']) for c in requirement_changes)}}


def apply_proposal(root, proposal, *, check=False):
    path = root / 'data/requirements.json'
    required_hash = proposal['after_requirements_sha256'] if check else proposal['baseline_requirements_sha256']
    if sha(path.read_bytes()) != required_hash:
        raise ValueError('Unexpected requirements file state; refusing to overwrite another revision.')
    requirements = read(path)
    for change in proposal['requirements']:
        expected = change['after'] if check else change['before']
        if requirements[change['index']] != expected:
            raise ValueError('Unexpected requirement value: ' + change['requirement_id'])
        requirements[change['index']] = copy.deepcopy(change['after'])
    for change in proposal['measures']:
        expected = change['after'] if check else change['before']
        if read(root / change['path']) != expected:
            raise ValueError('Unexpected measure file: ' + change['path'])
    if sha(encoded(requirements)) != proposal['after_requirements_sha256']:
        raise ValueError('Result does not match the reviewed proposal.')
    if not check:
        path.write_bytes(encoded(requirements))
        for change in proposal['measures']:
            (root / change['path']).write_bytes(encoded(change['after']))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--propose', action='store_true')
    mode.add_argument('--apply', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args()
    dest = args.root / 'docs/audit_v10/data_review_proposal.json'
    if args.propose:
        proposal = build_proposal(args.root)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(encoded(proposal))
    else:
        proposal = read(dest)
        apply_proposal(args.root, proposal, check=args.check)
    print(json.dumps({'mode': 'propose' if args.propose else 'check' if args.check else 'apply',
                      **proposal['summary']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
