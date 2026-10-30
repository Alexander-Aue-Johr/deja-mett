"""Roundtrip safety for SCE packets and durable decision archives."""
from copy import deepcopy
import unittest
from unittest.mock import Mock

import test_candidate_review_queue as fixtures
from test_candidate_review_queue import packet
from tools import candidate_review_queue as queue
from tools.candidate_review_exchange import (
    archive_rows, batch, import_reviews, restore_archive, review_rows,
)


class ExchangeTests(fixtures.ReviewQueueTests):
    def export(self):
        with queue.open_store(self.path) as connection:
            return list(review_rows(connection, queue.CurrentContext(self.data)))

    def apply(self, rows):
        with queue.open_store(self.path, write=True) as connection:
            return import_reviews(connection, queue.CurrentContext(self.data), rows)

    def reviewed(self):
        rows = self.export()
        rows[0]['review'].update(verdict='rejected', reason='Not required', evidence=['a1'], reviewer='pro')
        return rows

    def test_import_roundtrip_and_retry(self):
        rows = self.reviewed()
        self.assertEqual(rows[0]['requirement_text'], self.data.q['context']['requirement']['text'])
        self.assertEqual(self.apply(rows), 1)
        self.assertEqual(self.apply(rows), 0)
        self.assertEqual(self.rows()[0]['state'], 'rejected')

    def test_stale_and_tampered_packets_rejected(self):
        rows = self.reviewed()
        altered = deepcopy(rows)
        altered[0]['review_context']['context']['requirement']['text'] = 'Fake'
        with self.assertRaises(ValueError):
            self.apply(altered)
        self.data.q['context']['requirement']['text'] = 'Changed'
        with self.assertRaises(ValueError):
            self.apply(rows)
        self.assertIsNone(self.rows()[0]['decision'])

    def test_newer_decision_protected(self):
        rows = self.reviewed()
        self.decide('unclear')
        with self.assertRaises(ValueError):
            self.apply(rows)
        self.assertEqual(self.rows()[0]['decision']['verdict'], 'unclear')

    def test_invalid_packet_is_atomic(self):
        rows = self.reviewed()
        invalid = deepcopy(rows[0])
        invalid['pair_id'] = 'missing'
        with self.assertRaises(ValueError):
            self.apply(rows + [invalid])
        self.assertIsNone(self.rows()[0]['decision'])

    def test_archive_restores_history_without_canonical_data(self):
        self.decide('unclear')
        self.decide('supported')
        with queue.open_store(self.path) as connection:
            archive = list(archive_rows(connection))
        destination = self.path.with_name('restored.sqlite3')
        with queue.open_store(destination, write=True) as connection:
            self.assertEqual(restore_archive(connection, archive), 2)
        with queue.open_store(destination, write=True) as connection:
            self.assertEqual(restore_archive(connection, archive), 0)
            self.assertEqual(queue.latest_decision(connection, self.identifier)['verdict'], 'supported')

    def test_batch_resumes_and_refreshes_changed_context(self):
        self.data.data = {'requirements': [{'id': 'req'}]}
        search = Mock()
        search.classes = self.data.classes()
        search.metadata = {'name': 'fixture'}
        search.search.side_effect = lambda queries, **kwargs: [packet(queries[0], self.data.c)]
        with queue.open_store(self.path, write=True) as connection:
            self.assertEqual(batch(connection, self.data, search, ['jrc'], 20)['searched'], 1)
            self.assertEqual(batch(connection, self.data, search, ['jrc'], 20)['unchanged'], 1)
            self.data.q['context']['requirement']['text'] = 'Changed'
            self.assertEqual(batch(connection, self.data, search, ['jrc'], 20)['searched'], 1)
        self.assertEqual(search.search.call_count, 2)

    def test_archive_cannot_append_old_history_to_live_decisions(self):
        self.decide('unclear')
        with queue.open_store(self.path) as connection:
            archive = list(archive_rows(connection))
        archive[0]['event']['reason'] = 'Another history'
        archive[0]['event_hash'] = queue.fingerprint(archive[0]['event'])
        with self.assertRaises(ValueError):
            with queue.open_store(self.path, write=True) as connection:
                restore_archive(connection, archive)
        self.assertEqual(self.rows()[0]['decision']['reason'], 'Source does not require this practice.')

    def test_batch_committed_progress_survives_interruption(self):
        self.data.data = {'requirements': [{'id': 'req'}]}
        second = deepcopy(self.data.q)
        second['query_id'] = 'req/second'
        self.data.queries = lambda identifier: [self.data.q, second]
        search = Mock()
        search.classes, search.metadata = self.data.classes(), {'name': 'fixture'}
        calls = []
        def run(queries, **kwargs):
            calls.append(queries[0]['query_id'])
            if len(calls) == 2:
                raise RuntimeError('Interrupted')
            return [packet(queries[0], self.data.c)]
        search.search.side_effect = run
        with self.assertRaises(RuntimeError):
            with queue.open_store(self.path, write=True) as connection:
                batch(connection, self.data, search, ['jrc'], 20)
        search.search.side_effect = lambda queries, **kwargs: [packet(queries[0], self.data.c)]
        with queue.open_store(self.path, write=True) as connection:
            self.assertEqual(batch(connection, self.data, search, ['jrc'], 20),
                             {'searched': 1, 'unchanged': 1})
