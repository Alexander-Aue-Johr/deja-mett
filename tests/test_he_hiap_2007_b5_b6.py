"""Protect historical HIAP B5/B6 alternatives and source limitations.

These regressions check data semantics. They neither simulate an eligibility
assessment nor prove that an individual contract has been supplied.
"""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(relative):
    return json.loads((ROOT / 'data' / relative).read_text(encoding='utf-8'))


def evaluate(tree, true_facts):
    if tree['op'] == 'fact':
        return tree['fact_id'] in true_facts
    if tree['op'] == 'not':
        return not evaluate(tree['arg'], true_facts)
    values = [evaluate(arg, true_facts) for arg in tree['args']]
    return any(values) if tree['op'] == 'any' else all(values)


class HessenHIAP2007B5B6Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.measures = {code: read(f'measures/he-2007-hiap-{code}-2007.json')
                        for code in ('b5', 'b6')}
        cls.requirements = {r['id']: r for r in read('requirements.json')}
        cls.annotations = {a['id']: a for a in read('annotations.json')}
        cls.assertions = read('classification_assertions.json')['assertions']

    def req(self, code, slug):
        return self.requirements[f'req-he-hiap-2007-{code}-{slug}']

    def fact(self, code, slug, suffix):
        return next(f for f in self.req(code, slug)['structured']['facts']
                    if f['id'].endswith('-' + suffix))

    def test_b5_mowing_or_grazing_is_an_alternative_not_two_obligations(self):
        req = self.req('b5', 'culture-and-variants')
        tree = req['structured']['rules'][0]['body']
        mowing = self.fact('b5', 'culture-and-variants', 'mowing-variant')['id']
        grazing = self.fact('b5', 'culture-and-variants', 'grazing-variant')['id']
        self.assertFalse(evaluate(tree, set()))
        self.assertTrue(evaluate(tree, {mowing}))
        self.assertTrue(evaluate(tree, {grazing}))
        payments = self.measures['b5']['payments']
        base = [p for p in payments if p['kind'] in ('base', 'variant')]
        self.assertEqual({p['amount'] for p in base}, {90, 110, 140, 200})
        self.assertTrue(all(p['kind'] == 'variant' for p in base))
        self.assertFalse(any(p.get('amount') in {310, 230} for p in base))

    def test_nsl_2_to_6_are_one_workload_package_and_total_cap_is_not_payable(self):
        payments = self.measures['b5']['payments']
        workload = [p for p in payments if '-nsl-workload-' in p['id']]
        timing = [p for p in payments if '-nsl-first-use-' in p['id']]
        self.assertEqual({p['amount'] for p in workload}, {25, 50, 75})
        self.assertEqual({p['amount'] for p in timing}, {25, 50, 75})
        self.assertTrue(all(p['kind'] == 'addon' for p in workload + timing))
        self.assertTrue(all('gemeinsamer Aufwand' in p['label'] for p in workload))
        self.assertFalse(any('-nsl-category-' in p['id'] for p in payments))
        cap = next(p for p in payments if p['id'].endswith('-nsl-total-cap'))
        self.assertEqual((cap['amount'], cap['kind'], cap['unit']), (100, 'cap', 'ha'))
        self.assertIn('keine zusätzliche Auszahlung', cap['conditions'])

    def test_nsl_date_window_selects_not_before_date_and_keeps_exception(self):
        windows = [('06-01', '06-15'), ('06-16', '06-30'), ('07-01', '07-15')]
        req = self.req('b5', 'nsl-category-1')
        condition_ids = set()
        for tier, expected in enumerate(windows, 1):
            fid = f'fact-he-hiap-2007-b5-nsl-first-use-tier-{tier}-agreed-not-before-window'
            f = next(row for row in req['structured']['facts'] if row['id'] == fid)
            self.assertEqual((f['value'], f['max_value']), expected)
            self.assertEqual(f['modality'], 'condition')
            self.assertTrue(f['conditional'])
            self.assertIn('kein verbindliches Durchführungsfenster', f['scope']['interpretation'])
            exception_rule = next(rule for rule in req['structured']['rules']
                                  if rule['kind'] == 'unless' and
                                  rule['id'].endswith(f'first-use-tier-{tier}-deviation'))
            selected = next(row for row in req['structured']['facts']
                            if row['id'].endswith(f'first-use-tier-{tier}-selected'))
            self.assertTrue(evaluate(exception_rule['body'], set()))
            self.assertFalse(evaluate(exception_rule['body'], {selected['id']}))
            self.assertTrue(evaluate(exception_rule['body'], {selected['id'], f['id']}))
            condition = next(row for row in req['structured']['facts']
                             if row['id'] == exception_rule['exception']['fact_id'])
            condition_ids.add(condition['id'])
            self.assertEqual(condition['modality'], 'exception')
            self.assertTrue(condition['conditional'])
            self.assertIn('fachl. Begründung', condition['evidence']['quote'])
            self.assertNotIn('requirement_id', condition['evidence'])
            span = condition['evidence']['source_span']
            self.assertEqual(req['text'][span['start']:span['end']], condition['evidence']['quote'])
            self.assertNotIn('exceptions', f)
            self.assertNotIn(f'req-he-hiap-2007-b5-nsl-first-use-tier-{tier}', self.requirements)
        self.assertEqual(len(condition_ids), 1)
        self.assertEqual(sum(rule['kind'] == 'unless' for rule in req['structured']['rules']), 3)
        linked = [a for a in self.assertions if a['id'].startswith('cla-he-hiap-2007-b5-nsl-first-use-')]
        self.assertTrue(linked)
        self.assertTrue(all(a['requirement_id'] == req['id'] for a in linked))
        choice = next(rule['body'] for rule in req['structured']['rules'] if rule['kind'] == 'require')
        selected = [f['id'] for f in req['structured']['facts'] if f['id'].endswith('-selected')]
        self.assertFalse(evaluate(choice, set()))
        self.assertTrue(all(evaluate(choice, {fid}) for fid in selected))
        self.assertFalse(evaluate(choice, set(selected)))
        self.assertFalse(evaluate(choice, set(selected[:2])))

    def test_ambiguous_workload_hours_are_not_silently_normalized(self):
        for tier in (1, 2, 3):
            req = self.req('b5', f'nsl-workload-tier-{tier}')
            self.assertEqual(req['structured']['status'], 'partial')
            self.assertTrue(req['structured']['residual_spans'])
            self.assertFalse(any(f.get('unit') in {'hour', 'minute', 'day'}
                                 for f in req['structured']['facts']))
        self.assertIn('2 (>3 bis zu 6)', self.req('b5', 'nsl-workload-tier-2')['text'])
        self.assertIn('>2 (> 6)', self.req('b5', 'nsl-workload-tier-3')['text'])

    def test_optional_categories_do_not_become_universal_management_obligations(self):
        growth = self.fact('b5', 'nsl-category-3', 'nsl-category-3')
        wet = self.fact('b5', 'nsl-category-4', 'nsl-category-4')
        self.assertIn('nur Weide', growth['scope']['applies_when'])
        self.assertIn('nur Mahd', wet['scope']['applies_when'])
        for f in (growth, wet):
            self.assertTrue(f['conditional'])
            self.assertEqual(f['modality'], 'definition')
        assertions = [a for a in self.assertions
                      if a.get('requirement_id', '').startswith('req-he-hiap-2007-b5-nsl-')]
        self.assertTrue(assertions)
        self.assertTrue(all(a['context']['role'] == 'payment_variant' and
                            a['context']['source_kind'] == 'linked_source' for a in assertions))

    def test_b5_stocking_thresholds_keep_their_denominators_and_conditions(self):
        cap = self.fact('b5', 'grazing-variant', 'holding-rgv-maximum')
        low = self.fact('b5', 'nsl-eligibility', 'organic-low-rgv')
        self.assertEqual((cap['operator'], cap['value'], cap['unit']), ('lte', 2, 'rgv/ha'))
        self.assertEqual(cap['scope']['denominator'], 'Hauptfutterfläche')
        self.assertIn('Weidevariante', cap['scope']['applies_when'])
        self.assertEqual((low['operator'], low['value'], low['unit']), ('lt', .3, 'rgv/ha'))
        self.assertEqual(low['scope']['denominator'], 'Dauergrünland')
        self.assertEqual(low['modality'], 'condition')
        organic = self.fact('b5', 'nsl-eligibility', 'organic-nsl-only')
        self.assertEqual(organic['value'], 'NSL-only')
        self.assertTrue(organic['conditional'])

    def test_fertiliser_exceptions_are_local_and_grazing_does_not_erase_ban(self):
        organic = self.fact('b5', 'mowing-variant-inputs', 'organic-fertiliser-ban')
        grazing = self.fact('b5', 'grazing-variant', 'additional-fertiliser-ban')
        for f in (organic, grazing):
            self.assertEqual(f['modality'], 'prohibition')
            self.assertEqual(f['exception_status'], 'documented')
            self.assertEqual(f['exceptions'][0]['applies_to'], [f['subject']['id']])
        self.assertIn('organische Düngung', organic['exceptions'][0]['evidence']['quote'])
        self.assertIn('Kalkung', grazing['exceptions'][0]['evidence']['quote'])
        self.assertNotIn('organische Düngung', grazing['exceptions'][0]['evidence']['quote'])
        direct = [a for a in self.assertions
                  if a.get('requirement_id', '').startswith('req-he-hiap-2007-b5-')]
        self.assertFalse(any(a['class_id'] in {'jrc:F111', 'jrc:F112'} for a in direct))

    def test_b6_individual_contract_has_no_invented_flat_payment(self):
        p = self.measures['b6']['payments']
        self.assertTrue(p)
        self.assertTrue(all(row['amount'] is None for row in p))
        self.assertTrue(all(row.get('amount_max') is None for row in p))
        adjust = self.fact('b6', 'individual-calculation', 'standard-adjustment')
        self.assertEqual((adjust['value'], adjust['unit']), (30, 'percent'))
        self.assertTrue(adjust['conditional'])
        self.assertIn('positive oder negative', adjust['scope']['interpretation'])
        self.assertIn('dokumentationspflichtiger', adjust['scope']['applies_when'])
        self.assertIn('Einzelvertrag', self.req('b6', 'contract-management')['text'])

    def test_b6_control_sample_and_recovery_threshold_are_not_premium_caps(self):
        sample = self.fact('b6', 'contract-controls', 'control-sample')
        recovery = self.fact('b6', 'breach-consequences', 'repayment-de-minimis')
        self.assertEqual((sample['operator'], sample['value'], sample['unit']), ('gte', 5, 'percent'))
        self.assertEqual(sample['scope']['denominator'], 'Vertragsnehmer')
        self.assertEqual((recovery['operator'], recovery['value'], recovery['unit']), ('lte', 100, 'EUR'))
        self.assertIn('ausschließlich Zinsen', recovery['scope']['basis'])
        self.assertFalse(any(p['amount'] in {5, 30, 100} for p in self.measures['b6']['payments']))

    def test_duplicate_habitat_presentations_are_secondary_evidence_not_extra_rules(self):
        for slug, pages in [('annex-8a-biotope-catalogue', {41, 58}),
                            ('annex-8b-habitat-species', {42, 59})]:
            req = self.req('b6', slug)
            self.assertEqual({self.annotations[r]['page'] for r in req['source_refs']}, pages)
            self.assertEqual(self.measures['b6']['requirement_ids'].count(req['id']), 1)
            self.assertTrue(all(f['modality'] == 'definition' for f in req['structured']['facts']))
        species = self.req('b6', 'annex-8b-habitat-species')['structured']['facts']
        for name in ['Feldhamster', 'Europäische Sumpfschildkröte', 'Frauenschuh', 'Wachtel']:
            matches = [f for f in species if f.get('value') == name]
            self.assertEqual(len(matches), 1)
            self.assertIn('keine Nutztierhaltung', matches[0]['scope']['role'])
        habitat_assertions = [a for a in self.assertions
                              if a.get('requirement_id', '').startswith('req-he-hiap-2007-b6-annex-')]
        self.assertFalse(any(a['scheme'] == 'eurostat_animals' for a in habitat_assertions))
        self.assertTrue(all(a['context']['source_kind'] == 'linked_source' and
                            a['context']['role'] == 'conservation_target' for a in habitat_assertions))

    def test_source_claims_have_physical_pages_and_no_human_approval(self):
        own = [a for a in self.assertions if a['id'].startswith('cla-he-hiap-2007-b5-')
               or a['id'].startswith('cla-he-hiap-2007-b6-')]
        for a in own:
            self.assertEqual(a['context']['review']['human'], 'not_reviewed')
            for ref in a['source_refs']:
                ann = self.annotations[ref]
                self.assertEqual(ann['doc'], 'doc-he-hiap-agz-2007-fassung-2007')
                self.assertIn(ann['page'], {20, 21, 22, 23, 33, 41, 42, 58, 59})
                self.assertTrue(ann['boxes'])


if __name__ == '__main__':
    unittest.main()
