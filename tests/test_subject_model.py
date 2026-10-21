"""Semantic regression checks for additive subjects and canonical filter terms."""
import copy
import json
from pathlib import Path
import unittest

from tools.subject_normalization import is_active, normalized_subject, topic_for
from tools.subject_schema import subject_definitions
from tools.subject_vocabulary import subject_vocabulary
from tools.validate_subject_model import canonical_token, validate_subject_model

ROOT = Path(__file__).resolve().parents[1]


class SubjectModelV7Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.requirements = json.loads((ROOT / 'data/requirements.json').read_text(encoding='utf-8'))
        cls.vocabularies = json.loads((ROOT / 'data/vocabularies.json').read_text(encoding='utf-8'))
        cls.current_stats = json.loads((ROOT / 'data/metadata.json').read_text(encoding='utf-8'))['stats']
        cls.rows = {r['id']: r for r in cls.requirements}
        cls.facts = {f['id']: f for r in cls.requirements if is_active(r)
                     for f in r.get('structured', {}).get('facts', [])}

    def facts_by_label(self, label):
        return [f for f in self.facts.values() if f['subject']['label'] == label]

    def model_data(self, model):
        return {'vocabularies': self.vocabularies, 'requirements': [{
            'id': 'sample', 'structured': {'facts': [{
                'id': 'sample-fact', 'kind': 'quantity', 'subject': {'id': 'x', 'label': 'x', 'normalized': model},
                'dimension': 'slope', 'operator': 'gt', 'value': 10, 'unit': 'percent',
            }]}, 'constraints': [],
        }]}


    def test_complete_coverage_vocabularies_and_linked_facets_validate(self):
        data = {'requirements': self.requirements, 'vocabularies': self.vocabularies,
                'measures': [json.loads(p.read_text(encoding='utf-8')) for p in (ROOT / 'data/measures').glob('*.json')]}
        self.assertEqual(validate_subject_model(data), [])
        self.assertEqual(self.vocabularies['subject_model'], subject_vocabulary())
        self.assertEqual(len(self.facts), self.current_stats['structured_facts'])
        self.assertEqual(sum(len(r.get('constraints', [])) for r in self.requirements if is_active(r)), self.current_stats['filter_facets'])
        self.assertEqual(len({f['subject']['normalized']['topic'] for f in self.facts.values()}), self.current_stats['subject_topic_groups'])


    def test_grass_strip_liming_exception_is_not_a_prohibition_of_liming(self):
        facts = self.facts_by_label('Grünstreifen düngen') + self.facts_by_label('Grünstreifen düngen, außer Kalkung')
        self.assertEqual(len(facts), 3)
        for fact in facts:
            model = fact['subject']['normalized']
            self.assertEqual((model['topic'], model['action'], model['object']),
                             ('fertilisation', 'fertilise', 'grass_strip'))
            self.assertNotIn('exceptions', model)
            self.assertIn({'role': 'action', 'id': 'lime'},
                          [exception.get('concept') for exception in fact.get('exceptions', [])])
            self.assertTrue(all(exception.get('evidence', {}).get('source_refs')
                                for exception in fact['exceptions']))
            self.assertEqual(fact['modality'], 'prohibition')
            self.assertNotEqual(model['action'], 'lime')

    def test_fallow_action_and_arable_object_have_unambiguous_roles(self):
        for fact in self.facts_by_label('Ackerfläche brachlegen'):
            model = fact['subject']['normalized']
            self.assertEqual(model['action'], 'fallow')
            self.assertEqual(model['object'], 'arable_land')
            bad = copy.deepcopy(model)
            bad['action'], bad['object'] = bad['object'], bad['action']
            errors = validate_subject_model(self.model_data(bad))
            self.assertTrue(any('action role' in e for e in errors))
            self.assertTrue(any('object role' in e for e in errors))

    def test_canonical_synthetic_fertiliser_keeps_its_actual_material_scope(self):
        facts = self.facts_by_label('Chemisch-synthetische Düngemittel einsetzen')
        self.assertTrue(facts)
        for fact in facts:
            model = fact['subject']['normalized']
            self.assertEqual(model['action'], 'fertilise')
            self.assertEqual(model['material'], 'chemical_synthetic_fertiliser')
            self.assertNotEqual(model['material'], 'mineral_fertiliser')

    def test_slope_average_uses_metres_only_for_assessment_extent(self):
        fact = self.facts_by_label('Durchschnittliche Hangneigung zum Gewässer innerhalb 20 m')[0]
        model = fact['subject']['normalized']
        self.assertEqual((fact['operator'], fact['value'], fact['unit']), ('gt', 10, 'percent'))
        self.assertEqual(model['property'], 'slope')
        self.assertEqual(model['aggregation'], 'mean')
        self.assertEqual(model['qualifiers'], [{'role': 'assessment_distance', 'operator': 'lte',
                         'value': 20, 'unit': 'm', 'reference': 'water_body'}])
        self.assertNotIn('value', model)

    def test_distance_band_bounds_remain_on_the_original_fact(self):
        for label, bounds in [('Abstandszone 3 bis 10 m', (3, 10)), ('Abstandszone 10 bis 20 m', (10, 20))]:
            fact = self.facts_by_label(label)[0]
            self.assertEqual((fact['operator'], fact['value'], fact['max_value'], fact['unit']), ('between', *bounds, 'm'))
            model = fact['subject']['normalized']
            self.assertEqual((model['object'], model['property'], model['reference']), ('distance_zone', 'distance', 'bank_top'))
            self.assertNotIn('qualifiers', model)
            self.assertNotIn('value', model)
        near = self.facts_by_label('Abstand bis 3 m zur Böschungsoberkante')[0]
        self.assertEqual((near['operator'], near['value'], near['unit']), ('lt', 3, 'm'))

    def test_complex_conjunctions_and_conditional_actions_remain_exact(self):
        labels = ['Grundleistung mit spezieller Mähtechnik kombiniert',
                  'Wendende oder lockernde Bodenbearbeitung durchführen',
                  'Spezielle Mähtechnik auch beim Zusatzschnitt verwenden']
        for label in labels:
            facts = self.facts_by_label(label)
            self.assertTrue(facts)
            for fact in facts:
                model = fact['subject']['normalized']
                self.assertEqual(model['status'], 'grouped')
                self.assertFalse(set(model) & {'action', 'object', 'property', 'exceptions'})
                self.assertEqual(fact['subject']['label'], label)

    def test_aliases_merge_only_equivalence_and_preserve_animal_subtypes(self):
        vocabulary = self.vocabularies['filter_vocabulary']
        def lookup(kind):
            return {canonical_token(token): row['id'] for row in vocabulary[kind]
                    for token in [row['id'], row['label']] + row['aliases']}
        animals = lookup('animals')
        self.assertEqual({animals[canonical_token(x)] for x in ['water_buffalo', 'buffalo', 'Wasserbüffel']}, {'water_buffalo'})
        self.assertEqual({animals[canonical_token(x)] for x in ['cattle', 'Rind', 'Rinder']}, {'cattle'})
        self.assertNotEqual(animals['mutterschaf'], animals['schaf'])
        self.assertNotEqual(animals['mutterziege'], animals['ziege'])
        rows = {row['id']: row for row in vocabulary['animals']}
        self.assertEqual(rows['mother_sheep']['parents'], ['sheep'])
        self.assertEqual(rows['mother_goat']['parents'], ['goat'])
        dimensions = lookup('dimensions')
        self.assertEqual(dimensions['crop_count'], dimensions['crop_species_count'])
        self.assertEqual(dimensions['animal_equivalent'], dimensions['livestock_units'])
        units = lookup('units')
        self.assertNotEqual(units['gv'], units['rgv'])
        self.assertNotEqual(units['day'], units['working_day'])
        self.assertNotEqual(units['count'], units['head'])

    def test_german_labels_cover_technical_keys_without_changing_originals(self):
        dimensions={row['id']:row['label'] for row in self.vocabularies['filter_vocabulary']['dimensions']}
        self.assertEqual(dimensions['legal_penalty_amount'],'Geldbußenschwelle für Förderausschluss')
        original = {'kind': 'date', 'dimension': 'date', 'subject': {'id': 'date', 'label': 'date'},
                    'operator': 'gte', 'value': '03-01', 'unit': 'date'}
        before = copy.deepcopy(original)
        normalized = normalized_subject(original)
        self.assertEqual(normalized['display_label'], 'Datum')
        self.assertEqual(original, before, 'Display aliases must not alter authored source labels.')

    def test_topic_matching_does_not_read_sheep_into_bewirtschaftung_or_rice_into_kreis(self):
        samples = ['Ökologisch bewirtschaften', 'Landwirtschaftlicher Betrieb', 'Landschaftspflegeverband',
                   'Landkreise, Gemeinden und Teilnehmergemeinschaften', 'Zuständige Kreisstelle',
                   'Problematische Arten mit Freischneider beseitigen']
        for label in samples:
            topic = topic_for({'kind': 'category'}, label)
            self.assertNotEqual(topic, 'livestock_husbandry', label)
            self.assertNotEqual(topic, 'crop_management', label)
        self.assertEqual(topic_for({'kind': 'category'}, 'Erforderliche Unternehmensgröße'), 'eligibility')
        self.assertEqual(topic_for({'kind': 'action'}, 'Ökologisch bewirtschaften'), 'organic_farming')
        for label in ['Viehbesatz A11/A31 im Durchschnitt jedes Kalenderjahres', 'Jährlich durchschnittlicher Viehbesatz']:
            self.assertEqual(topic_for({'kind': 'quantity', 'dimension': 'stocking_density'}, label), 'livestock_husbandry')
        self.assertNotEqual(topic_for({'kind': 'category'}, 'Abschnitt des Merkblatts'), 'mowing')
        self.assertEqual(topic_for({'kind': 'category'}, 'Streifen stammt aus vorangegangener Verpflichtung'), 'commitment')
        self.assertEqual(topic_for({'kind': 'quantity', 'dimension': 'length'}, 'Kronenbreite der förderfähigen Dämme'), 'area_geometry')
        self.assertEqual(topic_for({'kind': 'quantity', 'dimension': 'feed_composition'}, 'Gesamtphosphor im aufbereiteten Futter'), 'livestock_husbandry')

    def test_recurrence_is_not_misread_as_an_average(self):
        sample = {'subject': {'id': 'x', 'label': 'Besatzdichte'}, 'kind': 'quantity',
                  'dimension': 'stocking_density', 'aggregation': 'jährlich'}
        self.assertNotIn('aggregation', normalized_subject(sample))
        sample['aggregation'] = 'Jahresdurchschnitt'
        self.assertEqual(normalized_subject(sample)['aggregation'], 'mean')

    def test_bad_qualifier_units_roles_and_ranges_are_rejected(self):
        model = copy.deepcopy(self.facts_by_label('Durchschnittliche Hangneigung zum Gewässer innerhalb 20 m')[0]['subject']['normalized'])
        mutations = [('unit', 'percent'), ('role', 'slope'), ('value', -1), ('value', True),
                     ('value', float('inf')), ('max_value', 30)]
        for key, value in mutations:
            bad = copy.deepcopy(model)
            bad['qualifiers'][0][key] = value
            self.assertTrue(validate_subject_model(self.model_data(bad)), (key, value))
        bad = copy.deepcopy(model)
        bad['property'] = 'distance'
        self.assertTrue(validate_subject_model(self.model_data(bad)))
        bad = copy.deepcopy(model)
        bad['qualifiers'][0].update(operator='between', max_value=10)
        self.assertTrue(validate_subject_model(self.model_data(bad)))
        bad['qualifiers'][0]['max_value'] = 30
        self.assertEqual(validate_subject_model(self.model_data(bad)), [])

    def test_schema_role_enums_match_the_authoritative_vocabulary(self):
        schema = json.loads((ROOT / 'schema/catalog.schema.json').read_text(encoding='utf-8'))
        for key, definition in subject_definitions().items():
            self.assertEqual(schema['$defs'][key], definition)
        self.assertEqual(schema['$defs']['fact']['properties']['subject']['properties']['normalized'],
                         {'$ref': '#/$defs/subject_normalization'})
        self.assertFalse(schema['$defs']['subject_normalization']['additionalProperties'])

    def test_grouped_status_cannot_hide_a_typed_action(self):
        model = {'version': '2', 'status': 'grouped', 'mapping_status': 'partial',
                 'topic': 'fertilisation', 'action': 'fertilise'}
        errors = validate_subject_model(self.model_data(model))
        self.assertTrue(any('grouped subjects' in error for error in errors))

    def test_exceptions_cannot_be_maintained_in_a_second_subject_model(self):
        model = {'version': '2', 'status': 'decomposed', 'mapping_status': 'mapped', 'topic': 'fertilisation',
                 'action': 'fertilise', 'object': 'grass_strip', 'exceptions': [{'action': 'fertilise'}]}
        errors = validate_subject_model(self.model_data(model))
        self.assertTrue(any('exceptions belong only to fact.exceptions' in error for error in errors))
        model['exceptions'] = [{'action': 'lime'}, {'action': 'lime'}]
        errors = validate_subject_model(self.model_data(model))
        self.assertTrue(any('exceptions belong only to fact.exceptions' in error for error in errors))
        model.pop('exceptions')
        self.assertEqual(validate_subject_model(self.model_data(model)), [])

    def test_v7_cannot_disable_validation_by_removing_its_vocabularies(self):
        self.assertTrue(validate_subject_model({'release_version': '7.0.0', 'vocabularies': {}}))
        self.assertTrue(validate_subject_model({'release_version': '10.0.0', 'vocabularies': {}}))
        self.assertEqual(validate_subject_model({'release_version': '6.0.0', 'vocabularies': {}}), [])

    def test_source_checked_topic_collisions_keep_the_main_statement(self):
        pairs = {
            'Saatgut als Antragsteller zukaufen': 'sowing',
            'Flächen- und tierbezogene Maßnahmen werden jährlich gezahlt': 'payments',
            'Zusätzliche Zwischenfruchtfläche nach E bewilligen und auszahlen': 'payments',
            'Winterzwischenfrucht gezielt chemisch abspritzen': 'plant_protection',
            'Zwischenfrucht chemisch behandeln': 'plant_protection',
            'Winterzwischenfrucht im Frühjahr chemisch abspritzen': 'plant_protection',
            'Obstbäume chemisch-synthetisch behandeln': 'plant_protection',
        }
        for label, topic in pairs.items():
            facts = self.facts_by_label(label)
            self.assertTrue(facts, label)
            self.assertTrue(all(f['subject']['normalized']['topic'] == topic for f in facts), label)
        for fact in self.facts.values():
            if fact.get('dimension') == 'control_share':
                self.assertEqual(fact['subject']['normalized']['topic'], 'controls')


if __name__ == '__main__':
    unittest.main()
