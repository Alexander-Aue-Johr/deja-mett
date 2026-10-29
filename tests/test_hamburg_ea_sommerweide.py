"""Source-bound edge cases for Hamburg EA Pflanzenschutz and Sommerweide.

The small Boolean interpreter checks the stored legal relationships, not a
complete eligibility decision. Numeric examples probe the source boundaries.
"""
import json
from pathlib import Path
import unittest

from tools.classification_rules import rule_context


ROOT = Path(__file__).resolve().parents[1]
EA = 'hh-2023-ea-pflanzenschutz-2023'
SUMMER = 'hh-2023-sommerweide-milchkuehe-2025'


def load_records():
    return {
        'measures': [json.loads((ROOT / 'data/measures' / f'{mid}.json').read_text(encoding='utf-8'))
                     for mid in (EA, SUMMER)],
        'requirements': json.loads((ROOT / 'data/requirements.json').read_text(encoding='utf-8')),
        'annotations': json.loads((ROOT / 'data/annotations.json').read_text(encoding='utf-8')),
        'classification_assertions': json.loads((ROOT / 'data/classification_assertions.json').read_text(encoding='utf-8')),
    }


def evaluate(node, present):
    if node['op'] == 'fact':
        return node['fact_id'] in present
    if node['op'] == 'not':
        return not evaluate(node['arg'], present)
    values = [evaluate(child, present) for child in node['args']]
    return all(values) if node['op'] == 'all' else any(values)


def comparison(fact, value):
    threshold = fact['value']
    return {
        'gte': lambda: value >= threshold,
        'gt': lambda: value > threshold,
        'lte': lambda: value <= threshold,
        'lt': lambda: value < threshold,
        'eq': lambda: value == threshold,
    }[fact['operator']]()


class HamburgEaSommerweideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = load_records()
        cls.measures = {row['id']: row for row in data['measures']}
        linked = {rid for row in cls.measures.values() for rid in row['requirement_ids']}
        cls.requirements = {row['id']: row for row in data['requirements'] if row['id'] in linked}
        cls.facts = {fact['id']: fact for row in cls.requirements.values()
                     for fact in row.get('structured', {}).get('facts', [])}
        cls.annotations = {row['id']: row for row in data['annotations']}
        cls.assertions = [row for row in data['classification_assertions']['assertions']
                          if set(row['measure_ids']) & {EA, SUMMER}]

    def requirement(self, suffix):
        return self.requirements['req-hh-' + suffix]

    def fact(self, suffix):
        return self.facts['fact-hh-' + suffix]

    def test_ea_needs_both_protected_status_and_natura2000(self):
        tree = self.requirement('ea-flaechenbedingungen-2023')['structured']['rules'][0]['body']
        conditions = {node['fact_id'] for node in tree['args']}
        self.assertTrue(evaluate(tree, conditions))
        for missing in ('ea-flaeche-hamburg-2023', 'ea-schutzkategorie-2023',
                        'ea-natura2000-2023', 'ea-psm-verzicht-2023'):
            with self.subTest(missing=missing):
                self.assertFalse(evaluate(tree, conditions - {self.fact(missing)['id']}))

    def test_ea_exclusions_are_alternatives_on_the_same_area(self):
        condition = self.requirement('ea-flaechenausschluesse-2023')['structured']['rules'][0]['condition']
        self.assertFalse(evaluate(condition, set()))
        for suffix in ('ea-keine-erzeugung-2023', 'ea-zugelassene-ausnahme-2023',
                       'ea-aukm-vns-foerderung-2023'):
            self.assertTrue(evaluate(condition, {self.fact(suffix)['id']}))
        self.assertFalse(evaluate(condition, {'only-an-exception-application-was-filed'}))
        self.assertIn('Dieselbe Förderfläche', self.fact('ea-aukm-vns-foerderung-2023')['scope']['area'])
        self.assertIn('zugelassene Ausnahme', self.fact('ea-zugelassene-ausnahme-2023')['scope']['interpretation'])

    def test_ea_rates_are_area_alternatives_and_not_addons(self):
        payments = self.measures[EA]['payments']
        self.assertEqual({p['amount'] for p in payments}, {382, 1527})
        self.assertEqual({(p['unit'], p['basis'], p['period'], p['kind']) for p in payments},
                         {('ha', 'area', 'year', 'variant')})
        self.assertEqual(self.requirement('ea-zahlungsvarianten-2023')['structured']['rules'][0]['body']['op'], 'any')
        threshold = self.fact('ea-bagatellgrenze-2023')
        self.assertFalse(comparison(threshold, 299.99))
        self.assertTrue(comparison(threshold, 300))

    def test_summer_uses_gve_average_and_strict_bagatelle(self):
        payment, = self.measures[SUMMER]['payments']
        self.assertEqual((payment['amount'], payment['unit'], payment['period']), (75, 'gv', 'year'))
        threshold = self.fact('sommerweide-bagatellgrenze-2025')
        self.assertFalse(comparison(threshold, 500))
        self.assertTrue(comparison(threshold, 500.01))
        self.assertIn('HI-Tier', self.fact('sommerweide-hittier-durchschnitt-2025')['subject']['label'])
        self.assertIn('Durchschnitt', self.fact('sommerweide-hittier-durchschnitt-2025')['value'])
        self.assertEqual(self.fact('sommerweide-aenderung-ab-maerz2025')['value'], '2025-03-01')
        self.assertIn('01.03.2025', self.measures[SUMMER]['edition'])

    def test_summer_minimum_grazing_time_and_inclusive_dates(self):
        duration = self.fact('sommerweide-sechs-stunden-2025')
        self.assertFalse(comparison(duration, 5.99))
        self.assertTrue(comparison(duration, 6))
        self.assertEqual(duration['unit'], 'hour')
        period = self.fact('sommerweide-weidezeitraum-2025')
        self.assertEqual((period['operator'], period['value'], period['max_value']),
                         ('between', '05-16', '09-15'))
        self.assertTrue(period['temporal']['inclusive'])
        self.assertTrue(period['temporal']['end_inclusive'])

    def test_unsuitable_pasture_needs_prior_notice(self):
        exception = self.requirement('sommerweide-weidegang-ausnahmen-2025')['structured']['rules'][0]['exception']
        unsuitable = self.fact('sommerweide-flaechenzustand-2025')['id']
        notice = self.fact('sommerweide-vorherige-anzeige-2025')['id']
        self.assertFalse(evaluate(exception, {unsuitable}))
        self.assertFalse(evaluate(exception, {notice}))
        self.assertTrue(evaluate(exception, {unsuitable, notice}))
        approval = self.fact('sommerweide-vorherige-genehmigung-2025')['id']
        self.assertFalse(evaluate(exception, {unsuitable, approval}))
        approval_rule = self.requirement('sommerweide-vorherige-genehmigung-2025')['structured']['rules'][0]
        self.assertEqual(approval_rule['then']['fact_id'], approval)
        self.assertEqual(self.fact('sommerweide-vorherige-genehmigung-2025')['operator'], 'required')

    def test_veterinary_disease_calving_and_weather_cases_keep_their_limits(self):
        exception = self.requirement('sommerweide-weidegang-ausnahmen-2025')['structured']['rules'][0]['exception']
        self.assertTrue(evaluate(exception, {self.fact('sommerweide-tierarztverordnung-2025')['id']}))
        illness = self.fact('sommerweide-offensichtliche-erkrankung-2025')['id']
        days = self.fact('sommerweide-einschaetzung-drei-tage-2025')
        self.assertFalse(evaluate(exception, {illness}))
        self.assertTrue(comparison(days, 3))
        self.assertFalse(comparison(days, 4))
        self.assertTrue(evaluate(exception, {illness, days['id']}))
        calving = self.fact('sommerweide-kalbung-weniger-14-tage-2025')
        self.assertTrue(comparison(calving, 13))
        self.assertFalse(comparison(calving, 14))
        storm = self.fact('sommerweide-unwetter-standort-2025')['id']
        warning = self.fact('sommerweide-dwd-warnstufe-2025')['id']
        self.assertFalse(evaluate(exception, {storm}))
        self.assertFalse(evaluate(exception, {warning}))
        self.assertTrue(evaluate(exception, {storm, warning}))

    def test_forage_and_pasture_area_are_distinct_per_cow_requirements(self):
        forage = self.fact('sommerweide-futterflaeche-2025')
        pasture = self.fact('sommerweide-weideflaeche-2025')
        self.assertEqual((forage['value'], pasture['value']), (2000, 1000))
        self.assertEqual((forage['unit'], pasture['unit']), ('m2/head', 'm2/head'))
        self.assertEqual(forage['scope']['excluded_area_type'], 'Mais')
        self.assertFalse(comparison(forage, 1999))
        self.assertTrue(comparison(pasture, 1000))
        self.assertIn('kein', pasture['scope']['interpretation'])

    def test_breed_list_includes_crossbreeds_without_classifying_them_as_land_codes(self):
        breeds = self.fact('sommerweide-rassenschluessel-2025')
        self.assertEqual(len(breeds['value']), 29)
        self.assertIn('98', breeds['value'])
        self.assertIn('99', breeds['value'])
        self.assertNotEqual(breeds['subject']['id'], 'land_use_code')
        text = self.requirement('sommerweide-rassenanlage-2025')['text']
        self.assertIn('52 Normande', text)
        self.assertIn('98 Kreuzung Fleischrind x Milchrind', text)
        self.assertIn('mindestens einer Kalbung', self.requirement('sommerweide-milchkuhdefinition-2025')['text'])

    def test_transfer_requires_takeover_and_deadlines_keep_units(self):
        condition = self.requirement('sommerweide-hofuebergabe-2025')['structured']['rules'][0]['condition']
        transfer = self.fact('sommerweide-hofuebertragung-2025')['id']
        takeover = self.fact('sommerweide-uebernahme-einhaltung-2025')['id']
        self.assertTrue(evaluate(condition, {transfer}))
        self.assertFalse(evaluate(condition, {transfer, takeover}))
        self.assertFalse(evaluate(condition, set()))
        notification = self.fact('sommerweide-hofuebergabe-vierzehn-tage-2025')
        force = self.fact('sommerweide-hoehere-gewalt-frist-2025')
        self.assertEqual((notification['value'], notification['unit']), (14, 'day'))
        self.assertEqual((force['value'], force['unit']), (15, 'working_day'))
        self.assertIn('in der Lage', force['temporal']['relative_to'])

    def test_document_conflicts_remain_source_context(self):
        codes = self.requirement('sommerweide-merkblatt-nutzcodes-2025')
        self.assertEqual(codes['role'], 'source_context')
        self.assertEqual(codes['structured']['facts'], [])
        self.assertIn('ausschließlich NC mit ausdrücklicher Mahdnutzung', codes['text'])
        header = self.requirement('sommerweide-tagebuch-kopfabweichung-2025')
        self.assertIn('Trockensteher', header['text'])
        self.assertEqual(header['structured']['facts'], [])
        proof = self.requirement('sommerweide-merkblatt-milchliefernachweis-2025')
        self.assertIn('Januar bis einschließlich März', proof['text'])
        self.assertEqual(proof['role'], 'source_context')

    def test_classifications_do_not_expand_selective_bans_or_land_alternatives(self):
        ea = [row for row in self.assertions if EA in row['measure_ids']]
        self.assertNotIn('jrc:P21X', {row['class_id'] for row in ea})
        self.assertNotIn('jrc:P213', {row['class_id'] for row in ea})
        self.assertNotIn('jrc-csp:OPRM', {row['class_id'] for row in ea})
        self.assertFalse(any(row['scheme'] == 'eurostat_animals' for row in ea))
        summer = [row for row in self.assertions if SUMMER in row['measure_ids']]
        animals = {row['class_id'] for row in summer if row['scheme'] == 'eurostat_animals'}
        self.assertEqual(animals, {'eurostat:animals:A2300F'})
        for row in summer:
            if row['context']['role'] == 'eligible_land_use':
                self.assertEqual(row['context']['position'], 'alternative')
                self.assertTrue(row['context']['conditional'])
        for row in self.assertions:
            requirement = self.requirements[row['requirement_id']]
            self.assertEqual(row['rule_context'], rule_context(requirement, row['fact_id']))
            self.assertEqual(row['context']['review']['human'], 'not_reviewed')

    def test_ea_anchors_exclude_neighbouring_programmes(self):
        aids = {aid for rid in self.measures[EA]['requirement_ids']
                for aid in self.requirements[rid]['source_refs']}
        for aid in aids:
            annotation = self.annotations[aid]
            self.assertEqual(annotation['doc'], 'doc-supp-hh-erschwernisausgleich-pflanzenschutz')
            self.assertIn(annotation['page'], (2, 3, 4, 5))
            for x0, y0, _, _ in annotation['boxes']:
                if annotation['page'] == 2 and x0 < 300:
                    self.assertGreater(y0, 625)
                if annotation['page'] == 5:
                    self.assertLess(x0, 300)
                    self.assertLess(y0, 615)
        all_text = ' '.join(self.requirements[rid]['text'] for rid in self.measures[EA]['requirement_ids'])
        self.assertNotIn('18. November 2018', all_text)
        self.assertNotIn('Anne-Becker-Ring', all_text)
        self.assertNotIn('Brookdeich', all_text)


if __name__ == '__main__':
    unittest.main()
