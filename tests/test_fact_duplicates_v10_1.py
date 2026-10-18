"""Semantic regression gates for the finite V10 duplicate review."""
import copy
import hashlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from audit_fact_duplicates_v10_1 import active, encoded, protected_check, reference_rewrite


class FactDuplicatesV10_1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.proposal = json.loads((ROOT / 'docs/audit_v10_1/duplicate_review_proposal.json').read_text(encoding='utf-8'))
        cls.records = json.loads((ROOT / 'data/requirements.json').read_text(encoding='utf-8'))
        cls.baseline = copy.deepcopy(cls.records)
        cls.after = copy.deepcopy(cls.records)
        for change in cls.proposal['changes']:
            i = change['requirement_index']
            cls.baseline[i] = change['before']
            cls.after[i] = change['after']

    def facts(self, index):
        return self.after[index]['structured']['facts']

    def test_exact_replay_hashes(self):
        self.assertEqual(hashlib.sha256(encoded(self.baseline)).hexdigest(), self.proposal['baseline_requirements_sha256'])
        self.assertEqual(hashlib.sha256(encoded(self.after)).hexdigest(), self.proposal['after_requirements_sha256'])

    def test_only_explicit_finite_changes_and_lossless_history(self):
        self.assertEqual(protected_check(self.baseline, self.after), [])
        for change in self.proposal['changes']:
            ids = {f['id'] for f in change['after']['structured']['facts']}
            histories = change['after']['structured'].get('fact_history', [])
            for item in histories:
                self.assertIn(item['replacement_fact_id'], ids)
                self.assertNotIn(item['original_fact']['id'], ids)
                self.assertEqual(item['original_fact'], change['before']['structured']['facts'][item['original_index']])

    def test_pond_example_single_plot_area_and_single_mirror(self):
        facts = self.facts(520)
        self.assertEqual(len(facts), 1)
        self.assertEqual(facts[0]['subject']['id'], 'plot_area')
        self.assertEqual((facts[0]['operator'], facts[0]['value'], facts[0]['unit']), ('gte', .05, 'ha'))
        self.assertEqual(len(self.after[520]['constraints']), 1)
        refs = {ref for f in self.baseline[520]['structured']['facts'] for ref in f['evidence']['source_refs']}
        self.assertEqual(set(facts[0]['evidence']['source_refs']), refs)

    def test_range_keeps_both_limits_once(self):
        facts = self.facts(73)
        self.assertEqual(len(facts), 1)
        self.assertEqual((facts[0]['subject']['id'], facts[0]['operator'], facts[0]['value'], facts[0]['max_value']), ('main_crop_share', 'between', 10, 30))
        self.assertEqual(facts[0]['temporal']['recurrence'], 'annual')
        fodder = next(f for f in self.facts(1588) if f['subject']['id'] == 'fodder_main_crop_share')
        self.assertEqual(fodder['subject']['normalized']['topic'], 'crop_management')
        self.assertEqual(fodder['scope']['area_basis'], 'arable_land')
        self.assertEqual((fodder['operator'], fodder['value'], fodder['unit']), ('lte', 40, 'percent'))

    def test_units_are_not_discarded(self):
        self.assertEqual([(f['value'], f['unit']) for f in self.facts(317)], [(20, 'cm')])
        self.assertEqual([(f['value'], f['unit']) for f in self.facts(261)], [(100, 'tree/ha')])

    def test_different_denominators_and_legal_objects_preserved(self):
        for index in [28, 686, 1034, 1241, 1566, 1903, 1967]:
            self.assertEqual(self.after[index], self.baseline[index])
        self.assertNotEqual(self.facts(1034)[0]['applies_to'], self.facts(1034)[1]['applies_to'])

    def test_independent_greening_variants_keep_their_own_widths(self):
        for index in [1128, 1232, 1243]:
            facts = self.facts(index)[:3]
            self.assertEqual([f['value'] for f in facts], [20, 20, 10])
            self.assertEqual([f['operator'] for f in facts], ['lte'] * 3)
            self.assertEqual(len({f['scope']['basis'] for f in facts}), 3)

    def test_seed_species_share_and_total_grass_share_remain_distinct(self):
        a, b = self.facts(1145)[2:4]
        self.assertEqual((a['operator'], b['operator']), ('lte', 'lte'))
        self.assertEqual((a['value'], b['value']), (60, 60))
        self.assertNotEqual(a['subject']['label'], b['subject']['label'])
        self.assertNotEqual(a['scope'], b['scope'])
        self.assertNotIn('Gewichtsanteil', a['subject']['label'])

    def test_first_and_second_cut_keep_event_identity(self):
        first = next(f for f in self.facts(1851) if f['subject']['id'] == 'mowing_date')
        second = next(f for f in self.facts(1893) if f['subject']['id'] == 'mowing_date')
        self.assertEqual(first['temporal']['event'], 'first_mowing')
        self.assertEqual(second['temporal']['event'], 'second_mowing')
        self.assertEqual(len(self.facts(1858)), 3)
        self.assertIn('abschluss_fr_hjahrsbearbeitung', [f['subject']['id'] for f in self.facts(1858)])

    def test_retention_and_approval_period_are_not_merged(self):
        facts = self.facts(586)
        self.assertEqual(len(facts), 2)
        self.assertEqual({f['operator'] for f in facts}, {'eq', 'gte'})
        self.assertEqual({f['subject']['id'] for f in facts}, {'commitment_period', 'retention_period'})

    def test_excluded_dates_and_activity_dates_not_confused(self):
        facts = self.facts(465)
        self.assertEqual(len(facts), 1)
        self.assertEqual(facts[0]['subject']['id'], 'management_rest')
        self.assertEqual(facts[0]['modality'], 'prohibition')
        self.assertEqual(facts[0]['temporal']['end_event'], 'agreed_mowing_date')
        self.assertEqual(self.facts(288)[1]['subject']['id'], 'mulching')
        self.assertEqual(self.facts(288)[1]['modality'], 'permission')

    def test_example_does_not_become_an_operational_fertilizer_ban(self):
        self.assertTrue(all(f['modality'] == 'definition' for f in self.facts(735)))
        self.assertTrue(all(f['scope']['role'] == 'illustrative_example' for f in self.facts(735)))

    def test_paired_inventory_excludes_embedded_history(self):
        inventory = self.proposal['inventory']['counts']
        self.assertEqual(inventory['active_requirements']['facts'], 3599)
        self.assertGreater(inventory['embedded_requirement_history']['multi_fact_arrays'], 0)
        actual_pairs = sum(len(r.get('structured', {}).get('facts', [])) * (len(r.get('structured', {}).get('facts', [])) - 1) // 2
                           for r in self.baseline if active(r))
        self.assertEqual(inventory['active_requirements']['pairs'], actual_pairs)
        self.assertEqual(sum(self.proposal['pair_counts']['active'].values()), actual_pairs)

    def test_reference_rewrite_is_typed_and_preserves_original_prose(self):
        node = {'fact_id': 'old', 'source_refs': ['old'], 'label': 'old',
                'temporal': {'related_action_ids': ['old', 'new']},
                'condition': {'op': 'fact', 'fact_id': 'old'}}
        updated = reference_rewrite(node, {'old': 'new'})
        self.assertEqual(updated['fact_id'], 'new')
        self.assertEqual(updated['source_refs'], ['old'])
        self.assertEqual(updated['label'], 'old')
        self.assertEqual(updated['temporal']['related_action_ids'], ['new'])


if __name__ == '__main__':
    unittest.main()
