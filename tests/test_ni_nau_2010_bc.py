"""Historical NAU/BAU source regressions for B0–B3, C and annexes 2/8/9.

Protect real alternatives, payment phases, deadlines and contextual categories.
The tests make no claim about current eligibility or a human source approval.
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'req-ni-nau-2010-'
DOC = 'doc-ni-nau-bau-2010-fassung-2010'


def nodes(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from nodes(child)
    elif isinstance(value, list):
        for child in value:
            yield from nodes(child)


class NauBau2010GrasslandAndOrganic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        read = lambda name: json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))
        cls.requirements = {r['id']: r for r in read('requirements.json')}
        cls.annotations = {a['id']: a for a in read('annotations.json')}
        cls.assertions = read('classification_assertions.json')['assertions']
        cls.relations = read('relations.json')
        cls.measures = {code: read(f'measures/ni-2007-nau-{code.lower()}-2010.json')
                        for code in ['B0', 'B1', 'B2', 'B3', 'C']}

    def req(self, slug):
        return self.requirements[PREFIX + slug]

    def fact(self, slug, key):
        return next(f for f in self.req(slug)['structured']['facts']
                    if f['subject']['id'] == key)

    def test_one_shared_measure_per_code_with_both_express_countries(self):
        for code, measure in self.measures.items():
            with self.subTest(code=code):
                self.assertEqual(measure['region'], 'NI')
                self.assertEqual(set(measure['region_ids']), {'NI', 'HB'})
                self.assertEqual(measure['period_id'], 'p2007')
                self.assertIn('02.12.2010', measure['edition'])
                self.assertNotIn('classifications', measure)

    def test_organic_six_phase_rates_and_independent_control_cap(self):
        payments = self.measures['C']['payments']
        self.assertEqual(sorted(p['amount'] for p in payments if p['kind'] == 'variant'),
                         [137, 262, 271, 662, 693, 1107])
        self.assertEqual(sorted(p['amount'] for p in payments
                                if p['id'].endswith('-introduction')), [262, 693, 1107])
        self.assertEqual(sorted(p['amount'] for p in payments
                                if p['id'].endswith('-maintenance')), [137, 271, 662])
        addon = next(p for p in payments if p['kind'] == 'addon')
        cap = next(p for p in payments if p['kind'] == 'cap')
        self.assertEqual((addon['amount'], addon['unit'], addon['period']), (35, 'ha', 'year'))
        self.assertEqual((cap['amount'], cap['basis'], cap['unit'], cap['period']),
                         (530, 'operation', 'operation', 'year'))
        intro = self.fact('c-payment-phases', 'introduction-years')
        following = self.fact('c-payment-phases', 'maintenance-years')
        self.assertEqual((intro['value'], intro['unit']), (2, 'year'))
        self.assertEqual(following['kind'], 'category')
        self.assertEqual(following['value'], 'commitment_years_3_to_5')
        self.assertEqual(following['temporal']['reference_period'], 'Verpflichtungsjahre 3 bis 5')
        self.assertEqual(following['temporal']['start_event'], 'Beginn des dritten Verpflichtungsjahres')
        self.assertEqual(following['temporal']['end_event'], 'Ende des fünften Verpflichtungsjahres')
        self.assertNotIn('duration', following.get('dimension', ''))
        self.assertFalse(any(c.get('fact_id') == following['id']
                             for c in self.req('c-payment-phases')['constraints']))

    def test_b0_organic_rate_is_alternative_and_quota_is_not_cow_count(self):
        self.assertEqual(sorted(p['amount'] for p in self.measures['B0']['payments']), [30, 45])
        for code in ['b0', 'b3']:
            quota = self.fact(code + '-milk-quota', 'quota')
            self.assertEqual((quota['operator'], quota['value'], quota['unit']), ('gte', 50000, 'kg'))
            self.assertEqual(self.fact(code + '-milk-quota', 'cutoff')['value'], '04-01')
            quota_assertions = [a for a in self.assertions if a.get('fact_id') == quota['id']]
            self.assertTrue(quota_assertions)
            self.assertTrue(all(a['class_id'] is None for a in quota_assertions))
        relations = [r for r in self.relations if r['id'] == 'rel-ni-nau-2010-b0-c']
        self.assertEqual(len(relations), 1)
        self.assertEqual(relations[0]['scope'], 'same_operation')
        self.assertNotEqual(relations[0].get('combination', {}).get('mode'), 'sum')

    def test_b1_mowing_uses_pheno_reference_not_fixed_may_25_deadline(self):
        reference = self.fact('b1-mowing-date', 'reference-date')
        actual = self.fact('b1-mowing-date', 'delayed-mow')
        self.assertEqual((reference['operator'], reference['value'], reference['modality']),
                         ('eq', '05-25', 'definition'))
        self.assertIn('jährlich festgelegter', actual['temporal']['relative_to'])
        self.assertNotIn('value', actual)
        self.assertIn('jährlich neu ermittelt', self.req('b1-mowing-date')['text'])
        all_assertions = [a for a in self.assertions
                          if a.get('requirement_id') == PREFIX + 'b1-input-ban']
        self.assertFalse(any(a['class_id'] == 'jrc:F112' for a in all_assertions))

    def test_b2_indicator_count_is_each_half_and_catalogue_count_is_separate(self):
        count = self.fact('b2-indicators', 'minimum')
        self.assertEqual((count['operator'], count['value']), ('gte', 4))
        self.assertEqual(count['scope']['basis'], 'each_transect_section')
        self.assertIn('jährlich', count['aggregation'])
        catalogue = self.fact('b2-indicators', 'catalogue-range')
        self.assertEqual((catalogue['value'], catalogue['max_value'], catalogue['modality']),
                         (20, 40, 'definition'))
        exceptions = [r for r in self.req('b2-indicators')['structured']['rules']
                      if r['kind'] == 'unless']
        self.assertTrue(exceptions)
        self.assertIn(self.fact('b2-indicators', 'curved-transect')['id'],
                      {n.get('fact_id') for n in nodes(exceptions[0]['exception'])})

    def test_b3_rest_boundaries_and_heads_or_gve_are_preserved(self):
        start, end = [self.fact('b3-spring-rest', k) for k in ['rest-start', 'rest-end']]
        self.assertEqual((start['operator'], start['value']), ('gt', '03-20'))
        self.assertEqual((end['operator'], end['value']), ('lte', '05-20'))
        heads, gve = [self.fact('b3-spring-rest', k) for k in ['heads', 'gve']]
        self.assertEqual((heads['value'], heads['unit']), (3, 'head/ha'))
        self.assertEqual((gve['value'], gve['unit']), (1.5, 'gv/ha'))
        wanted = {heads['id'], gve['id']}
        self.assertTrue(any(n.get('op') == 'any' and
                            {c.get('fact_id') for c in n.get('args', [])} == wanted
                            for n in nodes(self.req('b3-spring-rest')['structured']['rules'])))
        spring_jrc = [a['class_id'] for a in self.assertions
                      if a.get('requirement_id') == PREFIX + 'b3-spring-rest'
                      and a['scheme'] == 'jrc']
        self.assertIn('jrc:F13', spring_jrc)
        self.assertNotIn('jrc:F111', spring_jrc)
        self.assertNotIn('jrc:G23', spring_jrc)

    def test_b3_strip_width_and_half_boundary_not_half_area(self):
        width = self.fact('b3-strip', 'width')
        share = self.fact('b3-strip', 'boundary-share')
        self.assertEqual((width['value'], width['unit']), (2.5, 'm'))
        self.assertEqual((share['value'], share['unit']), (50, 'percent'))
        self.assertEqual(share['scope']['denominator'], 'Umfang aller Schlaggrenzen')
        self.assertEqual(self.fact('b3-strip', 'opening')['value'], '06-05')
        conditions = next(r['body'] for r in self.req('b3-strip')['structured']['rules']
                          if r['id'].endswith('-strip-conditions'))
        self.assertEqual(conditions['op'], 'all')
        self.assertTrue({width['id'], share['id']} <=
                        {n.get('fact_id') for n in nodes(conditions)})

    def test_control_deadline_and_expansion_strict_payment_threshold(self):
        deadline = self.fact('c-control', 'deadline')
        self.assertEqual((deadline['operator'], deadline['value'], deadline['unit']), ('lte', 1, 'month'))
        self.assertEqual(deadline['temporal']['relative_to'], 'commitment_start')
        threshold = self.fact('c-crop-expansion', 'amount')
        remaining = self.fact('c-crop-expansion', 'remaining')
        self.assertEqual((threshold['operator'], threshold['value']), ('gt', 250))
        self.assertEqual((remaining['operator'], remaining['value'], remaining['unit']), ('gte', 2, 'year'))
        combined = next(r['condition'] for r in self.req('c-crop-expansion')['structured']['rules']
                        if r['id'].endswith('-cumulative-conditions'))
        self.assertEqual(combined['op'], 'all')
        self.assertTrue({threshold['id'], remaining['id']} <=
                        {n.get('fact_id') for n in nodes(combined)})

    def test_maintenance_previous_support_or_more_than_twelve_months(self):
        duration = self.fact('c-maintainer', 'months')
        self.assertEqual((duration['operator'], duration['value'], duration['unit']), ('gt', 12, 'month'))
        condition = self.req('c-maintainer')['structured']['rules'][0]['condition']
        self.assertEqual(condition['op'], 'any')
        self.assertIn(self.fact('c-maintainer', 'previous-support')['id'],
                      {n.get('fact_id') for n in condition['args']})
        self.assertIn('Kartoffeln', self.req('c-vegetable-definition')['text'])
        strawberry = self.fact('c-permanent-definition', 'strawberries')
        self.assertIn('Sie sind Gemüsekulturen gleichgestellt', strawberry['evidence']['quote'])
        self.assertFalse(any(a['class_id'] == 'jrc-csp:ORCH' for a in self.assertions
                             if a.get('fact_id') == strawberry['id']))

    def test_annex9_thirty_one_groups_and_cross_page_exclusion(self):
        rows = [f for f in self.req('annex9-indicators')['structured']['facts']
                if f['subject']['id'].startswith('row-')]
        self.assertEqual(len(rows), 31)
        self.assertIn('Bolboschoenus', self.fact('annex9-indicators', 'row-07')['value'])
        galium = self.fact('annex9-indicators', 'row-30')
        self.assertIn('ohne Galium aparine', galium['value'])
        self.assertEqual({self.annotations[a]['page'] for a in galium['evidence']['source_refs']},
                         {48, 49})
        last = self.fact('annex9-indicators', 'row-31')
        self.assertEqual({self.annotations[a]['page'] for a in last['evidence']['source_refs']}, {49})

    def test_annex8_material_origin_never_becomes_farming_object(self):
        r = self.req('annex8-fertilisers')
        rows = [f for f in r['structured']['facts'] if f['subject']['id'].startswith('item-')]
        self.assertEqual(len(rows), 43)
        text = r['text']
        for material in ['Getrockneter Stallmist', 'Fischmehl', 'Calciumsulfat', 'Gesteinsmehl']:
            self.assertIn(material, text)
        self.assertEqual(self.fact('annex8-fertilisers', 'item-02')['subject']['normalized']['material'],
                         'solid_manure')
        self.assertEqual(self.fact('annex8-fertilisers', 'item-03')['subject']['normalized']['material'],
                         'organic_fertiliser')
        products = self.fact('annex8-fertilisers', 'products-and-mixtures')
        self.assertEqual(products['modality'], 'permission')
        self.assertEqual(set(products['affects_fact_ids']),
                         {self.fact('annex8-fertilisers', f'item-{n:02}')['id']
                          for n in range(1, 12)})
        self.assertIn('allgemein geltenden Rechtsvorschriften', products['scope']['applies_when'])
        animal = [a for a in self.assertions if a.get('requirement_id') == r['id']
                  and a['scheme'] == 'eurostat_animals']
        self.assertTrue(any(a['class_id'] == 'eurostat:animals:A5000' for a in animal))
        self.assertTrue(all(a['context']['role'] == 'input_origin' for a in animal))
        self.assertTrue(all(a['context']['source_kind'] == 'linked_source' for a in animal))
        self.assertNotIn(r['id'], self.measures['C']['requirement_ids'])

    def test_production_area_retains_complementary_hyphen_in_original_quote(self):
        r = self.req('c-production-area')
        f = self.fact('c-production-area', 'excluded-yards')
        self.assertIn('Lager-, Sortier- oder Verkaufsplätze', r['text'])
        self.assertEqual(f['evidence']['quote'], 'Lager-, Sortier- oder Verkaufsplätze zählen nicht dazu.')
        self.assertTrue(all('Sortieroder' not in self.annotations[a]['quote']
                            for a in f['evidence']['source_refs']))

    def test_own_facts_retain_exact_spans_and_physical_source_pages(self):
        ids = set().union(*(set(m['requirement_ids']) for m in self.measures.values()))
        for rid in ids:
            if not rid.startswith(PREFIX) or '-common-' in rid:
                continue
            r = self.requirements[rid]
            for f in r.get('structured', {}).get('facts', []):
                e = f['evidence'];span = e['source_span']
                with self.subTest(requirement=rid, fact=f['id']):
                    self.assertEqual(e['quote'], r['text'][span['start']:span['end']])
                    self.assertTrue(e['source_refs'])
                    for ref in e['source_refs']:
                        annotation = self.annotations[ref]
                        self.assertEqual(annotation['doc'], DOC)
                        self.assertGreaterEqual(annotation['page'], 1)
                        self.assertLessEqual(annotation['page'], 49)
                        self.assertTrue(annotation['boxes'])


if __name__ == '__main__':
    unittest.main()
