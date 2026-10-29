"""Hamburg VNS: source-defined alternatives, exceptions and payment partition.

Expectations refer to the guideline dated 25 July 2023 (physical pages 3–7),
effective from 2024. They do not certify individual eligibility or source
completeness. In particular, a documented power to grant permission is not a
permission for a particular holding.
"""
from decimal import Decimal
from itertools import combinations
from pathlib import Path
import unittest

from tools.build_catalog import load_catalogue


ROOT = Path(__file__).resolve().parents[1]
MID = 'hh-2023-vns-2024'
DOC = 'doc-supp-hh-vns-richtlinie-2024'


def evaluate(node, true_facts):
    if node['op'] == 'fact':
        return node['fact_id'] in true_facts
    if node['op'] == 'not':
        return not evaluate(node['arg'], true_facts)
    values = [evaluate(child, true_facts) for child in node['args']]
    return all(values) if node['op'] == 'all' else any(values)


class HamburgVnsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_catalogue(ROOT)
        cls.measure = next(m for m in cls.data['measures'] if m['id'] == MID)
        cls.requirements = {
            r['id']: r for r in cls.data['requirements']
            if r['id'] in cls.measure['requirement_ids']
        }
        cls.facts = {
            f['id']: f for r in cls.requirements.values()
            for f in r.get('structured', {}).get('facts', [])
        }
        cls.assertions = [
            a for a in cls.data['classification_assertions']['assertions']
            if MID in a['measure_ids']
        ]

    def fact(self, slug):
        return self.facts['fact-hh-vns-' + slug]

    def rule(self, requirement, slug):
        rules = self.requirements['req-hh-vns-' + requirement]['structured']['rules']
        return next(r for r in rules if r['id'] == 'rule-hh-vns-' + slug)

    def test_contract_variants_remain_one_measure_with_the_2024_source(self):
        rows = [m for m in self.data['measures'] if m.get('family_id') == 'hh-vns']
        self.assertEqual([MID], [m['id'] for m in rows])
        self.assertEqual([DOC], self.measure['source_documents'])
        self.assertEqual('partial', self.measure['extraction_status'])
        self.assertIn('25.07.2023', self.measure['edition'])
        self.assertIn('01.01.2024', self.measure['edition'])
        self.assertIn('31.12.2030', self.measure['edition'])

    def test_exactly_one_base_rate_can_be_selected(self):
        expected = {'gc': 512.66, 'gd': 521.75, 'gh': 440.17, 'gi': 637.31}
        payments = {p['id']: p for p in self.measure['payments']}
        base = [p for p in payments.values() if p['kind'] == 'base']
        self.assertEqual(4, len(base))
        for variant, amount in expected.items():
            payment = payments['pay-hh-vns-' + variant]
            self.assertEqual(amount, payment['amount'])
            self.assertEqual(('ha', 'year', 'area'),
                             (payment['unit'], payment['period'], payment['basis']))
        ids = [self.fact('praemie-' + key)['id'] for key in expected]
        rule = self.rule('grundpraemien', 'genau-eine-grundpraemie')
        for size in range(5):
            for selected in combinations(ids, size):
                self.assertEqual(size == 1, evaluate(rule['body'], set(selected)))

    def test_biotop_steps_are_optional_and_mutually_exclusive(self):
        ids = [self.fact('biotop-' + str(share))['id'] for share in (5, 10, 15)]
        rule = self.rule('zuschlaege', 'biotopstufen-nicht-additiv')
        for size in range(4):
            for selected in combinations(ids, size):
                self.assertEqual(size <= 1, evaluate(rule['body'], set(selected)))
        payments = {p['id']: Decimal(str(p['amount'])) for p in self.measure['payments']}
        self.assertEqual(Decimal('910.41'), payments['pay-hh-vns-gi'] +
                         payments['pay-hh-vns-biotop-15'] + payments['pay-hh-vns-vernaessung'])
        self.assertEqual(910.41, self.fact('gi-maximalpraemie')['value'])
        self.assertIn('Vertragshektar', self.fact('biotop-15')['subject']['label'])

    def test_natura_needs_location_actual_ordinance_and_vns_contract(self):
        rule = self.rule('natura-voraussetzungen', 'natura-zugang')
        ids = {self.fact(key)['id'] for key in (
            'natura-gebiet', 'natura-verordnungsauflage', 'natura-vns-vertrag')}
        self.assertTrue(evaluate(rule['body'], ids))
        for omitted in ids:
            self.assertFalse(evaluate(rule['body'], ids - {omitted}))
        self.assertEqual({'Natura-2000-Gebiet', 'sonstiges Naturschutzgebiet', 'Naturdenkmal'},
                         set(self.fact('natura-gebiet')['value']))

    def test_natura_is_a_partition_of_the_contract_payment(self):
        rule = self.rule('natura-verrechnung', 'natura-ersetzt-vns-anteil')
        trigger = self.fact('natura-zahlung-erfolgt')['id']
        deduction = self.fact('vns-gleichhohe-kuerzung')['id']
        self.assertEqual('if', rule['kind'])
        self.assertTrue(evaluate(rule['condition'], {trigger}))
        self.assertFalse(evaluate(rule['then'], {trigger}))
        self.assertTrue(evaluate(rule['then'], {trigger, deduction}))
        self.assertIn('genau die Höhe', self.fact('vns-gleichhohe-kuerzung')['subject']['label'])
        components = [p for p in self.measure['payments'] if '-natura-' in p['id']]
        self.assertEqual([], components)
        self.assertEqual(4, sum(p['kind'] == 'base' for p in self.measure['payments']))
        self.assertEqual(4, sum(p['kind'] == 'addon' for p in self.measure['payments']))
        self.assertEqual([87.85, 175.75, 72.49, 81.58], [
            self.fact('natura-' + key)['value'] for key in (
                'mineral-guelle', 'alle-duenger', 'gc-bewirtschaftung', 'gd-bewirtschaftung')])
        for key in ('mineral-guelle', 'alle-duenger', 'gc-bewirtschaftung', 'gd-bewirtschaftung'):
            component = self.fact('natura-' + key)
            self.assertEqual('annual', component['temporal']['recurrence'])
            self.assertEqual(['a-hh-vns-auszahlung-p7'], component['evidence']['context_source_refs'])
        gd = Decimal(str(self.fact('praemie-gd')['value']))
        natura = Decimal(str(self.fact('natura-alle-duenger')['value'])) + Decimal(str(self.fact('natura-gd-bewirtschaftung')['value']))
        self.assertEqual(Decimal('257.33'), natura)
        self.assertEqual(Decimal('264.42'), gd - natura)
        self.assertEqual(gd, (gd - natura) + natura)
        self.assertIn('kein monetärer Ausgleich', self.fact('natura-psm-ohne-ausgleich')['value'])
        self.assertEqual('ausschließlich Vertragsnaturschutz', self.fact('gi-zusaetze-nur-vns')['value'])

    def test_natura_fertiliser_and_gc_gd_components_are_not_cumulative(self):
        for requirement, rule_slug, first, second in [
            ('natura-betraege', 'natura-duengealternativen', 'natura-mineral-guelle', 'natura-alle-duenger'),
            ('natura-betraege', 'natura-gc-gd-alternativen', 'natura-gc-bewirtschaftung', 'natura-gd-bewirtschaftung'),
        ]:
            rule = self.rule(requirement, rule_slug)
            one, two = self.fact(first)['id'], self.fact(second)['id']
            self.assertTrue(evaluate(rule['body'], {one}))
            self.assertTrue(evaluate(rule['body'], {two}))
            self.assertFalse(evaluate(rule['body'], {one, two}))

    def test_gi_later_mowing_needs_july_and_two_weeks(self):
        rule = self.rule('gi', 'gi-spaetmahd-zwei-bedingungen')
        date = self.fact('gi-spaeter-termin')['id']
        distance = self.fact('gi-mindestabstand')['id']
        self.assertFalse(evaluate(rule['body'], {date}))
        self.assertFalse(evaluate(rule['body'], {distance}))
        self.assertTrue(evaluate(rule['body'], {date, distance}))
        self.assertEqual('07-01', self.fact('gi-spaeter-termin')['value'])
        self.assertEqual((2, 'week'), (self.fact('gi-mindestabstand')['value'], self.fact('gi-mindestabstand')['unit']))
        self.assertEqual((40, 60, 10), tuple(self.fact(key)['value'] for key in (
            'gi-erster-anteil', 'gi-zweiter-anteil', 'gi-zweite-mahd-refugium')))
        self.assertEqual('prohibition', self.fact('gi-weideverbot')['modality'])
        self.assertIn('ganzjährig', self.fact('gi-weideverbot')['subject']['label'])

    def test_general_rest_period_retains_gh_gi_and_case_exceptions(self):
        rest = self.fact('bearbeitungsruhe')
        self.assertEqual('documented', rest['exception_status'])
        source_requirements = {ex['evidence'].get('requirement_id') for ex in rest['exceptions']}
        self.assertEqual({'req-hh-vns-gh', 'req-hh-vns-gi', 'req-hh-vns-einzelfallgestattung'}, source_requirements)
        self.assertTrue(all(ex['conditional'] for ex in rest['exceptions']))
        self.assertEqual('06-01', self.fact('gh-mahdtermin')['value'])

    def test_grazing_animals_are_conditional_not_universal_funding_objects(self):
        animal_assertions = [a for a in self.assertions if a['scheme'] == 'eurostat_animals']
        self.assertEqual({'eurostat:animals:A2000', 'eurostat:animals:A1100'},
                         {a['class_id'] for a in animal_assertions})
        for assertion in animal_assertions:
            context = assertion['context']
            self.assertEqual('stocking_requirement', context['role'])
            self.assertEqual('variant', context['scope'])
            self.assertEqual('alternative', context['position'])
            self.assertEqual('conditional', context['applicability'])
        self.assertNotIn('jrc:G11', {a['class_id'] for a in self.assertions})
        self.assertNotIn('jrc-csp:DCOW', {a['class_id'] for a in self.assertions})
        self.assertNotIn('jrc-csp:OCAT', {a['class_id'] for a in self.assertions})
        self.assertEqual(2.5, self.fact('besatz-juli-november')['value'])
        self.assertEqual('gv/ha', self.fact('besatz-juli-november')['unit'])

    def test_small_fertilisation_is_not_permission_without_conditions(self):
        rule = self.rule('kalk-duengung', 'duengung-nur-gestattet')
        necessary = {self.fact(key)['id'] for key in (
            'bodenuntersuchung', 'duengegestattung', 'duengung-dokumentieren')}
        self.assertEqual('necessary_condition', rule['implication'])
        self.assertTrue(evaluate(rule['then'], necessary))
        for omitted in necessary:
            self.assertFalse(evaluate(rule['then'], necessary - {omitted}))
        ban = self.fact('duengeverbot')
        self.assertEqual('documented', ban['exception_status'])
        self.assertNotIn('jrc:F11X', {a['class_id'] for a in self.assertions})

    def test_notice_and_follow_on_terms_keep_their_special_context(self):
        notice = self.fact('gewalt-anzeigefrist')
        self.assertEqual((15, 'working_day'), (notice['value'], notice['unit']))
        self.assertIn('in der Lage', notice['temporal']['relative_to'])
        follow = self.fact('folge-laufzeit')
        self.assertEqual((1, 'year'), (follow['value'], follow['unit']))
        self.assertTrue(follow['conditional'])
        self.assertIn('unmittelbar', follow['scope']['applies_when'])
        regular = self.fact('vertragslaufzeit')
        self.assertEqual((5, 7), (regular['value'], regular['max_value']))
        self.assertEqual('documented', regular['exception_status'])

    def test_every_new_fact_has_a_traceable_unchanged_text_span(self):
        annotations = {a['id']: a for a in self.data['annotations']}
        for req in self.requirements.values():
            for fact in req['structured']['facts']:
                ev = fact['evidence']
                span = ev['source_span']
                self.assertEqual(req['text'][span['start']:span['end']], ev['quote'])
                for ref in ev['source_refs']:
                    annotation = annotations[ref]
                    self.assertEqual(DOC, annotation['doc'])
                    self.assertTrue(1 <= annotation['page'] <= 8)
                    self.assertTrue(annotation['text_runs'])
                    self.assertEqual([run['box'] for run in annotation['text_runs']], annotation['boxes'])


if __name__ == '__main__':
    unittest.main()
