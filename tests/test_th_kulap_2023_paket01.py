"""Source-semantic regressions for TH KULAP 2022, first-publication package 01.

Expected rates and boundaries were checked against physical PDF pages 13--16,
21--23. These tests need no PDF parser, generated web files or network access.
They do not constitute a complete extraction review or an eligibility engine.
"""
from pathlib import Path
import json
import os
import unittest
import unicodedata

ROOT = Path(os.environ.get('DEJAMETT_TEST_ROOT', Path(__file__).resolve().parents[1]))
DOC = 'doc-th-kulap-2022-erstfassung-2023'
CODES = {'ra': 'RA', 'sg': 'SG', 'e1': 'E1', 'e2': 'E2', 'f1': 'F1',
         'f2': 'F2', 'f3': 'F3', 's': 'S', 'oel1': 'ÖL1', 'oel2': 'ÖL2'}


def read(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))


def normalized(text):
    return ' '.join(unicodedata.normalize('NFKC', text).split())


class ThueringenKULAPPackage01Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.measures = {
            slug: read('measures/th-2023-kulap-' + slug + '-2023.json')
            for slug in CODES
        }
        cls.requirements = {r['id']: r for r in read('requirements.json')}
        cls.annotations = {a['id']: a for a in read('annotations.json')}
        cls.facts = {f['id']: f for r in cls.requirements.values()
                     if r['id'].startswith('req-th-p01-')
                     for f in r.get('structured', {}).get('facts', [])}

    def payment(self, slug, suffix):
        matches = [p for p in self.measures[slug]['payments'] if p['id'].endswith(suffix)]
        self.assertEqual(len(matches), 1, (slug, suffix))
        return matches[0]

    def assert_payment(self, payment, amount, kind, page, unit='ha'):
        self.assertEqual((payment['amount'], payment['kind'], payment['unit'],
                          payment['currency'], payment['period']),
                         (amount, kind, unit, 'EUR', 'year'))
        self.assertTrue(payment['source_refs'])
        anchors = [self.annotations[key] for key in payment['source_refs']]
        self.assertTrue(all(a['doc'] == DOC and a['page'] == page for a in anchors))
        # Keep the numeric rate tied to its cited PDF text, not just a card value.
        quotes = ' '.join(normalized(a['quote']).replace('.', '') for a in anchors)
        self.assertRegex(quotes, r'(?<!\d)' + str(amount) + r'(?!\d)')
        self.assertRegex(quotes, r'€/Baum' if unit == 'tree' else r'€(?:/ha| je ha)')

    def assert_fact(self, slug, operator, value, unit, page, maximum=None):
        fact = self.facts['fact-th-p01-' + slug + '-2023']
        self.assertEqual((fact['operator'], fact['value'], fact['unit']),
                         (operator, value, unit))
        if maximum is not None:
            self.assertEqual(fact['max_value'], maximum)
        anchors = [self.annotations[key] for key in fact['evidence']['source_refs']]
        self.assertTrue(anchors)
        self.assertTrue(all(a['doc'] == DOC and a['page'] == page for a in anchors))
        return fact

    def test_measures_retain_the_dated_partial_source_scope(self):
        for slug, code in CODES.items():
            with self.subTest(code=code):
                measure = self.measures[slug]
                self.assertEqual((measure['code'], measure['region'], measure['period_id']),
                                 (code, 'TH', 'p2023'))
                self.assertEqual(measure['source_documents'], [DOC])
                self.assertEqual(measure['extraction_status'], 'partial')
                self.assertIn('21.12.2022', measure['edition'])
                self.assertIn('14.05.2024 nicht eingearbeitet', measure['edition'])
                self.assertTrue(measure['code_source_refs'])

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

    def test_part_two_aid_conditions_do_not_spread_to_part_one(self):
        for slug, measure in self.measures.items():
            with self.subTest(slug=slug):
                self.assertEqual('req-th-p01-teil2-kmu-aid-2023' in measure['requirement_ids'],
                                 slug in ('f1', 'f2', 'f3', 's'))


if __name__ == '__main__':
    unittest.main()
