#!/usr/bin/env python3
"""Add conservative, typed subject indexes without rewriting V6 evidence.

--apply enriches the exact reviewed V6 core, or verifies an identical V7 result.
--check is read-only and validates the extension and its frozen original core.
No PDF extraction, fact reconstruction, lifecycle or source edits occur here.
"""
import argparse
import collections
import copy
import hashlib
import json
import os
from pathlib import Path
import re

try:
    from .subject_vocabulary import subject_vocabulary, filter_vocabulary
except ImportError:
    from subject_vocabulary import subject_vocabulary, filter_vocabulary

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_V6_CORE_SHA256 = '62029c86bb52cbc19bd37dcaf712008fe568b3d0b56c51c42460d9786e9893e3'
VERSION = '1'


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                    separators=(',', ':')).encode('utf-8')).hexdigest()


def is_active(requirement):
    return requirement.get('lifecycle', {}).get('status') != 'superseded'


def strip_subject_extensions(requirements):
    """Remove exactly the two additive V7 paths, never historical snapshots."""
    original = copy.deepcopy(requirements)
    for requirement in original:
        if not is_active(requirement):
            continue
        for fact in requirement.get('structured', {}).get('facts', []):
            if isinstance(fact.get('subject'), dict):
                fact['subject'].pop('normalized', None)
        for constraint in requirement.get('constraints', []):
            constraint.pop('subject_model', None)
    return original


