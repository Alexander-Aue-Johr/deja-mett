"""Regressions for the observed V6 source/history bugs and optional reanchoring."""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from tools.anchor_semantic_facts import make_anchors, preserved_annotation_ids, reviewed_source, source_refs_in
from tools.reconcile_requirements_v6 import load, validate

ROOT = Path(__file__).resolve().parents[1]


class ReconciliationV6Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.requirements = load(ROOT / 'data/requirements.json')
        cls.annotations = load(ROOT / 'data/annotations.json')
        cls.rows = {r['id']: r for r in cls.requirements}
        cls.measures = {p.stem: load(p) for p in (ROOT / 'data/measures').glob('*.json')}
        cls.applicability = load(ROOT / 'data/requirement_applicability.json')
        cls.manifest = load(ROOT / 'docs/audit_v6/data_reconciliation_manifest.json')

    def test_h33_has_one_source_faithful_minimum_with_separate_context_box(self):
        ids = self.measures['by-2014-h33-2015']['requirement_ids']
        correct = 'req-34b3acb45b33fb9d'
        old = 'req-de8697ea62044144'
        self.assertEqual(ids.count(correct), 1)
        self.assertNotIn(old, ids)
        self.assertEqual(self.rows[old]['lifecycle']['replaced_by'], [correct])
        self.assertEqual(self.requirements[1302]['id'], correct)
        self.assertEqual(self.requirements[1305]['id'], old)
        self.assertEqual(self.rows[correct]['text'], 'Förderkriterium ist, dass (K) die Mindestgröße einer Maßnahmenfläche 0,05 ha beträgt,')
        self.assertEqual(len(self.rows[correct]['source_refs']), 2)
        self.assertTrue(all('Teich-Sonderbestimmungen' not in self.rows[x]['text'] for x in ids))

    def test_alternative_mowing_dates_do_not_leak_to_other_table_rows(self):
        examples = [('by-2014-h21-2015', '06-01'), ('by-2014-f24-2015', '08-01'),
                    ('by-2007-g22-2012', '06-15'), ('by-2007-e25-2012', '09-01')]
        for mid, wanted in examples:
            with self.subTest(mid=mid):
                values = {f.get('value') for rid in self.measures[mid]['requirement_ids']
                          for f in self.rows[rid]['structured']['facts']
                          if f.get('subject', {}).get('id') == 'mowing_date' and f.get('operator') == 'gte'}
                self.assertEqual(values, {wanted})
        shared = self.rows['req-bbc941ed1dfd9b32']
        self.assertIn('H22/F22', shared['text'])
        self.assertIn(shared['id'], self.measures['by-2014-f22-2015']['requirement_ids'])

    def test_units_operators_and_frequency_survive_source_replacement(self):
        def facts(rid):
            return {f['id']: f for f in self.rows[rid]['structured']['facts']}
        tree = facts('req-85b5cd50caa13557')['fact-4155d1bc760556b2']
        self.assertEqual((tree['operator'], tree['value'], tree['unit']), ('lte', 100, 'tree/ha'))
        refill = facts('req-3c2a77889395b23c')['fact-1f209c4e8ae9fece']
        self.assertEqual((refill['operator'], refill['value'], refill['unit']), ('lte', 7, 'day'))
        frequency = facts('req-cd16b603d4a0aa2c')['fact-63fdfd27034c20aa']
        self.assertEqual((frequency['kind'], frequency['operator'], frequency['value']), ('frequency', 'gte', 3))
        self.assertEqual(frequency['temporal']['period'], {'value': 5, 'unit': 'year'})
        minimum = facts('req-76b8ab5dd17dd248')['fact-f3be66feae31c2ba']
        self.assertEqual((minimum['operator'], minimum['value'], minimum['unit']), ('gte', 10, 'head'))

    def test_nw_distinct_minima_and_uncertain_table_denominator_remain_distinct(self):
        minima = [self.rows[x] for x in ['req-beddd986a7bf2d1b', 'req-d9cbc793555850bf']]
        self.assertTrue(all(r.get('lifecycle', {}).get('status') != 'superseded' for r in minima))
        self.assertIn('0,1', minima[0]['text'])
        self.assertIn('0,01', minima[1]['text'])
        self.assertNotEqual(minima[0]['source_refs'], minima[1]['source_refs'])
        ambiguous = self.rows['req-6909b176ec2ca601']
        self.assertEqual(ambiguous['review']['status'], 'reviewed_ambiguous')
        self.assertEqual(ambiguous['source_fidelity']['status'], 'table_transcription')
        self.assertNotIn('sonstige Bedingungen und Kleinstflächenausnahme siehe Auflagen', ambiguous['text'])

    def test_all_active_history_and_source_links_validate(self):
        errors = validate(self.manifest, self.requirements, self.annotations,
                          self.applicability, self.measures)
        self.assertEqual(errors, [])
        for r in self.requirements:
            for revision in r.get('source_revisions', []):
                if revision.get('version') == '6.0.0':
                    self.assertTrue(revision.get('source_refs'))

    def test_optional_reanchoring_preserves_reviewed_and_retired_data_in_isolated_copy(self):
        paths = [ROOT / 'data/requirements.json', ROOT / 'data/annotations.json']
        hashes = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
        protected_ids = preserved_annotation_ids(self.requirements, self.annotations)
        protected_annotations = {a['id']: a for a in self.annotations if a['id'] in protected_ids}
        protected_requirements = {r['id']: r for r in self.requirements
                                  if reviewed_source(r) or r.get('lifecycle', {}).get('status') == 'superseded'}
        with tempfile.TemporaryDirectory(prefix='deja-mett-v6-anchor-check-') as folder:
            target = Path(folder)
            (target / 'data').mkdir()
            (target / 'docs').mkdir()
            for p in paths:
                shutil.copyfile(p, target / 'data' / p.name)
            shutil.copytree(ROOT / 'data/measures', target / 'data/measures')
            report = make_anchors(target, apply=True)
            new_requirements = load(target / 'data/requirements.json')
            new_annotations = load(target / 'data/annotations.json')
            rmap = {r['id']: r for r in new_requirements}
            amap = {a['id']: a for a in new_annotations}
            self.assertEqual(len(amap), len(new_annotations), 'No duplicate source IDs after a rebuild')
            self.assertEqual([r['id'] for r in new_requirements], [r['id'] for r in self.requirements])
            for rid, before in protected_requirements.items():
                self.assertEqual(rmap[rid], before, rid)
            for aid, before in protected_annotations.items():
                self.assertEqual(amap.get(aid), before, aid)
            for req in new_requirements:
                old_refs = source_refs_in(req.get('source_revisions', []))
                self.assertFalse((old_refs & {a['id'] for a in self.annotations}) - set(amap))
            self.assertEqual(report['superseded_requirements_skipped'], 65)
            self.assertEqual(report['reviewed_source_requirements_preserved'], 99)
            self.assertGreater(report['new_annotations'], 0, 'Unreviewed active facts still run through normal alignment')
        for p in paths:
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), hashes[p], 'Final canonical files were not touched')


if __name__ == '__main__':
    unittest.main()
