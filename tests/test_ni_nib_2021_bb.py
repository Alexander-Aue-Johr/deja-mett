"""Fachliche Regressionen für BB1/BB2 der NiB-AUM-Fassung 01.03.2021."""
import json
import os
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def mid(code):
    return f'ni-2014-nib-aum-{code.lower()}-2021'


class NiBAumBB2021(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.measures = {
            code: json.loads((ROOT / 'data/measures' / f'{mid(code)}.json').read_text())
            for code in ('BB1', 'BB2')
        }
        fragment = os.environ.get('DEJA_METT_BB_FRAGMENT')
        if fragment:
            data = json.loads(Path(fragment).read_text())
            cls.requirements = {r['id']: r for r in data['requirements']}
            cls.assertions = data['classification_assertions']
            cls.assignments = data['requirement_applicability']
            cls.annotations = {a['id']: a for a in data['annotations']}
        else:
            cls.requirements = {r['id']: r for r in json.loads((ROOT / 'data/requirements.json').read_text())}
            cls.assertions = json.loads((ROOT / 'data/classification_assertions.json').read_text())['assertions']
            cls.assignments = json.loads((ROOT / 'data/requirement_applicability.json').read_text())['assignments']
            cls.annotations = {a['id']: a for a in json.loads((ROOT / 'data/annotations.json').read_text())}

    def req(self, key):
        return self.requirements['req-ni-nib-2021-' + key]

    def fact(self, key, name):
        return next(f for f in self.req(key)['structured']['facts'] if f['id'] == f'fact-ni21-{key}-{name}')

    def test_two_measures_keep_historical_identity_and_original_titles(self):
        self.assertEqual({m['code'] for m in self.measures.values()}, {'BB1', 'BB2'})
        self.assertEqual(self.measures['BB1']['title'], 'Beweidung')
        self.assertEqual(self.measures['BB2']['title'], 'Mahd')
        for m in self.measures.values():
            self.assertEqual(m['period_id'], 'p2014')
            self.assertEqual(m['legal_metadata']['enactment_date'], '2015-07-15')
            self.assertEqual(m['legal_metadata']['version_date'], '2021-03-01')
            self.assertEqual(m['legal_metadata']['version_valid_to'], '2023-12-31')
            self.assertNotIn('classifications', m)

    def test_basic_payment_is_alternative_by_habitat_and_basis_premium_causes_reduction(self):
        base = [p for p in self.measures['BB1']['payments'] if p['kind'] == 'base']
        self.assertEqual({p['amount'] for p in base}, {315, 275})
        self.assertEqual([p['amount'] for p in self.measures['BB2']['payments'] if p['kind'] == 'base'], [325])
        self.assertEqual(self.fact('bb-common-124-2', 'grass-reduction')['value'], 65)
        heath = self.fact('bb-common-124-2', 'heath-reduction')
        self.assertEqual(heath['value'], 215)
        self.assertEqual(heath['applies_to']['measure_codes'], ['BB1'])
        rules = self.req('bb-common-124-2')['structured']['rules']
        for rule in rules:
            self.assertIn('fact-ni21-bb-common-124-2-basis-premium', str(rule['condition']))
        self.assertNotIn('ökologisch', self.req('bb-common-124-2')['text'])
        self.assertEqual({p['amount'] for p in self.measures['BB2']['payments'] if p['kind'] == 'reduction'}, {65})

    def test_special_area_shares_are_conditional_not_a_payment_or_universal_area_limit(self):
        f = self.fact('bb-common-124-1', 'special-area-share')
        self.assertEqual((f['value'], f['operator'], f['unit']), (25, 'lte', '%'))
        rule = self.req('bb-common-124-1')['structured']['rules'][0]
        self.assertEqual(rule['kind'], 'if')
        self.assertIn('no-basis-premium', str(rule['condition']))
        self.assertIn('unb-confirmation', str(rule['condition']))
        self.assertNotEqual(f['scope']['denominator'], 'Zuwendung')

    def test_goats_only_and_mixed_grazing_are_alternatives_with_ewes_denominator(self):
        f = self.fact('bb1-128-8', 'goat-ewes-ratio')
        self.assertEqual((f['value'], f['operator'], f['unit']), (5, 'gte', '%'))
        self.assertEqual(f['scope']['denominator'], 'Anzahl Mutterschafe')
        rule = self.req('bb1-128-8')['structured']['rules'][0]
        self.assertEqual(rule['then']['op'], 'any')
        alone, mixed = rule['then']['args']
        self.assertEqual(alone['fact_id'], 'fact-ni21-bb1-128-8-goats-only')
        self.assertNotIn('goat-ewes-ratio', str(alone))
        self.assertEqual(mixed['op'], 'all')
        self.assertIn('goat-ewes-ratio', str(mixed))

    def test_minimum_plan_contents_do_not_invent_individual_livestock_values(self):
        facts = self.req('bb-annex15-plan')['structured']['facts']
        minimum = self.fact('bb-annex15-plan', 'minimum-stocking')
        self.assertEqual(minimum['kind'], 'action')
        self.assertNotIn('value', minimum)
        for key in ['count', 'species', 'passes', 'period', 'husbandry']:
            f = self.fact('bb-annex15-plan', key)
            self.assertEqual(f['subject']['normalized']['topic'], 'documentation')
            self.assertNotIn('value', f)
        self.assertFalse(any(f['kind'] == 'quantity' and f.get('unit') in ['GV/ha', 'RGV/ha', 'LU/ha'] for f in facts))
        self.assertEqual(self.fact('bb-annex15-plan', 'no-penning')['modality'], 'prohibition')
        self.assertEqual(self.fact('bb-annex15-plan', 'no-feeding')['modality'], 'prohibition')

    def test_biennial_partial_mowing_is_an_addon_and_keeps_cuttings_removal(self):
        cycle = self.fact('bb1-128-6', 'cycle')
        self.assertEqual((cycle['value'], cycle['unit']), (2, 'year'))
        self.assertEqual(cycle['scope']['area'], 'Teilflächen')
        rule = self.req('bb1-128-6')['structured']['rules'][0]
        self.assertEqual(rule['kind'], 'if')
        self.assertEqual(rule['then']['op'], 'all')
        self.assertIn('remove', str(rule['then']))
        self.assertEqual(self.fact('bb1-128-7', 'manual-mowing')['scope']['context_requirement_id'], 'req-ni-nib-2021-bb1-128-6')
        self.assertEqual({p['amount'] for p in self.measures['BB1']['payments'] if p['kind'] == 'addon'}, {155, 175, 510, 105})

    def test_mowing_hand_variant_does_not_create_two_simultaneously_required_methods(self):
        first = self.fact('bb2-132-1', 'first-cut')
        self.assertEqual(first['subject']['normalized']['method'], 'mechanical')
        self.assertEqual(first['exception_status'], 'documented')
        exception = first['exceptions'][0]
        self.assertEqual(exception['concept'], {'role': 'method', 'id': 'manual'})
        self.assertEqual(exception['evidence']['requirement_id'], 'req-ni-nib-2021-bb2-132-7')
        self.assertTrue(exception['conditional'])
        self.assertEqual(self.fact('bb2-132-7', 'manual-mowing')['subject']['normalized']['method'], 'manual')
        self.assertEqual({p['amount'] for p in self.measures['BB2']['payments'] if p['kind'] == 'addon'}, {740, 755})
        self.assertIn('können kombiniert werden', self.req('bb2-130-2')['text'])

    def test_required_use_windows_are_distinct_and_are_not_whole_year_bans(self):
        grazing = self.fact('bb1-128-3', 'window')
        mowing = self.fact('bb2-132-1', 'window')
        self.assertEqual((grazing['value'], grazing['max_value']), ('05-01', '10-31'))
        self.assertEqual((mowing['value'], mowing['max_value']), ('06-25', '10-31'))
        for f in (grazing, mowing):
            self.assertEqual(f['modality'], 'obligation')
            self.assertEqual(f['temporal']['recurrence'], 'annual')
        bb2 = [a for a in self.assertions if mid('BB2') in a['measure_ids']]
        self.assertTrue(any(a['class_id'] == 'jrc:G21' for a in bb2))
        self.assertFalse(any(a['class_id'] == 'jrc:G221' and a.get('requirement_id') == 'req-ni-nib-2021-bb2-132-1' for a in bb2))

    def test_soil_definition_numbers_do_not_become_general_funding_thresholds(self):
        carbon = self.fact('bb-annex16-shallow', 'ranker-carbonate')
        depth = self.fact('bb-annex16-shallow', 'ranker-horizon')
        self.assertEqual((carbon['value'], carbon['operator']), (2, 'lt'))
        self.assertEqual((depth['value'], depth['operator'], depth['unit']), (30, 'lte', 'cm'))
        self.assertEqual(carbon['modality'], 'definition')
        self.assertEqual(depth['modality'], 'definition')
        enat = self.fact('bb-annex16-slope', 'enat52')
        self.assertEqual(enat['value'], 'Enat 5.2')
        self.assertNotIn('unit', enat)
        self.assertNotIn('req-ni-nib-2021-bb-annex16-shallow', self.measures['BB2']['requirement_ids'])

    def test_animal_assertions_are_optional_or_calculation_and_not_inferred_from_plan_fields(self):
        animals = [a for a in self.assertions if a['scheme'] == 'eurostat_animals' and mid('BB1') in a['measure_ids'] and a.get('requirement_id', '').startswith('req-ni-nib-2021-bb')]
        self.assertEqual({a['class_id'] for a in animals}, {'eurostat:animals:A4200', 'eurostat:animals:A4110K'})
        self.assertTrue(all(a['context']['role'] in ['payment_variant', 'calculation'] for a in animals))
        self.assertTrue(all(a['context']['scope'] == 'option' and a['context']['conditional'] for a in animals))
        self.assertFalse(any(a.get('requirement_id') == 'req-ni-nib-2021-bb-annex15-plan' and a['scheme'] == 'eurostat_animals' and a['class_id'] for a in self.assertions))
        bb = [a for a in self.assertions if any(mid(c) in a['measure_ids'] for c in ['BB1', 'BB2']) and a.get('requirement_id', '').startswith('req-ni-nib-2021-bb')]
        self.assertFalse(any(a['class_id'] in ['jrc:F111', 'jrc:F11X'] for a in bb))
        self.assertTrue(all(a['context']['review']['human'] == 'not_reviewed' for a in bb))

    def test_existing_annex3_definition_is_reused_and_shared_rules_are_not_parents(self):
        for code, m in self.measures.items():
            self.assertIn('req-ni-nib-2021-bs-annex3', m['requirement_ids'])
            own = [a for a in self.assignments if mid(code) in a['measure_ids'] and a['requirement_id'].startswith('req-ni-nib-2021-bb')]
            self.assertTrue(own)
            self.assertFalse(any(a['scope'] == 'parent' for a in own))
        plan = self.req('bb-annex17-plan')
        self.assertIn('nach Nummer 131.3', plan['text'])
        self.assertIn('Anlage 17', self.req('bb2-132-3')['text'])

    def test_original_clauses_and_annexes_have_physical_sources_and_exact_fact_spans(self):
        expected = ['bb-common-123', 'bb-common-124-1', 'bb-common-124-2', 'bb1-125', 'bb1-126-1', 'bb1-126-2', 'bb1-127-1', 'bb1-127-2']
        expected += [f'bb1-128-{i}' for i in range(1, 9)]
        expected += ['bb2-129', 'bb2-130-1', 'bb2-130-2', 'bb2-131-1', 'bb2-131-2']
        expected += [f'bb2-132-{i}' for i in range(1, 8)]
        for key in expected:
            r = self.req(key)
            self.assertTrue(r['source_refs'])
            self.assertTrue(all(66 <= self.annotations[a]['page'] <= 70 for a in r['source_refs']))
        for key, pages in [('bb-annex15-plan', {105, 106}), ('bb-annex17-plan', {108})]:
            self.assertEqual({self.annotations[a]['page'] for a in self.req(key)['source_refs']}, pages)
        for r in self.requirements.values():
            if not r['id'].startswith('req-ni-nib-2021-bb'):
                continue
            for f in r['structured']['facts']:
                e = f['evidence']; span = e['source_span']
                self.assertEqual(e['quote'], r['text'][span['start']:span['end']])


if __name__ == '__main__':
    unittest.main()
