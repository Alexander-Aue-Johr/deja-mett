"""Reverse indexes must follow current evidence, never retained cache content."""
import copy
import json
import unittest
from unittest.mock import patch
from pathlib import Path

from tools.catalog_projection import (annotation_owner_index,
                                      project_annotation_owners,
                                      validate_annotation_owners,
                                      current_catalog_stats,
                                      project_catalog_stats)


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


class CurrentStatisticsTests(unittest.TestCase):
    def test_current_counts_follow_sources_scopes_and_authored_memberships(self):
        data = {
            'stats': {'annotations': 999, 'classification_measure_links': 999,
                      'normalized_subject_facts': 3432, 'subject_model_statuses': {'grouped': 7}},
            'annotations': [
                {'id': 'a1', 'boxes': [[0, 0, 1, 1], [0, 1, 1, 2]]},
                {'id': 'a2', 'boxes': [[2, 0, 3, 1]]},
                {'id': 'retired', 'lifecycle': {'status': 'superseded'}, 'boxes': [[4, 0, 5, 1], [4, 1, 5, 2]]}],
            'requirements': [{'id': 'r1'}, {'id': 'r2'}, {'id': 'old', 'lifecycle': {'status': 'superseded'}}],
            # These are the already generated compatibility classifications:
            # m2 inherits a supported CSP class; m3 has only an open candidate.
            'measures': [
                {'id': 'm1', 'requirement_ids': ['r1', 'old'],
                 'classifications': [{'scheme': 'jrc_csp', 'class_ids': ['jrc-csp:GRAS']}]},
                {'id': 'm2', 'requirement_ids': ['r1'],
                 'classifications': [{'scheme': 'jrc_csp', 'class_ids': ['jrc-csp:GRAS']}]},
                {'id': 'm3', 'requirement_ids': ['r2'],
                 'classifications': [{'scheme': 'jrc_csp', 'class_ids': []}]}],
            'requirement_applicability': {
                'groups': [{'id': 'g1'}, {'id': 'old-group', 'lifecycle': {'status': 'superseded'}}],
                'assignments': [
                    {'requirement_id': 'r1', 'measure_ids': ['m1'], 'scope': 'direct'},
                    {'requirement_id': 'r1', 'measure_ids': ['m2'], 'scope': 'parent'},
                    {'requirement_id': 'r2', 'measure_ids': ['m3'], 'scope': 'common'},
                    {'requirement_id': 'old', 'measure_ids': ['m1'], 'scope': 'direct', 'lifecycle': {'status': 'superseded'}}]},
            'classification_assertions': {'assertions': [
                {'id': 'c1', 'scheme': 'jrc_csp', 'requirement_id': 'r1', 'fact_id': 'f1',
                 'facet_fact_ids': ['companion'], 'measure_ids': ['m1']},
                {'id': 'c2', 'scheme': 'jrc', 'requirement_id': 'r1', 'fact_id': 'f1', 'measure_ids': ['m1']},
                {'id': 'c3', 'scheme': 'eurostat_animals', 'class_id': None, 'measure_ids': ['m3']}]},
            'classification_context_index': {'by_measure': {
                'm1': {'c1': {}, 'c2': {}}, 'm2': {'c1': {}, 'c2': {}}, 'm3': {'c3': {}}}},
            'relations': [{'id': 'rel1'}, {'id': 'rel2'}],
        }
        original = copy.deepcopy(data)
        current = current_catalog_stats(data)
        self.assertEqual(data, original, 'Counting is pure; canonical references are untouched')
        self.assertEqual(3, current['annotations'])
        self.assertEqual(2, current['active_annotations'])
        self.assertEqual(5, current['annotation_text_boxes'])
        self.assertEqual(3, current['active_annotation_text_boxes'])
        self.assertEqual(2, current['relations'])
        self.assertEqual(3, current['measure_requirement_links'])
        self.assertEqual({'common': 1, 'direct': 1, 'parent': 1}, current['requirement_links_by_scope'])
        self.assertEqual(1, current['applicability_groups'])
        self.assertEqual(3, current['applicability_assignments'])
        self.assertEqual({'eurostat_animals': 1, 'jrc': 1, 'jrc_csp': 1}, current['classification_assertions_by_scheme'])
        self.assertEqual(3, current['classification_assertions'])
        self.assertEqual(2, current['fact_bound_classification_assertions'])
        self.assertEqual(1, current['classification_source_facts'], 'The shared principal fact counts once; companion facts are not principal sources')
        self.assertEqual(3, current['classification_measure_links'], 'Three authored memberships, not five inherited index entries')
        self.assertEqual(2, current['measures_with_classification_evidence'], 'Only authored targets enter this authored-evidence statistic')
        self.assertEqual((2, 1), (current['jrc_csp_assigned_measures'], current['jrc_csp_unresolved_measures']))
        project_catalog_stats(data)
        self.assertEqual(3, data['stats']['annotations'])
        self.assertEqual(0, data['stats']['normalized_subject_facts'], 'Stale authored counts cannot survive a rebuild')
        self.assertEqual({}, data['stats']['subject_model_statuses'])

        data['annotations'].append({'id': 'a3', 'boxes': [[8, 0, 9, 1]]})
        data['measures'][0]['requirement_ids'].append('r2')
        data['requirement_applicability']['assignments'][2].update(measure_ids=['m1', 'm3'], scope='direct')
        data['classification_assertions']['assertions'].append({
            'id': 'c4', 'scheme': 'jrc_csp', 'requirement_id': 'r2', 'fact_id': 'f1', 'measure_ids': ['m1', 'm3']})
        data['measures'][2]['classifications'][0]['class_ids'] = ['jrc-csp:GRAS']
        project_catalog_stats(data)
        self.assertEqual(4, data['stats']['annotations'])
        self.assertEqual(4, data['stats']['active_annotation_text_boxes'])
        self.assertEqual(4, data['stats']['measure_requirement_links'])
        self.assertEqual({'direct': 3, 'parent': 1}, data['stats']['requirement_links_by_scope'])
        self.assertEqual(4, data['stats']['classification_assertions'])
        self.assertEqual(2, data['stats']['classification_source_facts'], 'Fact identity includes its original requirement')
        self.assertEqual(5, data['stats']['classification_measure_links'])
        self.assertEqual((3, 0), (data['stats']['jrc_csp_assigned_measures'], data['stats']['jrc_csp_unresolved_measures']))
        self.assertEqual({}, data['stats']['subject_model_statuses'])

    def test_derived_current_statistics_have_no_second_canonical_copy(self):
        metadata = json.loads((Path(__file__).resolve().parents[1] / 'data/metadata.json').read_text(encoding='utf-8'))
        self.assertFalse(set(current_catalog_stats({})) & metadata['stats'].keys())
        self.assertIn('v10_reviewed_requirements', metadata['stats'])

    def test_new_state_refreshes_totals_without_counting_retired_facts(self):
        data = {'stats': {'measure_records': 458, 'structured_facts': 3480},
                'measures': [{'id': 'old', 'region': 'BY', 'status': 'recorded'},
                             {'id': 'new', 'region': 'BW', 'status': 'recorded'},
                             {'id': 'pending', 'status': 'placeholder'}],
                'requirements': [
                    {'id': 'own', 'review': {'status': 'reviewed_structured'},
                     'structured': {'facts': [{'id': 'f', 'subject': {'label': 'Düngung',
                         'normalized': {'topic': 'fertilisation', 'status': 'decomposed'}}}],
                                    'rules': [{'id': 'rule'}]}},
                    {'id': 'context', 'role': 'source_context'},
                    {'id': 'retired', 'lifecycle': {'status': 'superseded'},
                     'structured': {'facts': [{'id': 'old-fact'}]}}]}
        project_catalog_stats(data)
        stats = data['stats']
        self.assertEqual((3, 2), (stats['measure_records'], stats['live_records']))
        self.assertEqual((3, 2), (stats['unique_requirements'], stats['active_requirements']))
        self.assertEqual((1, 1), (stats['structured_facts'], stats['structured_rules']))
        self.assertEqual((1, 1), (stats['source_context_records'], stats['substantive_requirement_records']))
        self.assertEqual(1, stats['normalized_subject_facts'])
        self.assertEqual({'decomposed': 1}, stats['subject_model_statuses'])


if __name__ == '__main__':
    unittest.main()
