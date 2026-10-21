"""Statement-bound retrieval keeps meaning, evidence and review independent."""
import copy
import unittest

from tools.fact_search import build_fact_search_index, project_fact_search, validate_fact_search_index


def fact(fid, *, action='fertilise', kind='action', **fields):
    return {'id': fid, 'kind': kind,
            'subject': {'id': fid + '-subject', 'label': 'Düngen',
                        'normalized': {'version': '2', 'status': 'decomposed',
                                       'mapping_status': 'mapped', 'topic': 'fertilisation',
                                       'action': action}}, **fields}


def requirement(rid, facts, rules=None, **fields):
    return {'id': rid, 'structured': {'facts': facts, 'rules': rules or []}, **fields}


def ref(fid):
    return {'op': 'fact', 'fact_id': fid}


class FactSearchIndexTests(unittest.TestCase):
    def test_identity_is_requirement_and_fact_not_measure_fanout(self):
        data = {'requirements': [requirement('r1', [fact('f')]), requirement('r2', [fact('f')])],
                'measures': [{'id': 'm1', 'requirement_ids': ['r1']},
                             {'id': 'm2', 'requirement_ids': ['r1', 'r2']}]}
        before = copy.deepcopy(data)
        index = build_fact_search_index(data)
        self.assertEqual([(r['requirement_id'], r['fact_id']) for r in index['facts']],
                         [('r1', 'f'), ('r2', 'f')])
        self.assertEqual(index['coverage']['facts'], 2)
        self.assertEqual(data, before, 'A projection must never rewrite authored evidence.')

    def test_reviewed_bundle_is_bound_to_its_requirement(self):
        pattern = fact('shared', extraction={'method': 'pattern'})
        data = {'requirements': [requirement('r1', [copy.deepcopy(pattern)]),
                                 requirement('r2', [copy.deepcopy(pattern)])],
                'classification_assertions': {'reviewed_fact_bundles': [
                    {'requirement_id': 'r1', 'fact_ids': ['shared']}]}}
        first, second = build_fact_search_index(data)['facts']
        self.assertTrue(first['indexable'])
        self.assertFalse(second['indexable'])
        self.assertEqual(second['reason_code'], 'unreviewed_pattern')
        self.assertEqual(second['mapping_status'], 'mapped')
        self.assertNotIn('human_review', first)

    def test_known_interpretation_error_cannot_be_reapproved_by_a_bundle(self):
        fid = 'fact-e581647f7d494dd6'
        data = {'requirements': [requirement('r', [fact(fid)], review={'status': 'reviewed_structured'})],
                'classification_assertions': {'reviewed_fact_bundles': [
                    {'requirement_id': 'r', 'fact_ids': [fid]}]}}
        row = build_fact_search_index(data)['facts'][0]
        self.assertFalse(row['indexable'])
        self.assertEqual(row['reason_code'], 'excluded_interpretation')
        self.assertIn('Voraussetzung', row['reason'])

    def test_temporal_edges_are_explicit_and_may_target_a_quantity(self):
        data = {'requirements': [requirement('r', [fact('a'), fact('unrelated'),
            fact('q', kind='quantity'),
            fact('t', kind='date', temporal={'event': 'Erster Schnitt', 'related_action_ids': ['a', 'q']})])]}
        index = build_fact_search_index(data)
        self.assertEqual({(r['target_fact_id'], r['relation']) for r in index['links']},
                         {('a', 'time_constrains_action'), ('q', 'time_constrains_fact')})
        rows = {r['fact_id']: r for r in index['facts']}
        self.assertEqual(rows['unrelated']['related_fact_ids'], [])
        self.assertEqual(rows['t']['events'], ['first_mowing'])
        self.assertNotIn('temporal', rows['t'])
        self.assertNotIn('value', rows['q'])

    def test_dangling_temporal_reference_is_rejected_even_in_rebuilt_index(self):
        data = {'requirements': [requirement('r', [fact('t', kind='date',
                                  temporal={'related_action_ids': ['missing']})])]}
        project_fact_search(data)
        self.assertTrue(any('same requirement' in message for message in validate_fact_search_index(data)))

    def test_rule_positions_keep_alternatives_conditions_exceptions_and_negation(self):
        rules = [
            {'id': 'choice', 'kind': 'any', 'args': [ref('a'), ref('b')]},
            {'id': 'conditional', 'kind': 'if', 'condition': ref('c'), 'then': ref('a')},
            {'id': 'except', 'kind': 'unless', 'body': ref('a'),
             'exception': {'op': 'not', 'arg': ref('c')}},
        ]
        rows = {r['fact_id']: r for r in build_fact_search_index(
            {'requirements': [requirement('r', [fact('a'), fact('b'), fact('c')], rules)]})['facts']}
        self.assertTrue(rows['a']['rule_positions'][0]['alternative'])
        self.assertEqual(rows['a']['rule_positions'][0]['path'], '/structured/rules/0/args/0')
        self.assertEqual(rows['c']['rule_positions'][0]['branch'], 'condition')
        self.assertEqual(rows['c']['rule_positions'][1]['branch'], 'exception')
        self.assertTrue(rows['c']['rule_positions'][1]['negated'])

    def test_inline_exception_keeps_material_binding_and_authoritative_source(self):
        main = fact('f', exceptions=[{'id': 'local-lime', 'label': 'Kalkung',
            'concept': {'role': 'action', 'id': 'lime'}, 'applies_to': ['mineral'],
            'evidence': {'source_refs': ['liming-source']}}], exception_status='documented')
        main['subject']['items'] = [{'id': 'mineral', 'label': 'Mineraldünger'},
                                    {'id': 'organic', 'label': 'Organischer Dünger'}]
        row = build_fact_search_index({'requirements': [requirement('r', [main])]})['exceptions'][0]
        self.assertEqual(row['applies_to'], ['mineral'])
        self.assertEqual(row['source_refs'], ['liming-source'])
        self.assertEqual(row['concept'], {'role': 'action', 'id': 'lime'})
        self.assertEqual(row['id'], 'local-lime')

    def test_rule_exception_only_attaches_to_explicit_body_not_siblings(self):
        rule = {'id': 'r-exception', 'kind': 'unless', 'body': ref('target'), 'exception': ref('lime')}
        data = {'requirements': [requirement('r', [fact('target'), fact('sibling'),
                                                   fact('lime', action='lime')], [rule])]}
        rows = build_fact_search_index(data)['exceptions']
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['fact_id'], 'target')
        self.assertEqual(rows[0]['concept'], {'role': 'action', 'id': 'lime'})
        self.assertTrue(rows[0]['conditional'])
        self.assertEqual(rows[0]['condition_fact_ids'], ['lime'])

    def test_author_linked_inline_and_rule_are_one_exception(self):
        main = fact('target', exceptions=[{'id': 'lime-clause', 'label': 'Kalkung',
            'concept': {'role': 'action', 'id': 'lime'}, 'applies_to': ['target-subject'],
            'rule_ids': ['unless'], 'condition_fact_ids': ['approval'],
            'evidence': {'source_refs': ['clause-source']}}])
        rule = {'id': 'unless', 'kind': 'unless', 'body': ref('target'), 'exception': ref('lime')}
        rows = build_fact_search_index({'requirements': [requirement('r',
            [main, fact('approval', kind='category'), fact('lime', action='lime')], [rule])]})['exceptions']
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['origin'], 'inline')
        self.assertEqual(rows[0]['id'], 'lime-clause')
        self.assertEqual(rows[0]['condition_fact_ids'], ['approval', 'lime'])

    def test_absent_exception_is_not_reviewed_none_and_empty_requirements_are_counted(self):
        data = {'requirements': [requirement('with', [fact('unknown'),
                    fact('checked', exception_status='reviewed_none'),
                    fact('exception', exception_status='documented')]),
                requirement('empty', [], review={'status': 'reviewed_no_fact'}),
                requirement('superseded', [fact('old')], lifecycle={'status': 'superseded'})]}
        coverage = build_fact_search_index(data)['coverage']
        self.assertEqual(coverage['exception_review'], {'documented': 1, 'reviewed_none': 1, 'unreviewed': 1})
        self.assertEqual(coverage['requirements_without_facts'], 1)
        self.assertEqual(coverage['requirements_without_facts_review'], {'reviewed_no_fact': 1})
        self.assertEqual(coverage['facts'], 3)

    def test_stale_or_widened_projection_is_rejected(self):
        data = {'requirements': [requirement('r', [fact('f')])]}
        project_fact_search(data)
        self.assertEqual(validate_fact_search_index(data), [])
        data['fact_search_index']['facts'][0]['related_fact_ids'].append('invented')
        self.assertTrue(validate_fact_search_index(data))


if __name__ == '__main__':
    unittest.main()
