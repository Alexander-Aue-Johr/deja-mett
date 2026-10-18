"""Audit regressions for the individually reviewed former no-fact group B."""
import hashlib
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('review_v3_b', ROOT / 'tools/review_v3_b.py')
review_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review_module)


class ReviewAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inventory = json.loads((ROOT / 'analysis/review_v3_b/inventory.json').read_text(encoding='utf-8'))
        cls.patch = review_module.build(cls.inventory)
        cls.by_id = {p['requirement_id']: p for p in cls.patch}
        cls.by_n = {row['n']: cls.by_id[row['id']] for row in cls.inventory}

    def test_every_original_id_reviewed_once_with_its_original_hash(self):
        self.assertEqual(len(self.patch), 508)
        self.assertEqual(len(self.by_id), 508)
        self.assertEqual(set(self.by_id), {row['id'] for row in self.inventory})
        for row in self.inventory:
            patch = self.by_id[row['id']]
            self.assertEqual(patch['input_sha256'], hashlib.sha256(row['text'].encode()).hexdigest())
            self.assertTrue(patch['review']['reason'])
            for item in patch['facts'] + patch['rules']:
                evidence = item['evidence']; span = evidence['source_span']
                self.assertEqual(row['text'][span['start']:span['end']], evidence['quote'])
                self.assertTrue(set(evidence['source_refs']) <= set(row['source_refs']))

    def test_published_patch_is_exactly_reproducible(self):
        expected = json.dumps(self.patch, ensure_ascii=False, indent=2) + '\n'
        self.assertEqual((ROOT / 'data/review_v3_b.json').read_text(encoding='utf-8'), expected)

    def test_sanctions_and_equivalence_tables_supply_no_management_numbers(self):
        for row in self.inventory:
            if row['doc'] in {'doc-05', 'doc-08', 'doc-13'} or row['n'] == 469:
                patch = self.by_n[row['n']]
                self.assertEqual(patch['review']['status'], 'reviewed_no_fact')
                self.assertEqual(patch['facts'], [])
        for n in [40, 44, 48, 52, 150, 154, 185, 221, 225, 308, 315, 334, 490]:
            self.assertEqual(self.by_n[n]['facts'], [], n)

    def test_qualifying_heading_distance_is_preserved(self):
        for n in [198, 201]:
            fact = self.by_n[n]['facts'][0]
            self.assertEqual((fact['operator'], fact['value'], fact['unit'], fact['modality']), ('gte', 5, 'km', 'condition'))
            self.assertIn('Einfache Anfahrt', fact['subject']['label'])

    def test_annual_strip_maintenance_is_alternative_not_three_duties(self):
        row = self.by_n[69]
        self.assertEqual(len(row['facts']), 3)
        self.assertTrue(all(f['kind'] == 'frequency' and f['value'] == 1 and f['temporal']['recurrence'] == 'annual' for f in row['facts']))
        self.assertEqual(row['rules'][0]['kind'], 'require')
        self.assertEqual(row['rules'][0]['body']['op'], 'any')

    def test_sowing_year_summering_has_correct_share_window_and_scope(self):
        row = self.by_n[323]
        share = next(f for f in row['facts'] if f['kind'] == 'quantity')
        window = next(f for f in row['facts'] if f['kind'] == 'date')
        self.assertEqual((share['operator'], share['value'], share['unit']), ('lte', 50, 'percent'))
        self.assertEqual((window['operator'], window['value'], window['max_value']), ('between', '05-01', '09-01'))
        self.assertEqual(share['temporal']['anchor'], 'erstes Verpflichtungsjahr')

    def test_starter_fertilizer_exception_does_not_lift_pesticide_ban(self):
        row = self.by_n[378]
        bans = [f for f in row['facts'] if f['operator'] == 'prohibited']
        self.assertEqual(len(bans), 2)
        rule = row['rules'][0]
        subject = next(f['subject']['label'] for f in bans if f['id'] == rule['body']['fact_id'])
        self.assertIn('Stickstoff', subject)
        self.assertNotIn('Pflanzenschutz', subject)
        self.assertEqual(len(rule['exception']['args']), 3)

    def test_five_workdays_are_conditional_permission_not_calendar_days(self):
        row = self.by_n[471]
        fact = next(f for f in row['facts'] if f['kind'] == 'duration')
        self.assertEqual((fact['operator'], fact['value'], fact['unit'], fact['modality']), ('lte', 5, 'working_day', 'permission'))
        self.assertEqual(row['rules'][0]['implication'], 'necessary_condition')
        self.assertEqual(len(row['rules'][0]['then']['args']), 4)

    def test_compensation_examples_are_not_imposed_as_duties(self):
        for n in range(491, 497):
            self.assertEqual(self.by_n[n]['review']['status'], 'reviewed_no_fact')
            self.assertEqual(self.by_n[n]['facts'], [])

    def test_broken_source_fragments_are_not_guessed(self):
        for n in [66, 237, 301, 318, 361]:
            self.assertEqual(self.by_n[n]['review']['status'], 'reviewed_ambiguous')
            self.assertEqual(self.by_n[n]['facts'], [])


if __name__ == '__main__':
    unittest.main()
