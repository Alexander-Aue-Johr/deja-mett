"""Reverse indexes must follow current evidence, never retained cache content."""
import copy
import unittest
from unittest.mock import patch
from pathlib import Path

from tools.catalog_projection import (annotation_owner_index,
                                      project_annotation_owners,
                                      validate_annotation_owners)


def sample():
    return {
        'annotations': [{'id': key} for key in ['title', 'code', 'summary', 'payment',
                        'req', 'fact', 'exception', 'context', 'rule', 'scope',
                        'class', 'class-evidence', 'relation', 'animal', 'assertion', 'parent']],
        'measures': [
            {'id': 'm1', 'code': 'A1', 'title': 'First', 'requirement_ids': ['r1'],
             'title_source_refs': ['title'], 'code_source_refs': ['code'],
             'summary_source_refs': ['summary'],
             'payments': [{'id': 'p1', 'label': 'Rate', 'source_refs': ['payment']}],
             'animal_types': ['sheep'], 'animal_source_refs': {'sheep': ['animal']},
             'classifications': [{'scheme': 'jrc', 'class_ids': ['jrc:X'],
                                  'source_refs': ['class'], 'evidence_by_class': [
                                      {'class_id': 'jrc:X', 'source_refs': ['class-evidence']}]}]},
            {'id': 'm2', 'code': 'B2', 'title': 'Second', 'requirement_ids': ['r1']},
            {'id': 'm3', 'code': 'C3', 'title': 'Unlinked', 'requirement_ids': []}],
        'requirements': [{'id': 'r1', 'text': 'Source paragraph', 'source_refs': ['req'],
                          'structured': {'facts': [
                              {'id': 'f1', 'subject': {'label': 'Fine evidence'},
                               'evidence': {'source_refs': ['fact'], 'context_source_refs': ['context'],
                                            'parent_source_refs': ['parent']},
                               'applies_to': {'measure_codes': ['A1']},
                               'exceptions': [{'evidence': {'source_refs': ['exception']}}]},
                              {'id': 'f2', 'subject': {'label': 'Fallback'}}],
                                         'rules': [{'id': 'rule1', 'kind': 'require',
                                                    'body': {'op': 'fact', 'fact_id': 'f1'},
                                                    'evidence': {'source_refs': ['rule']}}]}}],
        'requirement_applicability': {'assignments': [
            {'requirement_id': 'r1', 'measure_ids': ['m1'], 'scope': 'common', 'source_refs': ['scope']}]},
        'relations': [{'id': 'rel1', 'from': 'm1', 'to': 'm2', 'source_refs': ['relation']}],
        'classification_assertions': {'assertions': [
            {'id': 'a1', 'scheme': 'jrc', 'class_id': 'jrc:X', 'requirement_id': 'r1',
             'fact_id': 'f1', 'measure_ids': ['m1', 'm2', 'm3'], 'source_refs': ['assertion']}]},
    }


class AnnotationProjectionTests(unittest.TestCase):
    def test_canonical_owner_cache_is_rejected_instead_of_silently_ignored(self):
        from tools.build_catalog import load_catalogue

        def read(path):
            if path.name == 'metadata.json':
                return {}
            if path.name == 'annotations.json':
                return [{'id': 'a', 'owners': []}]
            return []

        with patch('tools.build_catalog.read_json', side_effect=read):
            with self.assertRaisesRegex(ValueError, 'generated reverse index'):
                load_catalogue(Path('unused-fixture-directory'))

    def test_pure_deterministic_and_replaces_stale_cache(self):
        data = sample()
        data['annotations'][0]['owners'] = [{'measure_id': 'invented'}]
        original = copy.deepcopy(data)
        expected = annotation_owner_index(data)
        self.assertEqual(data, original)
        self.assertEqual(expected, annotation_owner_index(data))
        project_annotation_owners(data)
        self.assertEqual(validate_annotation_owners(data), [])
        project_annotation_owners(data)
        self.assertEqual(expected, {a['id']: a['owners'] for a in data['annotations']})

    def test_reverse_targets_for_authored_fields(self):
        owners = annotation_owner_index(sample())
        for aid, field in [('title', 'title'), ('code', 'code'), ('summary', 'summary'),
                           ('payment', 'p1'), ('scope', 'scope:r1'), ('animal', 'animal-sheep'),
                           ('class', 'classification-jrc'), ('class-evidence', 'classification-jrc:X')]:
            self.assertEqual([(o['measure_id'], o['field_id']) for o in owners[aid]], [('m1', field)])
        self.assertEqual({o['measure_id'] for o in owners['relation']}, {'m1', 'm2'})
        for aid in ['fact', 'context', 'exception']:
            self.assertEqual([(o['measure_id'], o['field_id']) for o in owners[aid]], [('m1', 'f1')])
        self.assertEqual(owners['parent'], [])
        self.assertEqual({o['measure_id'] for o in owners['req']}, {'m1', 'm2'})

    def test_no_silent_fact_or_assertion_scope_widening(self):
        owners = annotation_owner_index(sample())
        self.assertEqual({o['measure_id'] for o in owners['rule']}, {'m1'})
        self.assertEqual({o['measure_id'] for o in owners['assertion']}, {'m1'})
        self.assertFalse(any(o['measure_id'] == 'm3' for entries in owners.values() for o in entries))

    def test_fact_and_assertion_scope_honor_measure_ids(self):
        data = sample()
        fact = data['requirements'][0]['structured']['facts'][0]
        fact['applies_to'] = {'measure_ids': ['m2'], 'excluded_measure_ids': ['m1']}
        owners = annotation_owner_index(data)
        self.assertEqual({o['measure_id'] for o in owners['fact']}, {'m2'})
        self.assertEqual({o['measure_id'] for o in owners['assertion']}, {'m2'})
        self.assertEqual({o['measure_id'] for o in owners['rule']}, {'m2'})

    def test_removing_reference_removes_reverse_link(self):
        data = sample()
        project_annotation_owners(data)
        data['measures'][0]['title_source_refs'] = []
        self.assertTrue(validate_annotation_owners(data))
        project_annotation_owners(data)
        self.assertEqual(next(a['owners'] for a in data['annotations'] if a['id'] == 'title'), [])
        self.assertEqual(validate_annotation_owners(data), [])

    def test_histories_and_retired_records_do_not_create_owners(self):
        data = sample()
        data['requirements'][0]['source_revisions'] = [{'source_refs': ['parent']}]
        data['requirements'][0]['structured']['fact_history'] = [{'original_fact': {'evidence': {'source_refs': ['parent']}}}]
        data['requirements'].append({'id': 'retired', 'lifecycle': {'status': 'superseded'}, 'source_refs': ['parent']})
        data['measures'][0]['requirement_ids'].append('retired')
        self.assertEqual(annotation_owner_index(data)['parent'], [])

    def test_duplicate_refs_and_self_relation_have_one_owner(self):
        data = sample()
        data['measures'][0]['title_source_refs'] = ['title', 'title']
        data['relations'][0]['to'] = 'm1'
        owners = annotation_owner_index(data)
        self.assertEqual(len(owners['title']), 1)
        self.assertEqual(len(owners['relation']), 1)


if __name__ == '__main__':
    unittest.main()
