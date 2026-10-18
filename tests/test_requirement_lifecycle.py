import copy
import unittest
from tools.validate_requirement_lifecycle import validate_requirement_lifecycle
from tools.validate_applicability import validate_applicability


def fixture():
    life = {'status': 'superseded', 'replaced_by': ['current'], 'reason': 'Identische Quelle, vollständig transkribierter Nachfolger.', 'method': 'source_reconciliation_v6', 'reviewed_at': '2026-10-08', 'evidence_source_refs': ['line'], 'affected_measure_ids': ['m']}
    return {'release_version': '6.0.0', 'requirements': [
        {'id': 'old', 'source_refs': ['line'], 'lifecycle': life},
        {'id': 'current', 'source_refs': ['line']}],
        'measures': [{'id': 'm', 'requirement_ids': ['current']}],
        'annotations': [{'id': 'line', 'owners': [{'measure_id': 'm', 'field_id': 'current'}]}], 'relations': [],
        'requirement_applicability': {'schema_version': '1.0', 'status': 'complete', 'groups': [], 'assignments': [
            {'requirement_id': 'old', 'measure_ids': ['m'], 'scope': 'common', 'source_refs': ['line'], 'lifecycle': copy.deepcopy(life)},
            {'requirement_id': 'current', 'measure_ids': ['m'], 'scope': 'common', 'source_refs': ['line'], 'reason': 'Quelle', 'method': 'source_review'}]}}


class RequirementLifecycleTest(unittest.TestCase):
    def test_valid_retirement_keeps_history_and_exactly_one_scope(self):
        data = fixture()
        self.assertEqual(validate_requirement_lifecycle(data), [])
        self.assertEqual(validate_applicability(data), [])

    def test_active_link_to_retired_requirement_is_rejected(self):
        data = fixture(); data['measures'][0]['requirement_ids'].append('old')
        self.assertTrue(any('active measure links superseded' in e for e in validate_requirement_lifecycle(data)))

    def test_missing_replacement_for_actual_measure_is_rejected(self):
        data = fixture(); data['measures'][0]['requirement_ids'] = []
        self.assertTrue(any('no scoped replacement' in e for e in validate_requirement_lifecycle(data)))

    def test_missing_target_or_replacement_cycle_is_rejected(self):
        data = fixture(); data['requirements'][0]['lifecycle']['replaced_by'] = ['missing']
        self.assertTrue(any('invalid replacement' in e for e in validate_requirement_lifecycle(data)))
        data = fixture(); data['requirements'][1]['lifecycle'] = copy.deepcopy(data['requirements'][0]['lifecycle'])
        data['requirements'][1]['lifecycle']['replaced_by'] = ['old']
        self.assertTrue(any('replacement cycle' in e for e in validate_requirement_lifecycle(data)))

    def test_retired_pdf_owners_do_not_stay_active(self):
        data = fixture(); data['annotations'][0]['owners'].append({'measure_id': 'm', 'field_id': 'old'})
        self.assertTrue(any('retired field remains' in e for e in validate_requirement_lifecycle(data)))

    def test_archived_scope_must_not_be_applied_to_active_requirement(self):
        data = fixture(); data['requirement_applicability']['assignments'][1]['lifecycle'] = {'status': 'superseded', 'reason': 'wrong'}
        self.assertTrue(any('archived scope must refer' in e for e in validate_applicability(data)))

    def test_v6_requires_complete_scope_model(self):
        data = fixture(); del data['requirement_applicability']
        self.assertTrue(validate_applicability(data))

    def test_distinct_fact_review_and_funding_period_are_not_retirements(self):
        data = fixture(); data['requirements'][1]['review'] = {'status': 'unreviewed'}
        data['measures'][0]['period_id'] = 'p2007'
        self.assertEqual(validate_requirement_lifecycle(data), [])


if __name__ == '__main__':
    unittest.main()
