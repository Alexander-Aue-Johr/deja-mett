"""Historical HIAP source distinctions on physical PDF pages 15–24, 34–40, 53–57.

These tests protect payment phases, local exceptions, mixtures and source
conflicts. They do not prove full legal applicability outside the 2007 source.
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class HessianHiap2007B1B4B7(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        read = lambda name: json.loads((ROOT / 'data' / name).read_text())
        cls.requirements = {r['id']: r for r in read('requirements.json')}
        cls.annotations = {a['id']: a for a in read('annotations.json')}
        cls.assertions = read('classification_assertions.json')['assertions']
        cls.relations = read('relations.json')
        cls.measures = {c: read(f'measures/he-2007-hiap-{c}-2007.json')
                        for c in ('b1', 'b2', 'b3', 'b4', 'b7')}
        cls.facts = {f['id']: f for r in cls.requirements.values()
                     for f in r.get('structured', {}).get('facts', [])}

    def req(self, slug):
        return self.requirements['req-he-hiap-2007-' + slug]

    def fact(self, slug):
        return self.facts['fact-he07-' + slug]

    def test_organic_phases_keep_one_rate_schedule_and_control_cap(self):
        req = self.req('b1-funding-object')
        phases = [self.fact('b1-' + p) for p in ('introduction', 'maintenance')]
        alternatives = [r for r in req['structured']['rules'] if r['kind'] == 'any']
        self.assertTrue(any({n['fact_id'] for n in r['args']} == {f['id'] for f in phases}
                            for r in alternatives))
        self.assertEqual((self.fact('b1-conversion-complete')['value'],
                          self.fact('b1-conversion-complete')['unit']), (24, 'month'))
        self.assertEqual(self.fact('b1-regulation-transition')['value'], '2009-01-01')
        payments = self.measures['b1']['payments']
        self.assertEqual(sorted(p['amount'] for p in payments if p['kind'] == 'variant'),
                         [120, 120, 160, 160, 320, 560])
        addon = next(p for p in payments if p['id'].endswith('-control'))
        cap = next(p for p in payments if p['id'].endswith('-control-cap'))
        self.assertEqual((addon['kind'], addon['amount'], addon['unit']), ('addon', 35, 'ha'))
        self.assertNotIn('amount_max', addon)
        self.assertEqual((cap['kind'], cap['amount'], cap['unit'], cap['period']),
                         ('cap', 530, 'operation', 'year'))

    def test_organic_other_animals_are_conditional_and_sanctions_are_calculation(self):
        rgv, gv = self.fact('b1-stocking-rgv'), self.fact('b1-other-animals-gv')
        self.assertEqual((rgv['value'], rgv['unit']), (0.3, 'rgv/ha'))
        self.assertEqual((gv['value'], gv['unit']), (0.3, 'gv/ha'))
        rule = next(r for r in self.req('b1-minimum-stocking')['structured']['rules']
                    if r['id'] == 'rule-he07-b1-alternative-other-animals')
        self.assertEqual(rule['kind'], 'if')
        self.assertEqual(rule['condition']['fact_id'], 'fact-he07-b1-other-animals-confirmation')
        self.assertEqual(rule['then']['fact_id'], gv['id'])
        sanctions = [a for a in self.assertions
                     if a.get('requirement_id') == 'req-he-hiap-2007-b1-animal-sanction-conversion']
        self.assertTrue(sanctions)
        self.assertTrue(all(a['context']['role'] == 'calculation' for a in sanctions))
        self.assertTrue(all(a['relation'] == 'animal_reference' for a in sanctions))
        self.assertFalse(self.measures['b1'].get('animal_types'))

    def test_organic_llh_gv_alternative_fulfils_rgv_rule_only_with_both_conditions(self):
        # Physical pages 15–16: other outdoor animals may fulfil the minimum.
        # Prior LLH confirmation and 0.3 GV/ha are conjunctive; neither alone
        # removes the ordinary 0.3 RGV/ha branch. This checks the authored
        # logical statement, not individual eligibility or a payment decision.
        req = self.req('b1-minimum-stocking')
        rule = next(r for r in req['structured']['rules']
                    if r['id'] == 'rule-he07-b1-stocking-unless-ban')

        def evaluate(node, true_facts):
            if node['op'] == 'fact':
                return node['fact_id'] in true_facts
            values = [evaluate(child, true_facts) for child in node['args']]
            if node['op'] == 'all':
                return all(values)
            if node['op'] == 'any':
                return any(values)
            self.fail('Unexpected rule operator: ' + node['op'])

        ordinary = 'fact-he07-b1-stocking-rgv'
        legal_ban = 'fact-he07-b1-stocking-law-exception'
        confirmation = 'fact-he07-b1-other-animals-confirmation'
        alternative_gv = 'fact-he07-b1-other-animals-gv'
        scenarios = [
            ('ordinary minimum', {ordinary}, True),
            ('statutory exclusion', {legal_ban}, True),
            ('confirmed GV alternative without RGV', {confirmation, alternative_gv}, True),
            ('confirmation without minimum', {confirmation}, False),
            ('GV without prior confirmation', {alternative_gv}, False),
            ('neither branch', set(), False),
        ]
        self.assertEqual(rule['kind'], 'unless')
        for label, true_facts, expected in scenarios:
            with self.subTest(case=label):
                self.assertEqual(evaluate(rule['body'], true_facts)
                                 or evaluate(rule['exception'], true_facts), expected)
        approval = self.fact('b1-other-animals-confirmation')
        self.assertEqual(approval.get('temporal'),
                         {'relative_to': 'Verpflichtungsbeginn', 'direction': 'before'})
        self.assertTrue(self.fact('b1-stocking-rgv')['conditional'])
        conversion = next(r for r in req['structured']['rules']
                          if r['id'] == 'rule-he07-b1-control-unless-conversion')
        self.assertEqual(conversion['body']['fact_id'], 'fact-he07-b1-counted-organic-animals')
        self.assertEqual(conversion['exception']['fact_id'], 'fact-he07-b1-conversion-counting')
        self.assertEqual({self.annotations[a]['page'] for a in rule['evidence']['source_refs']},
                         {15, 16})

    def test_organic_rgv_scope_includes_held_deer_without_redefining_eurostat_group(self):
        # Annex 1 includes Damwild in programme RGV. Eurostat A0011 is the
        # narrower cattle/sheep/goats/equidae group, so the full RGV statement
        # is represented by qualified livestock context, not group identity.
        assertion = next(a for a in self.assertions
                         if a['id'] == 'cla-he07-0d823328b6ea0525e3')
        self.assertEqual(assertion['class_id'], 'eurostat:animals:A0010')
        self.assertEqual(assertion['context']['role'], 'stocking_requirement')
        self.assertEqual(assertion['context']['mapping_status'], 'qualified')
        self.assertTrue(assertion['context']['conditional'])
        self.assertEqual(assertion['context']['review']['human'], 'not_reviewed')
        deer = self.facts['fact-he-hiap-2007-annex-rgv-gv-11-rgv']
        self.assertEqual(deer['value'], 0.08)
        self.assertTrue(set(assertion['source_refs']) & set(deer['evidence']['source_refs']))
        self.assertIn(28, {self.annotations[a]['page'] for a in assertion['source_refs']})

    def test_winter_cover_both_minima_and_following_year_stay_explicit(self):
        req = self.req('b2-minimum-and-cover')
        rule = next(r for r in req['structured']['rules'] if r['id'] == 'rule-he07-b2-two-minima')
        self.assertEqual(rule['kind'], 'all')
        self.assertEqual({n['fact_id'] for n in rule['args']},
                         {'fact-he07-b2-minimum-share', 'fact-he07-b2-minimum-area'})
        self.assertEqual((self.fact('b2-minimum-share')['value'], self.fact('b2-minimum-area')['value']),
                         (5, 1))
        cover, tillage = self.fact('b2-cover-window'), self.fact('b2-incorporation-window')
        self.assertEqual((cover['value'], cover['max_value']), ('10-01', '02-15'))
        self.assertTrue(cover['temporal']['wraps_year'])
        self.assertEqual((tillage['value'], tillage['max_value'], tillage['temporal']['year_offset']),
                         ('02-15', '04-15', 1))
        self.assertEqual(self.fact('b2-next-year-rotation')['temporal']['year_offset'], 1)

    def test_three_b3_payment_options_do_not_become_seed_species_measures(self):
        payments = self.measures['b3']['payments']
        self.assertEqual({p['id'].rsplit('-', 1)[-1]: p['amount'] for p in payments},
                         {'flowers': 55, 'crop': 452, 'mixture': 372})
        self.assertEqual(len(payments), 3)
        keys = [('life1', 34, 53, 33, 10), ('bee', 35, 54, 49, 10),
                ('dry', 36, 55, 49, 10), ('moist', 37, 56, 44, 10), ('wps', 38, 57, 20, 20)]
        for key, first, repeat, count, rate in keys:
            with self.subTest(mixture=key):
                req = self.req('b3-mixture-' + key)
                self.assertEqual(req['role'], 'source_context')
                shares = [f for f in req['structured']['facts'] if '-share-' in f['id']]
                self.assertEqual(len(shares), count)
                self.assertAlmostEqual(sum(f['value'] for f in shares), 100)
                self.assertEqual(self.fact('b3-mixture-' + key + '-rate')['value'], rate)
                for f in shares:
                    self.assertEqual(f['modality'], 'definition')
                    self.assertTrue(f['conditional'])
                    self.assertEqual({self.annotations[a]['page'] for a in f['evidence']['source_refs']},
                                     {first, repeat})
                self.assertFalse(any(a.get('requirement_id') == req['id'] for a in self.assertions))

    def test_grass_recipe_disagreement_is_retained_without_changing_either_source(self):
        general = self.fact('b3-strip-grass-share')
        self.assertEqual((general['operator'], general['value']), ('eq', 20))
        grass = [self.fact('b3-mixture-wps-share-' + n) for n in ('06', '08', '16')]
        self.assertEqual(sum(f['value'] for f in grass), 25)
        self.assertTrue(self.req('b3-strip-crop-options')['quality_notes'])
        self.assertTrue(self.req('b3-mixture-wps')['quality_notes'])
        exclusion = self.fact('b3-strip-protein-excluded')
        self.assertEqual(exclusion['modality'], 'condition')
        self.assertEqual(set(exclusion['value']), {'210', '220', '230'})

    def test_b4_bt_exception_is_local_and_does_not_require_the_written_approval(self):
        ban = self.fact('b4-no-same-target-pesticide')
        exceptions = {e['id']: e for e in ban['exceptions']}
        bt = exceptions['bt']
        self.assertEqual(bt['concept'], {'role': 'material', 'id': 'bt_preparation'})
        self.assertEqual(bt['applies_to'], [ban['subject']['id']])
        self.assertEqual(bt['condition_fact_ids'], ['fact-he07-b4-bt-exempt'])
        self.assertEqual(exceptions['approval']['condition_fact_ids'], ['fact-he07-b4-pesticide-approval'])
        rule = self.req('b4-other-pesticides')['structured']['rules'][0]
        self.assertEqual(rule['kind'], 'unless')
        self.assertEqual(rule['exception']['op'], 'any')
        self.assertEqual({n['fact_id'] for n in rule['exception']['args']},
                         {'fact-he07-b4-pesticide-approval', 'fact-he07-b4-bt-exempt'})

    def test_steep_vineyard_edges_and_zero_rate_remain_explicit(self):
        payments = self.measures['b7']['payments']
        self.assertEqual(sorted(p['amount'] for p in payments), [0, 1534, 1636, 1943, 2045, 2352])
        low = self.fact('b7-low-consolidated-lower')
        self.assertEqual((low['operator'], low['value']), ('gt', 30))
        self.assertEqual((self.fact('b7-low-consolidated-upper')['operator'],
                          self.fact('b7-low-consolidated-upper')['value']), ('lt', 40))
        for stage, lower in [('middle', 40), ('high', 45)]:
            f = self.fact('b7-' + stage + '-unconsolidated-lower')
            self.assertEqual((f['operator'], f['value']), ('gte', lower))
        self.assertEqual(self.fact('b7-exchange-not-consolidation')['value'], 'nicht flurbereinigt')

    def test_same_plot_and_same_area_combination_evidence_are_not_collapsed(self):
        relations = [r for r in self.relations
                     if r.get('conflict_group') == 'he-hiap07-b2-b3-special-scope']
        self.assertEqual(len(relations), 2)
        by_scope = {r['scope']: r for r in relations}
        self.assertEqual(by_scope['same_plot']['combination']['mode'], 'higher_only')
        self.assertEqual(by_scope['same_area']['type'], 'incompatible')
        self.assertEqual(by_scope['same_area']['status'], 'unresolved')
        for scope, expected_page in [('same_plot', 13), ('same_area', 40)]:
            self.assertIn(expected_page, {self.annotations[a]['page'] for a in by_scope[scope]['source_refs']})


if __name__ == '__main__':
    unittest.main()
