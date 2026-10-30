"""Retrieval contracts independent of the authored classifications."""
from copy import deepcopy
import io
import json
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import tempfile
import unittest

try:
    import numpy as np
except ImportError:
    np = None

from tools.classification_candidates import CandidateSearch, main, overview, tokens


def class_row(system, identifier, text):
    return {'scheme': system, 'class_id': identifier, 'code': identifier.split(':')[-1],
            'label': text, 'definition': text, 'definition_status': 'stored_definition',
            'search_text': text}


def query(text='Düngung verboten außer Festmist', *, modality='prohibition'):
    return {'query_id': 'req-1/fact-1', 'requirement_id': 'req-1', 'fact_id': 'fact-1',
            'search_text': text, 'origin': {'kind': 'fixture'},
            'context': {'selected_fact': {'id': 'fact-1', 'modality': modality},
                        'requirement': {'id': 'req-1', 'text': text}},
            'existing_assignments': [], 'review_questions': ['Welche Modalität ist belegt?']}


class CandidateSearchTests(unittest.TestCase):
    @unittest.skipIf(np is None, 'NumPy optional embedding dependency unavailable')
    def test_hybrid_alternates_rankings_preserving_scores_and_origins(self):
        class EncoderDouble:
            metadata = {'test_only': True}

            def encode(self, texts, role):
                return np.array([[1.0, 0.0] for _ in texts], dtype=np.float32)

        rows = [class_row('jrc', 'jrc:A', 'Organic manure'),
                class_row('jrc', 'jrc:B', 'Festmist'),
                class_row('jrc', 'jrc:C', 'Slurry')]
        vectors = np.array([[1, 0], [0, 1], [.6, .8]], dtype=np.float32)
        search = CandidateSearch(rows, backend='hybrid', encoder=EncoderDouble(), vectors=vectors)
        hits = search.search([query('Festmist')], systems=['jrc'], top_k=3)[0]['systems'][0]['candidates']
        self.assertEqual([row['class_id'] for row in hits], ['jrc:A', 'jrc:B', 'jrc:C'])
        self.assertEqual([row['score'] for row in hits], [1.0, 0.0, 0.6])
        self.assertEqual(hits[1]['retrieval_origin']['selected_by'], 'lexical')
        self.assertEqual(hits[1]['retrieval_origin']['component_ranks'], {'embedding': 3, 'lexical': 1})
        self.assertEqual(hits[1]['score_type'], 'cosine_similarity')
        self.assertEqual(len({row['class_id'] for row in hits}), 3)

    def test_each_system_has_its_own_quota_and_qualified_identity(self):
        rows = [class_row('jrc', 'jrc:F1', 'Festmist Festmist Düngung'),
                class_row('capri', 'capri:activity:COW', 'Festmist'),
                class_row('capri', 'capri:output:COW', 'Festmist')]
        result = CandidateSearch(rows).search([query()], systems=['jrc', 'capri'], top_k=1)[0]
        self.assertEqual([r['system'] for r in result['systems']], ['capri', 'jrc'])
        self.assertTrue(all(r['candidate_count'] == 1 for r in result['systems']))
        self.assertEqual(result['systems'][0]['candidates'][0]['class_id'], 'capri:activity:COW')

    def test_identical_scores_sort_by_stable_id_even_after_corpus_reordering(self):
        rows = [class_row('jrc', 'jrc:B', 'Festmist'), class_row('jrc', 'jrc:A', 'Festmist')]
        first = CandidateSearch(rows).search([query()], systems=['jrc'])[0]
        second = CandidateSearch(rows[::-1]).search([query()], systems=['jrc'])[0]
        self.assertEqual(first, second)
        self.assertEqual(first['systems'][0]['candidates'][0]['class_id'], 'jrc:A')

    def test_existing_assignments_are_context_and_do_not_insert_hits(self):
        rows = [class_row('jrc', 'jrc:M', 'Festmist'), class_row('jrc', 'jrc:T', 'Tierhaltung')]
        original = query()
        assigned = deepcopy(original)
        assigned['existing_assignments'] = [
            {'assertion': {'fact_id': 'fact-1', 'scheme': 'jrc', 'class_id': 'jrc:T',
                           'rationale': 'Expected class Tierhaltung'}},
        ]
        results = CandidateSearch(rows).search([original, assigned], systems=['jrc'])
        self.assertEqual(results[0]['systems'], results[1]['systems'])
        self.assertEqual(results[1]['systems'][0]['candidates'][0]['class_id'], 'jrc:M')
        self.assertEqual(results[1]['existing_assignments'], assigned['existing_assignments'])

    def test_same_requirement_does_not_imply_assignment_to_selected_fact(self):
        selected = query()
        selected['existing_assignments'] = [
            {'assertion': {'fact_id': 'another-fact', 'scheme': 'jrc', 'class_id': 'jrc:M'}},
        ]
        row = CandidateSearch([class_row('jrc', 'jrc:M', 'Festmist')]).search(
            [selected], systems=['jrc'])[0]['systems'][0]['candidates'][0]
        self.assertEqual(row['assignment_status'], 'new_candidate_for_query')

    def test_retrieved_existing_assignment_is_marked_without_changing_rank(self):
        selected = query()
        selected['existing_assignments'] = [
            {'assertion': {'fact_id': 'fact-1', 'scheme': 'jrc', 'class_id': 'jrc:M'}},
        ]
        group = CandidateSearch([class_row('jrc', 'jrc:M', 'Festmist')]).search(
            [selected], systems=['jrc'])[0]['systems'][0]
        self.assertEqual(group['new_candidate_ids'], [])
        self.assertEqual(group['candidates'][0]['rank'], 1)
        self.assertFalse(group['candidates'][0]['retrieval_origin']['supplemental_context'])

    def test_modality_is_preserved_without_candidate_suppression(self):
        search = CandidateSearch([class_row('jrc', 'jrc:M', 'Festmist')])
        queries = [query('Festmist', modality=m) for m in ('obligation', 'permission', 'exception')]
        originals = deepcopy(queries)
        packets = search.search(queries, systems=['jrc'])
        self.assertEqual(queries, originals)
        self.assertEqual([p['context']['selected_fact']['modality'] for p in packets],
                         ['obligation', 'permission', 'exception'])
        self.assertTrue(all(p['systems'][0]['candidate_count'] == 1 for p in packets))
        self.assertTrue(all(p['decision'] is None for p in packets))

    def test_no_shared_terms_returns_no_forced_candidate(self):
        packet = CandidateSearch([class_row('jrc', 'jrc:M', 'Festmist')]).search(
            [query('Kontrollvertrag rechtswirksam abschließen')], systems=['jrc'])[0]
        self.assertEqual(packet['systems'][0]['status'], 'no_candidates_retrieved')
        self.assertIn('no_suitable_class', [row['id'] for row in packet['decision_options']])

    def test_explicit_cutoff_can_reject_all_candidates(self):
        packet = CandidateSearch([class_row('jrc', 'jrc:M', 'Festmist')]).search(
            [query()], systems=['jrc'], min_score=100)[0]
        self.assertEqual(packet['systems'][0]['candidates'], [])

    def test_invalid_identity_and_parameters_fail_closed(self):
        row = class_row('jrc', 'jrc:M', 'Festmist')
        with self.assertRaisesRegex(ValueError, 'Doppelte'):
            CandidateSearch([row, row])
        search = CandidateSearch([row])
        for parameters in ({'top_k': 0}, {'systems': ['unknown']}, {'min_score': float('nan')}):
            with self.assertRaises(ValueError):
                search.search([query()], **parameters)

    def test_lexical_output_is_reproducible_and_exposes_matching_terms(self):
        search = CandidateSearch([class_row('jrc', 'jrc:M', 'FESTMIST Düngung')])
        one = search.search([query()], systems=['jrc'])
        two = search.search([query()], systems=['jrc'])
        self.assertEqual(json.dumps(one, ensure_ascii=False), json.dumps(two, ensure_ascii=False))
        self.assertEqual(one[0]['systems'][0]['candidates'][0]['retrieval_origin']['matched_tokens'],
                         ['düngung', 'festmist'])
        self.assertEqual(tokens('ÄPFEL ß __'), ['äpfel', 'ss'])

    def test_missing_model_has_nonzero_exit_and_no_success_json(self):
        with tempfile.TemporaryDirectory() as folder:
            stdout, stderr = io.StringIO(), io.StringIO()
            with redirect_stdout(stdout), redirect_stderr(stderr), self.assertRaises(SystemExit) as raised:
                main(['prepare-model', '--model-dir', str(Path(folder) / 'missing')])
        self.assertEqual(raised.exception.code, 2)
        self.assertEqual(stdout.getvalue(), '')
        self.assertIn('--download', stderr.getvalue())


if __name__ == '__main__':
    unittest.main()
