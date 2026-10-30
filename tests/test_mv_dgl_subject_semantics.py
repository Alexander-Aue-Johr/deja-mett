"""Regression checks for source-bound MV actions and shared rule ownership."""

import json
import os
from pathlib import Path
import unittest

from tools.classification_rules import fact_terms
from tools.validate_applicability import validate_applicability
from tools.validate_subject_model import validate_subject_model


ROOT = Path(os.environ.get('DEJAMETT_TEST_ROOT', str(Path(__file__).resolve().parents[1])))


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


class MVDGLSubjectSemantics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.requirements = [r for r in read_json(ROOT / 'data/requirements.json')
                            if r['id'].startswith('req-mv-dgl-')]
        cls.requirement_by_id = {r['id']: r for r in cls.requirements}
        cls.facts = {f['id']: (r, f) for r in cls.requirements
                     for f in r['structured']['facts']}
        cls.vocabularies = read_json(ROOT / 'data/vocabularies.json')
        cls.applicability = read_json(ROOT / 'data/requirement_applicability.json')

    def action_terms(self, fact_id):
        requirement, fact = self.facts[fact_id]
        return {term['id'] for term in fact_terms(fact, requirement, self.vocabularies).get('action', [])}

    def test_no_exchange_does_not_forbid_grassland_preservation(self):
        fact_id = 'fact-mv-dgl-flaechentausch-2026-no-exchange'
        _, fact = self.facts[fact_id]
        self.assertEqual(fact['modality'], 'prohibition')
        self.assertIn('Austausch', fact['subject']['label'])
        self.assertEqual(self.action_terms(fact_id), set())

    def test_tolerating_interventions_is_not_an_active_management_action(self):
        facts = [f for _, f in self.facts.values() if 'dulden' in f['subject']['label']]
        self.assertGreaterEqual(len(facts), 10)
        for fact in facts:
            with self.subTest(fact=fact['id']):
                self.assertEqual(fact['modality'], 'obligation')
                self.assertEqual(self.action_terms(fact['id']), set())
                self.assertTrue(fact['evidence']['source_refs'])

    def test_unmown_refuge_share_is_not_a_required_mown_share(self):
        for fact_id in [
            'fact-mv-dgl-6-2-5-2026-refuge',
            'fact-mv-dgl-6-4-6-2026-refuge',
            'fact-mv-dgl-6-5-5-2026-refuge',
            'fact-mv-dgl-6-6-inherits-6-5-5-2026-refuge',
        ]:
            with self.subTest(fact=fact_id):
                _, fact = self.facts[fact_id]
                self.assertEqual((fact['operator'], fact['value'], fact['unit']), ('gte', 20, 'percent'))
                self.assertIn('Ungemähte', fact['subject']['label'])
                self.assertEqual(self.action_terms(fact_id), set())
                self.assertEqual(fact['subject']['normalized']['property'], 'share')
                self.assertTrue(fact['exceptions'])

    def test_pressure_limits_and_fences_do_not_become_machine_or_grassland_preservation(self):
        for fact_id in [
            'fact-mv-dgl-6-4-2-2026-avoid-damage',
            'fact-mv-dgl-6-5-6-2026-avoid-damage',
            'fact-mv-dgl-6-6-inherits-6-5-6-2026-avoid-damage',
            'fact-mv-dgl-praedatorenzuschlag-2026-exclosure',
            'fact-mv-dgl-praedatorenzuschlag-2026-nest-fence',
        ]:
            with self.subTest(fact=fact_id):
                self.assertEqual(self.action_terms(fact_id), set())
        _, existing = self.facts['fact-mv-dgl-6-2-4-1-2026-existing']
        self.assertEqual(existing['modality'], 'permission')
        self.assertNotEqual(existing['subject']['normalized'].get('object'), 'permanent_grassland')
        _, strip = self.facts['fact-mv-dgl-6-2-5-2026-refuge-next-year']
        self.assertEqual((strip['modality'], strip['subject']['normalized']['object']), ('permission', 'grass_strip'))

    def test_common_rules_remain_shared_without_creating_parent_inheritance(self):
        assignments = {a['requirement_id']: a for a in self.applicability['assignments']
                       if a['requirement_id'].startswith('req-mv-dgl-')}
        expected_measures = {f'mv-2023-dgl-6-{n}-2026' for n in range(2, 9)}
        for tag in ['rechtsrahmen', 'abzuege', 'laufzeit', 'tagebuecher', 'zahlungsnachweise']:
            with self.subTest(requirement=tag):
                assignment = assignments[f'req-mv-dgl-{tag}-2026']
                self.assertEqual(assignment['scope'], 'common')
                self.assertEqual(set(assignment['measure_ids']), expected_measures)
                self.assertTrue(assignment['source_refs'])
                self.assertNotIn('parent_measure_id', assignment)
        for key, assignment in assignments.items():
            if key.startswith('req-mv-dgl-6-6-inherits-'):
                self.assertEqual(assignment['scope'], 'direct')
                self.assertEqual(assignment['measure_ids'], ['mv-2023-dgl-6-6-2026'])

    def test_mv_subject_models_and_applicability_validate(self):
        measures = [read_json(p) for p in (ROOT / 'data/measures').glob('mv-2023-dgl-6-*-2026.json')]
        assignments = [a for a in self.applicability['assignments']
                       if a['requirement_id'].startswith('req-mv-dgl-')]
        group_ids = {a.get('group_id') for a in assignments}
        data = {
            'release_version': '10.0.0',
            'requirements': self.requirements,
            'measures': measures,
            'annotations': [a for a in read_json(ROOT / 'data/annotations.json')
                            if a['id'].startswith('a-mv-')],
            'relations': [],
            'vocabularies': self.vocabularies,
            'requirement_applicability': {
                **self.applicability,
                'groups': [g for g in self.applicability['groups'] if g['id'] in group_ids],
                'assignments': assignments,
            },
        }
        self.assertEqual(validate_subject_model(data), [])
        self.assertEqual(validate_applicability(data), [])


if __name__ == '__main__':
    unittest.main()