# Ordered topical indexes. These are retrieval groups, not legal predicates.
# They inspect the subject itself, never an entire multi-condition source quote.
TOPIC_PATTERNS = [
    ('legal_sanctions', r'geldbuß|geldbus|freiheitsstraf|tagessätz|tagessatz|strafrecht|vorbestraf|strafschwelle|straftat|verurteil'),
    ('funding_combinations', r'kombin|grundleistung|grundmaßnahme|zusatzleistung|grundförderung|kombinationspartner|matrixsymbol|nur in verbindung mit|erforderliche begleitmaßnahme'),
    ('funding_reductions', r'sanktion|kürzung|kürzen|gekürzt|bewertungsstufe|tabellenstufe [iv0]|förderfolge|zahlungsfolge|nicht ausgezahlt|nichtauszahlung|abweichung|unterschreitung des flächenumfangs|rückforderung|rückzahlung'),
    ('documentation', r'melden|meldung|meldetermin|nachweis|dokument|aufzeichn|aufbewahr|beleg|mitteilung|mitteilen|anzeige|anzeigen|schlagkartei|begehungsprotokoll|informieren|weinbaukartei|verträge.*vorlegen'),
    ('approvals', r'zustimmung|genehmigung|genehmigt|genehmigen|beratung|beraten|abstimm|gestattung'),
    ('eligibility', r'antragsteller|antragsberechtigt|antragsberechtigung|unternehmensgröße|unternehmenstyp|unternehmensart|kleinstunternehmen|kleine unternehmen|mittlere unternehmen|jahresumsatz|jahresbilanz|beschäftigt|betriebssitz|hofstelle|verbundene unternehmen|partnerunternehmen|unternehmen in schwierigkeiten|ausgeschlossene unternehmen|empfängerstatus|berechtigung zur durchführung|produktionsfaktoren'),
    ('applications', r'antrag|anträge|bewilligung|bewilligt|auswahlverfahren|vorhabenbeginn|vorhaben.*beginn|beihilfeempfänger|fördertatbestand|bewertungsblatt'),
    ('controls', r'kontroll|prüfung|prüfen|prüfungsrecht|vor.ort|inspektion|besichtigung|evaluier|einsicht in.*unterlagen'),
    ('terrain', r'hangneigung|höhenlage|neigung zum gewässer'),
    ('fertilisation', r'düng|dung(?:mittel|anfall)|nährstoff|stickstoff|phosph|kalkung|kalkdünger|gülle|jauche|festmist|wirtschaftsdünger|klärschlamm|dünge|fäkal|geflügelmist|gärreste|branntkalk|kalken'),
    ('plant_protection', r'pflanzenschutz|herbizid|insektizid|fungizid|bakterizid|psm\b|chemische.*bekämpfung|chemisch(?:-synthetisch)? (?:abspritzen|behandeln)|unkraut|beikraut|rodentizid|wachstumsregulator|nützling|trichogramma'),
    ('pond_management', r'teich|fisch|karpfen|schleie|bespann|einstau|abstau|fre(i|ie)wasser|winterstau|verland|sömmer|schwimmblatt|submersvegetation|ablaich'),
    ('mowing', r'mahd|mäh|(?<!durch)(?<!ab)schnitt(?!stelle)|gemäht|mähen'),
    ('grazing', r'beweid|weidezeit|weideperiode|weidefläche|weidenutzung|weidegang|weidehaltung|weidevieh|weideverbot|weideführung|weidepflege|vorweide|hütehaltung|hütefläche|behirt'),
    ('livestock_husbandry', r'\btier(?:e\b|en\b|zahl|bestand|besatz|halt|art)|vieh|besatz|mutterschaf|mutterziege|\b(?:rind(?:er|ern)?|schaf(?:e|en)?|ziege(?:n)?|pferd(?:e|en)?|esel|büffel)\b|raufutter|f[uü]tter|silage|\b(?:gv|rgv|gve|rgve)\b'),
    ('tree_management', r'baum|bäume|bäumen|streuobst|\bstamm\b|stammhöhe|stammumfang|stammdurchmesser|hochstamm|krone|obstbest|obstgehölz|obstart|totholz|beschirm'),
    ('hedge_management', r'hecke|gehölz|gehölze|sträucher|busch|entbusch'),
    ('soil_management', r'bodenbearbeit|boden bearbeit|boden.*bearbeiten|bearbeitungstiefe|eggen|striegel|walzen|pflüg|pflug|erosion|bodenuntersuch|bodengare|bodenqualität|ertragsmess|bodenverdicht|mulch.*direktsaat|\bemz\b|gefrorener boden|überschwemmter boden'),
    ('fallow_management', r'brache|brachleg|stillleg'),
    ('grassland_management', r'grünland.*um|um.*grünland|pflegeumbruch|grünland.*erneuer|erneuer.*grünland|grünlandentsteh|grasnarbe|dauergrünland'),
    ('sowing', r'aussaat|aussä|einsaat|neuansaat|ansaat|säen|saatgut|saatmisch|saatstärke|saatzeit|untersaat|nachsaat|begrün|ansäen|bestellen|neu bestellen|wildpflanzenmischung'),
    ('harvest_management', r'ernte|ernten|aufwuchs|stroh|stoppel|mulchen|mulchverbot|verwert'),
    ('crop_management', r'frucht|früchte|kultur|\banbau\b|anbauen|anbaufläche|getreide|legumin|mais|weizen|roggen|hafer|gerste|dinkel|klee|ackerbohne|luzerne|kartoffel|\breis\b|sommerung|winterung|reihenkultur'),
    ('habitat_conservation', r'lebensraum|lebensräum|biotop|kennart|artenschutz|brut|habitat|schutzgebiet|naturschutz|röhricht|wiesenbrüter|biodivers|vogelschutz|ffh|artenvielfalt'),
    ('water_management', r'gewässer|wasser|entwässer|bewässer|drain|überflut|vernäss'),
    ('land_use', r'nutzungsart|nutzungscode|nutzungsform|nutzungscod|gebietskuliss|förderkuliss|moorkuliss|vornutzung|landwirtschaftlich.*genutzt|landwirtschaftlich.*nutzbar|beihilfefähig|förderfähig'),
    ('organic_farming', r'ökolog|ökobetrieb|öko.betrieb|öko.vorgabe|öko.verordnung|ökologisch'),
    ('machinery', r'maschin|gerät|technik|motor|reifendruck|spezialschlepper'),
    ('management_timing', r'bewirtschaftungsruhe|bewirtschaftungszeit|bewirtschaften|bearbeitungszeit|pflegezeit|ruhezeit|pflegeverbot|frühjahrsbearbeitung|vegetationsperiode|hauptnutzung|nutzungszeit'),
    ('commitment', r'verpflicht|zweckbind|erhaltungsdauer|bindungsfrist|laufzeit|verzichtsdauer'),
    ('payments', r'präm|betrag|zahlung|auszahl|zuwendung|zuschuss|ausgab|beihilfe|kosten|förderhöhe|förderhöchst|fördersatz|förderung|finanzier|budget'),
    ('area_geometry', r'fläche|feldstück|flurstück|feldblock|breite|längenmaß|bewirtschaftungseinheit|grundstück|streifen'),
    ('legal_framework', r'rechtsgrund|richtlinie|gesetz|verordnung|vorschrift|geltung|inkraft|außerkraft|begriffsbestimmung|definition|nicht.*angewendet|\bgab\b|glöz|cross.compliance|konditionalität|nationales recht|grundanforderungen an die betriebsführung'),
]


