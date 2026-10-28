"""Organic farming payments and Annex 9 conditions."""
import unittest
from th_kulap_2023_arable_support import ArableData
from th_kulap_2023_support import AuditData


class OrganicPaymentTests(ArableData, unittest.TestCase):
    def test_organic_base_and_eco_scheme_rates_remain_distinct_by_year(self):
        # Physical page 21: category rates, then 2023/2024/2025ff replacement tables.
        for slug, bases, al1, al2, gl, dk in [
            ('oel1', [314, 320, 485, 1210], [184, 194, 204], 264, 270, [1080, 1090, 1100]),
            ('oel2', [242, 219, 485, 987], [112, 122, 132], 192, 169, [857, 867, 877]),
        ]:
            for category, rate in zip(('al', 'gl', 'fh', 'dk'), bases):
                with self.subTest(slug=slug, category=category):
                    self.assert_payment(self.payment(slug, '-' + category + '-base-2023'), rate, 'base', 21)
            for index, year in enumerate((2023, 2024, 2025)):
                rates = {'al-oer6-1': al1[index], 'al-oer6-2': al2,
                         'gl-oer4': gl, 'fh-oer6': [355, 365, 375][index], 'dk-oer6': dk[index]}
                for variant, rate in rates.items():
                    with self.subTest(slug=slug, year=year, variant=variant):
                        payment = self.payment(slug, '-' + variant + '-' + str(year) + '-2023')
                        self.assert_payment(payment, rate, 'alternative', 21)
                        self.assertIn(str(year), payment['conditions'])
                        self.assertRegex(payment['conditions'], r'Nicht plus Grundbetrag|statt Grundbetrag')


    def test_organic_fifteen_hectare_cap_applies_only_to_transaction_subsidy(self):
        for slug in ('oel1', 'oel2'):
            with self.subTest(slug=slug):
                payment = self.payment(slug, '-tx-2023')
                self.assert_payment(payment, 40, 'supplement', 21)
                fact = self.assert_fact(slug + '-tx-flaechendeckel', 'lte', 15, 'ha', 21)
                self.assertIn('nicht die Gesamtförderfläche', fact['scope']['applies_to'])
                owners = [r for r in self.requirements.values()
                          if any(f['id'] == fact['id'] for f in r.get('structured', {}).get('facts', []))]
                self.assertEqual(len(owners), 1)
                self.assertTrue(owners[0]['id'].endswith('-transaktion-2023'))
                self.assertIn(owners[0]['id'], self.measures[slug]['requirement_ids'])



