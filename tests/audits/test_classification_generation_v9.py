"""Focused opt-in generator regressions; no production-data mutations."""
import copy
import hashlib
import inspect
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from tools.enrich_classifications_v8 import (
    REQUIREMENTS_V7_SHA256, build_extensions, category_fact_matches,
    csp_classification, fact_indexable, fact_species, fact_terms,
    typed_fact_species,
)


ROOT = Path(__file__).resolve().parents[2]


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
    def test_v8_resolver_remains_the_default_at_every_entry_point(self):
        for function in [build_extensions, fact_terms, category_fact_matches, csp_classification]:
            self.assertIs(inspect.signature(function).parameters['species_resolver'].default,
                          fact_species, function.__name__)
        self.assertEqual(REQUIREMENTS_V7_SHA256,
                         inspect.signature(build_extensions).parameters['expected_requirements_sha256'].default)
        fact = grazing_fact(animal_types=['goat'])
        self.assertEqual([], fact_species(fact, {}), 'The frozen V8 resolver is unchanged.')
        self.assertNotIn('species', fact_terms(fact, {}, {}))
        self.assertEqual(['goat'], typed_fact_species(fact, {}))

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

    def fixture(self, root):
        data = root / 'data'
        (data / 'measures').mkdir(parents=True)
        (root / 'docs/sources').mkdir(parents=True)
        shutil.copyfile(ROOT / 'docs/sources/jrc_csp.json', root / 'docs/sources/jrc_csp.json')
        fact = grazing_fact(animal_types=['goat'], extraction={'method': 'pattern'})
        requirement = {'id': 'qa-requirement', 'text': 'Hüteschafhaltung ist möglich.',
                       'source_refs': ['qa-source'], 'constraints': [],
                       'structured': {'facts': [fact], 'rules': []}}
        measure = {'id': 'qa-measure', 'code': 'QA1', 'title': 'Quellengebundene QA-Maßnahme',
                   'classifications': [], 'payments': [], 'title_source_refs': ['qa-source'],
                   'requirement_ids': ['qa-requirement']}
        tables = {
            'requirements.json': [requirement],
            'vocabularies.json': {'jrc': [], 'capri': []},
            'annotations.json': [{'id': 'qa-source', 'doc': 'qa-doc', 'page': 1},
                                 {'id': 'old-source', 'historical_only': True}],
            'requirement_applicability.json': {'assignments': [
                {'requirement_id': 'qa-requirement', 'measure_ids': ['qa-measure'], 'scope': 'direct'}]},
            'measures/qa-measure.json': measure,
        }
        for name, value in tables.items():
            (data / name).write_text(json.dumps(value, ensure_ascii=False) + '\n', encoding='utf-8')
        return hashlib.sha256((data / 'requirements.json').read_bytes()).hexdigest()

    def test_full_build_is_opt_in_and_accepts_only_the_explicitly_reviewed_sha(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            sha = self.fixture(root)
            with self.assertRaisesRegex(ValueError, 'V7 requirements changed'):
                build_extensions(root)
            with self.assertRaisesRegex(ValueError, 'explicitly reviewed SHA256'):
                build_extensions(root, expected_requirements_sha256='0' * 64)
            legacy = build_extensions(root, expected_requirements_sha256=sha)
            explicit_legacy = build_extensions(root, expected_requirements_sha256=sha,
                                                species_resolver=fact_species,
                                                reviewed_fact_ids=frozenset(), csp_additions={})
            self.assertEqual(legacy, explicit_legacy)
            self.assertEqual([], legacy[1][0]['classifications'][-1]['class_ids'])
            typed_unreviewed = build_extensions(root, expected_requirements_sha256=sha,
                                                species_resolver=typed_fact_species)
            self.assertEqual([], typed_unreviewed[1][0]['classifications'][-1]['class_ids'])
            enriched = build_extensions(root, expected_requirements_sha256=sha,
                                         species_resolver=typed_fact_species,
                                         reviewed_fact_ids={'qa-graze'})
            self.assertEqual(['jrc-csp:SHGT'], enriched[1][0]['classifications'][-1]['class_ids'])
            source_assertions = [a for a in enriched[2]['assertions'] if a.get('fact_id') == 'qa-graze']
            self.assertEqual(1, len(source_assertions))
            self.assertEqual([{'id': 'species:goat', 'label': 'Ziegen'}],
                             source_assertions[0]['facet_terms']['species'])
            self.assertEqual(sha, enriched[3]['requirements_sha256'])
            self.assertEqual(sha, hashlib.sha256((root / 'data/requirements.json').read_bytes()).hexdigest())

    def test_reviewed_category_additions_use_real_active_sources_without_inventing_obligations(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            sha = self.fixture(root)
            additions = {'qa-measure': [
                {'code': 'HORT', 'source_refs': ['qa-source'], 'reason': 'Explicit reviewed horticultural variant.'},
                {'code': 'OANI', 'source_refs': ['qa-source'], 'reason': 'Explicit camelid variant.', 'species': ['camel']},
                {'code': 'OLIV', 'source_refs': ['old-source'], 'reason': 'Inactive evidence is not used.'},
                {'code': 'VINE', 'source_refs': ['missing-source'], 'reason': 'Unknown evidence is not used.'},
            ]}
            original = copy.deepcopy(additions)
            _, measures, model, _ = build_extensions(root, expected_requirements_sha256=sha,
                                                      csp_additions=additions)
            classification = measures[0]['classifications'][-1]
            self.assertEqual(['jrc-csp:HORT', 'jrc-csp:OANI'], classification['class_ids'])
            camel = next(a for a in model['assertions'] if a['class_id'] == 'jrc-csp:OANI')
            self.assertEqual([{'id': 'species:camelid', 'label': 'Kamelartige'}], camel['facet_terms']['species'])
            self.assertNotIn('fact_id', camel)
            self.assertNotIn('modality', camel)
            self.assertEqual(original, additions)

    def test_reviewed_additions_reject_unknown_codes_or_cross_category_species(self):
        measure = {'id': 'qa-measure'}
        for entry in [
            {'code': 'invented', 'source_refs': ['qa'], 'reason': 'Invalid'},
            {'code': 'SHGT', 'source_refs': ['qa'], 'reason': 'Invalid', 'species': ['duck']},
        ]:
            with self.assertRaises(ValueError):
                csp_classification(measure, {}, {}, {'qa': {'id': 'qa'}},
                                   csp_additions={'qa-measure': [entry]})


if __name__ == '__main__':
    unittest.main()