def topic_for(fact, label):
    text = label.lower()
    dimension = fact.get('dimension') or fact.get('kind')
    # Individually checked subjects where the actor/crop noun would otherwise
    # obscure the main statement (purchase or payment). Original labels persist.
    specific_topics = {
        'Saatgut als Antragsteller zukaufen': 'sowing',
        'Flächen- und tierbezogene Maßnahmen werden jährlich gezahlt': 'payments',
        'Zusätzliche Zwischenfruchtfläche nach E bewilligen und auszahlen': 'payments',
    }
    if label in specific_topics:
        return specific_topics[label]
    # Already-typed specialist dimensions disambiguate shared vocabulary such
    # as phosphorus in feed versus phosphorus in fertiliser.
    specialist_topics = {'feed_composition': 'livestock_husbandry', 'fertilizer_composition': 'fertilisation',
                         'machine_capability': 'machinery', 'organism_density': 'plant_protection',
                         'tree_density': 'tree_management', 'slope': 'terrain', 'control_share': 'controls'}
    if dimension in specialist_topics:
        return specialist_topics[dimension]
    if dimension in ('length', 'distance') and re.search(r'abstand|abstandszone|entfernung', text):
        return 'spatial_distances'
    if dimension in ('length', 'width') and re.search(r'kronenbreite.*dämme', text):
        return 'area_geometry'
    if re.search(r'futterkohl.*saat', text):
        return 'sowing'
    for topic, pattern in TOPIC_PATTERNS:
        if re.search(pattern, text):
            return topic
    if dimension in ('date', 'duration', 'frequency', 'calendar_year', 'planting_year'):
        return 'temporal_details'
    if dimension in ('area', 'length', 'width', 'width_ratio', 'distance'):
        return 'area_geometry'
    if dimension in ('animal_count', 'livestock_units', 'stocking_density'):
        return 'livestock_husbandry'
    if dimension == 'slope':
        return 'terrain'
    if dimension in ('money', 'grant_amount', 'funding_amount', 'payment_amount', 'payment_threshold', 'payment_rate', 'payment_area_band', 'payment_deduction', 'investment_amount'):
        return 'payments'
    if dimension in ('legal_penalty_amount', 'legal_penalty_duration', 'legal_penalty_count'):
        return 'legal_sanctions'
    if dimension in ('quantity', 'percentage', 'area_share', 'count', 'density', 'canopy_share', 'control_share'):
        return 'quantitative_details'
    return 'other'


SIMPLE_ACTIONS = {
    'Pflanzenschutzmittel einsetzen': 'apply_pesticides',
    'Herbizide einsetzen': 'apply_pesticides',
    'Chemische Pflanzenschutzmittel einsetzen': 'apply_pesticides',
    'Flächendeckenden chemischen Pflanzenschutz einsetzen': 'apply_pesticides',
    'Düngemittel ausbringen': 'fertilise', 'Mineraldünger ausbringen': 'fertilise',
    'Wirtschaftsdünger ausbringen': 'fertilise', 'Klärschlamm ausbringen': 'fertilise',
    'Grünstreifen düngen': 'fertilise', 'Grünstreifen düngen, außer Kalkung': 'fertilise',
    'Mineralische Stickstoffdünger einsetzen': 'fertilise', 'Jegliche Stickstoffdünger einsetzen': 'fertilise',
    'Mähen': 'mow', 'Mähen: Häufigkeit': 'mow', 'Beweiden': 'graze',
    'Aussäen': 'sow', 'Aussaat': 'sow', 'Ernten': 'harvest', 'Mulchen': 'mulch',
    'Mähgut abfahren': 'remove_cuttings', 'Fische besetzen': 'stock_fish',
    'Tiere zufüttern': 'feed_animals', 'Boden bearbeiten': 'till',
    'Bodenbearbeitung': 'till', 'Ackerfläche brachlegen': 'fallow',
    'Pflegeumbruch durchführen': 'renew_grassland',
    'Streuobstbäume erhalten': 'maintain', 'Nachweise dokumentieren': 'document',
    'Förderantrag stellen': 'apply_for_funding', 'Walzen': 'roll',
}

