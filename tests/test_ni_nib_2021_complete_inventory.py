"""Gesamtinventar und Anwendbarkeitsgrenzen der NiB-AUM-Fassung 01.03.2021.

Das Inventar folgt Inhaltsübersicht und Nr. 2.1–2.6 des Originaldokuments.
Die bloße Nennung von AL6 im Zuständigkeitsabsatz erzeugt keine Maßnahme.
"""
from collections import Counter
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.classification_rules import fact_applies  # noqa: E402

DOC = 'doc-ni-nib-aum-2014-fassung-2021'
FAMILIES = {
    'BV': {'BV1', 'BV2', 'BV3'},
    'AL': {'AL1', 'AL2', 'AL2.1', 'AL2.2', 'AL3', 'AL4', 'AL5'},
    'BS': {'BS1', 'BS1.1', 'BS1.2', 'BS2', 'BS3', 'BS4', 'BS5', 'BS6',
           'BS7', 'BS7.1', 'BS7.2', 'BS8', 'BS9'},
    'GL': {'GL1', 'GL1.1', 'GL1.2', 'GL2', 'GL2.1', 'GL2.2', 'GL3',
           'GL3.1', 'GL3.2', 'GL4', 'GL5', 'GL5.1', 'GL5.2', 'GL5.3'},
    'BB': {'BB1', 'BB2'},
    'NG': {'NG1', 'NG2', 'NG3', 'NG4'},
}
ALL_CODES = set().union(*FAMILIES.values())
PREVIOUS_CODES = FAMILIES['BV'] | FAMILIES['AL'] | FAMILIES['BS']
PREFIX = 'req-ni-nib-2021-'


def mid(code):
    return 'ni-2014-nib-aum-' + code.lower().replace('.', '-') + '-2021'


