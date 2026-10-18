#!/usr/bin/env python3
"""Finite, source-reviewed V10 fact deduplication; never a fuzzy auto-merger.

The inventory visits every JSON/facts array, including frozen and generated
copies. Only the explicit decisions below may change active requirements.
Input bytes and full before/after records are guarded. No PDF or source text is
rewritten. Historical requirements and review/import snapshots are immutable.
"""
import argparse
import copy
import hashlib
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE_SHA = '888822c29f309e4f0451eb0a45caed0acaf26cde46fe428e00e8bab8126645db'
REPORT_DIR = Path('docs/audit_v10_1')
PROPOSAL = REPORT_DIR / 'duplicate_review_proposal.json'
NUMERIC_KINDS = {'quantity', 'date', 'duration', 'frequency'}


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def digest(value):
    return hashlib.sha256(value).hexdigest()


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encoded(value))


def active(requirement):
    return requirement.get('lifecycle', {}).get('status', 'active') == 'active'


def pointer(path, token):
    return path + '/' + str(token).replace('~', '~0').replace('/', '~1')


def fact_arrays(value, path=''):
    if isinstance(value, dict):
        for key, child in value.items():
            child_path = pointer(path, key)
            if key == 'facts' and isinstance(child, list):
                yield child_path, child
            yield from fact_arrays(child, child_path)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from fact_arrays(child, pointer(path, index))


def inventory(root, requirements):
    """Do not mistake data/review_v3_*.json for the live canonical tables."""
    from build_catalog import canonical_paths
    canonical = {p.relative_to(root).as_posix() for p in canonical_paths(root)}
    counts = defaultdict(Counter)
    files = []
    ignored_own_outputs = []
    for path in sorted(root.rglob('*.json')):
        rel = path.relative_to(root).as_posix()
        # A report must not recursively count its own before/after payload.
        if rel.startswith('docs/audit_v10_1/duplicate_review'):
            ignored_own_outputs.append(rel)
            continue
        group = ('runtime_projection' if rel.startswith('web/data/') else
                 'canonical_live' if rel in canonical else
                 'frozen_import' if rel in {'data/review_v3_a.json', 'data/review_v3_b.json'} else
                 'historical_audit_or_support')
        try:
            value = requirements if rel == 'data/requirements.json' else read_json(path)
        except (ValueError, UnicodeError):
            continue
        counts[group]['json_files'] += 1
        locations = []
        for loc, facts in fact_arrays(value):
            scope = group
            if rel == 'data/requirements.json':
                req_index = int(loc.split('/')[1])
                if loc != '/' + str(req_index) + '/structured/facts':
                    scope = 'embedded_requirement_history'
                else:
                    scope = 'active_requirements' if active(requirements[req_index]) else 'archived_requirements'
            counts[scope]['facts_arrays'] += 1
            counts[scope]['facts'] += len(facts)
            if len(facts) >= 2:
                pairs = len(facts) * (len(facts) - 1) // 2
                counts[scope]['multi_fact_arrays'] += 1
                counts[scope]['pairs'] += pairs
                locations.append({'pointer': loc, 'scope': scope, 'facts': len(facts), 'pairs': pairs})
        if locations:
            files.append({'file': rel, 'scope': group, 'arrays': locations})
    return {'counts': {k: dict(v) for k, v in counts.items()}, 'files': files,
            'scope_note': 'Alle JSON-Dateien wurden rekursiv nach facts durchsucht. Aktuelle kanonische Tabellen folgen der Allowlist von build_catalog.canonical_paths. Verschachtelte source_revisions/previous_structured-Vorherstände, bereits abgelöste Auflagen, eingefrorene V3-Importe und erzeugte Kopien werden separat gezählt und nicht als aktuelle Aussagen verändert.',
            'own_report_recursion_excluded': ignored_own_outputs}


def reference_rewrite(value, aliases):
    """Rewrite only typed fact references, never source_refs or free text."""
    if isinstance(value, list):
        return [reference_rewrite(x, aliases) for x in value]
    if not isinstance(value, dict):
        return value
    result = {}
    for key, child in value.items():
        if key == 'fact_id' and isinstance(child, str):
            result[key] = aliases.get(child, child)
        elif key in {'affects_fact_ids', 'related_action_ids', 'related_fact_ids'} and isinstance(child, list):
            result[key] = list(dict.fromkeys(aliases.get(x, x) for x in child))
        else:
            result[key] = reference_rewrite(child, aliases)
    return result


def update_dict(target, patch):
    for key, value in patch.items():
        if value is None:
            target.pop(key, None)
        elif isinstance(value, dict) and isinstance(target.get(key), dict):
            update_dict(target[key], value)
        else:
            target[key] = copy.deepcopy(value)


def merge_evidence(requirement, facts, explicit_quote=None):
    evidences = [f.get('evidence', {}) for f in facts]
    # Prefer the complete coherent sentence over the pattern's naked number.
    evidence = copy.deepcopy(max(evidences, key=lambda e: len(e.get('quote', ''))))
    for key in ('source_refs', 'parent_source_refs', 'context_source_refs'):
        refs = list(dict.fromkeys(ref for e in evidences for ref in e.get(key, [])))
        if refs:
            evidence[key] = refs
    if explicit_quote is not None:
        start = requirement['text'].find(explicit_quote)
        if start < 0:
            raise ValueError('Reviewed quote absent: ' + requirement['id'] + ' / ' + explicit_quote)
        evidence['source_span'] = {'start': start, 'end': start + len(explicit_quote)}
        evidence['quote'] = explicit_quote
    return evidence


