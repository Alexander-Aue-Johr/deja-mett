"""Cross-record invariants for explicit scope assignments and immediate parents."""
import copy
import unittest
from tools.validate_applicability import validate_applicability


def fixture():
    return {
        'release_version': '5.0.0',
        'measures': [{'id': 'child', 'requirement_ids': ['r']}, {'id': 'parent', 'requirement_ids': ['r']}],
        'requirements': [{'id': 'r'}],
        'annotations': [{'id': 'a'}],
        'relations': [{'from': 'child', 'to': 'parent', 'type': 'requires', 'status': 'documented'}],
        'requirement_applicability': {
            'schema_version': '1.0', 'status': 'complete',
            'groups': [{'id': 'g', 'kind': 'measure_parent', 'label': 'Basismaßnahme', 'parent_measure_id': 'parent', 'source_refs': ['a']}],
            'assignments': [
                {'requirement_id': 'r', 'measure_ids': ['child'], 'scope': 'parent', 'group_id': 'g', 'source_refs': ['a'], 'reason': 'Explizit vorausgesetzte Basismaßnahme.', 'method': 'source_review'},
                {'requirement_id': 'r', 'measure_ids': ['parent'], 'scope': 'direct', 'source_refs': ['a'], 'reason': 'Eigene Bedingung der Basismaßnahme.', 'method': 'source_review'},
            ],
        },
    }


class ApplicabilityV5Tests(unittest.TestCase):
    def test_source_grounded_parent_and_own_assignment_are_valid(self):
        self.assertEqual(validate_applicability(fixture()), [])

    def test_plain_combinability_cannot_prove_inheritance(self):
        data = fixture()
        data['relations'][0]['type'] = 'combinable'
        self.assertTrue(any('directed base relation' in e for e in validate_applicability(data)))

    def test_self_parent_and_parent_without_requirement_are_rejected(self):
        data = fixture()
        data['requirement_applicability']['groups'][0]['parent_measure_id'] = 'child'
        self.assertTrue(any('invalid immediate parent' in e for e in validate_applicability(data)))
        data = fixture()
        data['measures'][1]['requirement_ids'] = []
        self.assertTrue(any('parent does not contain' in e for e in validate_applicability(data)))

    def test_each_actual_measure_requirement_link_needs_exactly_one_scope(self):
        data = fixture()
        data['requirement_applicability']['assignments'].pop()
        self.assertTrue(any('unassigned requirement links' in e for e in validate_applicability(data)))
        data = fixture()
        data['requirement_applicability']['assignments'].append(copy.deepcopy(data['requirement_applicability']['assignments'][0]))
        self.assertTrue(any('multiple conflicting scopes' in e for e in validate_applicability(data)))

    def test_retired_source_geometry_is_not_scope_evidence(self):
        data = fixture()
        data['annotations'][0]['historical_only'] = True
        self.assertTrue(any('historical-only evidence' in e for e in validate_applicability(data)))

    def test_v5_cannot_publish_an_incomplete_scope_model(self):
        data = fixture()
        del data['requirement_applicability']
        self.assertTrue(validate_applicability(data))
        data = fixture()
        data['requirement_applicability']['status'] = 'draft'
        self.assertTrue(validate_applicability(data))


if __name__ == '__main__':
    unittest.main()
