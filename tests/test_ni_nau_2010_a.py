"""Source regressions for NAU/BAU 2010 A2/A3/A5/A6/A7 (Dec. amendment).

Protects actual alternatives, denominators, administrative thresholds and
historical annex values. These are source tests, not a grant eligibility engine.
"""
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class NauBau2010A(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        read = lambda name: json.loads((ROOT / 'data' / name).read_text())
        cls.requirements = {r['id']: r for r in read('requirements.json')}
        cls.annotations = {a['id']: a for a in read('annotations.json')}
        cls.assertions = read('classification_assertions.json')['assertions']
        cls.measures = {c: read(f'measures/ni-2007-nau-{c}-2010.json')
                        for c in ('a2', 'a3', 'a5', 'a6', 'a7')}
        cls.facts = {f['id']: f for r in cls.requirements.values()
                     for f in r.get('structured', {}).get('facts', [])}

    def req(self, slug):
        return self.requirements['req-ni-nau-2010-' + slug]

    def fact(self, slug):
        return self.facts['fact-ni-nau-2010-' + slug]

    def pages(self, fact):
        return {self.annotations[a]['page'] for a in fact['evidence']['source_refs']}

    def test_distinct_historical_editions_and_joint_territory(self):
        for code, measure in self.measures.items():
            self.assertEqual(measure['period_id'], 'p2007')
            self.assertEqual(measure['region'], 'NI')
            self.assertEqual(set(measure['region_ids']), {'NI', 'HB'})
            self.assertIn('02.12.2010', measure['edition'])
            self.assertEqual(measure['code'], code.upper())
        self.assertEqual(len(self.measures), 5)

    def test_a2_three_methods_are_alternatives_with_frozen_denominator(self):
        req = self.req('a2-minimum-and-alternatives')
        rule = next(r for r in req['structured']['rules'] if r['id'].endswith('method-alternatives'))
        self.assertEqual(rule['kind'], 'any')
        self.assertEqual({n['fact_id'] for n in rule['args']},
                         {'fact-ni-nau-2010-a2-' + s for s in ('mulch', 'direct', 'plant')})
        share = self.fact('a2-share')
        self.assertEqual((share['operator'], share['value'], share['unit']), ('gte', 5, 'percent'))
        self.assertIn('Zeitpunkt der Antragstellung', share['scope']['denominator'])
        self.assertIn('unberücksichtigt', share['scope']['time_basis'])
        self.assertEqual(self.pages(share), {16})
        self.assertEqual(self.fact('a2-duration')['operator'], 'gte')

    def test_a2_crop_exclusions_remain_conditional_not_general_bans(self):
        fact = self.fact('a2-example-crops')
        self.assertTrue(fact['conditional'])
        self.assertEqual(set(fact['value']),
                         {'Ackerbohnen', 'Kartoffeln', 'Mais', 'Sonnenblumen', 'Zuckerrüben'})
        self.assertIn('vorgeschrieben', fact['scope']['applies_when'])
        rule = self.req('a2-mandatory-baseline-exclusion')['structured']['rules'][0]
        self.assertEqual(rule['kind'], 'if')
        self.assertEqual(rule['condition']['fact_id'], 'fact-ni-nau-2010-a2-mandatory-law')
        self.assertEqual(self.fact('a2-erosion-classes')['value'], ['Enat 3', 'Enat 4', 'Enat 5'])

    def test_a3_standard_slurry_payment_and_rejected_application_are_distinct(self):
        payments = self.measures['a3']['payments']
        self.assertEqual(len(payments), 1)
        self.assertEqual((payments[0]['amount'], payments[0]['unit']), (15, 'gv'))
        self.assertEqual(payments[0]['basis'], 'livestock_unit')
        self.assertNotIn('amount_max', payments[0])
        over = self.fact('a3-over-cap')
        self.assertEqual((over['operator'], over['value'], over['unit']), ('gt', 30, 'EUR/ha'))
        rule = self.req('a3-payment-ceiling')['structured']['rules'][0]
        self.assertEqual(rule['kind'], 'if')
        self.assertEqual(rule['condition']['fact_id'], over['id'])
        self.assertEqual(rule['then']['fact_id'], self.fact('a3-reject')['id'])
        self.assertEqual(self.pages(over), {17})

    def test_a3_annual_lab_and_document_deadlines(self):
        lab = self.fact('a3-lab-frequency')
        self.assertEqual((lab['value'], lab['operator'], lab['aggregation']), (1, 'gte', 'jährlich'))
        self.assertIn('UND', self.fact('a3-laboratory')['scope']['property'])
        self.assertEqual(self.fact('a3-proof-deadline')['value'], '11-15')
        retention = self.fact('a3-retain-years')
        self.assertEqual((retention['value'], retention['unit']), (6, 'year'))
        self.assertIn('nach Ablauf', retention['scope']['time_basis'])
        req = self.req('a3-eu-reserved-exception')
        for rule in req['structured']['rules']:
            self.assertEqual(rule['condition']['op'], 'all')
            self.assertIn('fact-ni-nau-2010-a3-commission-approval',
                          {n['fact_id'] for n in rule['condition']['args']})

    def test_annex1_gve_factors_and_zero_slurry_are_not_interchanged(self):
        req = self.req('annex1-conversion')
        facts = req['structured']['facts']
        self.assertEqual(len(facts), 36)
        self.assertEqual((self.fact('annex1-01-gv')['value'], self.fact('annex1-02-gv')['value']), (.3, .4))
        self.assertEqual((self.fact('annex1-05-gv')['value'], self.fact('annex1-05-slurry')['value']), (1, 20))
        self.assertEqual((self.fact('annex1-11-gv')['value'], self.fact('annex1-11-slurry')['value']), (.02, 18))
        self.assertEqual((self.fact('annex1-16-gv')['value'], self.fact('annex1-16-slurry')['value']), (.004, 17))
        for i in (6, 7, 8, 9, 10, 17, 18):
            f = self.fact(f'annex1-{i:02}-slurry')
            self.assertEqual(f['value'], 0)
            self.assertEqual(f['applies_to']['measure_codes'], ['A3'])
        for f in facts:
            self.assertEqual(f['modality'], 'definition')
            self.assertEqual(self.pages(f), {38})
        assertions = [a for a in self.assertions if a.get('requirement_id') == req['id']]
        self.assertTrue(assertions)
        self.assertTrue(all(a['context']['role'] == 'calculation' for a in assertions))

    def test_annex6_distances_are_strict_and_receipt_requires_three_fields(self):
        self.assertEqual((self.fact('a3-hose-spacing')['operator'], self.fact('a3-hose-spacing')['value']), ('lt', 30))
        self.assertEqual((self.fact('a3-shoe-spacing')['operator'], self.fact('a3-shoe-spacing')['value']), ('lt', 25))
        rule = self.req('a3-annex6-proof')['structured']['rules'][0]
        self.assertEqual(rule['kind'], 'all')
        self.assertEqual({n['fact_id'] for n in rule['args']},
                         {'fact-ni-nau-2010-a3-proof-' + s for s in ('date', 'quantity', 'method')})
        self.assertFalse(any(a['class_id'] in ('jrc:F218', 'jrc:F211')
                             and 'ni-2007-nau-a3-2010' in a['measure_ids'] for a in self.assertions))

    def test_annex6_recognises_all_direct_deposition_methods_not_only_three_examples(self):
        req = self.req('a3-annex6-methods')
        direct = self.fact('a3-annex6-direct')
        self.assertIn('alle Verfahren anerkannt', direct['evidence']['quote'])
        self.assertEqual(direct['modality'], 'definition')
        self.assertEqual(self.pages(direct), {40})
        openness = self.fact('a3-annex6-examples-open')
        self.assertIn('insbesondere', openness['evidence']['quote'])
        self.assertEqual(openness['value'], 'nicht abschließend')
        examples = [self.fact('a3-annex6-' + s) for s in ('hose', 'shoe', 'injection')]
        self.assertTrue(all((f['operator'], f['modality']) == ('permitted', 'permission')
                            for f in examples))
        self.assertTrue(all(f['scope']['list_status'] == 'nicht abschließendes Beispiel'
                            for f in examples))
        self.assertFalse(any(r['kind'] in ('any', 'all')
                             for r in req['structured']['rules']))
        for assertion in self.assertions:
            if assertion.get('requirement_id') == req['id']:
                self.assertNotEqual(assertion['context'].get('position'), 'alternative')
                self.assertEqual(assertion['rule_context'], [])

    def test_a5_strip_and_field_geometry_are_two_different_branches(self):
        rule = self.req('a5-geometry')['structured']['rules'][0]
        self.assertEqual(rule['kind'], 'any')
        self.assertEqual(len(rule['args']), 2)
        self.assertTrue(all(n['op'] == 'all' for n in rule['args']))
        boundary = {n['fact_id'] for n in rule['args'][0]['args']}
        field = {n['fact_id'] for n in rule['args'][1]['args']}
        self.assertNotIn('fact-ni-nau-2010-a5-field-area', boundary)
        self.assertIn('fact-ni-nau-2010-a5-field-area', field)
        self.assertEqual((self.fact('a5-boundary-width')['value'],
                          self.fact('a5-boundary-width')['max_value']), (3, 24))
        self.assertEqual(self.fact('a5-field-area')['value'], 1)
        self.assertEqual(self.fact('a5-no-artificial-split')['modality'], 'prohibition')
        self.assertEqual(self.pages(self.fact('a5-field-area')), {20})

    def test_a5_care_is_conditional_with_height_window_and_notice(self):
        req = self.req('a5-care-exception')
        rule = next(r for r in req['structured']['rules'] if r['id'].endswith('care-eligibility'))
        self.assertEqual(rule['condition']['op'], 'any')
        self.assertEqual(rule['then']['op'], 'all')
        self.assertEqual((self.fact('a5-cut-height')['value'], self.fact('a5-cut-height')['unit']), (20, 'cm'))
        self.assertEqual((self.fact('a5-cut-window')['value'], self.fact('a5-cut-window')['max_value']), ('07-15', '09-01'))
        self.assertEqual((self.fact('a5-cut-notice')['value'], self.fact('a5-cut-notice')['unit']), (2, 'week'))
        self.assertEqual(self.pages(self.fact('a5-cut-notice')), {21})

    def test_a5_authority_may_refuse_care_instead_of_automatic_refusal(self):
        refusal = self.fact('a5-authority-refusal')
        self.assertEqual((refusal['operator'], refusal['modality']), ('permitted', 'permission'))
        self.assertEqual(refusal['actor'], 'Bewilligungsbehörde')
        self.assertTrue(refusal['conditional'])
        self.assertIn('kann die Bewilligungsbehörde', refusal['evidence']['quote'])
        self.assertEqual(self.pages(refusal), {21})
        rule = next(r for r in self.req('a5-care-exception')['structured']['rules']
                    if r['id'].endswith('refuse-care'))
        self.assertEqual(rule['condition']['op'], 'any')
        self.assertEqual({n['fact_id'] for n in rule['condition']['args']},
                         {'fact-ni-nau-2010-a5-insufficient-reason',
                          'fact-ni-nau-2010-a5-incomprehensible-reason'})
        self.assertEqual(rule['then']['fact_id'], refusal['id'])
        self.assertNotEqual(refusal['subject']['normalized'].get('action'), 'mulch')

    def test_a5_approved_annual_reseeding_is_not_the_standard_may_deadline(self):
        self.assertEqual(self.fact('a5-sowing-deadline')['value'], '05-31')
        self.assertEqual(self.fact('a5-exception-deadline')['value'], '04-30')
        share = self.fact('a5-exception-renewal-share')
        self.assertEqual((share['operator'], share['value'], share['max_value']), ('between', 30, 70))
        self.assertIn('jeder einzelne', share['scope']['denominator'])
        self.assertIn('zweiten', share['scope']['time_basis'])
        rule = self.req('a5-accompanied-exception')['structured']['rules'][0]
        self.assertEqual(rule['condition']['op'], 'all')
        self.assertEqual(rule['condition']['args'][0]['op'], 'any')
        self.assertIn('fact-ni-nau-2010-a5-ministry-approval',
                      {n.get('fact_id') for n in rule['condition']['args']})

    def test_a5_full_establishment_and_later_partial_reseeding_have_local_conditions(self):
        rules = self.req('a5-accompanied-exception')['structured']['rules']
        full = next(r for r in rules if r['id'].endswith('first-or-new-establishment'))
        partial = next(r for r in rules if r['id'].endswith('later-partial-renewal'))
        prefix = 'fact-ni-nau-2010-a5-'

        def holds(node, present):
            if node['op'] == 'fact':
                return node['fact_id'] in present
            if node['op'] == 'not':
                return not holds(node['arg'], present)
            if node['op'] == 'all':
                return all(holds(n, present) for n in node['args'])
            if node['op'] == 'any':
                return any(holds(n, present) for n in node['args'])
            self.fail('Unexpected condition operator: ' + node['op'])

        approved = {prefix + s for s in ('scientific', 'extra-benefit',
                                         'request-exception', 'ministry-approval')}
        first_year = approved | {prefix + 'first-commitment-year'}
        new_establishment = approved | {prefix + 'new-establishment', prefix + 'from-second-year'}
        later_year = approved | {prefix + 'from-second-year'}
        for conditions in (first_year, new_establishment):
            self.assertTrue(holds(full['condition'], conditions))
            self.assertFalse(holds(partial['condition'], conditions))
        self.assertFalse(holds(full['condition'], later_year))
        self.assertTrue(holds(partial['condition'], later_year))
        for rule in (full, partial):
            self.assertFalse(holds(rule['condition'],
                                   later_year - {prefix + 'ministry-approval'}))
        self.assertEqual(full['then']['fact_id'], prefix + 'exception-first')
        self.assertEqual({n['fact_id'] for n in partial['then']['args']},
                         {prefix + s for s in ('exception-renewal-share',
                                              'exception-rest', 'exception-alternation')})
        general = next(r for r in rules if r['id'].endswith('approved-exception'))
        self.assertEqual({n['fact_id'] for n in general['then']['args']},
                         {prefix + 'annex7b-exception', prefix + 'exception-deadline'})
        self.assertIn('Neuansaat', self.fact('a5-exception-first')['temporal']['within'])
        self.assertIn('zweiten Jahr', self.fact('a5-exception-rest')['temporal']['within'])
        self.assertIn('nicht neu angesäter Teil', self.fact('a5-exception-rest')['scope']['area'])
        self.assertEqual(self.pages(self.fact('a5-from-second-year')), {21})

    def test_a6_once_in_whole_commitment_and_final_year_only_removal(self):
        self.assertEqual(self.fact('a6-reseeding-count')['value'], 1)
        self.assertIn('gesamte fünfjährige', self.fact('a6-reseeding-count')['scope']['time_basis'])
        ban = self.fact('a6-maintenance-ban')
        self.assertEqual((ban['value'], ban['max_value'], ban['modality']), ('04-01', '07-15', 'prohibition'))
        self.assertEqual(self.fact('a6-removal-earliest')['scope']['time_basis'], 'letztes Verpflichtungsjahr')
        self.assertEqual(self.fact('a6-sowing-deadline')['scope']['time_basis'], 'erstes Verpflichtungsjahr')
        self.assertEqual(self.fact('a6-no-use')['modality'], 'prohibition')

    def test_a7_c_payment_and_next_year_rotation_are_explicit(self):
        self.assertEqual(sorted(p['amount'] for p in self.measures['a7']['payments']), [45, 70])
        self.assertTrue(all(p['kind'] == 'variant' for p in self.measures['a7']['payments']))
        self.assertEqual(self.fact('a7-sowing-deadline')['value'], '09-15')
        earliest = self.fact('a7-removal-earliest')
        self.assertEqual((earliest['value'], earliest['temporal']['year_offset']), ('02-15', 1))
        follow = self.fact('a7-followup-deadline')
        self.assertEqual((follow['value'], follow['temporal']['year_offset']), ('05-31', 1))
        rule = self.req('a7-following-crop')['structured']['rules'][0]
        self.assertEqual(rule['kind'], 'any')
        self.assertEqual({n['fact_id'] for n in rule['args']},
                         {'fact-ni-nau-2010-a7-next-main', 'fact-ni-nau-2010-a7-next-fallow'})
        self.assertFalse(any(a['class_id'] == 'jrc:O1X'
                             and 'ni-2007-nau-a7-2010' in a['measure_ids'] for a in self.assertions))

    def test_annex7a_weight_denominator_and7b_botanical_options(self):
        self.assertEqual(len(self.fact('a5-seed-species')['value']), 31)
        self.assertEqual(self.fact('a5-lupin-bitter')['value'], 5)
        legume = self.fact('a5-legume-seed-share')
        self.assertEqual(legume['value'], 10)
        self.assertIn('Gewicht', legume['scope']['denominator'])
        self.assertEqual(self.pages(legume), {42})
        rows = [f for f in self.req('a6-annex7b')['structured']['facts'] if '-seed-row-' in f['id']]
        self.assertEqual(len(rows), 30)
        self.assertEqual(self.fact('a6-seed-row-02')['value'], ['einjährig', 'zweijährig'])
        self.assertEqual(self.fact('a6-seed-row-30')['value'], ['zweijährig'])
        self.assertTrue(all(f['conditional'] and f['modality'] == 'definition' for f in rows))
        self.assertFalse(any(a.get('requirement_id') == 'req-ni-nau-2010-a6-annex7b' for a in self.assertions))

    def test_original_evidence_spans_and_machine_review(self):
        required = {rid for m in self.measures.values() for rid in m['requirement_ids']
                    if rid.startswith('req-ni-nau-2010-a')}
        for rid in required:
            req = self.requirements[rid]
            if 'input_sha256' in req.get('review', {}):
                self.assertEqual(req['review']['input_sha256'], hashlib.sha256(req['text'].encode()).hexdigest())
            for fact in req['structured']['facts']:
                ev = fact['evidence']
                self.assertEqual(req['text'][ev['source_span']['start']:ev['source_span']['end']], ev['quote'])
                for aid in ev['source_refs']:
                    annotation = self.annotations[aid]
                    self.assertEqual(annotation['doc'], 'doc-ni-nau-bau-2010-fassung-2010')
                    self.assertGreaterEqual(annotation['page'], 1)
                    self.assertLessEqual(annotation['page'], 49)
                    self.assertTrue(annotation['boxes'])
        for assertion in self.assertions:
            if any(m.startswith('ni-2007-nau-') for m in assertion['measure_ids']):
                self.assertEqual(assertion['context']['review']['human'], 'not_reviewed')


if __name__ == '__main__':
    unittest.main()