def build_decisions(requirements):
    """Explicit decisions taken after inspecting each source-backed candidate.

    Indices are only authoring conveniences: the proposal freezes requirement
    IDs, exact records, hashes, and exact retiring/surviving fact IDs.
    """
    decisions = defaultdict(lambda: {'groups': [], 'quality_corrections': []})
    subjects = defaultdict(list)
    for req in requirements:
        if active(req):
            for fact in req.get('structured', {}).get('facts', []):
                subjects[fact['subject']['id']].append(fact['subject'])

    def subject(subject_id, label=None):
        options = subjects[subject_id]
        if not options:
            raise ValueError('Requested existing subject is not present: ' + subject_id)
        selected = copy.deepcopy(options[0])
        if label is not None:
            selected['label'] = label
        return selected

    def merge(index, keep, remove, reason, patch=None, quote=None, kind='duplicate'):
        req = requirements[index]
        if not active(req):
            raise ValueError('A decision would rewrite a historical requirement: ' + req['id'])
        decisions[index]['groups'].append({'keep': keep, 'remove': list(remove),
                                          'reason': reason, 'patch': patch or {},
                                          'quote': quote, 'correction_kind': kind})

    def quality(index, fact_index, reason, patch, quote=None):
        decisions[index]['quality_corrections'].append({'fact_index': fact_index,
                                                      'reason': reason, 'patch': patch, 'quote': quote})

    basic = 'Dieselbe belegte Aussage wurde aus früherer Extraktion und erneut aus einem Textmuster erfasst. Der vorhandene fachlich passende strukturierte Subject-Begriff bleibt einmal erhalten; die PDF-Belege werden vereinigt.'
    for index in [204, 223, 226, 234, 235, 253, 317, 321, 323, 325, 327, 335, 359, 365, 366, 376, 388, 401, 453, 457, 519, 520, 524, 525, 526, 1587, 1680, 1697, 1760, 1772, 1792]:
        merge(index, 1, [0], basic)

    for index in [42, 47]:
        merge(index, 1, [0], 'Der früheste zulässige Nutzungsbeginn und das Verbot vor demselben Datum sind zwei Darstellungen derselben Regel. Die quellentreue Verbotsfassung mit usage_date und prohibited_window bleibt erhalten.',
              patch={'subject': subject('usage_date', 'Nutzung einschließlich Mulchen')}, kind='duplicate_and_semantic_correction')

    for index in [73, 84, 96, 107, 121]:
        merge(index, 0, [1, 2], 'Die vollständige Spanne 10–30 % war zusätzlich als Unter- und Obergrenze eingetragen. Sie wird einmal mit main_crop_share und operator between erfasst; beide Grenzen bleiben enthalten.',
              patch={'subject': subject('main_crop_share'), 'context': 'Anteil einer Hauptfruchtart',
                     'scope': {'area_basis': 'arable_land'}})
    for index in [109, 123, 474, 1590, 1636, 1646, 1657, 1675, 1720]:
        merge(index, 0, [1], 'Das allgemeine Prozentmuster wiederholt denselben Grenzwert ohne seinen fachlichen Gegenstand. Das präzisere bereits vorhandene Subject mit Kultur-/Flächenbezug bleibt erhalten.')
    merge(166, 1, [0], basic + ' Die Frist betrifft Nutzung, Bearbeitung, Einarbeitung und Mulchen; die bloße Bezeichnung Bodenbearbeitung war zu eng.',
          patch={'subject': subject('management_date', 'Nutzung, Bearbeitung, Einarbeitung oder Mulchen'),
                 'context': 'Nutzung, Bearbeitung, Einarbeitung oder Mulchen'}, kind='duplicate_and_semantic_correction')
    merge(210, 0, [1], 'Die Förderobergrenze und das allgemeine Flächenmuster sind derselbe Höchstbetrag in ha. eligible_area wird mit dem belegten Bezug je Maßnahme und Betrieb verwendet.',
          patch={'subject': subject('eligible_area', 'Förderfläche je Maßnahme und Betrieb'),
                 'scope': {'holding': 'entire_farm', 'basis': 'je Maßnahme und Betrieb'}})
    for index in [224, 232, 382]:
        merge(index, 2, [1], 'Das isolierte Ende der Bewirtschaftungsruhe wiederholt die vollständig belegte Zeitspanne. Die vollständige Verbotszeitspanne bleibt erhalten; die gesonderte Tätigkeit ist eine andere Aussageart.', kind='duplicate_and_semantic_correction')
    for index in [261, 340, 346, 352, 415]:
        merge(index, 1, [0], 'Die Baumzahl war einmal ohne den Nenner ha und nochmals korrekt als Bäume/ha erfasst. Derselbe Förderhöchstbestand bleibt mit tree_count und tree/ha erhalten.',
              patch={'subject': subject('tree_count', 'Förderfähiger Streuobstbaumbestand'),
                     'scope': {'area_basis': 'agricultural_area', 'basis': 'LF beziehungsweise landwirtschaftlich nutzbare Fläche des Nutzungsschlags'}},
              kind='duplicate_and_unit_correction')
    merge(283, 3, [0, 2], 'Zwei unbedingte Einzelgrenzen wiederholen die Bewirtschaftungsruhe bei Winterungen. Der Zeitraum gilt für Winterungen; die alternative Zeitangabe nach Frühjahrssaat bleibt im Quellentext. Die spätere Unkraut-Ausnahme macht die Regelzeit nicht selbst zur Ausnahme.',
          patch={'subject': subject('management_rest', 'Bewirtschaftungsruhe bei Winterungen'), 'modality': 'prohibition',
                 'predicate_role': 'prohibited_window', 'conditional': True,
                 'temporal': {'relation': None}, 'scope': {'crop_group': 'Winterungen'}},
          quote='Bewirtschaftungsruhe nach der Saat im Frühjahr bzw. bei Winterungen ab 15.03. bis einschl. 30.06. eines Jahres', kind='duplicate_and_semantic_correction')
    merge(283, 4, [1], 'Das Ende 31.08. gehört allein zum Brachejahr und ist kein zweites allgemeines Ende derselben Bewirtschaftungsruhe. Die doppelte Erfassung wird zusammengefasst, der Brachejahr-Bezug bleibt ausdrücklich getrennt.',
          patch={'subject': subject('management_rest', 'Bewirtschaftungsruhe im Brachejahr'), 'modality': 'prohibition',
                 'predicate_role': 'prohibited_window', 'conditional': True,
                 'temporal': {'relation': None}, 'scope': {'applies_when': 'Brachejahr'}},
          quote='im Brachejahr bis 31.08.', kind='duplicate_and_semantic_correction')
    for index, keep, removed in [(288, 2, [1]), (294, 1, [0]), (302, 3, [0])]:
        merge(index, keep, removed, 'Die gleichlautende Frist beschreibt das erlaubte Mulchen nach dem 31.08., keine eigenständige Bodenbearbeitungspflicht. Die Begrenzung wird einmal mit vorhandenem Subject mulching und Terminrolle erhalten.',
              patch={'subject': {**subject('mulching', 'Mulchzeitpunkt'), 'normalized': {**subject('mulching')['normalized'], 'property': 'date'}},
                     'context': 'Mulchzeitpunkt', 'modality': 'permission', 'temporal': {'event': 'mulching'}}, kind='duplicate_and_semantic_correction')
    merge(302, 2, [1], 'Die isolierte Endgrenze wiederholt die vollständige Bewirtschaftungsruhe vom 16.03. bis einschließlich 31.08. Der eigenständige Mulchtermin nach der Ruhe bleibt getrennt.', kind='duplicate_and_semantic_correction')
    for index in [391, 552]:
        facts = requirements[index]['structured']['facts']
        merge(index, 3, [2], 'Der Schnittzeitpunkt und der allgemeine Bewirtschaftungstermin beziehen sich auf dieselbe Hauptnutzung aus Mahd und Abfuhr. Ein Termin bleibt, mit beiden bereits getrennt erfassten Tätigkeiten verknüpft.',
              patch={'subject': subject('management_date', 'Hauptnutzung durch Mahd und Abfuhr'),
                     'temporal': {'related_action_ids': [facts[0]['id'], facts[1]['id']]}})
    for index in [465, 468]:
        merge(index, 1, [0], 'Das Ausgangsdatum gehört zum Beginn der Bewirtschaftungsruhe, nicht zu einem eigenständigen Schnitttermin. Die vollständigere Fassung mit dem vereinbarten Schnitt als Endereignis bleibt einmal erhalten.',
              kind='duplicate_and_semantic_correction')
    merge(538, 1, [0], 'Das allgemeine Flächenmuster und die ausgeschriebene Teichgröße sind identisch. Die vorhandene Flächengrößenstruktur bleibt einmal mit explizitem Teichbezug erhalten.',
          patch={'subject': subject('area', 'Teichfläche'), 'scope': {'entity': 'pond'}})
    merge(564, 1, [0], 'Die Datumsangabe 14.06. wurde zweimal für dieselbe vollständige Mahd und Abfuhr erfasst. Das kanonische Termin-Subject bleibt mit dem vollständigen Tätigkeitsbezug erhalten.',
          patch={'subject': subject('mowing_date', 'Mahd und Abfuhr'), 'context': 'Mahd und Abfuhr'}, quote='Mahd und Abfuhr bis einschl. 14.06.')
    merge(564, 4, [3], 'Dieselbe Bewirtschaftungsruhe war als Pflichtdatum und als Verbotszeitraum doppelt erfasst. Die zeitlich vollständige Verbotsfassung bleibt; ein Mahdtermin ist hiervon unabhängig.', kind='duplicate_and_semantic_correction')
    merge(586, 2, [0], 'Zweckbindung/Erhaltung und das allgemeine Dauermuster beschreiben dieselben mindestens fünf Jahre nach der letzten Erneuerungsperiode. Der separate fünfjährige Bewilligungszeitraum bleibt unberührt.',
          patch={'subject': subject('retention_period'), 'context': 'Erhaltungsdauer',
                 'temporal': {'start_event': 'last_renewal_period_end'}},
          quote='Die erneuerte Hecke/das erneuerte Feldgehölz muss nach Ende der letzten Erneuerungsperiode noch mindestens fünf Jahre erhalten bleiben.')
    merge(588, 1, [0], 'Die Vorhabenfläche für Hecken/Feldgehölze und das allgemeine Flächenmuster belegen dieselbe Mindestgröße. Das bereits vorhandene Subject project_area bezeichnet diese Fläche passend.',
          patch={'subject': subject('project_area', 'Vorhabenfläche Hecke/Feldgehölz'), 'context': 'Vorhabenfläche Hecke/Feldgehölz'})
    merge(599, 3, [2], 'Die fünfjährige Erhaltung des gepflegten Streuobstbaums war zweifach erfasst. Der zweijährige Bewilligungszeitraum und der eigene Beginn der Zweckbindung bleiben getrennt.',
          patch={'subject': subject('retention_period', 'Erhaltung des gepflegten Streuobstbaums'), 'context': 'Erhaltung nach dem Pflegeschnitt'})
    for index in [618, 657]:
        merge(index, 2, [1], 'Die Quelle nennt exakt fünf Jahre Zweckbindung ab Auszahlung. Das zusätzliche mindestens war eine ungenaue Altextraktion derselben Frist; retention_period mit eq bleibt.',
              patch={'temporal': {'start_event': 'payment'}}, kind='duplicate_and_operator_correction')
    merge(643, 2, [1], 'Die geförderte Steinmauer ist ab Auszahlung mindestens fünf Jahre zu erhalten. Derselbe Zeitraum war unter zwei Subjects doppelt erfasst.',
          patch={'temporal': {'start_event': 'payment'}})
    for index in [914, 953]:
        merge(index, 2, [1], 'Zwei Darstellungen desselben Bewirtschaftungsruhe-Zeitraums werden zu einem vollständigen Verbotsfenster vereinigt.', kind='duplicate_and_semantic_correction')
    merge(1585, 1, [0], 'Beide Fakten bezeichnen dieselbe Mindestdauer der Agrarumweltverpflichtung. Der nicht im Absatz belegte Hinweis auf Übergangsregeln wird nicht im Subject fortgeschrieben.',
          patch={'subject': subject('commitment_period'), 'context': 'Verpflichtungszeitraum'}, kind='duplicate_and_semantic_correction')
    for index in [1588, 1673]:
        merge(index, 1, [2, 3], 'Die vollständige Spanne je Hauptfruchtart wurde zusätzlich als zwei Einzelgrenzen erfasst. Ein main_crop_share-Fakt enthält beide Grenzen und den jährlichen Bezug.',
              patch={'subject': subject('main_crop_share'), 'context': 'Anteil einer Hauptfruchtart', 'scope': {'area_basis': 'arable_land'}})
    fodder_crop_subject = subject('fodder_main_crop_share', 'Raufuttergemenge mit Leguminosen')
    # This is a share of planted arable land, not a livestock-husbandry limit.
    # Keep the existing subject ID/object/property without copying its old,
    # overly broad topic into this explicitly crop-based source context.
    fodder_crop_subject['normalized']['topic'] = 'crop_management'
    merge(1588, 4, [5], '40 % beziehen sich auf die mit leguminosenhaltigen Raufuttergemengen belegte Ackerfläche, nicht auf den Leguminosenanteil innerhalb eines Gemenges. Das fachlich passende vorhandene Futterkultur-Subject erhält den Flächenbezug und das Thema crop_management statt livestock_husbandry.',
          patch={'subject': fodder_crop_subject,
                 'scope': {'area_basis': 'arable_land', 'crop_group': 'Raufuttergemenge mit Leguminosen'}}, kind='duplicate_and_semantic_correction')
    for index, label, group in [(1591, 'Leguminosen oder leguminosenhaltige Gemenge', 'Leguminosen oder Gemenge mit Leguminosen'),
                                (1595, 'Großkörnige Leguminosen für erhöhte Prämie', 'großkörnige Leguminosen'),
                                (1676, 'Großkörnige Leguminosen', 'großkörnige Leguminosen')]:
        merge(index, 1, [0], 'Derselbe Anbauflächenanteil war unter allgemeinem und konkretem Leguminosenbegriff doppelt erfasst. legume_share bleibt mit dem belegten Kultur-/Prämienbezug erhalten.',
              patch={'subject': subject('legume_share', label), 'context': label,
                     'scope': {'crop_group': group, 'area_basis': 'arable_land'}})
    merge(1601, 0, [1], 'Der jährliche durchschnittliche Raufutterfresserbesatz ist zweimal mit derselben Spanne erfasst. Die bereits ausführlich modellierte Fassung mit Jahresdurchschnitt und Dauergrünlandbezug bleibt.', quote='Im Gesamtbetrieb ist jährlich durchschnittlich ein Viehbesatz von mindestens 0,60 und höchstens 1,40 raufutterfressenden Großvieheinheiten (RGV) je Hektar Dauergrünland einzuhalten')
    merge(1601, 4, [2], 'Die höchstens 50 Unterschreitungstage im Verpflichtungsjahr wurden doppelt erfasst. Die Fassung stocking_shortfall_days bleibt mit der vorhandenen Bedingungsregel verknüpft; der tägliche Unterschreitungsschwellenwert bleibt getrennt.')
    merge(1608, 1, [0], 'Die jährliche Mindestnutzung des Dauergrünlands und das Häufigkeitsmuster sind derselbe Sachverhalt.',
          patch={'subject': subject('annual_management_frequency', 'Jährliche Dauergrünlandnutzung'),
                 'scope': {'area_basis': 'permanent_grassland'}})
    merge(1628, 1, [2], 'Die Obergrenze 0,25 ha je Blüh-/Schonfläche und das allgemeine Flächenmuster belegen dieselbe Aussage. Die Alternative Streifenbreite bleibt gesondert erhalten.')
    merge(1636, 2, [3], 'Der Anteil von Blühflächen am Bezugsschlag und das generische Prozentmuster erfassen dieselbe 20-%-Grenze; der andere 10-%-Anteil hat einen anderen Nenner und bleibt eigenständig.')
    merge(1636, 4, [5], 'Die Einzelgrößenobergrenze der Blüh-/Schonfläche wurde zusätzlich ohne Gegenstand als allgemeine Fläche erfasst. Der konkrete Flächenbezug bleibt erhalten.')
    merge(1640, 1, [3], 'Die 15–70 % Zwischenfrüchte in Saatmischung A wurden zusätzlich als allgemeines Prozentmuster erfasst. Der konkrete Saatmischungsbezug bleibt.')
    merge(1640, 2, [5], 'Die 5–60 % Leguminosen in Saatmischung A wurden doppelt erfasst. Das genaue Subject bleibt; der bisher falsch auf die Zwischenfruchtzeile zeigende Textspan wird zur tatsächlich benannten Leguminosenzeile berichtigt.',
          quote='Leguminosen einschließlich zugelassenem Rotklee/Esparsette 5–60 % und mindestens vier Arten.', kind='duplicate_and_evidence_correction')
    for keep, removed in [(2, 3), (4, 6), (9, 10)]:
        merge(1641, keep, [removed], 'Der artspezifische Anteil der Saatmischung B wurde zusätzlich unter einem allgemeinen Anteil-Subject erfasst. Einjährige und mehrjährige Leguminosen sowie Gräser und Zwischenfrüchte bleiben verschiedene Gegenstände.')
    merge(1641, 8, [7], 'Die Obergrenze 20 % für einjährige Leguminosen und die Spanne 0–20 % sind dieselbe nichtnegative Saatmischungsgrenze. Die vollständige ausgewiesene Spanne erhält den spezifischen einjährigen Leguminosenbezug.',
          patch={'subject': copy.deepcopy(requirements[1641]['structured']['facts'][7]['subject']), 'context': 'Einjährige Leguminosen Saatmischung B'})
    merge(1642, 2, [3], 'Das erste 0–30-%-Muster in der Quelle gehört zu Buchweizen und wiederholt dessen Obergrenze. Der gleich hohe gemeinsame Anteil von Waldstaudenroggen und Hafer ist ein anderer Gegenstand und bleibt erhalten.',
          patch={'operator': 'between', 'value': 0, 'max_value': 30}, quote='Buchweizen (nicht steril) 0–30 %')
    merge(1642, 1, [4], 'Die ausgeschriebene Futterkohl-Obergrenze und das 0–3-%-Muster sind dieselbe Saatmischungsgrenze.',
          patch={'operator': 'between', 'value': 0, 'max_value': 3}, quote='Futterkohl 0–3 %')
    for index, groups in [(1723, [(0, 2), (3, 4)]), (1724, [(0, 3), (5, 6), (2, 7), (4, 8)]),
                           (1725, [(0, 3), (2, 4)]), (1727, [(0, 2)]), (1728, [(1, 2)]), (1738, [(2, 3)])]:
        for keep, removed in groups:
            merge(index, keep, [removed], 'Das generische Zahlenmuster wiederholt den artspezifischen Saatgut-/Gewichtsanteil derselben Quellenstelle. Das vorhandene konkrete Subject bleibt; andere Arten und Mindestartenzahlen werden nicht zusammengefasst.')
    merge(1758, 0, [1], 'Der 30. Juni bezeichnet die Grundantragsfrist vor Verpflichtungsbeginn. Die gleiche Datumsangabe unter Verpflichtungsbeginn/-ende war ein falsch benanntes Duplikat; die konkrete Antragsfrist bleibt.',
          kind='duplicate_and_semantic_correction')
    merge(1759, 1, [0], 'Beide Datumsfakten meinen den Beginn der Verpflichtung am 1. Januar des ersten Verpflichtungsjahres. Die zusätzliche jährliche Wiederholung eines Vertragsbeginns war unpassend.',
          patch={'subject': subject('commitment_date', 'Beginn des Verpflichtungszeitraums'),
                 'temporal': {'recurrence': None, 'event': 'first_commitment_year_start'}}, kind='duplicate_and_semantic_correction')
    merge(1777, 0, [1], 'Die Teilschlaggröße im Regelfall und das allgemeine Flächenmuster sind identisch. Der Teilschlag-/Regelfallbezug bleibt erhalten.')
    for index in [1851, 1852, 1853, 1855, 1856, 1857, 1858, 1859, 1860, 1861, 1862, 1863, 1864, 1865, 1866, 1867, 1868, 1869]:
        facts = requirements[index]['structured']['facts']
        lookup = {f['subject']['id']: j for j, f in enumerate(facts)}
        if 'h_henlage_ber_nn' in lookup:
            merge(index, lookup['elevation'], [lookup['h_henlage_ber_nn']], 'Die Höhenstufe 200–400 m wurde aus Tabellenzeile und Muster doppelt übernommen. elevation bleibt; die Höhenbedingung ist vom Mahdtermin und dem Pflegeende unabhängig.')
        merge(index, lookup['mowing_date'], [lookup['erster_schnittzeitpunkt']], 'Der höhen- und paketspezifische erste Mahdtermin wurde zweimal aus derselben Tabellenzelle erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis erste Mahd erhalten.',
              patch={'subject': subject('mowing_date', 'Erster Schnittzeitpunkt'), 'temporal': {'event': 'first_mowing'}})
        merge(index, lookup['abschluss_fr_hjahrsbearbeitung'], [lookup['tillage_date']], 'Die Frühjahrsfrist wurde unter Abschluss Frühjahrsbearbeitung und Bodenbearbeitung doppelt erfasst. Laut Tabellenhinweis betrifft sie Pflege- und Düngemaßnahmen; deshalb bleibt der breitere vorhandene Fristbegriff, nicht die zu enge Bodenbearbeitungskategorie.',
              patch={'temporal': {'recurrence': 'annual'}, 'scope': {'action': 'zulässige Pflege- und Düngemaßnahmen'}}, kind='duplicate_and_semantic_correction')
    merge(1871, 0, [1], 'Das allgemeine Flächenmuster wiederholt die mindestens 10 ha durchgängige Beweidungsfläche. Der spezielle Durchgängigkeits-/Beweidungsbezug bleibt erhalten.')
    merge(1872, 1, [0], 'Beweidungsdichte und Besatzdichte sind hier dieselbe maximale GVE/ha-Grenze. stocking_density bleibt mit dem expliziten Beweidungsbezug.',
          patch={'subject': {**copy.deepcopy(requirements[1872]['structured']['facts'][1]['subject']), 'label': 'Beweidungsdichte'}, 'context': 'Beweidungsdichte',
                 'scope': {'area_basis': 'grazing_area'}})
    merge(1893, 1, [0], 'Die zweite Mahd ab 15.09. war zweimal erfasst. mowing_date bleibt mit dem ausdrücklichen Ereignis zweite Mahd erhalten; erste und zweite Mahd werden nicht gleichgesetzt.',
          patch={'subject': subject('mowing_date', 'Zweiter Schnittzeitpunkt'), 'temporal': {'event': 'second_mowing'}})
    merge(1902, 1, [0], 'Der Mindestobstbaumbestand und das Baumzahlmuster sind dieselbe Dichte von 35 Bäumen/ha. tree_count bleibt mit der originalen Dichte-Einheit und dem Obstbaumbezug.',
          patch={'subject': subject('tree_count', 'Obstbaumbestand je Hektar')})

    # Similar-looking pairs which are independent. Correct their missing role or
    # mistyped comparison so a later duplicate scan cannot confuse them again.
    for index in [1128, 1232, 1243]:
        for fact_index, label, nc in [(0, 'Feldrand', '058'), (1, 'Pufferstreifen', '056'), (2, 'Ackerstreifen an Waldrändern', '054')]:
            quality(index, fact_index, 'Eigenständige Maximalbreite der Variante ' + label + '; gleich große Varianten sind keine Dubletten. Der Tabellen-/Aufzählungsbezug und das einheitliche höchstens werden explizit erfasst.',
                    {'subject': subject('width', 'Maximalbreite ' + label), 'operator': 'lte',
                     'context': 'Maximalbreite ' + label, 'scope': {'basis': label + ' (NC ' + nc + ')'}})
    quality(1145, 2, 'Höchstens 60 % für den Anteil jeder einzelnen Art an der Saatmischung; dieser Gegenstand unterscheidet sich vom Gesamtanteil aller Gräser.',
            {'subject': {'id': 'percentage', 'label': 'Anteil einer einzelnen Art an den Samen der Mischung',
                         'normalized': {'version': '1', 'status': 'decomposed', 'topic': 'sowing', 'object': 'seed_mixture', 'property': 'share'}},
             'context': 'Anteil einer einzelnen Art an den Samen der Mischung',
             'scope': {'basis': 'Samen der Kulturpflanzenmischung', 'entity': 'single_species'}})
    # Retain the existing percent structure, but do not carry "Gewichtsanteil"
    # into a source which merely says share among seeds.
    decisions[1145]['quality_corrections'][-1]['patch']['subject']['label'] = 'Anteil einer einzelnen Art an den Samen der Mischung'
    quality(1145, 3, 'Die Quelle sagt nicht über 60 % Gräser. gt war falsch; die Grenze lautet lte. Alle Gräser zusammen und jede Einzelart sind verschiedene Bezugsgrößen und bleiben zwei Fakten.',
            {'subject': copy.deepcopy(requirements[1641]['structured']['facts'][2]['subject']),
             'operator': 'lte', 'context': 'Gesamtanteil Gräser an den Samen der Mischung',
             'scope': {'basis': 'Samen der Kulturpflanzenmischung', 'crop_group': 'Gräser'}})
    decisions[1145]['quality_corrections'][-1]['patch']['subject']['label'] = 'Gesamtanteil Gräser an den Samen der Mischung'
    # Subjects must not claim they belong to Saatmischung B in a Greening rule.
    decisions[1145]['quality_corrections'][-1]['patch']['subject']['id'] = 'percentage'
    for fact_index in [0, 1]:
        quality(735, fact_index, 'Dieser Absatz erläutert anhand zweier verschiedener Verbote die förderschädliche Teilidentität. Es ist ein Beispiel einer Definition, keine zusätzliche Düngeverpflichtung jeder zugeordneten Maßnahme. Beide Vergleichsgegenstände bleiben getrennt.',
                {'modality': 'definition', 'scope': {'role': 'illustrative_example'}})
    return dict(decisions)


