import copy
import unittest

from tools.validate_current_data import validate_current_data


def fixture():
    return {'requirements': [{'id': 'r', 'text': 'Historische Verpflichtung aus 2007.',
                              'review': {'status': 'reviewed_structured', 'reviewed_at': '2020-01-01'},
                              'source_fidelity': {'status': 'source_transcription'},
                              'structured': {'facts': [{'id': 'f'}]}}],
            'annotations': [{'id': 'a', 'doc': 'old-pdf', 'page': 1, 'boxes': [[0, 0, 1, 1]],
                             'quote': 'Originalwortlaut', 'text_runs': [{'text': 'Text', 'box': [0, 0, 1, 1]}]}],
            'measures': [{'id': 'm', 'period_id': 'p2007', 'edition': 'Richtlinie 2007'}],
            'documents': [{'id': 'old-pdf', 'original_filename': '2007.pdf', 'audit': {'reviewed_at': '2020-01-01'}}],
            'requirement_applicability': {'groups': [], 'assignments': []}}


class CurrentDataValidation(unittest.TestCase):
    def test_funding_history_and_current_review_evidence_are_domain_data(self):
        data = fixture()
        before = copy.deepcopy(data)
        self.assertEqual(validate_current_data(data), [])
        self.assertEqual(data, before)

    def test_retired_editorial_records_are_rejected(self):
        data = fixture()
        data['requirements'][0]['lifecycle'] = {'status': 'superseded'}
        data['requirement_applicability']['assignments'].append({'lifecycle': {'status': 'superseded'}})
        self.assertEqual(len(validate_current_data(data)), 2)

    def test_snapshots_are_rejected_even_when_empty(self):
        cases = [('annotations', 'original_boxes'), ('annotations', 'historical_owners'),
                 ('requirements', 'source_revisions'), ('requirements', 'source_fragments'),
                 ('measures', 'payment_revisions'), ('documents', 'audit_history')]
        for table, field in cases:
            with self.subTest(table=table, field=field):
                data = fixture()
                data[table][0][field] = []
                self.assertTrue(validate_current_data(data))
        data = fixture()
        data['requirements'][0]['structured']['fact_history'] = []
        self.assertTrue(validate_current_data(data))


if __name__ == '__main__':
    unittest.main()
