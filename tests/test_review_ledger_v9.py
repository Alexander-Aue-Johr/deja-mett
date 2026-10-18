"""Historical guards must reject unreviewed changes while permitting exact replay."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from tools.review_ledger_v9 import baseline_bytes, baseline_files, validate_ledger, ReviewLedgerError


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def sha(value):
    return hashlib.sha256(value).hexdigest()


class ReviewLedgerV9Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / 'data').mkdir()
        (self.root / 'docs/audit_v9').mkdir(parents=True)
        self.relative = 'data/requirements.json'
        self.before = [{'id': 'A', 'value': 100.0, 'label': 'Fläche'},
                       {'id': 'B', 'value': 1, 'nested': {'active': False}}]
        self.after = deepcopy(self.before)
        self.after[0]['label'] = 'Überprüfte Fläche'
        self.after[1]['nested']['active'] = True
        self.ledger = {
            'schema_version': '1.0.0', 'baseline_archive_sha256': 'a' * 64,
            'files': {self.relative: {
                'before_sha256': sha(encoded(self.before)), 'after_sha256': sha(encoded(self.after)),
                'changes': [
                    {'pointer': f'/{index}', 'before_exists': True, 'before': self.before[index],
                     'after_exists': True, 'after': self.after[index], 'reason_ids': ['review-source-1']}
                    for index in (0, 1)
                ],
            }},
        }
        (self.root / self.relative).write_bytes(encoded(self.after))
        self.write_ledger()

    def tearDown(self):
        self.tmp.cleanup()

    def write_ledger(self):
        (self.root / 'docs/audit_v9/corrections.json').write_bytes(encoded(self.ledger))

    def test_multiple_record_replay_preserves_unicode_float_and_key_order(self):
        self.assertEqual(baseline_bytes(self.root, self.relative), encoded(self.before))
        self.assertIn(b'100.0', baseline_bytes(self.root, self.relative))
        report = validate_ledger(self.root)
        self.assertEqual(len(report), 1)
        self.assertEqual(report[0]['changes'], 2)

    def test_whole_root_replay_preserves_removed_and_added_key_order(self):
        self.before = {'first': 'before', 'removed': 100.0, 'last': 2}
        self.after = {'first': 'after', 'last': 2, 'added': 'new'}
        self.ledger['files'][self.relative] = {
            'before_sha256': sha(encoded(self.before)), 'after_sha256': sha(encoded(self.after)),
            'changes': [{'pointer': '', 'before_exists': True, 'before': self.before,
                         'after_exists': True, 'after': self.after, 'reason_ids': ['review-2']}],
        }
        (self.root / self.relative).write_bytes(encoded(self.after)); self.write_ledger()
        self.assertEqual(baseline_bytes(self.root, self.relative), encoded(self.before))

    def test_unknown_current_edit_is_rejected_before_replay(self):
        tampered = deepcopy(self.after); tampered[0]['value'] = 99
        (self.root / self.relative).write_bytes(encoded(tampered))
        with self.assertRaisesRegex(ReviewLedgerError, 'unlogged edit'):
            baseline_bytes(self.root, self.relative)

    def test_forged_after_patch_is_rejected_even_when_file_hash_matches(self):
        self.ledger['files'][self.relative]['changes'][0]['after']['value'] = 1
        self.write_ledger()
        with self.assertRaisesRegex(ReviewLedgerError, 'declared after patch'):
            baseline_bytes(self.root, self.relative)

    def test_bool_and_number_are_not_treated_as_the_same_after_value(self):
        self.ledger['files'][self.relative]['changes'][1]['after']['nested']['active'] = 1
        self.write_ledger()
        with self.assertRaisesRegex(ReviewLedgerError, 'declared after patch'):
            baseline_bytes(self.root, self.relative)

    def test_forged_before_reconstruction_is_rejected(self):
        self.ledger['files'][self.relative]['changes'][0]['before']['value'] = 98
        self.write_ledger()
        with self.assertRaisesRegex(ReviewLedgerError, 'before_sha256'):
            baseline_bytes(self.root, self.relative)

    def test_unlogged_file_is_returned_unchanged(self):
        actual = b'{ "a": 100.0, "format": "retained" }\n'
        (self.root / 'data/untouched.json').write_bytes(actual)
        self.assertEqual(baseline_bytes(self.root, 'data/untouched.json'), actual)
        batch = baseline_files(self.root, [self.relative, 'data/untouched.json'])
        self.assertEqual(batch[self.relative], encoded(self.before))
        self.assertEqual(batch['data/untouched.json'], actual)

    def test_without_a_ledger_the_historical_bytes_are_unchanged(self):
        (self.root / 'docs/audit_v9/corrections.json').unlink()
        self.assertEqual(baseline_bytes(self.root, self.relative), encoded(self.after))
        with self.assertRaisesRegex(ReviewLedgerError, 'Missing'):
            validate_ledger(self.root)

    def test_overlapping_patches_and_escaping_paths_are_rejected(self):
        self.ledger['files'][self.relative]['changes'].append({
            'pointer': '/0/label', 'before_exists': True, 'before': self.before[0]['label'],
            'after_exists': True, 'after': self.after[0]['label'], 'reason_ids': ['review-3'],
        })
        self.write_ledger()
        with self.assertRaisesRegex(ReviewLedgerError, 'overlapping'):
            baseline_bytes(self.root, self.relative)
        with self.assertRaisesRegex(ReviewLedgerError, 'Invalid project path'):
            baseline_bytes(self.root, '../outside.json')


if __name__ == '__main__':
    unittest.main()