def requirement_after(before, decision):
    after = copy.deepcopy(before)
    original_facts = before['structured']['facts']
    working = copy.deepcopy(original_facts)
    aliases = {}
    retired = set()
    history = list(after['structured'].get('fact_history', []))
    groups = []
    for item in decision['groups']:
        keep = item['keep']
        if keep in retired or any(i in retired for i in item['remove']):
            raise ValueError('Overlapping finite decisions: ' + before['id'])
        target = working[keep]
        member_facts = [original_facts[keep]] + [original_facts[i] for i in item['remove']]
        # Supplement compatible typed context, preserving richer curated facts.
        for source in member_facts:
            for key in ['scope', 'temporal']:
                if key in source:
                    target.setdefault(key, {})
                    for subkey, value in source[key].items():
                        target[key].setdefault(subkey, copy.deepcopy(value))
            for key in ['aggregation', 'animal_types', 'animal_labels', 'applies_to', 'conditional', 'exception_status', 'exceptions', 'affects_fact_ids']:
                if key in source and key not in target:
                    target[key] = copy.deepcopy(source[key])
        target['evidence'] = merge_evidence(before, member_facts, item['quote'])
        # Replacing subject must not accidentally keep a narrower old role.
        patch = copy.deepcopy(item['patch'])
        if 'subject' in patch:
            target['subject'] = patch.pop('subject')
        update_dict(target, patch)
        target['extraction'] = {'method': 'reviewed_duplicate_reconciliation_0_10', 'confidence': 'high'}
        for index in item['remove']:
            old = original_facts[index]
            aliases[old['id']] = target['id']
            retired.add(index)
            history.append({'original_index': index, 'replacement_fact_id': target['id'],
                            'original_fact': copy.deepcopy(old), 'reason': item['reason'],
                            'version': '0.10', 'source_release': '10.0.0'})
        groups.append({'survivor_fact_id': target['id'], 'retired_fact_ids': [original_facts[i]['id'] for i in item['remove']],
                       'original_indices': [keep] + item['remove'], 'reason': item['reason'],
                       'correction_kind': item['correction_kind'], 'subject_id': target['subject']['id']})
    quality = []
    for item in decision['quality_corrections']:
        index = item['fact_index']
        if index in retired:
            raise ValueError('Quality correction points to a removed fact')
        target = working[index]
        patch = copy.deepcopy(item['patch'])
        if 'subject' in patch:
            target['subject'] = patch.pop('subject')
        update_dict(target, patch)
        if item['quote']:
            target['evidence'] = merge_evidence(before, [target], item['quote'])
        target['extraction'] = {'method': 'reviewed_duplicate_disambiguation_0_10', 'confidence': 'high'}
        quality.append({'fact_id': target['id'], 'reason': item['reason']})
    after['structured']['facts'] = [reference_rewrite(fact, aliases) for i, fact in enumerate(working) if i not in retired]
    if history:
        after['structured']['fact_history'] = sorted(history, key=lambda h: h['original_index'])
    after['structured']['rules'] = reference_rewrite(after['structured'].get('rules', []), aliases)
    # Rebuild only mirrors of changed facts. Legacy display/filter adapters then
    # see the same statement once, with the surviving fact's subject and unit.
    changed_ids = {g['survivor_fact_id'] for g in groups} | {q['fact_id'] for q in quality}
    by_id = {f['id']: f for f in after['structured']['facts']}
    constraints = []
    seen_changed = set()
    mirror_sources = defaultdict(list)
    for old in before.get('constraints', []):
        fid = aliases.get(old.get('fact_id'), old.get('fact_id'))
        mirror_sources[fid].append(old)
    for old in before.get('constraints', []):
        fid = aliases.get(old.get('fact_id'), old.get('fact_id'))
        if fid not in changed_ids:
            constraints.append(reference_rewrite(old, aliases))
            continue
        if fid in seen_changed:
            continue
        seen_changed.add(fid)
        fact = by_id[fid]
        if fact.get('kind') not in NUMERIC_KINDS:
            continue
        mirror = {'dimension': fact.get('dimension', 'date' if fact['kind'] == 'date' else fact['kind']),
                  'subject': fact['subject']['label'], 'operator': fact['operator'],
                  'value': fact.get('value'), 'unit': fact.get('unit'),
                  'context': fact.get('context', fact['subject']['label']),
                  'origin': 'structured_v2', 'fact_id': fid, 'modality': fact['modality'],
                  'source_refs': list(fact.get('evidence', {}).get('source_refs', []))}
        for key in ['max_value', 'scope', 'temporal', 'aggregation', 'animal_types', 'animal_labels', 'predicate_role']:
            if key in fact:
                mirror[key] = copy.deepcopy(fact[key])
        if 'normalized' in fact['subject']:
            mirror['subject_model'] = copy.deepcopy(fact['subject']['normalized'])
        rule_ids = list(dict.fromkeys(rid for c in mirror_sources[fid] for rid in c.get('condition_rule_ids', [])))
        if rule_ids:
            mirror['condition_rule_ids'] = rule_ids
        constraints.append(mirror)
    after['constraints'] = constraints
    return after, groups, quality


