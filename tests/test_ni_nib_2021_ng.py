"""Source-specific regressions for NG1–NG4, NiB-AUM edition 01.03.2021.

The tests preserve the materially different zones, time windows, optional
payment branches and area denominators. They can also inspect a private staging
fragment before the canonical shared files have been integrated.
"""
import json
import os
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'req-ni-nib-2021-'
FACT = 'fact-ni-nib-2021-'


def mid(n):
    return f'ni-2014-nib-aum-ng{n}-2021'


def evaluate(node, selected):
    if node['op'] == 'fact':
        return node['fact_id'] in selected
    if node['op'] == 'not':
        return not evaluate(node['arg'], selected)
    parts = [evaluate(child, selected) for child in node['args']]
    return all(parts) if node['op'] == 'all' else any(parts)


class NiBAumNG2021(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        read = lambda path: json.loads(path.read_text(encoding='utf-8'))
        fragment = os.environ.get('DEJA_METT_NG_FRAGMENT')
        if fragment:
            data = read(Path(fragment))
            cls.measures = {m['code']: m for m in data['measures']}
            cls.requirements = {r['id']: r for r in data['requirements']}
            cls.annotations = {a['id']: a for a in data['annotations']}
            cls.assertions = data['classification_assertions']
            cls.assignments = data['applicability_assignments']
        else:
            cls.measures = {f'NG{n}': read(ROOT / 'data/measures' / f'{mid(n)}.json') for n in range(1, 5)}
            cls.requirements = {r['id']: r for r in read(ROOT / 'data/requirements.json')}
            cls.annotations = {a['id']: a for a in read(ROOT / 'data/annotations.json')}
            cls.assertions = read(ROOT / 'data/classification_assertions.json')['assertions']
            cls.assignments = read(ROOT / 'data/requirement_applicability.json')['assignments']

    def req(self, key):
        return self.requirements[PREFIX + key]

    def fact(self, key, name):
        return next(f for f in self.req(key)['structured']['facts'] if f['id'] == FACT + key + '-' + name)

    def rule(self, key, name):
        return next(r for r in self.req(key)['structured']['rules'] if r['id'] == 'rule-ni-nib-2021-' + key + '-' + name)

    def payment(self, n, suffix):
        return next(p for p in self.measures[f'NG{n}']['payments'] if p['id'] == f'pay-ni-nib-2021-ng{n}-{suffix}')

    def test_all_four_measures_keep_2021_identity_and_niedersachsen_zones(self):
        self.assertEqual(set(self.measures), {'NG1', 'NG2', 'NG3', 'NG4'})
        for m in self.measures.values():
            self.assertEqual(m['period_id'], 'p2014')
            self.assertEqual(m['legal_metadata']['enactment_date'], '2015-07-15')
            self.assertEqual(m['legal_metadata']['version_date'], '2021-03-01')
            self.assertEqual(m['legal_metadata']['version_valid_to'], '2023-12-31')
            self.assertEqual(m['region_ids'], ['NI'])
            self.assertNotIn('parent_ids', m)

    def test_original_clause_inventory_and_annexes_have_physical_sources(self):
        expected = ['ng-common-purpose'] + [f'ng-common-134-{i}' for i in range(1, 4)]
        expected += ['ng1-135', 'ng1-136-1', 'ng1-136-2'] + [f'ng1-137-{i}' for i in range(1, 4)] + [f'ng1-138-{i}' for i in range(1, 9)]
        expected += ['ng2-139', 'ng2-140'] + [f'ng2-141-{i}' for i in range(1, 5)] + [f'ng2-142-{i}' for i in range(1, 8)]
        expected += ['ng3-143'] + [f'ng3-144-{i}' for i in range(1, 4)] + [f'ng3-145-{i}' for i in range(1, 4)] + [f'ng3-146-{i}' for i in range(1, 9)]
        expected += ['ng4-147'] + [f'ng4-148-{i}' for i in range(1, 4)] + [f'ng4-149-{i}' for i in range(1, 4)] + [f'ng4-150-{i}' for i in range(1, 13)] + ['ng4-150-4-1', 'ng4-150-4-2']
        for key in expected:
            r = self.req(key)
            self.assertTrue(r['source_refs'], key)
            self.assertTrue(all(70 <= self.annotations[a]['page'] <= 81 for a in r['source_refs']), key)
        for key, pages in [('ng-annex18-stock-survey', {108, 109}), ('ng-annex19-half-area', {109})]:
            self.assertEqual({self.annotations[a]['page'] for a in self.req(key)['source_refs']}, pages)
        for r in self.requirements.values():
            if not r['id'].startswith(PREFIX + 'ng'):
                continue
            for f in r['structured']['facts']:
                e = f['evidence']; span = e['source_span']
                self.assertEqual(e['quote'], r['text'][span['start']:span['end']], f['id'])
                self.assertTrue(all(self.annotations[a]['boxes'] for a in e['source_refs']))

    def test_zone2_v35_is_only_in_grassland_not_ng1_and_ng2_is_zone1(self):
        arable = set(self.fact('ng1-137-2', 'zone2')['value'])
        self.assertNotIn('V35', arable)
        for n, section in [(3, 145), (4, 149)]:
            grassland = set(self.fact(f'ng{n}-{section}-2', 'zone2')['value'])
            self.assertEqual(grassland, arable | {'V35'})
            self.assertIn('BR_Niedersaechsische_Elbtalaue_outside_V37', grassland)
        self.assertEqual(self.fact('ng2-141-3', 'nature-zone1')['value'], ['V04', 'V06', 'V10', 'V18', 'V27'])
        self.assertEqual(self.fact('ng2-141-4', 'inner-dyke-only')['value'], 'within_dykes')
        self.assertIn('maximal', self.fact('ng2-141-2', 'approved-area-cap')['evidence']['quote'])

    def test_zone_deviations_require_both_approval_and_confirmed_current_survey(self):
        for n, section in [(1, 137), (3, 145), (4, 149)]:
            key = f'ng{n}-{section}-3'
            r = self.rule(key, 'zone-deviation-approval')
            self.assertEqual(r['condition']['op'], 'all')
            needed = {self.fact(key, name)['id'] for name in ['mu-approval', 'agency-confirmation', 'current-survey']}
            self.assertTrue(evaluate(r['condition'], needed))
            for fact_id in needed:
                self.assertFalse(evaluate(r['condition'], needed - {fact_id}))

    def test_ng1_deductions_are_optional_mutually_exclusive_positive_subtractions(self):
        self.assertEqual([self.payment(1, 'zone1')['amount'], self.payment(1, 'zone2')['amount']], [410, 330])
        p1 = self.payment(1, 'two-grass-years'); p2 = self.payment(1, 'one-unrestricted-year')
        self.assertEqual((p1['kind'], p1['amount'], p2['kind'], p2['amount']), ('deduction', 100, 'deduction', 75))
        rule = self.rule('ng1-136-2', 'exclusive-reductions')['body']
        first = self.fact('ng1-136-2', 'two-grass-years')['id']
        second = self.fact('ng1-136-2', 'one-unrestricted-year')['id']
        for selection in [set(), {first}, {second}]:
            self.assertTrue(evaluate(rule, selection))
        self.assertFalse(evaluate(rule, {first, second}))
        twice = self.fact('ng1-138-7', 'two-years')
        once = self.fact('ng1-138-8', 'once')
        self.assertEqual((twice['value'], once['value']), (2, 1))
        self.assertEqual(twice['temporal']['period'], {'value': 5, 'unit': 'year'})
        self.assertEqual(once['temporal']['period'], {'value': 5, 'unit': 'year'})

    def test_ng1_source_cross_reference_is_retained_without_wrong_inheritance(self):
        f = self.fact('ng1-138-4', 'reference23-1')
        self.assertEqual(f['value'], '23.1')
        self.assertEqual(f['scope']['context_requirement_id'], 'req-ni-nib-2021-bv1-organic-system')
        self.assertTrue(f['evidence']['context_source_refs'])
        self.assertNotIn('req-ni-nib-2021-bv1-organic-system', self.measures['NG1']['requirement_ids'])
        rule = self.rule('ng1-138-4', 'organic-procedure-options')
        self.assertEqual(rule['then']['op'], 'any')
        self.assertEqual(len(rule['then']['args']), 3)
        self.assertEqual(self.fact('ng1-138-4', 'mineral-frequency')['value'], 1)
        self.assertEqual(self.fact('ng1-138-4', 'organic-frequency')['value'], 1)

    def test_ng2_eight_crops_are_options_and_organic_rate_is_alternative(self):
        crops = self.rule('ng2-142-2', 'eight-crop-options')
        self.assertEqual(crops['kind'], 'any')
        self.assertEqual(len(crops['args']), 8)
        self.assertEqual(self.fact('ng2-142-1', 'no-self-greening')['value'], 'self_greening_not_qualifying')
        self.assertEqual([self.payment(2, name)['amount'] for name in ['standard', 'organic']], [160, 140])
        self.assertTrue(all(self.payment(2, name)['kind'] == 'base' for name in ['standard', 'organic']))
        self.assertEqual(self.rule('ng2-140', 'alternative-business-rates')['kind'], 'any')

    def test_ng2_sowing_and_removal_exceptions_have_different_approval_dates(self):
        self.assertEqual(self.fact('ng2-142-1', 'normal-deadline')['value'], '10-15')
        self.assertEqual(self.fact('ng2-142-1', 'extended-deadline')['value'], '10-31')
        self.assertEqual(self.fact('ng2-142-5', 'earliest')['value'], '04-01')
        self.assertEqual(self.fact('ng2-142-5', 'earliest-exception')['value'], '03-15')
        for key, name in [('ng2-142-1', 'approved-late-sowing'), ('ng2-142-5', 'approved-early-removal')]:
            self.assertEqual(self.rule(key, name)['condition']['op'], 'all')
        self.assertEqual(self.fact('ng2-142-4', 'no-grazing')['modality'], 'prohibition')
        self.assertEqual(self.rule('ng2-142-6', 'following-year-options')['kind'], 'any')
        for name in ['normal-deadline', 'extended-deadline']:
            self.assertEqual(self.fact('ng2-142-1', name)['temporal']['related_action_ids'], [self.fact('ng2-142-1', 'winter-catch-crops')['id']])
        ng1 = self.fact('ng1-138-2', 'sowing-deadline')
        self.assertEqual(ng1['subject']['normalized']['action'], 'sow')
        self.assertEqual(ng1['scope']['context_requirement_id'], PREFIX + 'ng1-138-1')
        self.assertNotIn('related_action_ids', ng1['temporal'])

    def test_winter_bans_keep_ng2_earlier_start_and_outer_dyke_extension(self):
        for n, section in [(1, '138-3'), (2, '142-3'), (3, '146-2'), (4, '150-2')]:
            key = f'ng{n}-{section}'
            f = self.fact(key, 'normal-window')
            self.assertEqual((f['value'], f['max_value']), ('10-16' if n == 2 else '11-01', '03-31'))
            self.assertTrue(f['temporal']['wraps_year'])
            if n != 2:
                self.assertEqual(self.fact(key, 'outer-dyke-end')['value'], '04-30')
            else:
                self.assertFalse(any(f['id'].endswith('-outer-dyke-end') for f in self.req(key)['structured']['facts']))
        self.assertEqual(self.fact('ng-common-134-1', 'wader-core-optical-end')['value'], '02-15')
        gate = self.rule('ng-common-134-1', 'core-optical-end')
        self.assertIn('wader-core-area', str(gate['condition']))
        self.assertEqual(self.fact('ng-common-134-3', 'care-window')['max_value'], '12-31')

    def test_actual_use_is_mandatory_but_cutting_and_grazing_are_nonexhaustive_examples(self):
        for n, section in [(3, '146-1'), (4, '150-1')]:
            key = f'ng{n}-{section}'
            f = self.fact(key, 'annual-minimum')
            self.assertEqual((f['operator'], f['value'], f['unit']), ('gte', 1, 'event'))
            window = self.fact(key, 'use-window')
            self.assertEqual((window['value'], window['max_value']), ('08-01', '09-30'))
            self.assertEqual(self.rule(key, 'annual-use-obligation')['kind'], 'all')
            example = self.rule(key, 'usage-examples')
            self.assertEqual(example['kind'], 'if')
            self.assertEqual(example['condition']['op'], 'any')
            self.assertEqual(example['then']['fact_id'], self.fact(key, 'actual-use')['id'])
            self.assertIn('z. B.', self.req(key)['text'])

    def test_organic_and_maintenance_windows_differ_between_ng3_and_ng4(self):
        self.assertEqual(self.fact('ng3-146-8', 'organic-start')['value'], '02-01')
        march = self.fact('ng3-146-8', 'care-window')
        self.assertEqual((march['value'], march['max_value']), ('03-01', '03-31'))
        spring = self.fact('ng4-150-3', 'organic-care-window')
        self.assertEqual((spring['value'], spring['max_value']), ('02-01', '03-20'))
        self.assertEqual(self.fact('ng4-150-3', 'approved-care-end')['value'], '03-31')
        for key in ['ng3-146-8', 'ng4-150-3']:
            condition = self.rule(key, 'conditional-reseeding')['condition']
            self.assertEqual(condition['op'], 'all')
            self.assertIn('no-soil-intervention', str(condition))
            self.assertIn('direct-care-link', str(condition))

    def test_half_area_rule_applies_to_aggregate_area_not_four_applications_per_plot(self):
        key = 'ng-annex19-half-area'
        self.assertEqual(self.fact(key, 'max-intervals')['value'], 4)
        share = self.fact(key, 'max-half-share')
        self.assertEqual((share['value'], share['operator'], share['unit']), (50, 'lte', 'percent'))
        self.assertIn('als eine Einheit', share['scope']['denominator'])
        self.assertIn('145.1', share['scope']['denominator'])
        self.assertIn('149.1', share['scope']['denominator'])
        duration = self.fact(key, 'max-application-duration')
        gap = self.fact(key, 'minimum-gap')
        self.assertEqual((duration['value'], duration['operator'], duration['unit']), (7, 'lte', 'day'))
        self.assertEqual((gap['value'], gap['operator'], gap['unit']), (14, 'gte', 'day'))
        for section in ['ng3-146-8', 'ng4-150-3']:
            self.assertEqual(self.fact(section, 'organic-frequency')['value'], 1)
        assigned = {m for a in self.assignments if a['requirement_id'] == PREFIX + key for m in a['measure_ids']}
        self.assertEqual(assigned, {mid(3), mid(4)})

    def test_hydrology_premiums_require_distinct_windows_and_individual_approval(self):
        for n, section, start, end in [(3, '146-6', '11-01', '03-31'), (4, '150-6', '11-01', '03-31'), (4, '150-7', '03-01', '05-31'), (4, '150-8', '01-01', '05-31')]:
            key = f'ng{n}-{section}'
            f = self.fact(key, 'water-window')
            self.assertEqual((f['value'], f['max_value']), (start, end))
            rule = self.rule(key, 'premium-needs-water-and-plan')
            self.assertEqual(rule['kind'], 'if')
            self.assertEqual(rule['then']['op'], 'all')
            self.assertIn('individual-protocol', str(rule['then']))
            self.assertIn('unb-approval', str(rule['then']))
            self.assertEqual(self.fact(key, 'individual-protocol')['value'], 'individual_approved_water_protocol_annex12')
            self.assertIn('req-ni-nib-2021-annex12-water-protocol', self.measures[f'NG{n}']['requirement_ids'])

    def test_seventy_percent_and_five_hectares_are_joint_conditions(self):
        for key in ['ng3-146-7', 'ng4-150-9']:
            share = self.fact(key, 'holding-share'); area = self.fact(key, 'water-area')
            self.assertEqual((share['value'], share['operator']), (70, 'gte'))
            self.assertEqual(share['scope']['denominator'], 'landwirtschaftliche Nutzfläche des Betriebes')
            self.assertEqual((area['value'], area['operator'], area['unit']), (5, 'gte', 'ha'))
            self.assertEqual(self.rule(key, 'both-area-thresholds')['kind'], 'all')
        self.assertEqual(self.payment(3, 'majority-area')['amount'], 35)
        self.assertEqual(self.payment(4, 'addon4')['amount'], 75)

    def test_ng4_spring_rest_and_milk_refuge_use_different_denominators(self):
        rest = self.fact('ng4-150-4', 'minimum-rest-share')
        refuge = self.fact('ng4-150-4-2', 'refuge-share')
        self.assertEqual((rest['value'], refuge['value']), (10, 10))
        self.assertEqual(rest['scope']['denominator'], 'jährlich zur Zahlung ermittelte NG4-Fläche')
        self.assertEqual(refuge['scope']['denominator'], 'jeweilige Schlaggröße')
        window = self.fact('ng4-150-4-1', 'rest-window')
        self.assertEqual((window['value'], window['max_value']), ('04-01', '06-05'))
        self.assertEqual(self.fact('ng4-150-4-2', 'milk-rest-end')['value'], '05-20')
        self.assertEqual(self.fact('ng4-150-4-2', 'refuge-end')['value'], '06-06')
        self.assertIn('req-ni-nib-2021-annex11-milk-producers', self.measures['NG4']['requirement_ids'])
        self.assertNotIn('req-ni-nib-2021-annex11-milk-producers', self.measures['NG3']['requirement_ids'])

    def test_ng4_stocking_limits_are_alternatives_and_horses_have_own_date(self):
        key = 'ng4-150-4-1'
        heads = self.fact(key, 'head-count'); units = self.fact(key, 'livestock-units')
        self.assertEqual((heads['value'], heads['unit']), (3, 'head/ha'))
        self.assertEqual((units['value'], units['unit']), (1.5, 'gv/ha'))
        self.assertEqual(self.rule(key, 'alternative-stocking-limits')['kind'], 'any')
        self.assertEqual(self.fact(key, 'horse-first-day')['value'], '06-06')
        mapped = [a for a in self.assertions if a['scheme'] == 'eurostat_animals' and a.get('requirement_id', '').startswith(PREFIX + 'ng') and a['class_id']]
        self.assertEqual({a['class_id'] for a in mapped}, {'eurostat:animals:A1100'})
        self.assertTrue(all(a['context']['scope'] == 'option' and a['context']['applicability'] == 'conditional' for a in mapped))

    def test_ng4_fertiliser_restriction_is_a_partial_area_class_not_whole_commitment_area(self):
        rows = [a for a in self.assertions if a.get('requirement_id') == PREFIX + 'ng4-150-4-1' and a['scheme'] == 'jrc' and a.get('fact_id', '').endswith('-mineral')]
        self.assertEqual({a['class_id'] for a in rows}, {'jrc:F14'})
        self.assertTrue(all(a['context']['scope'] == 'plot' and a['context']['meaning'] == 'prohibition' for a in rows))
        self.assertTrue(all('Ruheteilfläche' in a['context']['qualification'] for a in rows))

    def test_ng4_extended_rest_and_extra_area_do_not_assume_ten_percent_or_sum_all_addons(self):
        extra = self.fact('ng4-150-10', 'beyond-set-rest-area')
        self.assertEqual(extra['value'], 'area_above_actual_fixed_share_150.4')
        self.assertIn('tatsächlich', extra['scope']['denominator'])
        self.assertEqual(self.fact('ng4-150-11', 'extended-rest-end')['value'], '06-15')
        self.assertEqual(self.fact('ng4-150-11', 'milk-refuge')['value'], 'extension_applies_to_milk_refuge_only')
        self.assertEqual([self.payment(4, f'addon{i}')['amount'] for i in range(1, 7)], [100, 180, 180, 75, 145, 175])
        self.assertIn('soweit die Nummern 150.6 bis 150.11 dies zulassen', self.fact('ng4-148-2', 'conditional-combination')['evidence']['quote'])
        self.assertEqual(self.payment(4, 'unb')['amount'], 100)
        proof = set(self.req('ng4-150-12')['source_refs'])
        self.assertTrue(proof <= set(self.payment(4, 'unb')['source_refs']))

    def test_guest_bird_survey_is_conditional_and_never_poultry_husbandry(self):
        key = 'ng-annex18-stock-survey'
        self.assertEqual((self.fact(key, 'fortnightly')['value'], self.fact(key, 'fortnightly')['unit']), (14, 'day'))
        self.assertEqual((self.fact(key, 'survey-season')['value'], self.fact(key, 'survey-season')['max_value']), ('10-01', '04-30'))
        self.assertEqual(self.fact(key, 'minimum-period')['value'], 1)
        self.assertEqual(self.rule(key, 'coordinated-spring-exception')['condition']['fact_id'], self.fact(key, 'spring-coordination')['id'])
        assigned = {m for a in self.assignments if a['requirement_id'] == PREFIX + key for m in a['measure_ids']}
        self.assertEqual(assigned, {mid(1), mid(3), mid(4)})
        birds = [a for a in self.assertions if a.get('requirement_id') == PREFIX + 'ng-common-purpose' and a['scheme'] == 'eurostat_animals']
        self.assertTrue(birds)
        self.assertTrue(all(a['class_id'] is None and a['context']['role'] == 'conservation_target' for a in birds))
        ng = [a for a in self.assertions if a.get('requirement_id', '').startswith(PREFIX + 'ng')]
        self.assertTrue(all(a['context']['review']['human'] == 'not_reviewed' for a in ng))

    def test_shared_ng_rules_are_once_canonical_with_exact_applicability(self):
        for key in ['ng-common-purpose', 'ng-common-134-1', 'ng-common-134-2', 'ng-common-134-3']:
            rows = [a for a in self.assignments if a['requirement_id'] == PREFIX + key]
            self.assertEqual({m for a in rows for m in a['measure_ids']}, {mid(n) for n in range(1, 5)})
            self.assertTrue(all(a['scope'] == 'common' for a in rows))
        self.assertFalse(any(a['scope'] == 'parent' for a in self.assignments if a['requirement_id'].startswith(PREFIX + 'ng')))
        for code in ['NG3', 'NG4']:
            self.assertNotIn('req-ni-nib-2021-gl2-2-105-2', self.measures[code]['requirement_ids'])


if __name__ == '__main__':
    unittest.main()