class OrganicConditionTests(AuditData, unittest.TestCase):
    def test_organic_eligible_cultures_keep_market_alternatives_and_both_principles(self):
        rid = 'req-th-audit-oel-foerderfaehige-kulturen-2023'
        requirement = self.reqs[rid]
        self.assertEqual(
            {code for code, measure in self.measures.items()
             if rid in measure['requirement_ids']},
            {'ÖL1', 'ÖL2'},
        )
        rule = requirement['structured']['rules'][0]
        self.assertEqual(rule['implication'], 'necessary_condition')
        self.assertEqual(rule['kind'], 'if')
        self.assertEqual(rule['condition']['fact_id'],
                         'fact-th-audit-oel-kultur-foerderfaehig-2023')
        self.assertTrue(all(fact['modality'] == 'condition'
                            for fact in requirement['structured']['facts']))

        def evaluate(node, true_suffixes):
            if node['op'] == 'fact':
                return node['fact_id'] in {
                    'fact-th-audit-oel-kultur-' + suffix + '-2023'
                    for suffix in true_suffixes
                }
            values = [evaluate(arg, true_suffixes) for arg in node['args']]
            return all(values) if node['op'] == 'all' else any(values)

        # Nr. 6.3 permits either market branch on its own. The alternative
        # primary-purpose branch requires both cited principles together.
        for true_suffixes, expected in [
            ({'inverkehrgebracht'}, True),
            ({'inverkehrbringen-bestimmt'}, True),
            ({'primaerziel-art6a', 'primaerziel-art6d'}, True),
            ({'primaerziel-art6a'}, False),
            ({'primaerziel-art6d'}, False),
            (set(), False),
        ]:
            with self.subTest(true_suffixes=true_suffixes):
                self.assertEqual(evaluate(rule['then'], true_suffixes), expected)

    def test_anlage9_mindestnutzung_is_independent_of_certificate_and_has_exception(self):
        rid=self.request('oel-mindestnutzung-anlage9')
        a=self.reqs[rid]
        self.assertEqual({s for s in ('ÖL1','ÖL2') if rid in self.measures[s]['requirement_ids']},{'ÖL1','ÖL2'})
        self.assertEqual(a['structured']['rules'][0]['kind'],'unless')
        facts={f['id']:f for f in a['structured']['facts']}
        self.assertEqual(a['structured']['rules'][0]['exception']['fact_id'],
                         'fact-th-audit-oel-mindestnutzung-ernte-ausnahme-2023')
        self.assertEqual(facts['fact-th-audit-oel-mindestnutzung-mehrfachschnitt-2023']['value'],1)
        self.assertTrue(facts['fact-th-audit-oel-mindestnutzung-mehrfachschnitt-2023']['conditional'])


    def test_source_exact_planting_density_and_proper_land_basis(self):
        expected={'walnuss':44,'suesskirsche':100,'baumobst':200,'holunder':300,
                  'sauerkirsche-haselnuss-quitte':400,'strauchobst':1900}
        rid=self.request('oel-dauerkulturen-anlage9')
        self.assertIn(rid,self.measures['ÖL1']['requirement_ids'])
        self.assertIn(rid,self.measures['ÖL2']['requirement_ids'])
        for slug,value in expected.items():
            f=next(x for x in self.reqs[rid]['structured']['facts']
                   if x['id']=='fact-th-audit-oel-dauerkultur-dichte-'+slug+'-2023')
            self.assertEqual((f['value'],f['unit'],f['operator']),(value,'count/ha','gte'))
            self.assertIn('ohne technologisch notwendiges Vorgewende',f['scope']['area_basis'])


    def test_oel1_uses_source_conversion_periods_not_oel2(self):
        rid=self.request('oel1-umstellung-anlage9')
        self.assertIn(rid,self.measures['ÖL1']['requirement_ids'])
        self.assertNotIn(rid,self.measures['ÖL2']['requirement_ids'])
        self.assertEqual(sorted(f['value'] for f in self.reqs[rid]['structured']['facts']),[2,2,3])
        self.assertTrue(all('rückwirkende Verkürzung' in f['scope']['exception']
                            for f in self.reqs[rid]['structured']['facts']))

    def test_annex9_definitions_are_available_without_new_organic_stocking_duty(self):
        grassland_id = 'req-th-definitionen-dauergruenland-2023'
        livestock_id = 'req-th-audit-definition-gve-rgv-anlage9-2023'
        for code in ('ÖL1', 'ÖL2'):
            with self.subTest(code=code):
                measure = self.measures[code]
                self.assertIn(grassland_id, measure['requirement_ids'])
                self.assertIn(livestock_id, measure['requirement_ids'])
                assignment = next(
                    item for item in self.assignments
                    if item['requirement_id'] == grassland_id
                    and measure['id'] in item['measure_ids']
                )
                self.assertEqual(assignment['scope'], 'common')
                self.assertIn('ausschließlich Grünlandbezug', assignment['reason'])

        definition = self.reqs[livestock_id]
        self.assertEqual(definition['kind'], 'definition')
        self.assertEqual(definition['role'], 'source_context')
        self.assertIn('mittleren Lebend-', definition['text'])
        self.assertIn('Raufutter', definition['text'])
        # These explain the units used in priority criteria; they do not add
        # a numeric stocking condition to every organic holding.
        self.assertFalse(definition['structured']['facts'])
        self.assertFalse(definition['structured']['rules'])



if __name__ == '__main__':
    unittest.main()