def screened_pairs(requirements, changes):
    merges = {}
    quality_requirements = set()
    for change in changes:
        for group in change['groups']:
            for fid in group['retired_fact_ids']:
                merges[(change['requirement_id'], fid)] = group['survivor_fact_id']
        if change['quality_corrections']:
            quality_requirements.add(change['requirement_id'])
    rows = []
    counts = Counter()
    for req in requirements:
        facts = req.get('structured', {}).get('facts', [])
        for a, b in itertools.combinations(facts, 2):
            scope = 'active' if active(req) else 'archived'
            ta = merges.get((req['id'], a['id']), a['id'])
            tb = merges.get((req['id'], b['id']), b['id'])
            same_core = all(a.get(k) == b.get(k) for k in ['kind', 'operator', 'value', 'max_value', 'unit', 'modality'])
            if scope == 'archived':
                status = 'historical_preserved'
                reason = 'Bereits abgelöste Auflage; historischer Extraktionsstand bleibt unverändert und ist nicht im aktiven Auflagenfilter.'
            elif ta == tb:
                status = 'reviewed_duplicate_merged'
                reason = 'Explizite Quellenentscheidung in der zugehörigen Änderung; keine automatische Verschmelzung allein nach Zahlen.'
            elif req['id'] in quality_requirements:
                status = 'reviewed_distinct_roles_corrected'
                reason = 'Unabhängige Gegenstände/Varianten derselben Auflage; fehlender Bezug oder Vergleich korrigiert, Fakten bleiben getrennt.'
            elif any(a.get(k) != b.get(k) for k in ['scope', 'applies_to']) and same_core:
                status = 'distinct_scope'
                reason = 'Gleicher Kernvergleich, aber verschiedene fachliche Gegenstände, Geltungsbereiche, Varianten oder Kulturgruppen.'
            elif a.get('modality') != b.get('modality') or a.get('operator') != b.get('operator'):
                status = 'distinct_predicate_or_logic_role'
                reason = 'Abweichender Vergleich, Bedingungs-/Folgerollenbezug oder Modalität; kein freigegebener gleichbedeutender Quellenfall.'
            elif a.get('kind') != b.get('kind'):
                status = 'distinct_fact_kind'
                reason = 'Tätigkeit, Zeitraum, Menge oder Häufigkeit bildet einen anderen Bestandteil der Aussage ab.'
            elif a.get('subject', {}).get('id') != b.get('subject', {}).get('id'):
                status = 'distinct_subject'
                reason = 'Unterschiedliche konkrete Gegenstände/Teilbedingungen; gleicher Wert oder gemeinsame Quellenbox allein ist keine Dublette.'
            else:
                status = 'distinct_value_or_context'
                reason = 'Unterschiedlicher Wert, Zeitpunkt, Bezugszeitraum oder Quellenkontext; kein freigegebener identischer Sachverhalt.'
            counts[(scope, status)] += 1
            rows.append({'requirement_id': req['id'], 'fact_ids': [a['id'], b['id']],
                         'scope': scope, 'decision': status, 'reason': reason})
    return rows, {scope: {status: count for (s, status), count in counts.items() if s == scope}
                  for scope in ['active', 'archived']}


