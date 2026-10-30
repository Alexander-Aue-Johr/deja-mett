"""Read-only CLI contracts using an independent miniature canonical snapshot."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools.review_requirements import (
    evidence_spans, load_snapshot, make_report, prioritise, review_index,
    selected_requirements, overview,
)


PROJECT = Path(__file__).resolve().parents[1]


def fixture():
    """A base and variant share one rule; a third measure is only a taxon peer."""
    facts = [{
        'id': 'minimum', 'kind': 'action', 'modality': 'prohibition',
        'subject': {'id': 'fertilise', 'label': 'Düngung'},
        'operator': 'prohibited',
        'applies_to': {'excluded_measure_ids': ['variant']},
        'evidence': {'source_span': {'start': 0, 'end': 7}, 'quote': 'Düngung', 'source_refs': ['a1']},
        'exceptions': [{
            'description': 'Genehmigte Ausnahme',
            'evidence': {'requirement_id': 'exception', 'source_span': {'start': 0, 'end': 10},
                         'quote': 'Genehmigte', 'source_refs': ['a2']},
        }],
    }]
    rules = [{'id': 'r1', 'kind': 'require', 'body': {'op': 'fact', 'fact_id': 'minimum'}}]
    requirements = [{
        'id': 'suspect', 'text': 'Düngung ist verboten. C.1.2 Zuwendungsempfänger',
        'kind': 'management', 'source_refs': ['a1'],
        'structured': {'status': 'partial', 'facts': facts, 'rules': rules,
                       'coverage_note': 'Ausnahme benötigt Behördenprüfung.'},
    }, {'id': 'exception', 'text': 'Genehmigte Ausnahmen sind zulässig.', 'source_refs': ['a2']},
        {'id': 'plain', 'text': 'Das Grünland wird jährlich gemäht.', 'source_refs': ['a2']}]
    measures = [{
        'id': 'base', 'code': 'D.1', 'title': 'Basis', 'region': 'NI', 'region_ids': ['NI', 'HH'],
        'requirement_ids': ['suspect', 'plain'], 'extraction_status': 'partial',
    }, {'id': 'variant', 'code': 'D.1 A', 'title': 'Variante A', 'region': 'HE',
        'requirement_ids': ['suspect'], 'family_id': 'family'},
        {'id': 'taxon-peer', 'code': 'D.2', 'title': 'Taxonomie-Nachbar', 'region': 'HE',
         'requirement_ids': ['exception'], 'family_id': 'family'}]
    return {
        'requirements': requirements, 'measures': measures,
        'annotations': [
            {'id': 'a1', 'doc': 'document', 'page': 1, 'quote': requirements[0]['text'],
             'boxes': [[10, 20, 200, 35]], 'text_runs': []},
            {'id': 'a2', 'doc': 'document', 'page': 2, 'quote': requirements[1]['text'],
             'boxes': [[10, 20, 200, 35]], 'text_runs': []},
        ],
        'documents': [{'id': 'document', 'title': 'Testquelle', 'url': 'pdf/document.pdf',
                       'sha256': '0' * 64, 'page_count': 2, 'versions': [{'pages': [1, 2], 'label': 'Fassung 2025'}]}],
        'requirement_applicability': {
            'groups': [{'id': 'base-group', 'kind': 'measure_parent', 'parent_measure_id': 'base'}],
            'assignments': [
                {'requirement_id': 'suspect', 'measure_ids': ['base'], 'scope': 'direct', 'source_refs': ['a1']},
                {'requirement_id': 'suspect', 'measure_ids': ['variant'], 'scope': 'parent',
                 'group_id': 'base-group', 'source_refs': ['a1']},
            ],
        },
        'relations': [{'id': 'base-link', 'from': 'variant', 'to': 'base',
                       'type': 'extends', 'status': 'documented', 'source_refs': ['a1']}],
        'classification_assertions': {'assertions': [{
            'id': 'negative-detail', 'requirement_id': 'suspect', 'fact_id': 'minimum',
            'scheme': 'jrc', 'class_id': 'fertilisation', 'relation': 'detail_reference',
            'measure_ids': ['base'], 'source_refs': ['a1'],
            'context': {'meaning': 'prohibition', 'scope': 'plot'},
        }]},
        'vocabularies': {'jrc': [{'id': 'fertilisation', 'description': 'Application of fertiliser.'}]},
        'taxonomies': {'schemes': {'jrc': {'nodes': [
            {'id': 'fertilisation', 'label': 'Düngung', 'parent_id': 'agriculture'},
            {'id': 'agriculture', 'label': 'Landwirtschaft'},
        ]}}},
    }


def write_fixture(root, data):
    (root / 'data/measures').mkdir(parents=True)
    for name, value in data.items():
        if name == 'measures':
            for measure in value:
                (root / 'data/measures' / (measure['id'] + '.json')).write_text(
                    json.dumps(measure, ensure_ascii=False), encoding='utf-8')
        else:
            (root / 'data' / (name + '.json')).write_text(
                json.dumps(value, ensure_ascii=False), encoding='utf-8')


class ReviewPacketsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.data = fixture()
        write_fixture(self.root, self.data)
        self.data, self.snapshot = load_snapshot(self.root)

    def report(self, **options):
        return make_report(self.root, self.data, self.snapshot, **options)

    def test_full_text_rules_exception_and_negative_class_reference_survive(self):
        report = self.report(requirement_ids=['suspect'])
        packet = report['review_packets'][0]
        self.assertEqual(packet['requirement'], self.data['requirements'][0])
        external = next(row for row in packet['resolved_evidence_spans'] if row['requirement_id'] == 'exception')
        self.assertEqual(external['text'], 'Genehmigte')
        self.assertEqual(packet['external_evidence_requirements'][0]['id'], 'exception')
        classification = packet['classification_context'][0]
        self.assertEqual(classification['assertion']['context']['meaning'], 'prohibition')
        self.assertEqual(classification['class_definition']['description'], 'Application of fertiliser.')
        self.assertFalse(any('classification' in s['kind'] for s in packet['signals']))
        self.assertEqual(len(report['decision_options']), 5)

    def test_authored_origins_and_fact_scope_are_per_measure(self):
        packet = self.report(requirement_ids=['suspect'])['review_packets'][0]
        self.assertEqual({m['id'] for m in packet['measures']}, {'base', 'variant'})
        self.assertEqual({a['scope'] for a in packet['applicability']['assignments']}, {'direct', 'parent'})
        self.assertEqual(packet['applicability']['explicit_base_relations'][0]['id'], 'base-link')
        self.assertEqual(packet['fact_applicability'][0]['applies_to_linked_measure_ids'], ['base'])
        self.assertEqual(packet['fact_applicability'][0]['excluded_linked_measure_ids'], ['variant'])

    def test_region_membership_and_measure_filter_intersect_on_same_owner(self):
        index = review_index(self.data)
        self.assertEqual({r['id'] for r in selected_requirements(index, regions=['HH'])}, {'suspect', 'plain'})
        self.assertEqual(selected_requirements(index, regions=['HH'], measure_ids=['variant']), [])

    def test_calibration_is_independent_of_selection(self):
        entire = self.report(limit=0)
        one = self.report(requirement_ids=['suspect'], limit=0)
        self.assertEqual(entire['calibration'], one['calibration'])
        self.assertEqual(one['summary']['selected_requirements'], 1)
        self.assertEqual(entire['review_packets'], [])

    def test_explicit_non_candidate_context_is_not_reported_as_an_error(self):
        packet = self.report(requirement_ids=['plain'])['review_packets'][0]
        self.assertFalse(packet['candidate'])
        self.assertEqual(packet['status'], 'requested_context')
        self.assertIsNone(packet['priority'])
        self.assertTrue(packet['sources']['missing'])

    def test_packet_paging_and_kind_filter_do_not_change_full_scan_counts(self):
        all_rows = self.report(requirement_ids=['suspect', 'plain'], sort='id')
        paged = self.report(requirement_ids=['suspect', 'plain'], sort='id', offset=1, limit=1)
        self.assertEqual(paged['review_packets'][0]['requirement_id'], all_rows['review_packets'][1]['requirement_id'])
        filtered = self.report(kinds=['incomplete_reference'])
        self.assertEqual(filtered['summary']['candidates_before_kind_filter'], all_rows['summary']['candidates_before_kind_filter'])
        self.assertEqual(filtered['summary']['candidates_after_kind_filter'], 0)

    def test_report_is_deterministic_and_does_not_mutate_inputs(self):
        before = copy.deepcopy(self.data)
        first = self.report()
        second = self.report()
        self.assertEqual(first, second)
        self.assertEqual(self.data, before)

    def test_unknown_ids_and_duplicate_identity_fail_explicitly(self):
        with self.assertRaisesRegex(ValueError, 'Unknown requirement'):
            self.report(requirement_ids=['typo'])
        self.data['requirements'].append(copy.deepcopy(self.data['requirements'][0]))
        with self.assertRaisesRegex(ValueError, 'duplicate id'):
            self.report()

    def test_missing_context_tables_are_visible_in_snapshot(self):
        self.assertIn('data/metadata.json', self.snapshot['missing_context_files'])
        self.assertNotIn('data/annotations.json', self.snapshot['missing_context_files'])

    def test_missing_core_table_is_an_error_not_an_empty_catalogue(self):
        (self.root / 'data/requirements.json').unlink()
        with self.assertRaises(FileNotFoundError):
            load_snapshot(self.root)

    def test_input_fingerprint_covers_measure_changes(self):
        first = self.snapshot['sha256']
        measure = self.root / 'data/measures/base.json'
        measure.write_text(measure.read_text(encoding='utf-8') + '\n', encoding='utf-8')
        self.assertNotEqual(load_snapshot(self.root)[1]['sha256'], first)

    def test_cli_writes_only_bounded_utf8_stdout_and_summary_stderr(self):
        before = {p.relative_to(self.root): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in self.root.rglob('*') if p.is_file()}
        command = [sys.executable, '-B', '-m', 'tools.review_requirements', '--root', str(self.root),
                   '--limit', '1', '--requirement', 'suspect']
        run = subprocess.run(command, cwd=PROJECT, capture_output=True, encoding='utf-8', check=False)
        self.assertEqual(run.returncode, 0, run.stderr)
        report = json.loads(run.stdout)
        self.assertEqual(len(report['review_packets']), 1)
        self.assertIn('Zuwendungsempfänger', run.stdout)
        self.assertIn('keine bestätigten Fehler', run.stderr)
        after = {p.relative_to(self.root): hashlib.sha256(p.read_bytes()).hexdigest()
                 for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(before, after)
        bad = subprocess.run(command + ['--limit', '201'], cwd=PROJECT,
                             capture_output=True, encoding='utf-8', check=False)
        self.assertEqual(bad.returncode, 2)
        self.assertEqual(bad.stdout, '')


class EvidenceAndPriorityTest(unittest.TestCase):
    def test_invalid_span_is_reported_and_never_guessed_from_quote(self):
        for span in (None, {}, {'start': -1, 'end': 4}, {'start': 0, 'end': 999}):
            result = evidence_spans({'source_span': span, 'quote': 'Alpha'}, {'r': {'text': 'Alpha'}}, 'r')
            self.assertEqual(result[0]['status'], 'invalid_span')
            self.assertIsNone(result[0]['text'])

    def test_missing_external_requirement_is_visible(self):
        rows = evidence_spans({'requirement_id': 'missing', 'source_span': {'start': 0, 'end': 2}}, {}, 'r')
        self.assertEqual(rows[0]['status'], 'missing_requirement')

    def test_correlated_length_metrics_are_one_low_urgency_signal(self):
        priority = prioritise([{'kind': 'length_outlier', 'family': 'length', 'strength': 'supporting',
                                'evidence': {'characters': 2000, 'words': 300, 'sentences': 10}}])
        self.assertEqual(priority['band'], 'P3')
        self.assertEqual(priority['independent_families'], ['length'])
        self.assertIsNone(prioritise([{'kind': 'multiple_list_items', 'family': 'structure', 'strength': 'supporting'}]))


class HumanTextOutputTests(unittest.TestCase):
    def test_full_multiline_text_is_visible_without_expanding_json_summary(self):
        text = "Erster Satz.\n" + "Weitere Bedingung. " * 100 + "Folgeueberschrift"
        data = fixture()
        data['requirements'][0]['text'] = text
        with tempfile.TemporaryDirectory() as root:
            report = make_report(root, data, {'missing_context_files': []},
                                 requirement_ids=['suspect'], pdf=False)
        compact = overview(report)
        expanded = overview(report, include_text=True)
        self.assertNotIn('Folgeueberschrift', compact)
        for line in text.splitlines():
            self.assertIn('  ' + line, expanded)
        self.assertIn('suspect', expanded)

if __name__ == '__main__':
    unittest.main()
