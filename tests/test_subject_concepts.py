"""Concept identity, semantic boundaries and conservative normalization regressions."""
import copy
import unittest

from tools.subject_normalization import normalized_subject
from tools.subject_vocabulary import (
    ROLE_GROUPS, canonical_concept, canonical_basis, canonical_event,
    subject_vocabulary, filter_vocabulary,
)
from tools.validate_subject_model import validate_subject_model


class SubjectConceptTests(unittest.TestCase):
    def vocabulary_data(self):
        return {'vocabularies': {'subject_model': subject_vocabulary(),
                                 'filter_vocabulary': filter_vocabulary()}}

    def model_data(self, profile):
        data = self.vocabulary_data()
        data['requirements'] = [{'id': 'req', 'structured': {'facts': [
            {'id': 'fact', 'kind': 'action', 'subject': {'id': 'source-id', 'label': 'Originalbezug',
                                                       'normalized': profile}},
        ]}}]
        return data

    def normalize(self, label, **fields):
        return normalized_subject({'kind': 'action', 'subject': {'id': 'source-id', 'label': label}, **fields})

    def test_all_concepts_have_definitions_scope_notes_and_one_declared_role(self):
        vocabulary = subject_vocabulary()
        self.assertEqual(vocabulary['version'], '2')
        for role, group in ROLE_GROUPS.items():
            self.assertTrue(vocabulary[group])
            for row in vocabulary[group]:
                self.assertEqual(row['role'], role)
                self.assertTrue(row['definition'].strip(), row['id'])
                self.assertTrue(row['scope_note'].strip(), row['id'])
                self.assertEqual(canonical_concept(role, row['id']), row['id'])
                self.assertEqual(canonical_concept(role, row['label']), row['id'])
        self.assertEqual(validate_subject_model(self.vocabulary_data()), [])

    def test_equivalent_fertilising_formulations_share_identity_without_erasing_original(self):
        for label in ['Düngen', 'Düngemittel anwenden', 'Düngemittel ausbringen', 'Teich düngen']:
            fact = {'kind': 'action', 'modality': 'prohibition',
                    'subject': {'id': 'original-' + label, 'label': label},
                    'evidence': {'quote': label, 'source_refs': ['original-pdf-source']}}
            before = copy.deepcopy(fact)
            profile = normalized_subject(fact)
            self.assertEqual(profile['action'], 'fertilise')
            self.assertEqual(profile['mapping_status'], 'mapped')
            self.assertEqual(fact, before)
            self.assertNotIn('review', profile)
            self.assertNotIn('human_approval', profile)
        self.assertEqual(self.normalize('Teich düngen')['object'], 'pond')

    def test_search_typo_and_roles_do_not_merge_activity_material_and_topic(self):
        self.assertEqual(canonical_concept('action', 'Düngung'), 'fertilise')
        self.assertEqual(canonical_concept('topic', 'Düngung'), 'fertilisation')
        self.assertIsNone(canonical_concept('material', 'Düngung'))
        self.assertEqual(canonical_concept('action', 'Dügen'), 'fertilise')
        self.assertEqual(canonical_concept('topic', 'Dügung'), 'fertilisation')
        self.assertEqual(canonical_concept('action', 'Kalkung'), 'lime')
        self.assertEqual(canonical_concept('material', 'Kalk'), 'lime_material')
        self.assertIsNone(canonical_concept('action', 'Kalk'))
        self.assertIsNone(canonical_concept('material', 'Kalkung'))
        self.assertIsNone(canonical_concept('action', 'Düngemittel irgendwann vielleicht anwenden'))

    def test_role_local_alias_collisions_and_bad_roles_are_rejected(self):
        data = self.vocabulary_data()
        row = next(x for x in data['vocabularies']['subject_model']['actions'] if x['id'] == 'fertilise')
        row['aliases'].append('Mähen')
        self.assertTrue(any('refers to two concepts' in e for e in validate_subject_model(data)))
        row['aliases'].pop()
        row['role'] = 'material'
        self.assertTrue(any('invalid concept role' in e for e in validate_subject_model(data)))

    def test_animal_welfare_units_keep_denominators_and_angles_distinct(self):
        data = self.vocabulary_data()
        units = {row['id']: row for row in data['vocabularies']['filter_vocabulary']['units']}
        expected = {'m2/head': 'm²/Tier', 'ha/rgv': 'ha/RGV', 'kg/m2': 'kg/m²',
                    'head/m2': 'Tiere/m²', 'g/day': 'g/Tag', 'degree': '°',
                    'm/1000head': 'm/1000 Tiere', '100_head': '100 Tiere'}
        for unit, label in expected.items():
            self.assertEqual(units[unit]['label'], label)
        for first, second in [('ha/rgv', 'rgv/ha'), ('m2/head', 'head/m2'),
                              ('kg/m2', 'kg/ha'), ('degree', 'percent')]:
            self.assertNotIn(second, units[first]['aliases'])
            self.assertNotIn(first, units[second]['aliases'])
        self.assertEqual(validate_subject_model(data), [])

    def test_hundred_head_payment_unit_and_chicken_do_not_alias_broader_terms(self):
        vocabulary = filter_vocabulary()
        units = {row['id']: row for row in vocabulary['units']}
        self.assertEqual(units['100_head']['aliases'], ['100 head'])
        self.assertNotIn('100_head', units['head']['aliases'])
        self.assertEqual(units['species']['label'], 'Arten')
        self.assertEqual(units['species']['aliases'], [])
        self.assertNotIn('species', units['crop_species']['aliases'])
        chicken = next(row for row in vocabulary['animals'] if row['id'] == 'chicken')
        self.assertIn('Hühner', chicken['aliases'])
        self.assertIn('Huehner', chicken['aliases'])
        self.assertNotIn('Geflügel', chicken['aliases'])
        self.assertEqual(chicken['parents'], [])

    def test_electric_fence_voltage_is_a_numeric_dimension_with_its_own_unit(self):
        data = self.vocabulary_data()
        vocabulary = data['vocabularies']['filter_vocabulary']
        units = {row['id']: row for row in vocabulary['units']}
        dimensions = {row['id']: row for row in vocabulary['dimensions']}
        self.assertEqual(dimensions['electric_voltage']['label'], 'Elektrische Spannung')
        self.assertEqual(units['V']['aliases'], ['Volt'])
        self.assertNotIn('V', units['count']['aliases'])
        self.assertEqual(validate_subject_model(data), [])

    def test_parent_edges_are_explicit_directional_and_cycle_checked(self):
        data = self.vocabulary_data()
        rows = {x['id']: x for x in data['vocabularies']['subject_model']['materials']}
        self.assertEqual(rows['solid_manure']['parents'], ['farm_manure'])
        self.assertNotIn('solid_manure', rows['farm_manure']['parents'])
        rows['farm_manure']['parents'] = ['solid_manure']
        self.assertTrue(any('parent cycle' in e for e in validate_subject_model(data)))
        rows['farm_manure']['parents'] = ['unknown-material']
        self.assertTrue(any('invalid parent' in e for e in validate_subject_model(data)))

    def test_material_and_method_do_not_replace_the_main_action(self):
        profile = self.normalize('Chemische Pflanzenschutzmittel flächig einsetzen')
        self.assertEqual((profile['action'], profile['material'], profile['method']),
                         ('apply_pesticides', 'chemical_pesticide', 'blanket_application'))
        self.assertEqual(validate_subject_model(self.model_data(profile)), [])
        bad = copy.deepcopy(profile)
        bad['material'] = 'blanket_application'
        self.assertTrue(any('material role' in e for e in validate_subject_model(self.model_data(bad))))

    def test_material_and_land_use_boundaries_are_not_false_equivalences(self):
        synthetic = self.normalize('Chemisch-synthetische Düngemittel einsetzen')
        mineral = self.normalize('Mineraldünger ausbringen')
        self.assertEqual(synthetic['material'], 'chemical_synthetic_fertiliser')
        self.assertEqual(mineral['material'], 'mineral_fertiliser')
        vocabulary = subject_vocabulary()
        materials = {row['id']: row for row in vocabulary['materials']}
        objects = {row['id']: row for row in vocabulary['objects']}
        self.assertNotIn('mineral_fertiliser', materials['chemical_synthetic_fertiliser']['parents'])
        self.assertNotIn('fertiliser_material', materials['lime_material']['parents'])
        self.assertNotIn('grassland', objects['pasture']['parents'])
        self.assertNotEqual(canonical_concept('material', 'Geflügelmist'), canonical_concept('material', 'Geflügelkot'))

    def test_whole_evidence_paragraph_does_not_create_a_main_action(self):
        profile = self.normalize('Zahlung nach Prüfung der Voraussetzungen', kind='category',
                                 evidence={'quote': 'Düngen und Kalkung sind verboten. Zahlung nach Prüfung der Voraussetzungen.'})
        self.assertNotIn('action', profile)
        approval = self.normalize('Vorherige uNB-Zustimmung zur Freiwasserkalkung einholen')
        self.assertEqual(approval['action'], 'obtain_approval')
        self.assertNotEqual(approval['action'], 'lime')
        livestock = self.normalize('Raufutterfresser als Teilnahmevoraussetzung', kind='category')
        self.assertNotIn('animal_types', livestock)
        self.assertNotIn('action', livestock)

    def test_compounds_and_unknown_subjects_keep_honest_partial_mapping(self):
        profile = self.normalize('Mähen und Mähgut abfahren')
        self.assertEqual(profile['status'], 'grouped')
        self.assertEqual(profile['mapping_status'], 'partial')
        self.assertNotIn('action', profile)
        unknown = self.normalize('Spezialfall QXZ gemäß einzelner Entscheidung')
        self.assertEqual((unknown['status'], unknown['mapping_status']), ('verbatim', 'unresolved'))
        invalid = {**profile, 'mapping_status': 'mapped'}
        self.assertTrue(validate_subject_model(self.model_data(invalid)))
        invalid = {**unknown, 'mapping_status': 'mapped'}
        self.assertTrue(validate_subject_model(self.model_data(invalid)))

    def test_authored_roles_and_qualifiers_are_preserved_and_normalization_is_idempotent(self):
        authored = {'version': '2', 'status': 'decomposed', 'mapping_status': 'partial',
                    'topic': 'terrain', 'property': 'slope', 'object': 'land_parcel',
                    'qualifiers': [{'role': 'assessment_distance', 'operator': 'lte',
                                    'value': 20, 'unit': 'm', 'reference': 'bank_top'}]}
        fact = {'kind': 'quantity', 'dimension': 'slope',
                'subject': {'id': 'original', 'label': 'Individuell abgegrenzte Neigung', 'normalized': authored}}
        profile = normalized_subject(fact)
        self.assertEqual(profile, authored)
        profile['qualifiers'][0]['value'] = 15
        self.assertEqual(authored['qualifiers'][0]['value'], 20)
        fact['subject']['normalized'] = normalized_subject(fact)
        self.assertEqual(normalized_subject(fact), fact['subject']['normalized'])

    def test_v1_migration_keeps_roles_but_removes_the_secondary_exception_copy(self):
        fact = {'kind': 'action', 'subject': {'id': 'original', 'label': 'Grünstreifen düngen',
                'normalized': {'version': '1', 'status': 'decomposed', 'topic': 'fertilisation',
                               'action': 'fertilise', 'object': 'grass_strip', 'exceptions': [{'action': 'lime'}]}},
                'exceptions': [{'id': 'lime-exception', 'concept': {'role': 'action', 'id': 'lime'}}]}
        before = copy.deepcopy(fact)
        profile = normalized_subject(fact)
        self.assertEqual(profile['version'], '2')
        self.assertEqual((profile['action'], profile['object']), ('fertilise', 'grass_strip'))
        self.assertNotIn('exceptions', profile)
        self.assertEqual(fact, before)

    def test_existing_event_and_basis_values_resolve_without_changing_their_time_role(self):
        self.assertEqual(canonical_event('Aussaat'), 'sowing_event')
        self.assertEqual(canonical_event('Ernte der Hauptfrucht'), 'main_crop_harvest')
        self.assertEqual(canonical_event('Ernte der Hauptkultur'), 'main_crop_harvest')
        self.assertEqual(canonical_event('Gewährung Beihilfe'), 'grant_award')
        self.assertEqual(canonical_event('Zahlung'), 'payment_event')
        self.assertNotEqual(canonical_event('first_commitment_year_start'), canonical_event('commitment_start'))
        self.assertIsNone(canonical_event('im ersten Verpflichtungsjahr'))
        self.assertIsNone(canonical_event('während des gesamten Verpflichtungszeitraums'))
        self.assertEqual(canonical_basis('HFF'), 'main_fodder_area')
        self.assertEqual(canonical_basis('arable_land'), 'arable_area')
        self.assertEqual(canonical_basis('tree_row_spacing'), 'tree_row_spacing')
        self.assertNotEqual(canonical_basis('tree_row_spacing'), canonical_basis('land_parcel_area'))
        profile = self.normalize('Begrünte Breite der Fahrgasse', kind='quantity', dimension='width_ratio',
                                 scope={'denominator': 'tree_row_spacing'})
        self.assertEqual(profile['property'], 'share')
        self.assertNotIn('basis', profile)
        self.assertNotIn('event', profile)


if __name__ == '__main__':
    unittest.main()