def protected_check(before, after):
    problems = []
    if len(before) != len(after):
        return ['Requirement count changed']
    for index, (old, new) in enumerate(zip(before, after)):
        if old['id'] != new['id']:
            problems.append('Requirement order/ID changed at ' + str(index))
        if not active(old) and old != new:
            problems.append('Historical requirement changed: ' + old['id'])
        for key in set(old) | set(new):
            if key not in {'structured', 'constraints'} and old.get(key) != new.get(key):
                problems.append(old['id'] + ': protected requirement field changed: ' + key)
        for key in set(old.get('structured', {})) | set(new.get('structured', {})):
            if key not in {'facts', 'fact_history', 'rules'} and old.get('structured', {}).get(key) != new.get('structured', {}).get(key):
                problems.append(old['id'] + ': protected structured field changed: ' + key)
        new_facts = {f['id']: f for f in new.get('structured', {}).get('facts', [])}
        histories = {h['original_fact']['id']: h for h in new.get('structured', {}).get('fact_history', [])}
        for old_fact in old.get('structured', {}).get('facts', []):
            if old_fact['id'] in new_facts:
                continue
            row = histories.get(old_fact['id'])
            if not row or row['original_fact'] != old_fact or row['replacement_fact_id'] not in new_facts:
                problems.append(old['id'] + ': retired fact not losslessly preserved and redirected: ' + old_fact['id'])
            elif not set(old_fact.get('evidence', {}).get('source_refs', [])) <= set(new_facts[row['replacement_fact_id']].get('evidence', {}).get('source_refs', [])):
                problems.append(old['id'] + ': retired source reference missing from survivor')
        def refs(value):
            if isinstance(value, dict):
                for k, child in value.items():
                    if k == 'fact_id' and child not in new_facts:
                        problems.append(new['id'] + ': dangling fact reference ' + str(child))
                    elif k in {'affects_fact_ids', 'related_action_ids'}:
                        for child_id in child:
                            if child_id not in new_facts:
                                problems.append(new['id'] + ': dangling fact reference ' + str(child_id))
                    else:
                        refs(child)
            elif isinstance(value, list):
                for child in value:
                    refs(child)
        refs(new.get('structured', {}).get('rules', []))
        refs(new.get('structured', {}).get('facts', []))
        refs(new.get('constraints', []))
    return problems


