"""Behavioural checks for the read-only candidate data adapter."""
import copy
import hashlib
from contextlib import redirect_stderr
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.classification_candidate_data import CandidateData, text_segments
from tools.extract_candidate_definitions import extract_definitions, main as extract_main, supplement_image_text


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False), encoding='utf-8')


def fixture(root):
    text = 'Düngung ist verboten, außer Festmist von Rindern auf einer Teilfläche.'
    fact = {
        'id': 'fact-manure', 'kind': 'action',
        'subject': {'id': 'fertiliser', 'label': 'Düngemittel ausbringen'},
        'modality': 'prohibition', 'operator': 'prohibited',
        'scope': {'area': 'Teilfläche'},
        'exceptions': [{'id': 'exception-manure', 'label': 'Festmist',
                        'qualifier': 'von Rindern', 'conditional': False}],
        'evidence': {'source_refs': ['a1'], 'source_span': {'start': 0, 'end': len(text)}, 'quote': text},
        'extraction': {'method': 'manual', 'confidence': 'high'},
    }
    requirement = {
        'id': 'req-manure', 'text': text, 'kind': 'management', 'source_refs': ['a1'],
        'structured': {'schema_version': '2.0', 'status': 'curated', 'facts': [fact], 'rules': []},
        'review': {'reason': 'NEVER_INDEX_REVIEW_HINT', 'status': 'reviewed_structured'},
    }
    nodes = [
        {'id': 'jrc:root', 'kind': 'root', 'label': 'Practices', 'parent_id': None},
        {'id': 'jrc:F1', 'kind': 'class', 'label': 'Düngung', 'original_label': 'Fertilisation',
         'description': 'General fertilisation definition.', 'parent_id': 'jrc:root', 'edge_kind': 'section'},
        {'id': 'jrc:F2', 'code': 'F2', 'kind': 'class', 'label': 'Festmist',
         'original_label': 'Solid manure', 'description': 'The entire stored solid manure definition.',
         'description_kind': 'source_excerpt', 'parent_id': 'jrc:F1', 'edge_kind': 'subclass'},
    ]
    taxonomies = {'sources': {'jrc-source': {'title': 'Original definitions', 'year': 2024}},
                  'schemes': {'jrc': {'source': 'jrc-source', 'nodes': nodes}}}
    assertion = {
        'id': 'a-class', 'scheme': 'jrc', 'class_id': 'jrc:F2', 'requirement_id': 'req-manure',
        'fact_id': 'fact-manure', 'facet_fact_ids': [], 'source_refs': ['a1'],
        'measure_ids': ['measure-a'], 'status': 'proposed', 'rule_context': [],
        'context': {'role': 'other', 'scope': 'plot', 'mapping_status': 'exact',
                    'review': {'source': 'retained_excerpt', 'taxonomy': 'machine_reviewed', 'human': 'not_reviewed'}},
        'rationale': 'NEVER_INDEX_ASSERTION_HINT',
    }
    tables = {
        'requirements': [requirement], 'annotations': [{'id': 'a1', 'doc': 'doc-a', 'page': 1, 'quote': text}],
        'documents': [{'id': 'doc-a', 'title': 'Original source', 'url': 'pdf/missing.pdf'}],
        'vocabularies': {'jrc': [{'id': 'jrc:F1', 'taxonomy_version': '2024'},
                               {'id': 'jrc:F2', 'taxonomy_version': '2024'}]},
        'taxonomies': taxonomies,
        'classification_assertions': {'assertions': [assertion]},
    }
    for name, value in tables.items():
        write_json(root / 'data' / (name + '.json'), value)
    write_json(root / 'data/measures/measure-a.json', {
        'id': 'measure-a', 'code': 'A1', 'title': 'Example', 'requirement_ids': ['req-manure'],
        'source_documents': ['doc-a'], 'variant_codes': ['A'],
    })
    return tables


class CandidateDataTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.tables = fixture(self.root)

    def update(self, table):
        write_json(self.root / 'data' / (table + '.json'), self.tables[table])

    def test_fact_context_and_assignment_are_separate_from_query(self):
        adapter = CandidateData(self.root)
        query = adapter.queries('fact-manure')[0]
        self.assertEqual(query['fact_id'], 'fact-manure')
        self.assertEqual(query['requirement_id'], 'req-manure')
        self.assertEqual(query['context']['requirement'], self.tables['requirements'][0])
        self.assertEqual(query['context']['selected_fact']['modality'], 'prohibition')
        self.assertIn('Ausnahme: Festmist von Rindern', query['search_text'])
        self.assertIn('Teilfläche', query['search_text'])
        self.assertNotIn('NEVER_INDEX_', query['search_text'])
        self.assertNotIn('jrc:F2', query['search_text'])
        self.assertEqual(query['existing_assignments'][0]['relation_to_query'], 'primary_fact')
        self.assertFalse(query['existing_assignments'][0]['counts_as_retrieval_success'])
        self.assertIn('projected_context_by_measure', query['existing_assignments'][0])
        self.assertTrue(query['context']['sources']['missing'])

    def test_other_fact_assertion_is_not_presented_as_selected_fact_assignment(self):
        other = copy.deepcopy(self.tables['requirements'][0]['structured']['facts'][0])
        other['id'] = 'fact-other'
        self.tables['requirements'][0]['structured']['facts'].append(other)
        self.update('requirements')
        query = CandidateData(self.root).queries('fact-other')[0]
        self.assertEqual(query['existing_assignments'][0]['relation_to_query'], 'other_fact_in_requirement')

    def test_shared_multi_fact_evidence_is_context_not_query(self):
        requirement = self.tables['requirements'][0]
        other = copy.deepcopy(requirement['structured']['facts'][0])
        other['id'] = 'fact-drainage'
        other['subject']['label'] = 'Drainage unterlassen'
        requirement['structured']['facts'].append(other)
        self.update('requirements')
        query = CandidateData(self.root).queries('fact-drainage')[0]
        self.assertNotIn('Beleg:', query['search_text'])
        self.assertEqual(query['origin']['search_omissions'][0]['also_used_by_fact_ids'], ['fact-manure'])
        self.assertEqual(query['context']['requirement']['text'], requirement['text'])

    def test_rule_context_preserves_alternatives_and_exception(self):
        requirement = self.tables['requirements'][0]
        requirement['structured']['rules'] = [{
            'id': 'rule-1', 'kind': 'implication',
            'condition': {'op': 'any', 'args': [{'op': 'fact', 'fact_id': 'fact-manure'}]},
            'exception': {'op': 'not', 'arg': {'op': 'fact', 'fact_id': 'fact-manure'}},
        }]
        self.update('requirements')
        context = CandidateData(self.root).queries('fact-manure')[0]['context']
        self.assertEqual(context['requirement']['structured']['rules'], requirement['structured']['rules'])
        self.assertTrue(any(row['alternative'] for row in context['rule_positions']))
        self.assertTrue(any(row['negated'] for row in context['rule_positions']))

    def test_fact_id_ambiguity_requires_requirement_qualifier(self):
        duplicate = copy.deepcopy(self.tables['requirements'][0])
        duplicate['id'] = 'req-second'
        self.tables['requirements'].append(duplicate)
        self.update('requirements')
        adapter = CandidateData(self.root)
        with self.assertRaisesRegex(ValueError, 'Ambiguous fact ID'):
            adapter.queries('fact-manure')
        self.assertEqual(adapter.queries('req-second/fact-manure')[0]['requirement_id'], 'req-second')
        with self.assertRaisesRegex(ValueError, 'Unknown'):
            adapter.queries('missing/fact-manure')

    def test_long_evidence_is_retained_without_becoming_one_query_blob(self):
        requirement = self.tables['requirements'][0]
        requirement['text'] = ('Unabhängiger langer Quellenkontext. ' * 100) + requirement['text']
        evidence = requirement['structured']['facts'][0]['evidence']
        evidence['source_span']['end'] = len(requirement['text'])
        evidence['quote'] = requirement['text']
        self.update('requirements')
        query = CandidateData(self.root).queries('fact-manure')[0]
        self.assertEqual(query['context']['requirement']['text'], requirement['text'])
        self.assertTrue(query['origin']['search_omissions'])
        self.assertNotIn('Unabhängiger langer', query['search_text'])
        self.assertIn('Festmist', query['search_text'])

    def test_class_definition_and_parent_definition_are_complete(self):
        rows = CandidateData(self.root).classes(['jrc'])
        self.assertEqual([row['class_id'] for row in rows], ['jrc:F1', 'jrc:F2'])
        record = rows[1]
        self.assertEqual(record['definition'], 'The entire stored solid manure definition.')
        self.assertEqual(record['parents'][0]['definition'], 'General fertilisation definition.')
        self.assertEqual(record['version'], '2024')
        self.assertEqual(record['parents'][0]['edge_kind'], 'subclass')
        self.assertNotIn('General fertilisation definition.', record['search_text'])

    def test_missing_definition_preparation_is_visible(self):
        adapter = CandidateData(self.root)
        adapter.classes(['jrc'])
        status = adapter.snapshot['definition_preparation']['jrc']
        self.assertEqual(status['status'], 'not_prepared_using_registry_excerpts')
        self.assertIn('extract_candidate_definitions', status['command'])

    def test_prepared_definition_identity_and_source_fingerprint_are_checked(self):
        source = self.root / 'original.pdf'
        source.write_bytes(b'fixture PDF bytes, not opened by the adapter')
        generator = self.root / 'tools/extract_candidate_definitions.py'
        generator.parent.mkdir(parents=True, exist_ok=True)
        generator.write_text('# fixture generator\n', encoding='utf-8')
        nodes = self.tables['taxonomies']['schemes']['jrc']['nodes']
        prepared = {
            'schema_version': '1', 'source': {
                'path': 'original.pdf', 'sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
            },
            'extraction': {'generator': 'tools/extract_candidate_definitions.py',
                           'generator_sha256': hashlib.sha256(generator.read_bytes()).hexdigest()},
            'classes': [{
                'class_id': node['id'], 'code': node.get('code'), 'definition': 'Full primary cell ' + node['id'],
                'status': 'primary_pdf_table_text', 'physical_pages': [1], 'source_cells': [],
            } for node in nodes if node['kind'] == 'class'],
        }
        output = self.root / 'var/classification-candidates/jrc-definitions.json'
        write_json(output, prepared)
        with patch('tools.classification_candidate_data.JRC_SOURCE_SHA256', prepared['source']['sha256']):
            adapter = CandidateData(self.root)
            self.assertTrue(adapter.classes(['jrc'])[0]['definition'].startswith('Full primary cell'))
            self.assertEqual(adapter.snapshot['definition_preparation']['jrc']['status'], 'prepared_primary_table_text')
            generator.write_text('# changed preprocessing\n', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'extraction code fingerprint differs'):
                CandidateData(self.root).classes(['jrc'])
            generator.write_text('# fixture generator\n', encoding='utf-8')
            source.write_bytes(b'changed source')
            with self.assertRaisesRegex(ValueError, 'fingerprint differs'):
                CandidateData(self.root).classes(['jrc'])
            prepared['classes'].pop()
            write_json(output, prepared)
            with self.assertRaisesRegex(ValueError, 'stale/ambiguous'):
                CandidateData(self.root).classes(['jrc'])

    def test_namespaces_remain_separate_and_missing_definition_is_explicit(self):
        self.tables['taxonomies']['schemes']['capri'] = {'nodes': [
            {'id': 'capri:root', 'label': 'CAPRI', 'kind': 'root', 'parent_id': None},
            {'id': 'capri:landuse:GRAS', 'code': 'GRAS', 'label': 'Grassland area', 'kind': 'class',
             'namespace': 'landuse', 'parent_id': 'capri:root', 'edge_kind': 'organisation'},
            {'id': 'capri:activity:GRAS', 'code': 'GRAS', 'label': 'Grassland activity', 'kind': 'class',
             'namespace': 'activity', 'parent_id': 'capri:root', 'edge_kind': 'organisation'},
        ]}
        self.update('taxonomies')
        rows = CandidateData(self.root).classes(['capri'])
        self.assertEqual(len(rows), 2)
        self.assertNotEqual(rows[0]['class_id'], rows[1]['class_id'])
        self.assertTrue(all(row['definition'] is None for row in rows))
        self.assertTrue(all(row['definition_status'] == 'missing_definition' for row in rows))
        self.assertEqual(rows[0]['boundaries']['same_code_other_classes'][0]['class_id'], rows[1]['class_id'])
        with self.assertRaisesRegex(ValueError, 'Unknown classification'):
            CandidateData(self.root).classes(['unknown'])

    def test_unstructured_unicode_windows_keep_exact_offsets_and_whole_original(self):
        text = '  Äöß 🐄; ' + ('Eine unveränderte Aussage; ' * 110)
        windows = CandidateData.text_queries(text, origin='input.txt')
        self.assertGreater(len(windows), 1)
        for query in windows:
            span = query['origin']['segments'][0]
            self.assertEqual(span['text'], text[span['start']:span['end']])
            self.assertEqual(query['context']['original_text'], text)
            self.assertEqual(query['origin']['file'], 'input.txt')
            self.assertEqual(query['origin']['text_sha256'], hashlib.sha256(text.encode('utf-8')).hexdigest())
            self.assertLessEqual(len(query['search_text']), 700)
        self.assertEqual(''.join(''.join(w['search_text'].split()) for w in windows), ''.join(text.split()))
        self.assertEqual(windows, CandidateData.text_queries(text, origin='input.txt'))
        self.assertEqual(list(text_segments('x' * 1500))[-1]['end'], 1500)

    def test_requirement_without_facts_has_search_windows_and_existing_context(self):
        self.tables['requirements'][0]['structured']['facts'] = []
        self.update('requirements')
        query = CandidateData(self.root).queries('req-manure')[0]
        self.assertIsNone(query['fact_id'])
        self.assertEqual(query['origin']['kind'], 'canonical_requirement_text_window')
        self.assertEqual(query['existing_assignments'][0]['relation_to_query'], 'requirement_context')

    def test_reading_is_reproducible_and_does_not_write_inputs(self):
        paths = sorted(self.root.rglob('*.json'))
        before = {path: path.read_bytes() for path in paths}
        first = CandidateData(self.root)
        second = CandidateData(self.root)
        self.assertEqual(first.snapshot, second.snapshot)
        self.assertEqual(first.queries('req-manure'), second.queries('req-manure'))
        self.assertEqual(before, {path: path.read_bytes() for path in paths})

    def test_primary_extraction_keeps_cross_page_cell_continuation(self):
        streams = [{'pieces': [
            {'text': 'Mowing (G21) includes', 'physical_page': 1, 'bbox': [1, 2, 3, 4]},
            {'text': 'the continuation.\n\nDrainage (W171) is separate.',
             'physical_page': 2, 'bbox': [1, 2, 3, 4]},
        ]}]
        nodes = {'G21': {'id': 'jrc:G21', 'original_label': 'Mowing'},
                 'W171': {'id': 'jrc:W171', 'original_label': 'Drainage'}}
        rows = extract_definitions(streams, nodes)
        self.assertEqual(rows[0]['definition'], 'Mowing (G21) includes\n\nthe continuation.')
        self.assertEqual(rows[0]['physical_pages'], [1, 2])
        self.assertNotIn('Drainage', rows[0]['definition'])

    def test_image_transcription_is_inserted_by_geometry_or_fails_explicitly(self):
        class Page:
            def get_image_info(self):
                return [{'bbox': [1, 10, 90, 20]}]

            def get_text(self, kind):
                return [(1, 1, 30, 5, 'First', 0, 0, 0), (1, 30, 30, 35, 'Last', 0, 1, 0)]

        transcripts = {(1, (1, 10, 90, 20)): {'text': 'Original image line', 'verification': 'visual_transcription'}}
        text, references = supplement_image_text(Page(), 1, [0, 0, 100, 100], 'First\nLast', transcripts)
        self.assertEqual(text, 'First\nOriginal image line\nLast')
        self.assertEqual(len(references), 1)
        with self.assertRaisesRegex(ValueError, 'Untranscribed image'):
            supplement_image_text(Page(), 1, [0, 0, 100, 100], 'First\nLast', {})

    def test_extractor_refuses_to_overwrite_canonical_input(self):
        destination = self.root / 'data/taxonomies.json'
        before = destination.read_bytes()
        stderr = io.StringIO()
        with redirect_stderr(stderr), self.assertRaises(SystemExit) as raised:
            extract_main(['--root', str(self.root), '--output', str(destination)])
        self.assertEqual(raised.exception.code, 2)
        self.assertIn('must be under var/', stderr.getvalue())
        self.assertEqual(destination.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
