from pathlib import Path
import json
import os
import unittest
import unicodedata

from th_kulap_2023_support import ROOT, DOC, read
DOC = 'doc-th-kulap-2022-erstfassung-2023'
CODES = {'ra': 'RA', 'sg': 'SG', 'e1': 'E1', 'e2': 'E2', 'f1': 'F1',
         'f2': 'F2', 'f3': 'F3', 's': 'S', 'oel1': 'ÖL1', 'oel2': 'ÖL2'}


def normalized(text):
    return ' '.join(unicodedata.normalize('NFKC', text).split())



class ArableData:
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