def proposal(root):
    source = root / 'data/requirements.json'
    original_bytes = source.read_bytes()
    if digest(original_bytes) != BASELINE_SHA:
        raise ValueError('Only the verified V10 input is accepted for proposing this finite review')
    original = json.loads(original_bytes)
    after = copy.deepcopy(original)
    decisions = build_decisions(original)
    changes = []
    for index, decision in sorted(decisions.items()):
        after[index], groups, quality = requirement_after(original[index], decision)
        changes.append({'requirement_index': index, 'requirement_id': original[index]['id'],
                        'before': original[index], 'after': after[index], 'groups': groups,
                        'quality_corrections': quality})
    errors = protected_check(original, after)
    if errors:
        raise ValueError('\n'.join(errors))
    pair_rows, pair_counts = screened_pairs(original, changes)
    data = {'schema_version': '1', 'source_release': '10.0.0', 'catalogue_version': '0.10',
            'baseline_requirements_sha256': BASELINE_SHA, 'after_requirements_sha256': digest(encoded(after)),
            'changed_file': 'data/requirements.json', 'changes': changes,
            'inventory': inventory(root, original), 'pair_counts': pair_counts,
            'pair_review': pair_rows,
            'summary': {'requirements_changed': len(changes),
                        'duplicate_groups': sum(len(c['groups']) for c in changes),
                        'facts_retired': sum(len(g['retired_fact_ids']) for c in changes for g in c['groups']),
                        'independent_quality_corrections': sum(len(c['quality_corrections']) for c in changes),
                        'active_facts_before': sum(len(r.get('structured', {}).get('facts', [])) for r in original if active(r)),
                        'active_facts_after': sum(len(r.get('structured', {}).get('facts', [])) for r in after if active(r))}}
    write_json(root / PROPOSAL, data)
    return data


