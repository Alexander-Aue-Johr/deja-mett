"""Focused opt-in generator regressions; no production-data mutations."""
import copy
from pathlib import Path
import unittest

from tools.classification_rules import category_fact_matches, fact_applies, fact_indexable, fact_species, fact_terms, typed_fact_species


ROOT = Path(__file__).resolve().parents[1]


def grazing_fact(**extra):
    return {
        'id': 'qa-graze', 'kind': 'action',
        'subject': {'id': 'grazing', 'label': 'Beweiden',
                    'normalized': {'topic': 'grazing', 'action': 'graze'}},
        'operator': 'permitted', 'modality': 'permission',
        'evidence': {'source_refs': ['qa-source'], 'quote': 'Hüteschafhaltung ist möglich.'},
        **extra,
    }


class ClassificationGenerationV9Tests(unittest.TestCase):


    def test_typed_species_reads_all_supported_shapes_and_normalizes_aliases(self):
        fact = grazing_fact(
            animal_types=['goat', 'buffalo', 'camel', 'goat'],
            animal_labels=['Schafe'],
            animals=[{'id': 'donkey', 'label': 'Esel'}, {'label': 'Pferde'}],
        )
        before = copy.deepcopy(fact)
        self.assertEqual(['camelid', 'donkey', 'goat', 'horse', 'sheep', 'water_buffalo'],
                         typed_fact_species(fact, {}))
        self.assertEqual(before, fact, 'Extraction must not rewrite the source fact.')

    def test_species_keeps_original_scope_and_same_fact_constraints(self):
        fact = grazing_fact(scope={'organism': 'Karpfen', 'species': [{'id': 'camel'}]},
                            animal_types=['goat'])
        requirement = {
            'animal_types': ['pig'],
            'constraints': [
                {'fact_id': 'qa-graze', 'animal_types': ['buffalo'], 'animals': [{'id': 'donkey'}]},
                {'fact_id': 'different-fact', 'animal_types': ['turkey']},
            ],
            'structured': {'facts': [fact, grazing_fact(id='other', animal_types=['duck'])]},
            'text': 'Eine andere Auflage nennt Schweine, Enten und Puten.',
        }
        self.assertEqual(['camelid', 'carp', 'donkey', 'fish', 'goat', 'water_buffalo'],
                         typed_fact_species(fact, requirement))
        self.assertTrue(set(fact_species(fact, requirement)) <= set(typed_fact_species(fact, requirement)))

    def test_source_quote_and_generic_livestock_unit_do_not_invent_species(self):
        fact = grazing_fact(subject={'label': 'Tierbesatz', 'normalized': {'topic': 'livestock_husbandry'}},
                            unit='rgv', value=1.2,
                            evidence={'source_refs': ['qa-source'], 'quote': 'Rinder oder Schafe stehen in einem anderen Absatz.'})
        self.assertEqual([], typed_fact_species(fact, {'animal_types': ['cattle']}))

    def test_review_override_is_specific_and_does_not_override_known_wrong_facts(self):
        fact = grazing_fact(extraction={'method': 'pattern'})
        self.assertFalse(fact_indexable(fact, {})[0])
        self.assertTrue(fact_indexable(fact, {}, reviewed_fact_ids={'qa-graze'})[0])
        self.assertFalse(fact_indexable(fact, {}, reviewed_fact_ids={'different-fact'})[0])
        excluded = grazing_fact(id='fact-1ab87783f381613c', extraction={'method': 'pattern'})
        self.assertFalse(fact_indexable(excluded, {}, reviewed_fact_ids={excluded['id']})[0])

    def test_category_and_facet_resolvers_share_identical_typed_animal_scope(self):
        fact = grazing_fact(animal_types=['goat'])
        self.assertTrue(category_fact_matches('GOAT', fact, {}, 'capri', species_resolver=typed_fact_species))
        self.assertFalse(category_fact_matches('SHEP', fact, {}, 'capri', species_resolver=typed_fact_species))
        self.assertEqual([{'id': 'species:goat', 'label': 'Ziegen'}],
                         fact_terms(fact, {}, {}, species_resolver=typed_fact_species)['species'])

    def test_csp_rest_category_and_buffalo_use_are_not_inferred_from_aliases(self):
        for species in ('horse', 'donkey', 'camelid', 'fish', 'carp', 'tench'):
            self.assertFalse(category_fact_matches('OANI', grazing_fact(animal_types=[species]), {},
                                                   'jrc_csp', species_resolver=typed_fact_species))
        self.assertFalse(category_fact_matches('OCAT', grazing_fact(animal_types=['water_buffalo']), {},
                                               'jrc_csp', species_resolver=typed_fact_species))
        self.assertTrue(category_fact_matches('OCAT', grazing_fact(animal_types=['suckler_cow']), {},
                                              'jrc_csp', species_resolver=typed_fact_species))

    def test_fact_scope_checks_exact_ids_and_codes_together(self):
        fact = {'applies_to': {'measure_ids': ['m1'], 'measure_codes': ['A1']}}
        self.assertTrue(fact_applies(fact, {'id': 'm1', 'code': 'A1'}))
        self.assertFalse(fact_applies(fact, {'id': 'm2', 'code': 'A1'}))
        self.assertFalse(fact_applies(fact, {'id': 'm1', 'code': 'B2'}))
        fact['applies_to']['excluded_measure_ids'] = ['m1']
        self.assertFalse(fact_applies(fact, {'id': 'm1', 'code': 'A1'}))

    def test_compound_measure_codes_keep_independent_variant_members(self):
        measure = {'id': 'combined', 'code': 'A41/A42'}
        self.assertTrue(fact_applies({'applies_to': {'measure_codes': ['A42']}}, measure))
        self.assertTrue(fact_applies({'applies_to': {'excluded_measure_codes': ['A41']}}, measure))
        self.assertFalse(fact_applies({'applies_to': {'excluded_measure_codes': ['A41', 'A42']}}, measure))
        self.assertFalse(fact_applies({'applies_to': {'excluded_measure_codes': ['A41/A42']}}, measure))
        self.assertFalse(fact_applies({'applies_to': {'excluded_measure_ids': ['combined']}}, measure))






if __name__ == '__main__':
    unittest.main()
