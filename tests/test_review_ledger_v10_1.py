"""Maintenance replay must preserve the exact V10, V9 and V8 provenance chain."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from tools import review_ledger_v10_1 as maintenance
from tools import review_ledger_v10 as v10
from tools import review_ledger_v9 as v9


class MaintenanceLedgerTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.root = self.base / 'working project with spaces'
        self.root.mkdir()
        self.relative = 'data/requirements.json'
        self.v8 = [{'id': 'req-1', 'text': 'Mindestens 100 ha Fläche.', 'source_refs': ['a1'],
                    'source_segments': [{'start': 0, 'end': 24, 'source_refs': ['a1']}],
                    'constraints': [{'fact_id': 'fact-2', 'value': 100.0, 'unit': 'ha'}],
                    'structured': {'status': 'partial', 'facts': [
                        {'id': 'fact-1', 'subject': {'id': 'area', 'label': 'Fläche'}, 'operator': 'gte', 'value': 100.0, 'unit': 'ha'},
                        {'id': 'fact-2', 'subject': {'id': 'area', 'label': 'Fläche'}, 'operator': 'gte', 'value': 100.0, 'unit': 'ha'},
                    ], 'rules': [{'id': 'rule-1', 'if': {'fact_ids': ['fact-2']}, 'then': {'fact_id': 'fact-1'}}]}}]
        self.v9 = deepcopy(self.v8)
        for fact in self.v9[0]['structured']['facts']:
            fact['value'] = 120.0
        v9_receipt = {'schema_version': '1.0.0', 'baseline_archive_sha256': 'a'*64,
                      'files': {self.relative: {'before_sha256': v10.sha(v10.encoded(self.v8)),
                                                'after_sha256': v10.sha(v10.encoded(self.v9)),
                                                'changes': [v10._patch('/0', self.v8[0], self.v9[0], 'v9:fixture')]}}}
        originals = {self.relative: v10.encoded(self.v9),
                     'data/metadata.json': v10.encoded({'release_version': '9.0.0', 'source': 'Original'}),
                     'data/annotations.json': v10.encoded([{'id': 'a1', 'bbox': [0, 0, 1, 1]}]),
                     'data/classification_assertions.json': v10.encoded({'assertions': []}),
                     'data/vocabularies.json': v10.encoded({'jrc': []}),
                     'data/measures/m1.json': v10.encoded({'id': 'm1', 'title': 'Original', 'classifications': []}),
                     v9.LEDGER_PATH: v10.encoded(v9_receipt),
                     'web/pdf/doc-01.pdf': b'%PDF-1.7\nOriginal test source\n',
                     'analysis/review_v3_a/inventory.json': b'{"unchanged": true}\n'}
        for name, content in originals.items():
            self.write(name, content)
        old_archive = self.archive('V9.zip', originals)
        anchor = patch.object(v10, 'BASELINE_ARCHIVE_SHA256', v10.sha(old_archive.read_bytes()))
        anchor.start(); self.addCleanup(anchor.stop)
        self.v10 = deepcopy(self.v9)
        for fact in self.v10[0]['structured']['facts']:
            fact['subject']['label'] = 'Geprüfte Fläche'
        self.write(self.relative, v10.encoded(self.v10))
        self.write('data/metadata.json', v10.encoded({'release_version': '10.0.0', 'source': 'Original'}))
        self.write('data/classification_filter_policy.json', v10.encoded({'categories': []}))
        old_proposal = {'baseline_requirements_sha256': v10.sha(v10.encoded(self.v9)),
                        'after_requirements_sha256': v10.sha(v10.encoded(self.v10)),
                        'requirements': [{'requirement_id': 'req-1', 'index': 0, 'before': self.v9[0], 'after': self.v10[0],
                                          'reasons': ['Präziser Quellenbezug.']}], 'measures': []}
        self.write(v10.PROPOSAL_PATH, v10.encoded(old_proposal))
        self.write(v10.LEDGER_PATH, v10.encoded(v10.build_ledger(self.root, old_archive)))
        self.v10_files = {name: (self.root/name).read_bytes() for name in v10.canonical_files(self.root)}
        self.v10_files.update({p.relative_to(self.root).as_posix(): p.read_bytes() for p in self.root.rglob('*')
                              if p.is_file() and maintenance.protected_source(p.relative_to(self.root).as_posix())})
        self.input_archive = self.archive('V10.zip', self.v10_files)
        anchor = patch.object(maintenance, 'BASELINE_ARCHIVE_SHA256', v10.sha(self.input_archive.read_bytes()))
        anchor.start(); self.addCleanup(anchor.stop)
        self.after = deepcopy(self.v10)
        structured = self.after[0]['structured']
        structured['facts'].pop(1)
        structured['rules'][0]['if']['fact_ids'] = ['fact-1']
        structured['fact_history'] = [{'original_index': 1, 'replacement_fact_id': 'fact-1',
                                       'original_fact': deepcopy(self.v10[0]['structured']['facts'][1]),
                                       'reason': 'Dieselbe belegte Einzelbedingung.', 'version': '0.10', 'source_release': '10.0.0'}]
        self.after[0]['constraints'][0]['fact_id'] = 'fact-1'
        self.write(self.relative, v10.encoded(self.after))
        self.write('data/metadata.json', v10.encoded({'release_version': '10.1.0', 'source': 'Original', 'catalog_version': '0.10'}))
        self.write('data/measures/m1.json', v10.encoded({'id': 'm1', 'title': 'Original', 'classifications': [], 'version': '0.10'}))
        self.write('data/classification_assertions.json', v10.encoded({'assertions': [{'id': 'derived-1', 'fact_id': 'fact-1'}]}))
        self.write('data/changelog.json', v10.encoded({'current_version': '0.10', 'entries': []}))
        self.proposal = {'schema_version': '1', 'source_release': '10.0.0', 'catalogue_version': '0.10',
                         'baseline_requirements_sha256': v10.sha(v10.encoded(self.v10)),
                         'after_requirements_sha256': v10.sha(v10.encoded(self.after)),
                         'changes': [{'requirement_id': 'req-1', 'requirement_index': 0,
                                      'before': deepcopy(self.v10[0]), 'after': deepcopy(self.after[0]),
                                      'groups': [{'survivor_fact_id': 'fact-1', 'retired_fact_ids': ['fact-2'],
                                                  'reason': 'Identische Regel.', 'correction_kind': 'exact_duplicate'}],
                                      'quality_corrections': []}]}
        self.write_proposal()

    def write(self, name, content):
        p = self.root/name; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(content)

    def archive(self, name, files):
        target = self.base/name
        with zipfile.ZipFile(target, 'w') as zipped:
            for relative, content in files.items():
                zipped.writestr('deja-mett/'+relative, content)
        return target

    def write_proposal(self):
        self.write(maintenance.PROPOSAL_PATH, v10.encoded(self.proposal))

    def adopt_after(self, after):
        self.write(self.relative, v10.encoded(after))
        self.proposal['after_requirements_sha256'] = v10.sha(v10.encoded(after))
        self.proposal['changes'][0]['after'] = deepcopy(after[0])
        self.write_proposal()

    def finalize(self):
        ledger = maintenance.build_ledger(self.root, self.input_archive)
        self.assertFalse((self.root/maintenance.LEDGER_PATH).exists())
        self.write(maintenance.LEDGER_PATH, v10.encoded(ledger))
        return ledger

    def test_exact_three_generation_replay_and_roundtrip(self):
        self.finalize()
        report = maintenance.compare_to_archive(self.root, self.input_archive)
        self.assertEqual(report['preservation']['retired_fact_ids'], 1)
        self.assertEqual(report['archive_comparison']['differences'], [])
        self.assertEqual(maintenance.baseline_bytes(self.root, self.relative), v10.encoded(self.v10))
        self.assertEqual(v10.baseline_bytes(self.root, self.relative), v10.encoded(self.v9))
        self.assertEqual(v9.baseline_bytes(self.root, self.relative), v10.encoded(self.v8))
        self.assertTrue(v10.validate_ledger(self.root)['valid'])
        self.assertEqual(v9.validate_ledger(self.root)[0]['after_sha256'], v10.sha(v10.encoded(self.v9)))
        self.assertNotIn('version', json.loads(v10.baseline_bytes(self.root, 'data/measures/m1.json')))
        self.assertNotIn('data/changelog.json', maintenance.baseline_canonical_paths(self.root))

    def test_unlogged_current_edit_is_rejected_by_every_generation(self):
        self.finalize()
        changed = deepcopy(self.after); changed[0]['structured']['facts'][0]['value'] = 99
        self.write(self.relative, v10.encoded(changed))
        for helper in (maintenance, v10, v9):
            with self.assertRaisesRegex(v9.ReviewLedgerError, 'unlogged edit'):
                helper.baseline_bytes(self.root, self.relative)

    def test_every_retired_fact_requires_exact_original_value_index_and_successor(self):
        for mutate in (lambda h: h.update(original_index=False), lambda h: h['original_fact'].update(value=120),
                       lambda h: h.update(replacement_fact_id='missing'), lambda h: h.update(source_release='9.0.0')):
            after = deepcopy(self.after); mutate(after[0]['structured']['fact_history'][0]); self.adopt_after(after)
            with self.assertRaises(v9.ReviewLedgerError):
                maintenance.build_ledger(self.root, self.input_archive)

    def test_removing_history_or_retaining_duplicate_is_not_blessed_by_proposal(self):
        for mutate in (lambda s: s.update(fact_history=[]),
                       lambda s: s['facts'].append(deepcopy(self.v10[0]['structured']['facts'][1])),
                       lambda s: s['facts'][0].update(id='invented-id')):
            after = deepcopy(self.after); mutate(after[0]['structured']); self.adopt_after(after)
            with self.assertRaises(v9.ReviewLedgerError):
                maintenance.build_ledger(self.root, self.input_archive)

    def test_no_source_or_semantically_unrelated_rule_changes(self):
        for mutate in (lambda q: q.update(text='Abgeschnitten.'),
                       lambda q: q['source_segments'][0].update(end=1),
                       lambda q: q['structured']['rules'][0].update(id='changed-rule'),
                       lambda q: q['structured'].update(status='invented-status')):
            after = deepcopy(self.after); mutate(after[0]); self.adopt_after(after)
            with self.assertRaises(v9.ReviewLedgerError):
                maintenance.build_ledger(self.root, self.input_archive)

    def test_measure_version_is_string_and_only_permitted_measure_edit(self):
        for value in ({'id':'m1','title':'Original','classifications':[],'version':0.10},
                      {'id':'m1','title':'Changed','classifications':[],'version':'0.10'}):
            self.write('data/measures/m1.json', v10.encoded(value))
            with self.assertRaisesRegex(v9.ReviewLedgerError, 'only the new version string'):
                maintenance.build_ledger(self.root, self.input_archive)

    def test_unrelated_metadata_policy_vocabulary_sources_and_history_are_immutable(self):
        for name, content in [('data/classification_filter_policy.json',v10.encoded({'categories':['changed']})),
                              ('data/vocabularies.json',v10.encoded({'jrc':['changed']})),
                              ('data/annotations.json',v10.encoded([])),
                              ('web/pdf/doc-01.pdf',b'changed'),
                              (v10.PROPOSAL_PATH,b'{}\n')]:
            original=(self.root/name).read_bytes();self.write(name,content)
            with self.assertRaises(v9.ReviewLedgerError):maintenance.build_ledger(self.root,self.input_archive)
            self.write(name,original)
        metadata=json.loads((self.root/'data/metadata.json').read_bytes());metadata['source']='Different source'
        self.write('data/metadata.json',v10.encoded(metadata))
        with self.assertRaisesRegex(v9.ReviewLedgerError,'unrelated metadata'):
            maintenance.build_ledger(self.root,self.input_archive)

    def test_additive_changelog_has_no_fabricated_baseline_and_unknown_files_fail(self):
        self.finalize()
        for helper in (maintenance,v10,v9):
            with self.assertRaisesRegex(v9.ReviewLedgerError,'added in V10.1'):
                helper.baseline_bytes(self.root,'data/changelog.json')
        self.write('data/extra.json',b'{}\n')
        with self.assertRaisesRegex(v9.ReviewLedgerError,'canonical file set'):
            maintenance.validate_ledger(self.root)
        with self.assertRaisesRegex(v9.ReviewLedgerError,'canonical file set'):
            v10.validate_ledger(self.root)

    def test_tampered_history_receipt_proposal_and_counts_fail(self):
        ledger=self.finalize();ledger['preservation']['retired_fact_ids']=100
        self.write(maintenance.LEDGER_PATH,v10.encoded(ledger))
        with self.assertRaisesRegex(v9.ReviewLedgerError,'preservation counts'):
            maintenance.validate_ledger(self.root)
        ledger['preservation']['retired_fact_ids']=1;self.write(maintenance.LEDGER_PATH,v10.encoded(ledger))
        self.proposal['changes'][0]['groups'][0]['reason']='Changed after receipt';self.write_proposal()
        with self.assertRaisesRegex(v9.ReviewLedgerError,'proposal changed'):
            v9.baseline_bytes(self.root,self.relative)

    def test_wrong_archive_unknown_file_and_noncanonical_format_fail_before_receipt(self):
        wrong=self.base/'wrong.zip';wrong.write_bytes(self.input_archive.read_bytes()+b'extra')
        with self.assertRaisesRegex(v9.ReviewLedgerError,'baseline SHA-256'):
            maintenance.build_ledger(self.root,wrong)
        self.write('data/extra.json',b'{}\n')
        with self.assertRaisesRegex(v9.ReviewLedgerError,'outside the maintenance scope'):
            maintenance.build_ledger(self.root,self.input_archive)
        (self.root/'data/extra.json').unlink()
        malformed=json.dumps(self.after).encode('utf-8');self.write(self.relative,malformed)
        self.proposal['after_requirements_sha256']=v10.sha(malformed);self.write_proposal()
        with self.assertRaisesRegex(v9.ReviewLedgerError,'formatting changed'):
            maintenance.build_ledger(self.root,self.input_archive)


if __name__ == '__main__':
    unittest.main()
