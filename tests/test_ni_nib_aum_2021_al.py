"""NiB-AUM 2021 AL source regressions; no current application eligibility claim."""
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get('DEJA_TEST_PROJECT', Path(__file__).resolve().parents[1]))
PREFIX = 'req-ni-nib-2021-'
DOC = 'doc-ni-nib-aum-2014-fassung-2021'
CODES = ['AL1', 'AL2', 'AL2.1', 'AL2.2', 'AL3', 'AL4', 'AL5']
MID = lambda code: 'ni-2014-nib-aum-' + code.lower().replace('.', '-') + '-2021'


def nodes(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from nodes(child)
    elif isinstance(value, list):
        for child in value:
            yield from nodes(child)


class NibAum2021Al(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fragment = os.environ.get('DEJA_AL_FRAGMENT')
        if fragment:
            data = json.loads(Path(fragment).read_text())
            data['requirement_applicability'] = {'groups': data['groups'], 'assignments': data['assignments']}
            data['classification_assertions'] = {'assertions': data['assertions']}
        else:
            read = lambda name: json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))
            data = {name: read(name + '.json') for name in [
                'requirements', 'annotations', 'relations', 'requirement_applicability', 'classification_assertions']}
            data['measures'] = [read('measures/' + MID(code) + '.json') for code in CODES]
        cls.requirements = {r['id']: r for r in data['requirements']}
        cls.annotations = {a['id']: a for a in data['annotations']}
        cls.measures = {m['code']: m for m in data['measures'] if m['id'] in {MID(c) for c in CODES}}
        cls.assertions = [a for a in data['classification_assertions']['assertions']
                          if set(a['measure_ids']) & {MID(c) for c in CODES}]
        cls.assignments = data['requirement_applicability']['assignments']
        cls.relations = data['relations']

    def req(self, slug):
        return self.requirements[PREFIX + slug]

    def fact(self, slug, key):
        return next(f for f in self.req(slug)['structured']['facts']
                    if f['subject']['id'] == key.replace('-', '_'))

    def test_source_codes_and_real_parent_do_not_turn_rates_into_measures(self):
        self.assertEqual(set(self.measures), set(CODES))
        self.assertEqual(self.measures['AL2']['record_scope'], 'program_group')
        self.assertEqual(self.measures['AL2']['payments'], [])
        for code, measure in self.measures.items():
            self.assertEqual(measure['region'], 'NI')
            self.assertEqual(set(measure['region_ids']), {'NI', 'HB'})
            self.assertEqual(measure['period_id'], 'p2014')
            self.assertIn('15.07.2015', measure['edition'])
            self.assertIn('01.03.2021', measure['edition'])
            self.assertNotIn('classifications', measure)

    def test_al1_rates_are_four_alternatives(self):
        payments = self.measures['AL1']['payments']
        self.assertEqual(sorted(p['amount'] for p in payments), [44, 90, 100, 119])
        self.assertTrue(all(p['kind'] == 'variant' for p in payments))
        for key in ['standard', 'organic']:
            self.assertEqual(self.fact('al1-26-1', key)['exception_status'], 'documented')

    def test_al1_area_denominators_and_grass_legume_exception(self):
        self.assertEqual(self.fact('al1-28-1-1', 'minimum-crops')['value'], 5)
        self.assertEqual(self.fact('al1-28-1-2', 'minimum-share')['value'], 10)
        self.assertEqual(self.fact('al1-28-1-2', 'maximum-share')['value'], 30)
        self.assertEqual(self.fact('al1-28-1-2', 'grass-legume-maximum')['value'], 40)
        cereal = self.fact('al1-28-1-5', 'cereal-cap')
        self.assertEqual(cereal['value'], 66)
        self.assertEqual(cereal['scope']['denominator'], 'arable_area_used_for_production')
        grouping = self.fact('al1-28-1-2', 'minimum-share')['exceptions'][0]
        self.assertEqual(grouping['evidence']['requirement_id'], PREFIX + 'al1-28-2')

    def test_legume_seed_fifty_percent_uses_pure_sowing_weight(self):
        seed = self.fact('al1-28-1-3', 'pure-sowing-equivalent')
        self.assertEqual((seed['value'], seed['unit'], seed['operator']), (50, '%', 'gte'))
        self.assertEqual(seed['scope']['denominator'], 'seed_weight_used_for_pure_sowing')
        self.assertNotEqual(seed['scope']['denominator'], 'mixture_seed_weight')
        removal = self.fact('al1-28-1-3', 'earliest-removal')
        self.assertEqual((removal['value'], removal['temporal']['year_offset']), ('07-01', 1))

    def test_al2_supplement_requires_one_base_without_duplicate_base_payment(self):
        self.assertEqual(sorted(p['amount'] for p in self.measures['AL2.1']['payments']
                                if p['kind'] not in ['reduction', 'deduction']), [55, 75])
        self.assertEqual([p['amount'] for p in self.measures['AL2.2']['payments']
                          if p['kind'] not in ['reduction', 'deduction']], [45])
        if not os.environ.get('DEJA_AL_FRAGMENT'):
            for code in ['AL2.1', 'AL2.2']:
                deductions = [p for p in self.measures[code]['payments'] if p['kind']=='reduction']
                self.assertEqual([p['amount'] for p in deductions], [75])
                self.assertIn('ÖVF', deductions[0]['conditions'])
        relation = next(r for r in self.relations if r['id'] == 'rel-ni-nib-2021-al2-2-extends-al2-1')
        self.assertEqual((relation['type'], relation['scope'], relation['combination']['mode']),
                         ('extends', 'same_area', 'sum'))
        self.assertEqual(len(relation['combination']['payment_ids']), 3)
        self.assertIn('genau ein', relation['combination']['note'])

    def test_al21_february_is_not_silently_inherited_as_al22_final_date(self):
        base = self.fact('al2-1-32-3', 'retention-february')
        supplement = self.fact('al2-2-36-6', 'retention-march')
        self.assertEqual(base['value'], '02-15')
        self.assertEqual(base['applies_to']['measure_ids'], [MID('AL2.1')])
        self.assertEqual(supplement['value'], '03-01')
        inherited = [a for a in self.assignments if a.get('scope') == 'parent'
                     and a.get('parent_measure_id') == MID('AL2.1') and MID('AL2.2') in a['measure_ids']]
        self.assertEqual({a['requirement_id'] for a in inherited},
                         {PREFIX + 'al2-1-32-' + str(i) for i in range(1, 8)})

    def test_al21_cover_area_and_sowing_deadline(self):
        self.assertEqual(self.fact('al2-1-32-1', 'cover-share')['value'], 5)
        self.assertEqual(self.fact('al2-1-32-2', 'latest-sowing')['value'], '10-01')
        self.assertEqual(self.fact('al2-1-32-1', 'no-self-greening')['operator'], 'not_in')
        self.assertEqual(self.fact('al2-1-32-3', 'fertiliser-ban')['exception_status'], 'documented')

    def test_al22_winterhard_and_organic_legume_exception(self):
        winterhard = self.fact('al2-2-36-2', 'winterhard-types')
        self.assertEqual(set(winterhard['value']), {'Gras', 'Grünroggen', 'Markstammkohl', 'Winterraps', 'Winterrübsen'})
        legfree = self.fact('al2-2-36-1', 'legume-free')
        self.assertEqual(legfree['exceptions'][0]['evidence']['requirement_id'], PREFIX + 'al2-2-36-3')
        rule = next(r for r in self.req('al2-2-36-3')['structured']['rules']
                    if r['id'].endswith('organic-exception-only-mixture'))
        self.assertEqual(rule['then']['op'], 'all')
        self.assertEqual(len(rule['then']['args']), 2)

    def test_al22_nitrogen_march_date_depends_on_the_six_precrops(self):
        precrop = self.fact('al2-2-36-4', 'precrop')
        self.assertEqual(set(precrop['value']), {'Kartoffeln', 'Mais', 'Raps', 'Zuckerrüben', 'Feldgemüse', 'Leguminosen'})
        self.assertEqual(self.fact('al2-2-36-4', 'nitrogen-earliest')['value'], '03-01')
        rule = self.req('al2-2-36-4')['structured']['rules'][0]
        self.assertEqual(rule['condition']['op'], 'all')
        self.assertIn(precrop['id'], {n.get('fact_id') for n in nodes(rule['condition'])})

    def test_water_threshold_has_one_canonical_rule_and_explicit_five_measure_scope(self):
        requirement = self.req('common-water-eligibility')
        assignment = next(a for a in self.assignments if a['requirement_id'] == requirement['id'])
        self.assertEqual(set(assignment['measure_ids']), {MID(c) for c in ['BV3', 'AL2.2', 'AL3', 'AL4', 'AL5']})
        rule = requirement['structured']['rules'][0]
        self.assertEqual(rule['then']['op'], 'all')
        self.assertTrue(any(n.get('op') == 'any' and len(n['args']) == 2 for n in nodes(rule['then'])))
        self.assertEqual(self.fact('common-water-eligibility', 'qualifying-share')['value'], 25)
        self.assertEqual(self.fact('common-water-eligibility', 'qualifying-area')['value'], 10)
        self.assertEqual(self.fact('common-water-eligibility', 'first-year')['temporal']['within'], 'first_commitment_year')
        self.assertEqual({self.annotations[r]['page'] for r in requirement['source_refs']}, {26, 31, 32, 33, 35, 36})

    def test_cultan_is_specific_depot_injection_with_nitrate_cap(self):
        method = self.fact('al3-40-1', 'cultan-only')
        self.assertEqual(method['subject']['normalized']['method'], 'cultan_injection')
        self.assertEqual(method['subject']['normalized']['material'], 'mineral_nitrogen_fertiliser')
        nitrate = self.fact('al3-40-4', 'nitrate-cap')
        self.assertEqual((nitrate['operator'], nitrate['value'], nitrate['unit']), ('lte', 25, '%'))
        self.assertEqual(self.fact('al3-40-5', 'submission-deadline')['value'], '08-01')
        self.assertFalse(any(a['class_id'] == 'jrc:F211' and MID('AL3') in a['measure_ids'] for a in self.assertions))

    def test_cultan_arable_and_grassland_windows_remain_distinct(self):
        arable = self.fact('al3-40-7', 'arable-window')
        grass = self.fact('al3-40-7', 'grassland-window')
        self.assertEqual(arable['temporal'], {'start_event': 'sowing_event', 'end_event': 'harvest_event'})
        self.assertEqual(grass['temporal'], {'within': 'calendar_year'})
        ids = {a['class_id'] for a in self.assertions if MID('AL3') in a['measure_ids']}
        self.assertTrue({'jrc-csp:ARAB', 'jrc-csp:GRAS', 'capri:landuse_aggregate:ARAB', 'capri:landuse_aggregate:GRAS'} <= ids)

    def test_al4_distinguishes_winter_following_from_summer_following(self):
        self.assertEqual(self.fact('al4-44-2', 'earliest-october')['value'], '10-01')
        self.assertEqual(self.fact('al4-44-3', 'earliest-march')['value'], '03-01')
        chemical = self.fact('al4-44-3', 'no-chemical')
        self.assertEqual(chemical['modality'], 'prohibition')
        self.assertTrue(chemical['conditional'])
        self.assertEqual(self.fact('al4-44-3', 'mechanical-only')['subject']['normalized']['method'], 'mechanical')

    def test_al5_requires_summer_following_and_stubble_destruction_without_tillage(self):
        self.assertEqual(self.fact('al5-45', 'summer-following')['modality'], 'condition')
        destroy = self.fact('al5-48-2', 'destroy-stubbles')
        self.assertEqual(destroy['subject']['normalized']['action'], 'destroy_stubbles')
        self.assertIn('ohne Bodenbearbeitung', destroy['evidence']['quote'])
        self.assertNotEqual(destroy['subject']['normalized'].get('action'), 'till')
        self.assertFalse(any(r['kind'] == 'any' for r in self.req('al5-48-2')['structured']['rules']))
        self.assertEqual(self.fact('al5-48-3', 'earliest-inputs')['value'], '03-01')
        self.assertEqual(self.fact('al5-48-3', 'liming')['modality'], 'permission')

    def test_water_maintenance_is_tolerance_of_third_party_work(self):
        maintenance = self.fact('al2-1-32-3', 'water-maintenance-tolerated')
        self.assertEqual((maintenance['kind'], maintenance['modality'], maintenance['actor']),
                         ('category', 'permission', 'Unterhaltungsverband'))
        self.assertNotIn('action', maintenance['subject']['normalized'])

    def test_sheep_categories_are_bound_to_the_grazing_exception(self):
        animal = [a for a in self.assertions if a['scheme'] == 'eurostat_animals' and a['class_id']]
        self.assertEqual({m for a in animal for m in a['measure_ids']}, {MID('AL2.2'), MID('AL4')})
        self.assertTrue(all(a['context']['meaning'] == 'exception' and a['context']['conditional'] for a in animal))
        self.assertTrue(all(a['class_id'] == 'eurostat:animals:A4100' for a in animal))
        self.assertTrue(all(a['context']['role'] != 'funding_object' for a in animal))

    def test_all_own_facts_keep_exact_source_spans_and_unique_identifiers(self):
        own = [r for r in self.requirements.values() if r['id'].startswith(PREFIX + 'al')
               or r['id'] == PREFIX + 'common-water-eligibility']
        all_ids = []
        for requirement in own:
            for fact in requirement.get('structured', {}).get('facts', []):
                all_ids.append(fact['id'])
                span = fact['evidence']['source_span']
                self.assertEqual(fact['evidence']['quote'], requirement['text'][span['start']:span['end']])
                for ref in fact['evidence']['source_refs']:
                    expected_doc = ('doc-supp-ni-al3-merkblatt-2019'
                                    if requirement['id'].startswith('req-ni-nib-2021-al3-merkblatt-') else DOC)
                    self.assertEqual(self.annotations[ref]['doc'], expected_doc)
                    if expected_doc == DOC:
                        self.assertTrue(26 <= self.annotations[ref]['page'] <= 37)
                    else:
                        self.assertEqual(self.annotations[ref]['page'], 1)
                    self.assertTrue(all('box' in run for run in self.annotations[ref].get('text_runs', [])))
        self.assertEqual(len(all_ids), len(set(all_ids)))
        self.assertTrue(all(a['context']['review']['human'] == 'not_reviewed'
                            for a in self.assertions if a['id'].startswith('ca-ni-nib-2021-al')))


if __name__ == '__main__':
    unittest.main()
