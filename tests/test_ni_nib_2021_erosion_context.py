"""Keep technical erosion definitions separate from historical aid eligibility."""
from pathlib import Path
import hashlib
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]
DOC = 'doc-supp-ni-lbeg-geoberichte19-2020'
WATER = 'req-ni-nib-2021-bs7-water-method-'
WIND = 'req-ni-nib-2021-bs8-wind-method-'


def load(name):
    return json.loads((ROOT / 'data' / (name + '.json')).read_text(encoding='utf-8'))


class ErosionContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reqs = {r['id']: r for r in load('requirements')}
        cls.contexts = {i: r for i, r in cls.reqs.items() if i.startswith((WATER, WIND))}
        cls.facts = {f['id']: f for r in cls.contexts.values() for f in r['structured']['facts']}
        cls.annotations = {a['id']: a for a in load('annotations')}
        cls.assignments = load('requirement_applicability')['assignments']

    def test_document_version_is_not_the_directive_version(self):
        doc = next(d for d in load('documents') if d['id'] == DOC)
        self.assertEqual(doc['source_version_date'], '2021-03-04')
        self.assertEqual(doc['original_filename'], 'GB_19_Text_2020_web.pdf')
        self.assertEqual(doc['page_count'], 386)
        self.assertEqual(len(doc['pages']), 386)
        self.assertEqual(doc['sha256'], '02b7e9d9ec0501e8732ff322e4be1c9759c31c7b8b76cda9ff1e777dcc5006d8')
        self.assertEqual(hashlib.sha256((ROOT / 'web' / doc['url']).read_bytes()).hexdigest(), doc['sha256'])
        main = next(d for d in load('documents') if d['id'] == 'doc-ni-nib-aum-2014-fassung-2021')
        self.assertEqual(main['legal_metadata']['version_date'], '2021-03-01')
        self.assertEqual(next(s['pages'] for s in main['sections'] if s['label'] == 'Nichtamtliches Anlagenverzeichnis'), [81, 81])
        self.assertEqual(next(s['pages'] for s in main['sections'] if s['label'] == 'NG'), [70, 81])

    def test_contexts_have_exact_targets_and_no_operational_rules(self):
        self.assertEqual(len(self.contexts), 8)
        for ident, req in self.contexts.items():
            with self.subTest(requirement=ident):
                self.assertEqual(req['role'], 'source_context')
                self.assertEqual(req['constraints'], [])
                self.assertEqual(req['structured']['rules'], [])
                self.assertTrue(all(f['modality'] == 'definition' for f in req['structured']['facts']))
                expected = 'ni-2014-nib-aum-bs7-1-2021' if ident.startswith(WATER) else 'ni-2014-nib-aum-bs8-2021'
                targets = {m for a in self.assignments if a['requirement_id'] == ident for m in a['measure_ids']}
                self.assertEqual(targets, {expected})

    def test_water_boundaries_keep_upper_exclusion_and_annual_basis(self):
        prefix = 'fact-ni-nib-2021-bs7-water-method-classes-class-'
        for level, lower, upper in [(3, 10, 15), (4, 15, 30), (5, 30, 55), (6, 55, None)]:
            low = self.facts[prefix + str(level) + '-lower']
            self.assertEqual((low['operator'], low['value'], low['unit']), ('gte', lower, 't/ha'))
            self.assertEqual(low['temporal']['period'], {'value': 1, 'unit': 'year'})
            if upper is None:
                self.assertNotIn(prefix + str(level) + '-upper', self.facts)
            else:
                high = self.facts[prefix + str(level) + '-upper']
                self.assertEqual((high['operator'], high['value']), ('lt', upper))
        self.assertEqual(self.facts['fact-ni-nib-2021-bs7-water-method-classes-formula']['value'], 'Enatwa = R * K * S * 2')

    def test_technical_sixth_water_class_does_not_rewrite_the_aid_clause(self):
        original = self.reqs['req-ni-nib-2021-bs7-80-2']
        self.assertIn('Enat', original['text'])
        self.assertIn('3', original['text'])
        self.assertNotIn('Enatwa 6', original['text'])
        self.assertNotIn('55', original['text'])
        self.assertNotEqual(original.get('role'), 'source_context')
        technical = self.reqs[WATER + 'classes']
        self.assertIn('nicht nachgewiesen', technical['structured']['coverage_note'])

    def test_wind_matrix_and_obstacle_reference_are_only_definitions(self):
        prefix = 'fact-ni-nib-2021-bs8-wind-method-'
        self.assertEqual(self.facts[prefix + 'classes-egwp-4']['value'], [4, 3, 2, 1, 0])
        self.assertEqual(self.facts[prefix + 'classes-egwp-5']['value'], [5, 4, 3, 2, 1])
        self.assertEqual(self.facts[prefix + 'obstacle-context-protection-formula']['value'], 'S = h * 25')
        self.assertEqual(self.reqs[WIND + 'obstacle-context']['structured']['rules'], [])
        for assertion in load('classification_assertions')['assertions']:
            self.assertFalse(any(ref in self.annotations and self.annotations[ref]['doc'] == DOC
                                 for ref in assertion.get('source_refs', [])))

    def test_method_facts_resolve_to_actual_pages_and_exact_spans(self):
        allowed = {38, 42, 43, 276, 277, 278, 282, 283, 291}
        for req in self.contexts.values():
            for fact in req['structured']['facts']:
                evidence = fact['evidence']
                span = evidence['source_span']
                self.assertEqual(req['text'][span['start']:span['end']], evidence['quote'])
                self.assertTrue(evidence['source_refs'])
                for ref in evidence['source_refs']:
                    annotation = self.annotations[ref]
                    self.assertEqual(annotation['doc'], DOC)
                    self.assertIn(annotation['page'], allowed)
                    self.assertTrue(annotation['boxes'])


if __name__ == '__main__':
    unittest.main()