class NiBAumCompleteInventory2021(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.all_measures = {m['id']: m for path in (ROOT / 'data/measures').glob('*.json')
                            for m in [json.loads(path.read_text())]}
        cls.measures = {m['code']: m for m in cls.all_measures.values() if DOC in m.get('source_documents', [])}
        cls.requirements = {r['id']: r for r in json.loads((ROOT / 'data/requirements.json').read_text())}
        cls.assignments = json.loads((ROOT / 'data/requirement_applicability.json').read_text())['assignments']
        cls.annotations = {a['id']: a for a in json.loads((ROOT / 'data/annotations.json').read_text())}

    def assigned_codes(self, suffix):
        rid = PREFIX + suffix
        linked = {code for code, m in self.measures.items() if rid in m['requirement_ids']}
        assigned = {self.all_measures[mid]['code'] for a in self.assignments
                    if a['requirement_id'] == rid for mid in a['measure_ids']}
        self.assertEqual(linked, assigned, rid)
        return assigned

    def test_exact_43_records_include_the_previous_23_and_all_20_new_records(self):
        self.assertEqual(len(ALL_CODES), 43)
        self.assertEqual(len(PREVIOUS_CODES), 23)
        self.assertEqual(set(self.measures), ALL_CODES)
        self.assertEqual(sum(DOC in m.get('source_documents', []) for m in self.all_measures.values()), 43)
        self.assertEqual({m['id'] for m in self.measures.values()}, {mid(code) for code in ALL_CODES})
        self.assertNotIn('AL6', self.measures)
        for family, codes in FAMILIES.items():
            self.assertEqual({code for code in self.measures if code.startswith(family)}, codes)
        for code in PREVIOUS_CODES:
            self.assertTrue(self.measures[code]['requirement_ids'])
            self.assertEqual(self.measures[code]['period_id'], 'p2014')
            self.assertIn('2021', self.measures[code]['edition'])

    def test_all_three_periods_survive_and_later_same_codes_are_distinct(self):
        # Minimum counts protect the exported historical baseline while allowing
        # later additions. Exact byte preservation is checked in the private SCE
        # acceptance against request.json, not by storing an old data dump here.
        periods = Counter(m['period_id'] for m in self.all_measures.values())
        for period, minimum in {'p2007': 138, 'p2014': 186, 'p2023': 406}.items():
            self.assertGreaterEqual(periods[period], minimum)
        for code in ('BB1', 'BB2'):
            later = self.all_measures[f'ni-2023-aukm-{code.lower()}-2026']
            self.assertEqual(later['period_id'], 'p2023')
            self.assertNotEqual(later['id'], mid(code))
            self.assertNotIn(DOC, later['source_documents'])
        expected = {mid(code) for code in ALL_CODES}
        for m in self.all_measures.values():
            if m['id'] not in expected:
                self.assertFalse(any(rid.startswith(PREFIX) for rid in m.get('requirement_ids', [])), m['id'])
        for m in self.measures.values():
            self.assertEqual(m['period_id'], 'p2014')
            self.assertEqual(m['legal_metadata']['version_date'], '2021-03-01')

    def test_nature_and_water_rules_have_explicit_different_scopes(self):
        nature = {'BS3', 'BS4', 'BS5', 'BS6', 'GL1.2', 'GL2.2', 'GL3.2',
                  'GL4', 'BB1', 'BB2', 'NG1', 'NG2', 'NG3', 'NG4'}
        for suffix in ('conservation-area', 'revision', 'regional-strategy', 'nature-authorities'):
            self.assertEqual(self.assigned_codes('common-' + suffix), nature)
        self.assertEqual(self.assigned_codes('common-water-eligibility'), {'BV3', 'AL2.2', 'AL3', 'AL4', 'AL5'})

    def test_annex3_is_reused_without_extending_it_to_gl4_gl5_ng_or_bs6(self):
        expected = {'BS1.1', 'BS1.2', 'BS2', 'BS3', 'BS4', 'BS5', 'BS7', 'BS7.1', 'BS7.2', 'BS8', 'BS9',
                    'GL1.1', 'GL1.2', 'GL2.1', 'GL2.2', 'GL3.1', 'GL3.2', 'BB1', 'BB2'}
        self.assertEqual(self.assigned_codes('bs-annex3'), expected)
        self.assertNotIn(PREFIX + 'gl-annex3', self.requirements)
        self.assertNotIn(PREFIX + 'bb-annex3', self.requirements)
        self.assertNotIn(PREFIX + 'ng-annex3', self.requirements)

    def test_other_land_managers_exception_is_only_gl4_and_bb(self):
        expected = {'GL4', 'BB1', 'BB2'}
        self.assertEqual(self.assigned_codes('common-other-land-managers'), expected)
        r = self.requirements[PREFIX + 'common-other-land-managers']
        self.assertEqual({a['page'] for ref in r['source_refs'] for a in [self.annotations[ref]]}, {10})
        for f in r['structured']['facts']:
            self.assertEqual({code for code, m in self.measures.items() if fact_applies(f, m)}, expected)
        self.assertTrue(any(rule['kind'] == 'if' and rule['implication'] == 'necessary_condition'
                            for rule in r['structured']['rules']))

    def test_commitment_starts_cover_43_records_with_separate_ng_dates(self):
        self.assertEqual(self.assigned_codes('common-start'), ALL_CODES)
        r = self.requirements[PREFIX + 'common-start']
        facts = {f['subject']['id']: f for f in r['structured']['facts']}
        self.assertEqual(set(facts), {'al2', 'al3', 'al3-latest', 'al45', 'default', 'ng12', 'ng34'})
        expected_counts = {'al2': 3, 'al3': 1, 'al3-latest': 1, 'al45': 2, 'default': 33, 'ng12': 2, 'ng34': 2}
        for name, expected_count in expected_counts.items():
            effective = {code for code, m in self.measures.items() if fact_applies(facts[name], m)}
            self.assertEqual(len(effective), expected_count, name)
        for codes, name, day in [({'NG1', 'NG2'}, 'ng12', '10-15'), ({'NG3', 'NG4'}, 'ng34', '11-01')]:
            f = facts[name]
            self.assertEqual((f['value'], f['operator']), (day, 'eq'))
            self.assertEqual(f['temporal']['year_offset'], 0)
            self.assertEqual(f['temporal']['event'], 'commitment_start')
            self.assertEqual({code for code, m in self.measures.items() if fact_applies(f, m)}, codes)
            self.assertFalse(any(fact_applies(facts['default'], self.measures[code]) for code in codes))
        # NG2 commitment begins 15 October; its disturbance ban starts 16 October.
        ng2 = self.requirements[PREFIX + 'ng2-142-3']
        dates = [f for f in ng2['structured']['facts'] if f['kind'] == 'date']
        self.assertTrue(any(f.get('value') == '10-16' and f.get('max_value') == '03-31' for f in dates))

    def test_shared_annex_definitions_and_individual_plan_templates_are_bounded(self):
        expected = {
            'annex9-allowed-fertilisers': {'GL1.1', 'GL1.2'},
            'annex11-milk-producers': {'GL2.1', 'NG4'},
            'annex12-water-protocol': {'GL1.2', 'GL2.2', 'GL4', 'NG3', 'NG4'},
            'annex13-intensive-portion-grazing': {'GL3.1', 'GL3.2'},
            'annex14-indicator-list': {'GL5', 'GL5.1', 'GL5.2', 'GL5.3'},
            'bb-annex15-plan': {'BB1'},
            'bb-annex17-plan': {'BB2'},
            'ng-annex18-stock-survey': {'NG1', 'NG3', 'NG4'},
            'ng-annex19-half-area': {'NG3', 'NG4'},
        }
        for suffix, codes in expected.items():
            self.assertEqual(self.assigned_codes(suffix), codes, suffix)

    def test_annex19_is_present_with_its_four_different_quantities(self):
        r = self.requirements[PREFIX + 'ng-annex19-half-area']
        values = {f['subject']['id']: f['value'] for f in r['structured']['facts']}
        self.assertEqual(values, {'max_intervals': 4, 'max_half_share': 50,
                                  'max_application_duration': 7, 'minimum_gap': 14})
        refs = [self.annotations[a] for a in r['source_refs']]
        self.assertEqual({a['doc'] for a in refs}, {'doc-supp-ni-nib-aum-anlagen-2019'})
        self.assertEqual({a['page'] for a in refs}, {109})


if __name__ == '__main__':
    unittest.main()