SIMPLE_OBJECTS = {
    'Grünstreifen düngen': 'grass_strip', 'Grünstreifen düngen, außer Kalkung': 'grass_strip',
    'Ackerfläche brachlegen': 'arable_land', 'Fische besetzen': 'fish_stock',
    'Tiere zufüttern': 'livestock', 'Boden bearbeiten': 'soil', 'Bodenbearbeitung': 'soil',
    'Streuobstbäume erhalten': 'orchard_tree', 'Nachweise dokumentieren': 'administrative_record',
    'Förderantrag stellen': 'funding_application', 'Baumbestand': 'tree_stock',
    'Flächengröße': 'land_parcel', 'Feldstückgröße': 'land_parcel',
    'Betriebsfläche': 'holding', 'Hauptfruchtarten': 'main_crop',
    'Verschiedene Hauptfruchtarten': 'main_crop',
}

DIMENSION_PROPERTIES = {
    'area': 'area_size', 'payment_area_band': 'area_size', 'percentage': 'share',
    'area_share': 'share', 'canopy_share': 'share', 'control_share': 'share',
    'stocking_density': 'stocking_density', 'tree_density': 'density_per_area', 'organism_density': 'density_per_area',
    'animal_count': 'count', 'count': 'count', 'application_count': 'count',
    'employee_count': 'count', 'legal_penalty_count': 'count',
    'crop_count': 'species_count', 'crop_species_count': 'species_count',
    'date': 'date', 'calendar_year': 'date', 'planting_year': 'date',
    'duration': 'duration', 'legal_penalty_duration': 'duration', 'frequency': 'frequency',
    'soil_quality': 'soil_quality', 'machine_capability': 'technical_capability',
    'species_growth_capability': 'growth_capability', 'slope': 'slope',
    'feed_composition': 'composition', 'fertilizer_composition': 'composition',
    'money': 'amount', 'grant_amount': 'amount', 'funding_amount': 'amount',
    'investment_amount': 'amount', 'payment_amount': 'amount',
    'payment_deduction': 'amount', 'payment_threshold': 'amount',
    'legal_penalty_amount': 'amount', 'mass': 'mass',
}


