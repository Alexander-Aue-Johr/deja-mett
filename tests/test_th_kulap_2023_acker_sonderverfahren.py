"""Arable and special-procedure regressions."""
import unittest
from th_kulap_2023_arable_support import ArableData, normalized


class ArableAndSpecialProcedureTests(ArableData, unittest.TestCase):
    def test_ra_rates_are_six_alternatives_with_distinct_area_conditions(self):
        expected = {'RA11': 525, 'RA21': 565, 'RA31': 672,
                    'RA12': 143, 'RA22': 183, 'RA32': 290}
        payments = self.measures['ra']['payments']
        self.assertEqual({p['label'].split()[0] for p in payments}, set(expected))
        self.assertEqual(len(payments), len(expected))
        for payment in payments:
            code = payment['label'].split()[0]
            with self.subTest(code=code):
                self.assert_payment(payment, expected[code], 'alternative', 13)
                self.assertIn('Außerhalb' if code.endswith('1') else 'Innerhalb',
                              payment['conditions'])


    def test_sg_printed_code_discrepancy_does_not_change_streuobst_rate(self):
        payment = self.payment('sg', '-base-2023')
        self.assert_payment(payment, 28, 'base', 14)
        quote = normalized(self.annotations[payment['source_refs'][0]]['quote'])
        self.assertIn('S: 28 €/ha', quote)
        self.assertIn('SG', payment['conditions'])
        self.assert_payment(self.payment('s', '-base-2023'), 20, 'base', 23, unit='tree')
        self.assert_fact('sg-pflichtflaeche-ueber', 'gt', 25, 'ha', 13)
        self.assert_fact('sg-flaeche-min', 'gt', 4, 'ha', 13)
        self.assert_fact('sg-groesster-schlag-anteil', 'lte', 70, 'percent', 14)


    def test_erosion_targets_keep_parcel_and_holding_scope_separate(self):
        for code, rate, page, obj in [('e1', 54, 15, 'land_parcel'),
                                      ('e2', 43, 16, 'holding')]:
            with self.subTest(code=code):
                self.assert_payment(self.payment(code, '-base-2023'), rate, 'base', page)
                fact = self.assert_fact(code + '-bodenabtrag-minderung', 'gte', 12,
                                        'percent', page)
                self.assertEqual(fact['subject']['normalized']['object'], obj)


    def test_f11_and_f12_are_alternative_total_rates(self):
        payments = self.measures['f1']['payments']
        self.assertEqual(len(payments), 2)
        self.assert_payment(self.payment('f1', '-f11-2023'), 282, 'alternative', 22)
        self.assert_payment(self.payment('f1', '-f12-2023'), 479, 'alternative', 22)
        fact = self.assert_fact('f12-ernteverzicht', 'gte', 5, 'percent', 22)
        self.assertTrue(fact['conditional'])
        self.assertIn('F12', fact['scope']['variant'])
        self.assertIn('nicht F11', fact['scope']['variant'])


    def test_f2_strips_and_f3_renewal_are_different_obligations(self):
        self.assert_payment(self.payment('f2', '-base-2023'), 697, 'base', 22)
        self.assert_payment(self.payment('f3', '-base-2023'), 906, 'base', 23)
        for slug, value in [('wintergetreide-mindestanteil', 20),
                            ('luzerne-mindestanteil', 20), ('bluehstreifen-anteil', 10)]:
            self.assert_fact('f2-' + slug, 'gte', value, 'percent', 22)
        self.assert_fact('f2-streifenzahl-min', 'gte', 4, 'count', 22)
        self.assert_fact('f2-streifenbreite-min', 'gte', 8, 'm', 22)
        self.assert_fact('f2-streifenbreite-max', 'lte', 110, 'm', 22)
        self.assert_fact('f3-wechselumbruch-anteil', 'between', 40, 'percent', 23, maximum=60)


    def test_streuobst_object_minimum_is_not_a_per_hectare_minimum(self):
        minimum = self.assert_fact('s-foerderbaeume-min', 'gte', 10, 'tree', 23)
        self.assertIn('Förderobjekt', minimum['scope']['basis'])
        self.assert_fact('s-lebende-baeume-dichte-min', 'gte', 30, 'tree/ha', 23)
        self.assert_fact('s-foerderbaeume-dichte-max', 'lte', 80, 'tree/ha', 23)



if __name__ == '__main__':
    unittest.main()
