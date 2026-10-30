"""Metric denominator, holdout isolation, and reference identities."""
from types import SimpleNamespace
import unittest

from tools.evaluate_classification_candidates import resolve_case_queries, retrieval_metrics, validate_cases


class EvaluationTests(unittest.TestCase):
    def test_macro_recall_distinguishes_alternatives_from_any_hit(self):
        rows = [
            {'acceptable_class_ids': ['jrc:A', 'jrc:B'], 'primary_reference_verified': True,
             'methods': {'lexical': {'class_ids': ['jrc:A']}}},
            {'acceptable_class_ids': ['jrc:C'], 'primary_reference_verified': True,
             'methods': {'lexical': {'class_ids': ['jrc:C']}}},
        ]
        metric = retrieval_metrics(rows, 'lexical')
        self.assertEqual(metric['eligible_cases'], 2)
        self.assertEqual(metric['macro_recall_at_5'], 0.75)
        self.assertEqual(metric['hit_rate_at_5'], 1.0)

    def test_negative_and_unverified_primary_references_are_not_recall_cases(self):
        rows = [
            {'acceptable_class_ids': [], 'primary_reference_verified': True, 'methods': {}},
            {'acceptable_class_ids': ['jrc:A'], 'primary_reference_verified': False, 'methods': {}},
        ]
        metric = retrieval_metrics(rows, 'embedding')
        self.assertEqual(metric['eligible_cases'], 0)
        self.assertIsNone(metric['macro_recall_at_10'])

    def test_same_query_in_two_systems_must_remain_in_same_split(self):
        case = {'id': 'one', 'split': 'development', 'system': 'jrc',
                'query': {'fact_id': 'f1'}, 'acceptable_class_ids': ['jrc:A']}
        other = {**case, 'id': 'two', 'system': 'capri', 'acceptable_class_ids': ['capri:A']}
        known = {('jrc', 'jrc:A'), ('capri', 'capri:A')}
        validate_cases({'cases': [case, other]}, known)
        data = SimpleNamespace(queries=lambda identifier: [{'query_id': 'req/f1'}])
        resolve_case_queries(data, [case, other])
        other['split'] = 'holdout'
        with self.assertRaisesRegex(ValueError, 'Entwicklung und Holdout'):
            resolve_case_queries(data, [case, other])

    def test_requirement_and_fact_alias_cannot_cross_split(self):
        cases = [
            {'id': 'one', 'split': 'development', 'query': {'requirement_id': 'req-a'}},
            {'id': 'two', 'split': 'holdout', 'query': {'fact_id': 'fact-a'}},
        ]
        data = SimpleNamespace(queries=lambda identifier: [{'query_id': 'req-a/fact-a'}])
        with self.assertRaisesRegex(ValueError, 'Entwicklung und Holdout'):
            resolve_case_queries(data, cases)

    def test_qualified_local_ids_in_different_requirements_are_different_queries(self):
        cases = [
            {'id': 'one', 'split': 'development', 'query': {'requirement_id': 'req-a', 'fact_id': 'local'}},
            {'id': 'two', 'split': 'holdout', 'query': {'requirement_id': 'req-b', 'fact_id': 'local'}},
        ]
        data = SimpleNamespace(queries=lambda identifier: [{'query_id': identifier}])
        resolved = resolve_case_queries(data, cases)
        self.assertNotEqual(resolved['one']['query_id'], resolved['two']['query_id'])

    def test_primary_verification_requires_explicit_flag_and_evidence(self):
        case = {'id': 'one', 'split': 'development', 'system': 'jrc',
                'query': {'fact_id': 'f1'}, 'acceptable_class_ids': ['jrc:A']}
        validate_cases({'cases': [case]}, {('jrc', 'jrc:A')})
        case['primary_reference_verified'] = True
        with self.assertRaisesRegex(ValueError, 'benötigt Dateien und SHA-256'):
            validate_cases({'cases': [case]}, {('jrc', 'jrc:A')})

    def test_unknown_reference_class_and_overlapping_contrasts_are_rejected(self):
        case = {'id': 'one', 'split': 'development', 'system': 'jrc',
                'query': {'fact_id': 'f1'}, 'acceptable_class_ids': ['jrc:A']}
        with self.assertRaisesRegex(ValueError, 'unbekannte Klassenidentität'):
            validate_cases({'cases': [case]}, {('capri', 'jrc:A')})
        conflict = {**case, 'contrast_class_ids': ['jrc:A']}
        with self.assertRaisesRegex(ValueError, 'widersprüchliche'):
            validate_cases({'cases': [conflict]}, {('jrc', 'jrc:A')})


if __name__ == '__main__':
    unittest.main()