def normalized_subject(fact, requirement_id=''):
    subject = fact.get('subject', '')
    label = subject.get('label', '') if isinstance(subject, dict) else subject
    text = label.casefold()
    dimension = fact.get('dimension') or fact.get('kind')
    result = {'version': VERSION, 'status': 'grouped', 'topic': topic_for(fact, label)}
    if label == 'date':
        result['display_label'] = 'Datum'
    # Exact phrase matches only. Complex conjunctions/conditions remain verbatim.
    if label in SIMPLE_ACTIONS:
        result['action'] = SIMPLE_ACTIONS[label]
    if label in SIMPLE_OBJECTS:
        result['object'] = SIMPLE_OBJECTS[label]
    if dimension in DIMENSION_PROPERTIES:
        result['property'] = DIMENSION_PROPERTIES[dimension]
    if dimension in ('length', 'distance', 'width'):
        result['property'] = ('distance' if re.search(r'abstand|abstandszone|entfernung', text) else
                              'width' if 'breite' in text else
                              'height' if re.search(r'höhe|höhenlage', text) else
                              'circumference' if 'umfang' in text else 'length_extent')
    if 'hangneigung' in text and dimension in ('slope', 'percentage'):
        result['property'] = 'slope'
    if label.startswith('Abstandszone ') and dimension == 'length':
        result['object'] = 'distance_zone'
    if 'böschungsoberkante' in text and result.get('property') in ('distance', 'slope'):
        result['reference'] = 'bank_top'
    elif result.get('property') in ('slope', 'distance') and 'zum gewässer' in text:
        result['reference'] = 'water_body'
    elif 'über nn' in text:
        result['reference'] = 'sea_level'
    if requirement_id == 'req-v4-byh-2015-steep-slope-phosphate' and label.startswith('Abstandszone '):
        # The original source explicitly locates both bands from the bank top.
        result['reference'] = 'bank_top'
    # A safe object is added to quantitative facts only when the label names one
    # object class. Mixed conversion/exception subjects are not split by keywords.
    if 'property' in result and 'object' not in result:
        candidates = set()
        for pattern, object_id in [
            (r'streuobst', 'orchard_tree'), (r'hauptfruchtart', 'main_crop'),
            (r'saatgut|saatmisch', 'seed_mixture'), (r'fischbesatz|fischbestand|karpfen|schleie', 'fish_stock'),
            (r'ackerfläche|ackerland', 'arable_land'), (r'dauergrünland', 'permanent_grassland'),
            (r'grünstreifen', 'grass_strip'), (r'tierbestand|mutterschaf|mutterziege|tierzahl', 'livestock'),
            (r'feldstück|maßnahmenfläche', 'land_parcel'),
        ]:
            if re.search(pattern, text):
                candidates.add(object_id)
        if len(candidates) == 1:
            result['object'] = candidates.pop()
    context = ' '.join([label, str(fact.get('context', '')), str(fact.get('scope', {}).get('basis', ''))])
    if result.get('action') == 'fertilise' and result.get('object') == 'grass_strip' and re.search(r'(?:ausgenommen|außer) kalkung', context, re.I):
        result['exceptions'] = [{'action': 'lime'}]
    # These qualifiers reuse explicit existing numeric scope fields. Main fact
    # values stay in operator/value/max_value/unit, never duplicated here.
    scope = fact.get('scope', {})
    qualifiers = []
    if result.get('property') == 'slope' and isinstance(scope.get('assessment_distance_m'), (int, float)):
        qualifiers.append({'role': 'assessment_distance', 'operator': 'lte',
                           'value': scope['assessment_distance_m'], 'unit': 'm', 'reference': 'water_body'})
    if result.get('property') == 'slope' and 'durchschnitt' in text:
        result['aggregation'] = 'mean'
    if result.get('property') == 'distance' and 'durchschnitt' in text:
        result['aggregation'] = 'mean'
    if 'property' in result and fact.get('aggregation') in ('Jahresdurchschnitt', 'annual_average'):
        # The annual time basis is already explicit in the original aggregation.
        # 'jährlich' is recurrence, not an averaging instruction, and is excluded.
        result['aggregation'] = 'mean'
    height = scope.get('measurement_height')
    if isinstance(height, dict) and isinstance(height.get('value'), (int, float)) and height.get('unit') in ('m', 'cm', 'mm'):
        qualifiers.append({'role': 'measurement_height', 'operator': 'eq',
                           'value': height['value'], 'unit': height['unit'], 'reference': 'ground_level'})
    if qualifiers:
        result['qualifiers'] = qualifiers
    if any(key in result for key in ('action', 'object', 'property', 'qualifiers')):
        result['status'] = 'decomposed'
    elif result['topic'] == 'other':
        result['status'] = 'verbatim'
    return result


def enrich(requirements):
    enriched = copy.deepcopy(requirements)
    for requirement in enriched:
        if not is_active(requirement):
            continue
        facts = requirement.get('structured', {}).get('facts', [])
        by_id = {fact['id']: fact for fact in facts}
        for fact in facts:
            fact['subject']['normalized'] = normalized_subject(fact, requirement['id'])
        for constraint in requirement.get('constraints', []):
            fact = by_id.get(constraint.get('fact_id'))
            constraint['subject_model'] = (copy.deepcopy(fact['subject']['normalized']) if fact else
                                           normalized_subject(constraint, requirement['id']))
    return enriched