def apply_or_check(root, apply=False):
    data = read_json(root / PROPOSAL)
    source = root / data['changed_file']
    actual_bytes = source.read_bytes()
    actual_hash = digest(actual_bytes)
    if actual_hash not in {data['baseline_requirements_sha256'], data['after_requirements_sha256']}:
        raise ValueError('Unreviewed requirements state: exact baseline/after bytes required')
    rows = json.loads(actual_bytes)
    is_after = actual_hash == data['after_requirements_sha256']
    baseline = copy.deepcopy(rows)
    after = copy.deepcopy(rows)
    for change in data['changes']:
        index = change['requirement_index']
        expected = change['after'] if is_after else change['before']
        if rows[index] != expected:
            raise ValueError('Finite proposal mismatch: ' + change['requirement_id'])
        baseline[index] = change['before']
        after[index] = change['after']
    if digest(encoded(baseline)) != data['baseline_requirements_sha256']:
        raise ValueError('Lossless baseline replay failed')
    if digest(encoded(after)) != data['after_requirements_sha256']:
        raise ValueError('Final output hash mismatch')
    errors = protected_check(baseline, after)
    if errors:
        raise ValueError('\n'.join(errors))
    if apply and not is_after:
        source.write_bytes(encoded(after))
        is_after = True
    report = {'status': 'passed', 'applied': is_after,
              'source_release': data['source_release'], 'catalogue_version': '0.10',
              'baseline_requirements_sha256': data['baseline_requirements_sha256'],
              'current_requirements_sha256': digest(source.read_bytes()),
              'summary': data['summary'], 'inventory_counts': data['inventory']['counts'],
              'pair_counts': data['pair_counts'],
              'checks': {'requirements_order_and_ids_preserved': True, 'original_texts_preserved': True,
                         'requirement_sources_preserved': True, 'source_boxes_untouched': True,
                         'archived_requirements_untouched': True, 'removed_facts_losslessly_archived': True,
                         'surviving_evidence_contains_original_sources': True, 'typed_references_resolve': True,
                         'exact_baseline_replay': True},
              'decisions': [{k: c[k] for k in ['requirement_index', 'requirement_id', 'groups', 'quality_corrections']}
                            for c in data['changes']],
              'limits': ['Paarprüfung innerhalb derselben facts-Liste. Gleiche Aussagen in verschiedenen Förderperioden oder Auflagen werden nicht global verschmolzen.',
                         'Historische Import-/Auditdaten und bereits abgelöste Auflagen behalten ihre ursprüngliche Darstellung.',
                         'Versionslose numerische JSON-Pointer können nach dem Kompaktieren nicht global umgedeutet werden. IDs, Originalindizes und Ursprungsobjekte sind erhalten; aktuelle Navigation ermittelt neue Pointer aus Fakt-IDs.',
                         'Dies ist eine Dubletten-/Abgrenzungsprüfung, keine vollständige Formalisierung aller noch unstrukturierten oder mehrdeutigen Auflagen.']}
    write_json(root / REPORT_DIR / 'duplicate_review.json', report)
    markdown_report(root, data, report)
    return report


