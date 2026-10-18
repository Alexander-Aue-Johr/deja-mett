"""An explicit V10 review preserves exact V9 -> V8 guards, not just semantic equality."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from tools import review_ledger_v10 as current
from tools import review_ledger_v9 as previous


class ReviewLedgerV10Tests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.base = Path(self.temporary.name)
        self.root = self.base / 'working project with spaces'
        self.root.mkdir()
        self.relative = 'data/requirements.json'
        self.v8 = [{'id': 'req-1', 'text': 'Die Originalauflage bleibt vollständig.',
                    'source_refs': ['a1'], 'source_segments': [{'start': 0, 'end': 39, 'source_refs': ['a1']}],
                    'structured': {'facts': [{'id': 'fact-1', 'subject': {'id': 'area', 'label': 'Fläche'},
                                              'operator': 'gte', 'value': 100.0, 'unit': 'ha'}],
                                   'rules': [{'id': 'rule-1', 'kind': 'require'}]}}]
        self.v9 = deepcopy(self.v8); self.v9[0]['structured']['facts'][0]['value'] = 120.0
        old_entry = {'before_sha256': current.sha(current.encoded(self.v8)),
                     'after_sha256': current.sha(current.encoded(self.v9)),
                     'changes': [current._patch('/0', self.v8[0], self.v9[0], 'v9:test-review')]}
        self.old_ledger = {'schema_version': '1.0.0', 'baseline_archive_sha256': 'a' * 64,
                           'files': {self.relative: old_entry}}
        self.originals = {
            self.relative: current.encoded(self.v9),
            'data/metadata.json': current.encoded({'release_version': '9.0.0'}),
            'data/annotations.json': current.encoded([{'id': 'a1', 'bbox': [0, 0, 1, 1]}]),
            'data/measures/m1.json': current.encoded({'id': 'm1', 'title': 'Unveränderter Titel', 'classifications': {}}),
            'docs/audit_v9/corrections.json': current.encoded(self.old_ledger),
            'web/pdf/doc-01.pdf': b'%PDF-1.7\nOriginal-source-fixture\n',
        }
        for relative, content in self.originals.items():
            self.write(relative, content)
        self.archive = self.base / 'verified V9.zip'
        with zipfile.ZipFile(self.archive, 'w') as zipped:
            for relative, content in self.originals.items():
                zipped.writestr('deja-mett/' + relative, content)
        # The production CLI pins the real uploaded ZIP. Only this isolated
        # unit fixture substitutes the exact hash of its own synthetic archive.
        self.anchor = patch.object(current, 'BASELINE_ARCHIVE_SHA256', current.sha(self.archive.read_bytes()))
        self.anchor.start()
        self.v10 = deepcopy(self.v9)
        self.v10[0]['structured']['facts'][0]['subject']['label'] = 'Geprüfte Fläche'
        self.v10[0]['structured']['facts'].append({'id': 'fact-2', 'subject': {'label': 'Ergänzte Ausnahme'}, 'conditional': True})
        self.write(self.relative, current.encoded(self.v10))
        self.write('data/metadata.json', current.encoded({'release_version': '10.0.0'}))
        self.write('data/classification_filter_policy.json', current.encoded({'schema_version': '1.0.0', 'categories': []}))
        self.proposal = {'baseline_requirements_sha256': current.sha(current.encoded(self.v9)),
                         'after_requirements_sha256': current.sha(current.encoded(self.v10)),
                         'requirements': [{'requirement_id': 'req-1', 'index': 0, 'before': self.v9[0],
                                           'after': self.v10[0], 'reasons': ['Präziser belegter Bezug.'], 'measure_ids': ['m1']}],
                         'measures': []}
        self.write_proposal()

    def tearDown(self):
        self.anchor.stop(); self.temporary.cleanup()

    def write(self, relative, value):
        target = self.root / relative
        target.parent.mkdir(parents=True, exist_ok=True); target.write_bytes(value)

    def write_proposal(self):
        self.write(current.PROPOSAL_PATH, current.encoded(self.proposal))

    def finalize(self):
        ledger = current.build_ledger(self.root, self.archive)
        self.assertFalse((self.root / current.LEDGER_PATH).exists(), 'The generator itself must be side-effect free.')
        self.write(current.LEDGER_PATH, current.encoded(ledger))
        return ledger

    def test_exact_reverse_forward_and_two_version_historical_chain(self):
        self.finalize()
        report = current.compare_to_archive(self.root, self.archive)
        self.assertTrue(report['valid'])
        self.assertEqual(report['preservation']['added_fact_ids'], 1)
        self.assertEqual(report['preservation']['existing_rule_ids'], 1)
        self.assertEqual(report['preservation']['pdfs'], 1)
        self.assertEqual(report['archive_comparison']['differences'], [])
        self.assertEqual(current.baseline_bytes(self.root, self.relative), current.encoded(self.v9))
        self.assertEqual(previous.baseline_bytes(self.root, self.relative), current.encoded(self.v8))
        self.assertIn(b'100.0', previous.baseline_bytes(self.root, self.relative))
        self.assertEqual(previous.validate_ledger(self.root)[0]['after_sha256'], current.sha(current.encoded(self.v9)))

    def test_unlogged_change_is_rejected_by_both_generations(self):
        self.finalize(); self.v10[0]['structured']['facts'][0]['value'] = 99
        self.write(self.relative, current.encoded(self.v10))
        for helper in (current, previous):
            with self.assertRaisesRegex(previous.ReviewLedgerError, 'unlogged edit'):
                helper.baseline_bytes(self.root, self.relative)

    def test_forged_after_values_and_types_are_rejected(self):
        ledger = self.finalize()
        ledger['files'][self.relative]['changes'][0]['after']['structured']['facts'][1]['conditional'] = 1
        self.write(current.LEDGER_PATH, current.encoded(ledger))
        with self.assertRaisesRegex(previous.ReviewLedgerError, 'declared after patch'):
            previous.baseline_bytes(self.root, self.relative)

    def test_historical_v9_receipt_cannot_be_rewritten_to_bless_current_data(self):
        self.finalize(); self.old_ledger['method'] = 'unreviewed replacement'
        self.write('docs/audit_v9/corrections.json', current.encoded(self.old_ledger))
        with self.assertRaisesRegex(previous.ReviewLedgerError, 'historical V9 ledger changed'):
            previous.baseline_bytes(self.root, self.relative)

    def test_additive_policy_has_no_fabricated_v9_baseline_and_is_checked(self):
        self.finalize()
        with self.assertRaisesRegex(previous.ReviewLedgerError, 'added in V10'):
            current.baseline_bytes(self.root, 'data/classification_filter_policy.json')
        self.write('data/classification_filter_policy.json', current.encoded({'categories': ['unreviewed']}))
        with self.assertRaisesRegex(previous.ReviewLedgerError, 'additive file differs'):
            current.validate_ledger(self.root)

    def test_original_texts_source_segments_existing_ids_and_pdf_are_protected(self):
        variants = [
            lambda r: r[0].update(text='Abgeschnittener Text'),
            lambda r: r[0]['source_segments'][0].update(end=20),
            lambda r: r[0]['structured']['facts'][0].update(id='replacement-id'),
            lambda r: r[0]['structured'].update(rules=[]),
        ]
        for mutate in variants:
            changed = deepcopy(self.v10); mutate(changed); self.write(self.relative, current.encoded(changed))
            with self.assertRaises(previous.ReviewLedgerError):
                current.build_ledger(self.root, self.archive)
        self.write(self.relative, current.encoded(self.v10))
        self.write('web/pdf/doc-01.pdf', b'Changed PDF')
        with self.assertRaisesRegex(previous.ReviewLedgerError, 'protected original source'):
            current.build_ledger(self.root, self.archive)

    def test_unrecorded_requirement_proposal_difference_is_rejected(self):
        self.proposal['requirements'][0]['after']['structured']['facts'][0]['subject']['label'] = 'Falscher Vorschlag'
        self.write_proposal()
        with self.assertRaisesRegex(previous.ReviewLedgerError, 'exactly covered'):
            current.build_ledger(self.root, self.archive)

    def test_unexpected_new_canonical_files_are_rejected(self):
        self.write('data/silent_extra.json', current.encoded({'unreviewed': True}))
        with self.assertRaisesRegex(previous.ReviewLedgerError, 'Unexpected new canonical'):
            current.build_ledger(self.root, self.archive)

    def test_changed_archive_wrong_format_and_escape_paths_are_rejected(self):
        wrong = self.base / 'wrong.zip'; wrong.write_bytes(self.archive.read_bytes() + b'changed')
        with self.assertRaisesRegex(previous.ReviewLedgerError, 'baseline SHA-256'):
            current.build_ledger(self.root, wrong)
        self.write(self.relative, json.dumps(self.v10).encode('utf-8'))
        self.proposal['after_requirements_sha256'] = current.sha((self.root / self.relative).read_bytes()); self.write_proposal()
        with self.assertRaisesRegex(previous.ReviewLedgerError, 'formatting changed'):
            current.build_ledger(self.root, self.archive)
        with self.assertRaisesRegex(previous.ReviewLedgerError, 'Invalid project path'):
            current.baseline_bytes(self.root, '../outside.json')

    def test_recorded_preservation_counts_and_review_proposal_are_verified(self):
        ledger = self.finalize(); ledger['preservation']['added_fact_ids'] = 999
        self.write(current.LEDGER_PATH, current.encoded(ledger))
        with self.assertRaisesRegex(previous.ReviewLedgerError, 'preservation counts'):
            current.validate_ledger(self.root)
        ledger['preservation']['added_fact_ids'] = 1; self.write(current.LEDGER_PATH, current.encoded(ledger))
        self.proposal['requirements'][0]['reasons'] = ['Undokumentiert geändert']; self.write_proposal()
        with self.assertRaisesRegex(previous.ReviewLedgerError, 'review proposal changed'):
            current.validate_ledger(self.root)


if __name__ == '__main__':
    unittest.main()