def report_for(requirements):
    topics, states = collections.Counter(), collections.Counter()
    subjects = collections.defaultdict(set)
    role_counts = collections.Counter()
    examples = []
    for requirement in requirements:
        if not is_active(requirement):
            continue
        for fact in requirement.get('structured', {}).get('facts', []):
            model = fact['subject']['normalized']
            topics[model['topic']] += 1
            states[model['status']] += 1
            subjects[model['topic']].add(fact['subject']['label'])
            for role in ('action', 'object', 'property', 'reference', 'aggregation', 'qualifiers', 'exceptions'):
                if role in model:
                    role_counts[role] += 1
            if fact['subject']['label'] in ('Grünstreifen düngen, außer Kalkung', 'Ackerfläche brachlegen',
                                          'Abstandszone 3 bis 10 m', 'Abstandszone 10 bis 20 m',
                                          'Abstand bis 3 m zur Böschungsoberkante',
                                          'Durchschnittliche Hangneigung zum Gewässer innerhalb 20 m',
                                          'Grundleistung mit spezieller Mähtechnik kombiniert',
                                          'Wendende oder lockernde Bodenbearbeitung durchführen',
                                          'Spezielle Mähtechnik auch beim Zusatzschnitt verwenden'):
                examples.append({'requirement_id': requirement['id'], 'fact': fact})
    return {
        'version': '7.0.0', 'subject_model_version': VERSION,
        'method': 'additive_subject_index_v7', 'review_date': '2026-10-08',
        'original_core_sha256': digest(strip_subject_extensions(requirements)),
        'expected_v6_core_sha256': EXPECTED_V6_CORE_SHA256,
        'requirements': len(requirements),
        'archived_requirements_untouched': sum(not is_active(r) for r in requirements),
        'active_facts': sum(states.values()),
        'active_constraints': sum(len(r.get('constraints', [])) for r in requirements if is_active(r)),
        'distinct_original_subject_labels': len(set().union(*subjects.values())),
        'topic_count_in_use': len(topics), 'statuses': dict(states), 'roles': dict(role_counts),
        'topics': [{'id': k, 'label': next(x['label'] for x in subject_vocabulary()['topics'] if x['id'] == k),
                    'facts': topics[k], 'distinct_original_subjects': len(subjects[k])} for k in topics],
        'examples': examples,
        'limitations': [
            'Topic assignments are retrieval indexes, not new legal predicates or source approvals.',
            'Structured rules, original labels/IDs/context, comparisons, units, numeric values and source references are unchanged.',
            'Complex conjunctions and conditional actions remain exact original subjects with topical grouping only.',
            'The original near-band fact retains lt 3 m; its label says bis 3 m. V7 does not reinterpret that boundary.',
            'Only explicit existing assessment-distance and measurement-height scopes become numeric qualifiers.',
        ],
    }


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    os.replace(temporary, path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--apply', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args()
    requirements_path = ROOT / 'data/requirements.json'
    vocabulary_path = ROOT / 'data/vocabularies.json'
    requirements = json.loads(requirements_path.read_text(encoding='utf-8'))
    original = strip_subject_extensions(requirements)
    if digest(original) != EXPECTED_V6_CORE_SHA256:
        raise SystemExit('The original V6 core changed. Review that change separately; this tool only adds V7 subject indexes.')
    expected = enrich(original)
    if strip_subject_extensions(expected) != original:
        raise AssertionError('Enrichment changed a field outside the two permitted additive paths.')
    vocabulary = json.loads(vocabulary_path.read_text(encoding='utf-8'))
    vocabulary['subject_model'] = subject_vocabulary()
    vocabulary['filter_vocabulary'] = filter_vocabulary()
    try:
        from .validate_subject_model import validate_subject_model
    except ImportError:
        from validate_subject_model import validate_subject_model
    errors = validate_subject_model({'requirements': expected, 'vocabularies': vocabulary, 'measures': []})
    if errors:
        raise SystemExit('\n'.join(errors))
    if args.check:
        if expected != requirements:
            raise SystemExit('Subject indexes differ from the reproducible V7 enrichment.')
        actual_vocabulary = json.loads(vocabulary_path.read_text(encoding='utf-8'))
        if vocabulary != actual_vocabulary:
            raise SystemExit('Controlled vocabularies differ from the reviewed V7 vocabulary.')
        print(json.dumps({'checks_passed': True, 'core_unchanged': True, 'active_facts': 3570,
                          'archived_requirements_unchanged': 65}, ensure_ascii=False))
        return 0
    if expected != requirements:
        dump(requirements_path, expected)
    if vocabulary != json.loads(vocabulary_path.read_text(encoding='utf-8')):
        dump(vocabulary_path, vocabulary)
    report = report_for(expected)
    dump(ROOT / 'docs/audit_v7/subject_enrichment.json', report)
    print(json.dumps({k: report[k] for k in ('requirements', 'active_facts', 'active_constraints',
                     'distinct_original_subject_labels', 'topic_count_in_use', 'statuses', 'roles')}, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