def markdown_report(root, data, report):
    s = data['summary']
    source_path = root / REPORT_DIR / 'duplicate_review_sources.json'
    source_report = read_json(source_path) if source_path.exists() else {}
    # A source receipt from an earlier proposal cannot silently accompany this
    # data state; regenerate it with verify_fact_duplicate_sources_v10_1.py.
    if source_report.get('requirements_sha256') != data['after_requirements_sha256']:
        source_report = {}
    source_by_requirement = {row['requirement_id']: row.get('sources', [])
                             for row in source_report.get('requirements', [])}
    lines = ['# Faktenprüfung · Nachtrag zu 0.10', '',
             f"Geprüfter Ausgangsstand: Release 10.0.0. {s['requirements_changed']} aktive Auflagen geändert; "
             f"{s['facts_retired']} redundante Faktobjekte in {s['duplicate_groups']} Gruppen zusammengeführt; "
             f"{s['independent_quality_corrections']} zusätzliche Korrekturen an eigenständigen, ähnlich aussehenden Sachverhalten.", '',
             f"Aktive Fakten: {s['active_facts_before']} → {s['active_facts_after']}. Jeder entfernte Fakt ist unverändert in structured.fact_history enthalten und auf die erhaltene Fakt-ID verwiesen.", '',
             '## Umfang und Methode', '', data['inventory']['scope_note'], '',
             'Jedes Binnenpaar erhält im maschinenlesbaren Proposal eine Entscheidung. Ein gleicher Betrag oder eine gemeinsame Bounding Box reicht nie als Löschkriterium. Die endliche Änderungsliste wurde anhand des Auflagentexts, des strukturierten Geltungsbereichs, der logischen Rollen sowie der PDF-Belege geprüft. Unverdächtige Paare werden anhand ihrer unterschiedlichen Typen, Vergleiche, Gegenstände, Werte und Geltungsbereiche ausgeschieden.', '',
             '| Datenbereich | Facts-Arrays | Davon mindestens zwei Fakten | Binnenpaare |', '|---|---:|---:|---:|']
    for scope, count in data['inventory']['counts'].items():
        if count.get('facts_arrays'):
            lines.append(f"| {scope} | {count.get('facts_arrays',0)} | {count.get('multi_fact_arrays',0)} | {count.get('pairs',0)} |")
    if source_report:
        source_counts = source_report['summary']
        lines += ['', '### Quellenprüfung', '',
                  f"Die Quellen der geänderten Auflagen verteilen sich auf {source_counts['documents']} Original-PDFs und {source_counts['physical_pages']} physische Seiten. Alle {source_counts['source_anchors']} zugehörigen Quellenanker sind auflösbar und liefern Text aus den unveränderten PDFs; SHA256 und Seitenzahlen stimmen mit den Dokumentmetadaten überein. Zwei gezielte visuelle Tabellenprüfungen (Saatmischungen und Mahd-/Pflegefristen) sind gesondert dokumentiert. Dies ist keine Behauptung, alle PDF-Seiten visuell geprüft zu haben.", '',
                  'Dateinamen, physische Seiten, Quellenanker, Textauszüge und die benannten visuellen Prüfungen stehen in [duplicate_review_sources.json](duplicate_review_sources.json).']
    lines += ['', '## Fachliche Abgrenzung', '',
              '- `plot_area` ersetzt die doppelte Bezeichnung „Beantragtes Feldstück“/„Feldstückgröße“ derselben Mindestgröße von 0,05 ha.',
              '- Vollständige Spannen bleiben als Spannen erhalten; ihre zusätzlich extrahierten Unter-/Obergrenzen werden nicht nochmals als eigenständige Verpflichtungen gezeigt.',
              '- Saatgutarten, Saatmischung A/B, ein-/mehrjährige Leguminosen, erste/zweite Mahd und Pflege-/Düngetermine behalten ihren spezifischen Bezug.',
              '- Tierbesatz je Hauptfutterfläche und Wirtschaftsdüngeraufnahme je LF, Kapital und Stimmrechte, allgemeiner Klärschlammausschluss und das Sonderregime B35–B38 bleiben getrennt.',
              '- Die Greening-Maximalbreiten von Feldrand, Pufferstreifen und Waldrandstreifen sind eigenständige Varianten. Fehlender Bezug und fälschliches `eq` werden berichtigt, die Varianten werden nicht verschmolzen.',
              '- Einzelartenanteil und Gesamtgrasanteil sind verschiedene Grenzen. Das fehlinterpretierte „nicht über 60 %“ wird zu `lte: 60` korrigiert.', '',
              '## Einzelentscheidungen', '']
    for c in data['changes']:
        lines += ['### ' + c['requirement_id'], '', c['before']['text'], '']
        sources = source_by_requirement.get(c['requirement_id'], [])
        if sources:
            locations = list(dict.fromkeys(source['original_filename'] + ', PDF-Seite ' + str(source['physical_page'])
                                           for source in sources))
            lines += ['Originalquelle: ' + '; '.join(locations) + '.', '']
        old_by_id = {f['id']: f for f in c['before']['structured']['facts']}
        new_by_id = {f['id']: f for f in c['after']['structured']['facts']}
        for group in c['groups']:
            labels = [old_by_id[fid]['subject']['label'] for fid in group['retired_fact_ids']]
            target = new_by_id[group['survivor_fact_id']]
            lines += ['- Zusammengeführt: ' + '; '.join(labels) + ' → **' + target['subject']['label'] + '** (`' + target['subject']['id'] + '`). ' + group['reason']]
        for q in c['quality_corrections']:
            lines += ['- Eigenständige Datenkorrektur: `' + q['fact_id'] + '`. ' + q['reason']]
        refs = list(dict.fromkeys(ref for f in c['after']['structured']['facts'] for ref in f.get('evidence', {}).get('source_refs', [])))
        lines += ['', 'Quellenanker: ' + ', '.join('`' + ref + '`' for ref in refs), '']
    lines += ['## Technische Nachvollziehbarkeit', '',
              'Das vollständige Vorher-/Nachher-JSON samt IDs, ursprünglichen Indizes, Paarentscheidungen und Dateiinventar steht in [duplicate_review_proposal.json](duplicate_review_proposal.json). Die kompakte Prüfung steht in [duplicate_review.json](duplicate_review.json).', '',
              'Originaltexte, PDF-Dateien, Bounding Boxes, Anwendungsbereiche der Auflagen und historische Auflagendatensätze wurden bei diesem Schritt nicht geändert. Quellenreferenzen der zusammengeführten Fakten sind im erhaltenen Fakt vereinigt. Verknüpfte Constraints und Regeln zeigen auf die erhaltene Fakt-ID.', '',
              '## Grenzen', '']
    lines.extend('- ' + line for line in report['limits'])
    (root / REPORT_DIR / 'duplicate_review.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--propose', action='store_true')
    mode.add_argument('--apply', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        result = proposal(root) if args.propose else apply_or_check(root, apply=args.apply)
    except (ValueError, KeyError, OSError) as exc:
        raise SystemExit('Fact duplicate review failed: ' + str(exc))
    print(json.dumps({k: result[k] for k in ['status', 'applied', 'summary', 'after_requirements_sha256', 'current_requirements_sha256'] if k in result}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
