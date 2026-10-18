"""Semantic regressions for the finite PDF review, independent of UI labels."""
import copy
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('review_data_v10', ROOT / 'tools/review_data_v10.py')
REVIEW = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REVIEW)


class ReviewedDataV10(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads((ROOT / 'docs/audit_v10/data_review_proposal.json').read_text(encoding='utf-8'))
        cls.changes = {x['requirement_id']: x for x in cls.plan['requirements']}
        cls.sources = {a['id']: a for a in json.loads((ROOT / 'data/annotations.json').read_text(encoding='utf-8'))}
        cls.source_texts = {q['id']: q['text'] for q in json.loads((ROOT / 'data/requirements.json').read_text(encoding='utf-8'))}

    def after(self, rid):
        return self.changes[rid]['after']

    def test_p22_preserves_one_fact_with_both_prohibited_targets(self):
        q = self.after('req-9020741d4d3e7da7')
        self.assertEqual(len(q['structured']['facts']), 1)
        f = q['structured']['facts'][0]
        self.assertEqual(f['id'], 'fact-379760478b782ec7')
        self.assertEqual(f['subject']['id'], 'fertiliser_application')
        self.assertEqual([s['id'] for s in f['subject']['items']], ['mineral_fertilizer', 'organic_fertilizer'])
        self.assertEqual((f['operator'], f['modality']), ('prohibited', 'prohibition'))
        manure, lime = f['exceptions']
        self.assertEqual(manure['applies_to'], ['organic_fertilizer'])
        self.assertEqual(manure['qualifier'], 'von Huf- und Klauentieren')
        self.assertFalse(manure['conditional'])
        self.assertTrue(lime['conditional'])
        self.assertNotIn('condition', lime)
        self.assertEqual(q['structured']['status'], 'partial')

    def test_historical_manure_rule_is_not_silently_narrowed_to_hoof_animals(self):
        old = self.after('req-f02417514a4bc30e')['structured']['facts'][0]
        manure = next(e for e in old['exceptions'] if e['label'] == 'Festmist')
        self.assertNotIn('qualifier', manure)
        self.assertNotEqual(manure['id'], self.after('req-9020741d4d3e7da7')['structured']['facts'][0]['exceptions'][0]['id'])

    def test_old_overlapping_facts_are_two_actual_targets_not_duplicates(self):
        for rid in ['req-1e68a141b0a25bba', 'req-1bebfef624d66b3a']:
            facts = self.after(rid)['structured']['facts']
            self.assertEqual(len(facts), 2)
            self.assertEqual({f['subject']['id'] for f in facts}, {'mineral_fertilizer', 'organic_fertilizer'})
            organic = next(f for f in facts if f['subject']['id'] == 'organic_fertilizer')
            self.assertEqual(organic['exceptions'][0]['applies_to'], ['organic_fertilizer'])

    def test_spot_treatment_does_not_license_fertilisation_or_blanket_pesticides(self):
        for rid in ['req-6add5cec4d6544d6', 'req-6121b0d90392755e']:
            facts = self.after(rid)['structured']['facts']
            fertilizer = next(f for f in facts if f['subject']['id'] == 'fertilizer')
            self.assertEqual(fertilizer['modality'], 'prohibition')
            pesticide = next(f for f in facts if f['subject']['id'] == 'pesticides_prohibition')
            self.assertEqual(pesticide['modality'], 'prohibition')
            spot = next(f for f in facts if f['subject']['id'] == 'spot_treatment')
            self.assertEqual(spot['modality'], 'permission')
            self.assertTrue(spot['conditional'])
        a35 = self.after('req-7d6f2db537f04f0e')['structured']['facts']
        self.assertEqual(a35[0]['modality'], 'prohibition')
        self.assertEqual({f['subject']['normalized']['topic'] for f in a35}, {'fertilisation', 'plant_protection', 'soil_management'})

    def test_late_mowing_prohibitions_do_not_leak_to_other_siblings(self):
        q = self.after('req-480f444f4a1b1c2d')
        for f in q['structured']['facts']:
            if f['subject']['id'] in {'fertilizer', 'pesticides_prohibition', 'spot_treatment'}:
                self.assertEqual(f['applies_to']['measure_codes'], ['G24', 'G25'])

    def test_maintenance_fertilisation_keeps_year_boundary_and_conditional(self):
        q = self.after('req-9282de1515fa1c41')
        permission = next(f for f in q['structured']['facts'] if f['kind'] == 'action')
        self.assertEqual(permission['modality'], 'permission')
        self.assertTrue(permission['conditional'])
        self.assertEqual(permission['temporal']['within'], '1. Verpflichtungsjahr')
        ban = self.after('req-d02aaf1cdb97d626')['structured']['facts'][0]
        self.assertEqual(ban['temporal']['within'], 'Verpflichtungsjahre 2–5')

    def test_permitted_grass_share_and_ea_frequency_scope(self):
        q = self.after('req-1f29bfab6b892e0e')
        share = next(f for f in q['structured']['facts'] if f['subject']['id'] == 'grass_strip_share')
        self.assertEqual(share['modality'], 'permission')
        self.assertEqual((share['operator'], share['value'], share['unit']), ('lte', 20, 'percent'))
        frequency = next(f for f in q['structured']['facts'] if f['kind'] == 'frequency')
        self.assertIn('F26', frequency['applies_to']['measure_codes'])
        self.assertNotIn('F22', frequency['applies_to']['measure_codes'])
        self.assertEqual(frequency['temporal']['recurrence'], 'annual')

    def test_source_identity_and_existing_fact_positions_survive(self):
        for change in self.plan['requirements']:
            before, after = change['before'], change['after']
            for field in ['id', 'text', 'source_refs', 'source_segments']:
                self.assertEqual(before.get(field), after.get(field), (before['id'], field))
            old_ids = [f['id'] for f in before['structured']['facts']]
            self.assertEqual(old_ids, [f['id'] for f in after['structured']['facts'][:len(old_ids)]])
            for f in after['structured']['facts']:
                subjects = {s['id'] for s in f['subject'].get('items', [])} or {f['subject']['id']}
                for e in f.get('exceptions', []):
                    self.assertLessEqual(set(e['applies_to']), subjects)
                    self.assertIsInstance(e['conditional'], bool)
                    self.assertTrue(all(ref in self.sources for ref in e['evidence']['source_refs']))
                    source = e['evidence']
                    if 'source_span' in source:
                        text = self.source_texts[source['requirement_id']] if source.get('requirement_id') else after['text']
                        span = source['source_span']
                        self.assertEqual(source['quote'], text[span['start']:span['end']])
                    if source.get('requirement_id'):
                        self.assertLessEqual(set(source['source_refs']), set(f['evidence'].get('context_source_refs', [])))
                ev = f['evidence']
                if 'source_span' in ev:
                    span = ev['source_span']
                    self.assertEqual(ev['quote'], after['text'][span['start']:span['end']])

    def test_only_genuine_general_bans_move_from_two_specific_leaves(self):
        self.assertEqual({c['measure_id'] for c in self.plan['measures']}, {'by-2007-z21-2012', 'by-2007-g26-2012'})
        for change in self.plan['measures']:
            c = next(c for c in change['after']['classifications'] if c['scheme'] == 'jrc')
            self.assertEqual(c['class_ids'], ['jrc:F11X'])
            self.assertTrue(all(ref in self.sources for ref in c['source_refs']))

    def test_replay_and_check_validate_exact_baseline_and_after_state(self):
        current = json.loads((ROOT / 'data/requirements.json').read_text(encoding='utf-8'))
        baseline = copy.deepcopy(current)
        for c in self.plan['requirements']:
            baseline[c['index']] = c['before']
        self.assertEqual(hashlib.sha256(REVIEW.encoded(baseline)).hexdigest(), self.plan['baseline_requirements_sha256'])
        with tempfile.TemporaryDirectory(prefix='deja v10 data review ') as temporary:
            root = Path(temporary)
            (root / 'data/measures').mkdir(parents=True)
            (root / 'data/requirements.json').write_bytes(REVIEW.encoded(baseline))
            for c in self.plan['measures']:
                (root / c['path']).write_bytes(REVIEW.encoded(c['before']))
            REVIEW.apply_proposal(root, self.plan)
            REVIEW.apply_proposal(root, self.plan, check=True)
            self.assertEqual(hashlib.sha256((root / 'data/requirements.json').read_bytes()).hexdigest(), self.plan['after_requirements_sha256'])
            with self.assertRaises(ValueError):
                REVIEW.apply_proposal(root, self.plan)


if __name__ == '__main__':
    unittest.main()
