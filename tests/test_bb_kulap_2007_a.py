"""Funding distinctions in the actual Brandenburg/Berlin KULAP 20.11.2007 source.

These tests protect scope, alternatives and payment units; they do not certify
complete source extraction or replace a review of the unchanged PDF.
"""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))


def evaluate(node, true_facts):
    if node['op'] == 'fact':
        return node['fact_id'] in true_facts
    if node['op'] == 'not':
        return not evaluate(node['arg'], true_facts)
    values = [evaluate(n, true_facts) for n in node['args']]
    return any(values) if node['op'] == 'any' else all(values)


class BrandenburgBerlinKULAP2007ATests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.measures = {m['code']: m for p in (ROOT / 'data/measures').glob('bb-2007-kulap-a*-2007.json')
                        for m in [json.loads(p.read_text(encoding='utf-8'))]}
        cls.requirements = {r['id']: r for r in read('requirements.json')}
        cls.relations = read('relations.json')

    def req(self, code, slug):
        return self.requirements[f'req-bb-kulap-2007-{code.lower()}-{slug}']

    def fact(self, code, slug, name):
        return next(f for f in self.req(code, slug)['structured']['facts'] if f['id'].endswith('-' + name))

    def test_five_measures_cover_both_lands_without_variant_records(self):
        self.assertEqual(set(self.measures), {'A1', 'A2', 'A3', 'A4', 'A5'})
        for m in self.measures.values():
            self.assertEqual(m['region_ids'], ['BB', 'BE'])
            self.assertEqual(m['period_id'], 'p2007')
            self.assertEqual(m['record_scope'], 'measure')
            self.assertIn('2007', m['edition'])
        self.assertEqual([len(self.measures[c]['payments']) for c in ['A1', 'A2', 'A3', 'A4', 'A5']], [1, 1, 2, 2, 5])

    def test_a1_distinguishes_fertiliser_equivalent_holding_and_pasture_stocking(self):
        manure = self.fact('A1', 'manure-limit', 'limit')
        holding = self.fact('A1', 'holding-stocking', 'range')
        pasture = self.fact('A1', 'pasture-stocking', 'maximum')
        self.assertEqual((manure['operator'], manure['value'], manure['unit']), ('lte', 1.4, 'gv/ha'))
        self.assertEqual(manure['subject']['normalized']['material'], 'farm_manure')
        self.assertEqual(manure['scope']['area_basis'], 'permanent_grassland_area')
        self.assertEqual((holding['value'], holding['max_value'], holding['unit']), (0.3, 1.4, 'rgv/ha'))
        self.assertEqual(holding['scope']['area_basis'], 'fodder_area')
        self.assertEqual(pasture['scope']['area_basis'], 'grazing_area')
        self.assertEqual(pasture['value'], 1.4)

    def test_a1_mowing_requires_removal_and_use_while_grazing_is_alternative(self):
        r = self.req('A1', 'annual-use')
        facts = {f['id'].removeprefix('fact-bb-kulap-2007-a1-annual-use-'): f['id'] for f in r['structured']['facts']}
        tree = next(x['body'] for x in r['structured']['rules'] if x['id'].endswith('-annual-choice'))
        fixed = {facts['frequency'], facts['deadline']}
        self.assertTrue(evaluate(tree, fixed | {facts['graze']}))
        self.assertFalse(evaluate(tree, fixed | {facts['mow']}))
        self.assertFalse(evaluate(tree, fixed | {facts['mow'], facts['remove']}))
        self.assertTrue(evaluate(tree, fixed | {facts['mow'], facts['remove'], facts['use']}))
        care = next(x for x in r['structured']['rules'] if x['id'].endswith('-care-if-grazed'))
        exclusive = self.fact('A1', 'annual-use', 'exclusive-grazing')['id']
        grounds = self.fact('A1', 'annual-use', 'nature-obstacle')['id']
        approval = self.fact('A1', 'annual-use', 'nature-confirmation')['id']
        self.assertFalse(evaluate(care['condition'], set()))
        self.assertTrue(evaluate(care['condition'], {exclusive}))
        self.assertTrue(evaluate(care['condition'], {exclusive, grounds}))
        self.assertFalse(evaluate(care['condition'], {exclusive, grounds, approval}))

    def test_a1_pesticide_exception_remains_bound_to_the_prohibition(self):
        r = self.req('A1', 'pesticides')
        ban = self.fact('A1', 'pesticides', 'ban')
        self.assertEqual(ban['modality'], 'prohibition')
        self.assertEqual(ban['exception_status'], 'documented')
        ex = ban['exceptions'][0]
        self.assertEqual(ex['applies_to'], [ban['subject']['id']])
        self.assertEqual(len(ex['condition_fact_ids']), 3)
        condition_ids = set(ex['condition_fact_ids'])
        rule = next(x for x in r['structured']['rules'] if x['kind'] == 'unless')
        self.assertTrue(evaluate(rule['exception'], condition_ids))
        for missing in condition_ids:
            self.assertFalse(evaluate(rule['exception'], condition_ids - {missing}))

    def test_a2_four_species_is_only_one_outside_natura_alternative(self):
        r = self.req('A2', 'area-eligibility')
        fs = {f['id'].rsplit('-', 1)[-1]: f['id'] for f in r['structured']['facts']}
        tree = r['structured']['rules'][0]['body']
        self.assertTrue(evaluate(tree, {fs['selection'], fs['natura']}))
        self.assertFalse(evaluate(tree, {fs['selection'], fs['outside']}))
        for option in ['sensitive', 'biotope', 'species']:
            self.assertTrue(evaluate(tree, {fs['selection'], fs['outside'], fs[option]}))
        self.assertEqual(self.fact('A2', 'area-eligibility', 'species')['value'], 4)
        exclusions = [x for x in self.relations if x['id'].startswith('rel-bb-kulap-2007-a2-excludes-')]
        self.assertEqual({x['to'] for x in exclusions}, {'bb-2007-kulap-a1-2007', 'bb-2007-kulap-b2-2007'})
        self.assertTrue(all(x['type'] == 'incompatible' and x['scope'] == 'same_operation' for x in exclusions))

    def test_a3_geometry_and_optional_mower_addon_are_distinct(self):
        self.assertEqual([(p['amount'], p['kind']) for p in self.measures['A3']['payments']], [(75, 'base'), (20, 'addon')])
        trigger = self.fact('A3', 'mowing-blocks', 'trigger-width')
        self.assertEqual((trigger['value'], trigger['operator']), (100, 'gt'))
        self.assertEqual(self.fact('A3', 'mowing-blocks', 'block-width')['value'], 80)
        self.assertEqual(self.fact('A3', 'mowing-blocks', 'strip-width')['value'], 3)
        self.assertTrue(self.fact('A3', 'water-edge-strip', 'maximum-width')['conditional'])
        self.assertEqual(self.fact('A3', 'water-edge-strip', 'maximum-width')['value'], 5)
        share = self.fact('A3', 'water-edge-strip', 'share')
        self.assertEqual((share['operator'], share['value']), ('eq', 1))
        self.assertIn('je Betrieb', share['scope']['denominator'])

    def test_a4_stocking_denominators_and_two_exclusive_rate_categories(self):
        rates = {p['amount']: p for p in self.measures['A4']['payments']}
        self.assertEqual(set(rates), {165, 220})
        self.assertIn('nicht beihilfefähig', rates[220]['conditions'])
        self.assertTrue(all(p['kind'] == 'variant' for p in rates.values()))
        minimum = self.fact('A4', 'stocking', 'holding-min')
        maximum = self.fact('A4', 'stocking', 'pasture-max')
        self.assertEqual((minimum['value'], maximum['value']), (0.2, 1))
        self.assertIn('einschließlich beantragter Pflegefläche', minimum['scope']['basis'])
        self.assertIn('Pflegefläche', maximum['scope']['basis'])
        self.assertEqual(self.fact('A4', 'additional-care', 'mow')['modality'], 'permission')

    def test_a5_does_not_confuse_understorey_trees_age_and_payment_cap(self):
        rows = {p['id'].replace('pay-bb-kulap-2007-a5-', ''): p for p in self.measures['A5']['payments']}
        self.assertEqual((rows['understorey']['amount'], rows['understorey']['unit']), (50, 'ha'))
        self.assertEqual((rows['young-tree-care']['amount'], rows['young-tree-care']['unit']), (10, 'tree'))
        self.assertEqual((rows['mature-tree-care']['amount'], rows['mature-tree-care']['unit']), (15, 'tree'))
        self.assertEqual((rows['replacement']['amount'], rows['replacement']['period']), (38, 'once'))
        self.assertEqual((rows['tree-care-cap']['amount'], rows['tree-care-cap']['kind']), (850, 'cap'))
        self.assertIn('Unterwuchszahlung a fällt nicht', rows['tree-care-cap']['conditions'])
        window = self.fact('A5', 'understorey-use', 'window')
        self.assertEqual((window['operator'], window['value'], window['max_value']), ('between', '06-15', '10-15'))
        young = self.fact('A5', 'young-tree-pruning', 'frequency')
        mature = self.fact('A5', 'mature-tree-pruning', 'frequency')
        self.assertEqual(young['aggregation'], 'je Jahr')
        self.assertEqual(mature['aggregation'], 'im Verpflichtungszeitraum')
        water = self.fact('A5', 'young-tree-care', 'water')
        self.assertIn('ausschließlich im 1.', water['scope']['applies_when'])


if __name__ == '__main__':
    unittest.main()
