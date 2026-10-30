"""Review decisions survive retrieval changes, never changes of their evidence."""
from copy import deepcopy
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from tools.candidate_review_queue import (
    CurrentContext, STATES, decide, list_pairs,
    open_store, pair_id, sync_pairs, validate_store_path,
)


def query():
    return {
        'query_id': 'req/fact', 'requirement_id': 'req', 'fact_id': 'fact',
        'search_text': 'Festmist ist erlaubt', 'existing_assignments': [],
        'context': {
            'requirement': {'id': 'req', 'text': 'Festmist ist erlaubt.'},
            'selected_fact': {'id': 'fact', 'modality': 'permission'},
            'measures': [{'id': 'measure', 'title': 'Variant A'}],
            'applicability': {'assignments': [{'scope': 'direct', 'measure_ids': ['measure']}]},
            'sources': {'anchors': [{'annotation': {'id': 'a1', 'quote': 'Festmist ist erlaubt.'}}],
                        'documents': [{'id': 'doc', 'provenance': {'sha256': 'old'},
                                       'availability': {'path': '/machine/a.pdf'}}]},
        },
    }


def candidate():
    return {'scheme': 'jrc', 'class_id': 'jrc:F421', 'definition': 'Solid manure application',
            'version': '2024', 'search_text': 'Solid manure', 'rank': 4, 'score': 5.0,
            'retrieval_origin': {'method': 'lexical'}, 'assignment_status': 'new_candidate_for_query'}


def packet(q, c):
    return {**q, 'systems': [{'candidates': [c]}]}


class Data:
    def __init__(self):
        self.q, self.c = query(), candidate()

    def classes(self):
        return [{key: value for key, value in self.c.items() if key not in
                 ('rank', 'score', 'retrieval_origin', 'assignment_status')}]

    def queries(self, identifier):
        if self.q is None:
            raise ValueError('Unknown requirement/fact ID: ' + identifier)
        return [self.q]


class ReviewQueueTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'reviews.sqlite3'
        self.data = Data()
        self.identifier = pair_id('req/fact', 'jrc', 'jrc:F421')
        self.sync()

    def sync(self):
        with open_store(self.path, write=True) as connection:
            sync_pairs(connection, [packet(self.data.q, self.data.c)], {'name': 'fixture'})

    def rows(self, states=STATES):
        before = self.path.read_bytes()
        with open_store(self.path) as connection:
            result = list_pairs(connection, CurrentContext(self.data), states)
        self.assertEqual(self.path.read_bytes(), before)
        return result

    def decide(self, verdict='rejected', expected=None):
        expected = expected or self.rows()[0]['current_review_fingerprint']
        with open_store(self.path, write=True) as connection:
            decide(connection, CurrentContext(self.data), self.identifier, expected,
                   verdict, 'Source does not require this practice.', ['a1, page 1'],
                   'test-reviewer', 'llm')

    def test_sync_is_idempotent_and_rejection_stays_hidden_from_pending(self):
        self.assertEqual(self.rows()[0]['state'], 'open')
        self.decide()
        self.sync()
        self.assertEqual(len(self.rows()), 1)
        self.assertEqual(self.rows()[0]['state'], 'rejected')
        with open_store(self.path) as connection:
            self.assertEqual(list_pairs(connection, CurrentContext(self.data)), [])

    def test_rank_score_backend_changes_do_not_reset_a_semantic_decision(self):
        self.decide()
        self.data.c.update(rank=1, score=0.99, retrieval_origin={'method': 'embedding'})
        self.sync()
        self.assertEqual(self.rows()[0]['state'], 'rejected')

    def test_changed_text_reopens_even_without_running_search_again(self):
        self.decide()
        self.data.q['context']['requirement']['text'] = 'Festmist ist vorgeschrieben.'
        row = self.rows()[0]
        self.assertEqual(row['state'], 'stale')
        self.assertTrue(row['context_changed_since_sync'])
        self.sync()
        self.assertEqual(self.rows()[0]['state'], 'stale')

    def test_modality_scope_source_class_and_variant_changes_invalidate(self):
        self.decide()
        original = deepcopy(self.data)
        mutations = [
            lambda d: d.q['context']['selected_fact'].update(modality='obligation'),
            lambda d: d.q['context']['applicability']['assignments'][0].update(scope='common'),
            lambda d: d.q['context']['sources']['anchors'][0]['annotation'].update(quote='Changed evidence'),
            lambda d: d.q['context']['sources']['documents'][0]['provenance'].update(sha256='new'),
            lambda d: d.c.update(definition='Different class definition'),
            lambda d: d.c.update(version='2025'),
            lambda d: d.q['context']['measures'][0].update(title='Variant B'),
        ]
        for mutate in mutations:
            self.data = deepcopy(original)
            mutate(self.data)
            self.assertEqual(self.rows()[0]['state'], 'stale')

    def test_machine_path_and_optional_pdf_reading_do_not_invalidate(self):
        self.decide()
        self.data.q['context']['sources']['documents'][0]['availability'] = {'path': '/other/location'}
        self.data.q['context']['sources']['anchors'][0]['pdf_context'] = {'status': 'extracted'}
        self.assertEqual(self.rows()[0]['state'], 'rejected')

    def test_supported_missing_becomes_recorded_and_returns_if_assertion_removed(self):
        self.decide('supported')
        self.assertEqual(self.rows()[0]['state'], 'supported_missing')
        self.data.q['existing_assignments'] = [{'assertion': {
            'scheme': 'jrc', 'class_id': 'jrc:F421', 'requirement_id': 'req',
            'fact_id': 'fact', 'status': 'proposed',
        }}]
        self.assertEqual(self.rows()[0]['state'], 'recorded')
        self.data.q['existing_assignments'].clear()
        self.assertEqual(self.rows()[0]['state'], 'supported_missing')

    def test_existing_link_does_not_hide_stale_decision(self):
        self.decide('supported')
        self.data.q['existing_assignments'] = [{'assertion': {
            'scheme': 'jrc', 'class_id': 'jrc:F421', 'requirement_id': 'req',
            'fact_id': 'fact', 'status': 'proposed',
        }}]
        self.data.q['context']['requirement']['text'] += ' A new restriction.'
        self.assertEqual(self.rows()[0]['state'], 'stale')

    def test_rejection_is_local_to_the_exact_pair(self):
        self.decide()
        other = deepcopy(self.data.q)
        other.update(query_id='req2/fact', requirement_id='req2')
        with open_store(self.path, write=True) as connection:
            sync_pairs(connection, [packet(other, self.data.c)], {'name': 'fixture'})
            self.assertEqual(connection.execute('SELECT COUNT(*) FROM entries').fetchone()[0], 2)
            self.assertEqual(connection.execute('SELECT COUNT(*) FROM decisions').fetchone()[0], 1)

    def test_disappeared_or_split_identity_is_not_silently_migrated(self):
        self.decide()
        self.data.q = None
        self.assertEqual(self.rows()[0]['state'], 'unavailable')

    def test_disappeared_class_is_visible(self):
        self.data.c['class_id'] = 'jrc:replacement'
        self.assertEqual(self.rows()[0]['state'], 'unavailable')

    def test_stale_submission_fails_without_overwriting_history(self):
        old = self.rows()[0]['current_review_fingerprint']
        self.data.q['context']['requirement']['text'] += ' Changed.'
        with self.assertRaisesRegex(ValueError, 'context changed'):
            self.decide(expected=old)
        with open_store(self.path) as connection:
            self.assertEqual(connection.execute('SELECT COUNT(*) FROM decisions').fetchone()[0], 0)

    def test_decisions_are_append_only_and_keep_provenance(self):
        self.decide()
        self.decide('supported')
        self.assertEqual(self.rows()[0]['state'], 'supported_missing')
        with open_store(self.path) as connection:
            decisions = connection.execute('SELECT * FROM decisions ORDER BY id').fetchall()
        self.assertEqual([d['verdict'] for d in decisions], ['rejected', 'supported'])
        self.assertEqual(decisions[0]['reviewer_kind'], 'llm')
        self.assertEqual(json.loads(decisions[0]['evidence_json']), ['a1, page 1'])

    def test_old_decision_keeps_its_original_context_after_a_change(self):
        self.decide()
        self.data.q['context']['requirement']['text'] = 'A different requirement.'
        self.sync()
        with open_store(self.path) as connection:
            stored = connection.execute('SELECT review_context_json FROM decisions').fetchone()[0]
        self.assertEqual(json.loads(stored)['context']['requirement']['text'], 'Festmist ist erlaubt.')
        self.assertEqual(self.rows()[0]['state'], 'stale')

    def test_search_coverage_records_top_k_without_claiming_completeness(self):
        with open_store(self.path, write=True) as connection:
            sync_pairs(connection, [packet(self.data.q, self.data.c)], {},
                       {'top_k': 20, 'systems': ['jrc'], 'query_fingerprints': {'req/fact': 'hash'}})
        with open_store(self.path) as connection:
            coverage = json.loads(connection.execute('SELECT details_json FROM searches').fetchone()[0])
        self.assertEqual(coverage['top_k'], 20)

    def test_claims_require_reason_evidence_and_explicit_reviewer(self):
        expected = self.rows()[0]['current_review_fingerprint']
        for reason, evidence, reviewer, kind in [('', ['a1'], 'x', 'llm'),
                                                ('because', [], 'x', 'llm'),
                                                ('because', ['a1'], '', 'llm'),
                                                ('because', ['a1'], 'x', 'unspecified')]:
            with self.subTest(reason=reason, evidence=evidence, reviewer=reviewer, kind=kind):
                with open_store(self.path, write=True) as connection:
                    with self.assertRaises(ValueError):
                        decide(connection, CurrentContext(self.data), self.identifier,
                               expected, 'supported', reason, evidence, reviewer, kind)

    def test_changed_search_text_is_reported_without_invalidating_same_semantics(self):
        self.decide()
        self.data.q['search_text'] += ' extra retrieval wording'
        row = self.rows()[0]
        self.assertTrue(row['search_changed_since_sync'])
        self.assertEqual(row['state'], 'rejected')

    def test_transaction_rolls_back_a_partial_sync_on_invalid_identity(self):
        bad = deepcopy(self.data.q)
        bad['requirement_id'] = None
        with self.assertRaises(ValueError):
            with open_store(self.path, write=True) as connection:
                sync_pairs(connection, [packet(self.data.q, self.data.c), packet(bad, self.data.c)], {})
        self.assertEqual(len(self.rows()), 1)

    def test_review_store_cannot_overwrite_canonical_or_source_files(self):
        root = Path(self.temp.name)
        for relative in ['data/requirements.json', 'sources/pdf/original.pdf', 'tools/module.py']:
            with self.assertRaises(ValueError):
                validate_store_path(root, root / relative)
        self.assertEqual(validate_store_path(root, root / 'var/reviews.sqlite3'), root / 'var/reviews.sqlite3')

    def test_unrelated_database_is_not_reinitialised(self):
        other = self.path.parent / 'other.sqlite3'
        connection = sqlite3.connect(other)
        try:
            connection.execute('CREATE TABLE unrelated(value TEXT)')
            connection.commit()
        finally:
            connection.close()
        before = other.read_bytes()
        with self.assertRaises(ValueError):
            with open_store(other, write=True):
                pass
        self.assertEqual(other.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
