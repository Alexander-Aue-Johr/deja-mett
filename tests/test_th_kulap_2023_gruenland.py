"""Grassland variants, thresholds and exceptions."""
import unittest
from th_kulap_2023_support import GrasslandData, AuditData, read


class GrasslandTests(GrasslandData, unittest.TestCase):
    @staticmethod
    def matches(facts, slope):
        for f in facts:
            if not any(k in f['id'] for k in ('hang-min', 'hang-max')):
                continue
            val = f['value']
            result = {'lt': slope < val, 'lte': slope <= val, 'gte': slope >= val, 'gt': slope > val}[f['operator']]
            if not result:
                return False
        return True


    def test_slope_stage_boundary_15_25_and_payments_are_exclusive(self):
        cases = {
            'm': ([(9, 22), (10, 23), (11, 24)], [325, 375, 400, 450, 500, 550]),
            'w': ([(9, 23), (10, 24), (11, 25)], [300, 350, 350, 400, 425, 475]),
            'h': ([(10, 25), (11, 26), (12, 27)], [400, 450, 475, 550, 575, 625]),
        }
        for fam, (stages, expected_amounts) in cases.items():
            pay = self.measures[fam]['payments']
            self.assertEqual([x['amount'] for x in pay], expected_amounts, fam)
            self.assertTrue(all(x['kind'] == 'alternative' and 'nicht additiv' in x['conditions'] for x in pay))
            for slope, expected_stage in [(0, 0), (14.9999, 0), (15, 1), (24.999, 1), (25, 2), (47, 2)]:
                eligible = [i for i, pair in enumerate(stages)
                            if self.matches(self.req(fam, pair[0])['structured']['facts'], slope)]
                self.assertEqual(eligible, [expected_stage], (fam, slope, eligible))
                for num in stages[expected_stage]:
                    self.assertTrue(self.matches(self.req(fam, num)['structured']['facts'], slope))


    def test_w_species_are_disjunction_not_four_concurrent_herds(self):
        f = self.fact('w', 12, 'weidetiere-alternativ')
        self.assertEqual(f['operator'], 'in')
        self.assertEqual(set(f['value']), {'Rinder', 'Pferde', 'Schafe', 'Ziegen'})
        self.assertEqual(self.fact('w', 12, 'nutzung-frequenz')['value'], 1)
        self.assertEqual(self.fact('w', 12, 'nutzung-frequenz')['scope']['time_basis'], 'je Kalenderjahr')


    def test_h_livestock_density_species_annual_usage_and_one_time_care(self):
        f = self.fact('h', 8, 'tierbesatz-min')
        self.assertEqual((f['operator'], f['value'], f['unit']), ('gte', 0.5, 'GVE/ha'))
        self.assertIn('H-Verpflichtungsfläche', f['scope']['denominator'])
        self.assertEqual(set(self.fact('h', 8, 'schafe-ziegen-alternativ')['value']), {'Schafe', 'Ziegen'})
        self.assertEqual(self.fact('h', 13, 'huete-frist')['value'], '08-30')
        self.assertEqual(self.fact('h', 14, 'zweitschnitt-ab')['value'], '07-01')
        self.assertEqual(self.fact('h', 23, 'nachpflege-einmal-laufzeit')['scope']['time_basis'],
                         'gesamter Verpflichtungszeitraum, nicht jährlich')


    def test_m_two_altitude_windows_and_schonflaeche_per_einzelflaeche(self):
        low = self.fact('m', 14, 'tiefland-altitude')
        high = self.fact('m', 14, 'mittelgebirge-altitude')
        self.assertEqual((low['operator'], low['value'], high['operator'], high['value']), ('lt', 400, 'gte', 400))
        self.assertEqual(self.fact('m', 14, 'tiefland-ruhe-ende')['value'], '06-10')
        self.assertEqual(self.fact('m', 14, 'mittelgebirge-ruhe-ende')['value'], '06-20')
        self.assertEqual(self.fact('m', 16, 'schonruhe-ende-tief')['value'], '07-10')
        self.assertEqual(self.fact('m', 16, 'schonruhe-ende-berg')['value'], '07-20')
        f = self.fact('m', 16, 'schonflaeche-anteil')
        self.assertEqual((f['operator'], f['value'], f['unit']), ('gte', 10, 'percent'))
        self.assertIn('Einzelfläche', f['scope']['denominator'])
        self.assertTrue(self.fact('m', 30, 'management-schon-20')['conditional'])
        self.assertTrue(self.fact('m', 30, 'management-schon-30')['conditional'])
        self.assertIn('ODER', self.fact('m', 30, 'management-schon-30')['scope']['applies_when'])


    def test_m_management_options_are_selected_not_a_fivefold_obligation(self):
        options = [self.fact('m', i, 'management-option-'+str(i)) for i in range(27, 32)]
        self.assertTrue(all(f['conditional'] and f['operator'] == 'permitted' for f in options))
        self.assertTrue(all('mindestens eine Option aus a–e, nicht alle fünf' in f['scope']['applies_when'] for f in options))


    def test_w_h_g_management_variants_conditional_on_selected_level(self):
        for fam, selector, choices, variants in (
            ('w', 26, (27, 28), 'W12/W22/W32'),
            ('h', 28, (29, 30), 'H12/H22/H32'),
            ('g', 24, (25, 26), 'G2'),
        ):
            self.assertEqual(self.fact(fam, selector, 'management-nur-zusatz')['scope']['applies_when'], variants)
            for num in choices:
                f = self.fact(fam, num, f'management-option-{num}')
                self.assertTrue(f['conditional'])
                self.assertIn(variants, f['scope']['applies_when'])


    def test_g_site_density_mowing_limit_and_strict_high_altitude(self):
        self.assertEqual(self.fact('g', 8, 'foerderobjekt-min')['value'], 5)
        f = self.fact('g', 12, 'besatzdichte-unter-und-ober')
        self.assertEqual((f['operator'], f['value'], f['max_value'], f['unit']), ('between', 0.1, 0.8, 'GVE/ha'))
        high = self.fact('g', 12, 'hoehenlage-sonderregel')
        self.assertEqual((high['operator'], high['value']), ('gt', 400))
        self.assertFalse(400 > high['value'])  # at exactly 400m the special >400m rule does NOT trigger
        self.assertTrue(400.01 > high['value'])
        f = self.fact('g', 13, 'mahd-anteil-max')
        self.assertEqual((f['operator'], f['value']), ('lte', 20))
        self.assertIn('Nettogrünlandfläche', f['scope']['denominator'])
        self.assertEqual((self.fact('g', 13, 'mahd-schnitte-max')['value'],
                          self.fact('g', 13, 'mahd-schnitte-max')['unit']), (2, 'event'))


    def test_be_requires_parent_m_or_w_or_h_and_identical_term_for_both_stages(self):
        be = self.measures['be']['payments'][0]
        self.assertEqual((be['kind'], be['amount'], be['unit']), ('supplement', 50, 'ha'))
        for rid, prefix in [(4, 'antrag'), (7, 'auszahlung')]:
            rules = self.req('be', rid)['structured']['rules']
            self.assertEqual(len(rules), 1)
            self.assertEqual(rules[0]['body']['op'], 'all')
            fact_ids = {x['fact_id'] for x in rules[0]['body']['args']}
            eligible = self.fact('be', rid, 'beantragte-grundmassnahme' if rid == 4 else 'bewilligte-grundmassnahme')
            term = self.fact('be', rid, 'gleiche-laufzeit-beantragt' if rid == 4 else 'gleiche-laufzeit-bewilligt')
            self.assertEqual(set(eligible['value']), {'M', 'W', 'H'})
            self.assertEqual((term['operator'], term['value']), ('eq', 'identisch'))
            self.assertEqual(fact_ids, {eligible['id'], term['id']})
            for parent in ('M', 'W', 'H'):
                self.assertTrue((parent in eligible['value']) and term['value'] == 'identisch')
            for other in ('B', 'K', 'ÖL1', 'F2'):
                self.assertFalse(other in eligible['value'])
        r = self.req('be', 5)['structured']['rules'][0]
        self.assertEqual(r['body']['op'], 'any')
        self.assertEqual(self.fact('be', 5, 'baumbestand-min')['value'], 30)
        self.assertEqual(self.fact('be', 5, 'ersteinrichtung-max-alter')['value'], 3)


    def test_k6_k8_alt_and_proof_are_not_independent_payments(self):
        self.assertEqual((self.fact('k', 9, 'k1-kennarten-min')['value'], self.fact('k', 9, 'k2-kennarten-min')['value']), (6, 8))
        self.assertIn('Liste A', self.fact('k', 9, 'k1-kennarten-min')['scope']['basis'])
        self.assertIn('Liste B', self.fact('k', 9, 'k2-kennarten-min')['scope']['basis'])
        self.assertEqual(self.fact('k', 6, 'kennarten-nachweis-frist')['value'], '07-15')
        self.assertEqual(set(self.fact('k', 8, 'nutzungsalternativen')['value']), {'Beweidung', 'Mahd', 'Mähweide'})
        self.assertEqual((self.fact('k', 5, 'mindestfoerderbetrag-k1-k2')['value'],
                          [p['amount'] for p in self.measures['k']['payments']]), (120, [60, 120]))
        self.assertTrue(all(p['kind'] == 'alternative' for p in self.measures['k']['payments']))


    def test_fact_quotes_match_requirement_text_and_reviews_have_reasons(self):
        topics = {row['id'] for row in read('vocabularies.json')['subject_model']['topics']}
        for r in self.requirements.values():
            if not r['id'].startswith('req-th-p02-'):continue
            self.assertTrue(r['review']['reason'])
            self.assertTrue(r['source_fidelity']['reason'])
            for f in r['structured']['facts']:
                span=f['evidence']['source_span']
                self.assertEqual(f['evidence']['quote'],r['text'][span['start']:span['end']])
                self.assertTrue(f['evidence']['source_refs'])
                self.assertIn(f['subject']['normalized']['topic'],
                              topics)


    def test_antrag_fertiliser_and_pesticide_prohibitions_have_narrow_unb_exception(self):
        for fam, n in (('m', 7), ('w', 7), ('h', 7), ('g', 9)):
            for action in ('fertilise', 'apply_pesticides'):
                f = self.fact(fam, n, 'unb-verzicht-'+action)
                self.assertEqual((f['operator'], f['modality']), ('prohibited', 'prohibition'))
            unb = self.fact(fam, n, 'duengung-psm-unb-ausnahme')
            self.assertTrue(unb['conditional'])
            self.assertEqual(unb['subject']['normalized']['action'], 'obtain_approval')


    def test_m_rest_prohibits_grazing_but_w_h_g_allow_it(self):
        f = self.fact('m', 13, 'bewirtschaftungsruhe-verbot-weide')
        self.assertEqual((f['operator'], f['modality']), ('prohibited', 'prohibition'))
        for fam, n in (('w', 14), ('h', 15), ('g', 14)):
            permitted = self.fact(fam, n, 'ruhe-weide-erlaubt')
            self.assertEqual((permitted['operator'], permitted['modality']), ('permitted', 'permission'))
            banned = self.fact(fam, n, 'ruhe-mahd-verbot')
            self.assertEqual((banned['operator'], banned['modality']), ('prohibited', 'prohibition'))


    def test_neophyte_and_resowing_exceptions_require_both_authority_steps(self):
        for fam, n in (('m', 15), ('m', 17), ('w', 15), ('h', 16), ('g', 15),
                       ('m', 20), ('w', 21), ('h', 22), ('g', 21)):
            rules = self.req(fam, n)['structured']['rules']
            rules = [r for r in rules if 'neophyten-bedingungen' in r['id'] or 'nachsaat-bedingungen' in r['id']]
            self.assertEqual(len(rules), 1)
            self.assertEqual(rules[0]['body']['op'], 'all')
            involved = {x['fact_id'] for x in rules[0]['body']['args']}
            facts = {f['id']:f for f in self.req(fam,n)['structured']['facts']}
            self.assertEqual({facts[i]['subject']['normalized']['action'] for i in involved},
                             {'obtain_approval', 'report'})
            self.assertTrue(all(facts[i]['conditional'] for i in involved))


    def test_g_parasite_management_and_h_penning_do_not_become_general_permission(self):
        self.assertEqual((self.fact('g', 16, 'parasiten-prophylaxe-verbot')['operator'],
                          self.fact('g', 16, 'parasiten-einzeltier-diagnose')['conditional']),
                         ('prohibited', True))
        self.assertEqual(self.fact('h', 18, 'pferchen-verbot')['operator'], 'prohibited')
        self.assertTrue(self.fact('h', 19, 'ausnahme-unb')['conditional'])
        self.assertTrue(self.fact('h', 19, 'ausnahme-anzeige')['conditional'])


    def test_k1_animal_priority_is_not_a_payment_or_eligibility_threshold(self):
        for n, value in ((15, 20), (16, 10), (17, 20)):
            r=self.req('k', n)
            self.assertEqual(r['kind'], 'selection')
            f=self.fact('k', n, 'prioritaet-tierzahl-'+str(n))
            self.assertEqual(f['value'], value)
            self.assertIn('keine Fördervoraussetzung', f['scope']['applies_to'])


    def test_be_new_establishment_mechanical_care_own_or_contractor(self):
        f1=self.fact('be',6,'be-eigene-technik')
        f2=self.fact('be',6,'be-dienstleister')
        r=self.req('be',6)['structured']['rules']
        self.assertEqual(len(r),1)
        self.assertEqual(r[0]['body']['op'],'any')
        self.assertEqual({x['fact_id'] for x in r[0]['body']['args']},{f1['id'],f2['id']})
        self.assertTrue(f1['conditional'] and f2['conditional'])




class UNBScopeTests(AuditData, unittest.TestCase):
    def test_grazing_consultation_depends_on_actual_permitted_grazing_and_k2(self):
        requirement_id = 'req-th-unb-beweidung-2023'
        requirement = self.reqs[requirement_id]
        expected = {'ST', 'U', 'W', 'H', 'G', 'M', 'BE', 'K'}
        actual = {code for code, measure in self.measures.items()
                  if requirement_id in measure['requirement_ids']}
        self.assertEqual(actual, expected)
        fact = requirement['structured']['facts'][0]
        self.assertTrue(fact['conditional'])
        self.assertEqual(set(fact['applies_to']['measure_ids']),
                         {self.measures[code]['id'] for code in expected})
        self.assertIn('K2, nicht K1', fact['scope']['applies_when'])
        self.assertIn('zulässige Beweidung', fact['scope']['applies_when'])
        self.assertIn('gewählten M-/W-/H-Grundmaßnahme', fact['scope']['interpretation'])
        self.assertIn('Schonflächenbeweidung', fact['scope']['interpretation'])
        self.assertIn('kein', fact['scope']['interpretation'].lower())

    def test_agreed_parameter_changes_only_take_effect_in_the_following_year(self):
        requirement_id = 'req-th-leistungsparameter-aenderung-2023'
        requirement = self.reqs[requirement_id]
        expected = {'B', 'RA', 'ST', 'U', 'M', 'W', 'H', 'BE', 'G', 'S'}
        actual = {code for code, measure in self.measures.items()
                  if requirement_id in measure['requirement_ids']}
        self.assertEqual(actual, expected)
        fact = requirement['structured']['facts'][0]
        self.assertEqual((fact['operator'], fact['modality']), ('permitted', 'permission'))
        self.assertTrue(fact['conditional'])
        self.assertEqual(set(fact['applies_to']['measure_ids']),
                         {self.measures[code]['id'] for code in expected})
        self.assertIn('tatsächlich vereinbarte Leistungsparameter', fact['scope']['applies_when'])
        self.assertIn('vorgegebenen Regelungsoptionen', fact['scope']['applies_when'])
        self.assertIn('nächsten Verpflichtungsjahr', fact['scope']['interpretation'])


class DocumentationScopeTests(AuditData, unittest.TestCase):
    def test_annex12_details_reach_grassland_requirements_without_animal_duties(self):
        for requirement_id in ['req-th-dokumentation-u-gruenland-2023',
                               'req-th-dokumentation-u-weidecodes-2023']:
            with self.subTest(requirement_id=requirement_id):
                actual = {code for code, measure in self.measures.items()
                          if requirement_id in measure['requirement_ids']}
                self.assertEqual(actual, {'U', 'M', 'W', 'H', 'G', 'K', 'BE'})
                assignments = [a for a in self.assignments
                               if a['requirement_id'] == requirement_id]
                self.assertEqual(len(assignments), 1)
                self.assertEqual(assignments[0]['scope'], 'common')
                self.assertIn('Grundmaßnahme', assignments[0]['reason'])
        codes = self.reqs['req-th-dokumentation-u-weidecodes-2023']['structured']['facts']
        self.assertTrue(all(fact['modality'] == 'definition' for fact in codes))
        self.assertEqual(len(codes[0]['value']), 5)
        self.assertEqual(len(codes[1]['value']), 9)
        self.assertIn('FOHLEN: Pferde und Esel bis 6 Monate', codes[1]['value'])
        self.assertIn('PFERD: Pferde und Esel über 6 Monate', codes[1]['value'])


class LivestockConversionTests(AuditData, unittest.TestCase):
    def test_h_conversion_uses_anlage6_and_not_k1(self):
        rid=self.request('h-gve-schaf-ziege-anlage6')
        self.assertIn(rid,self.measures['H']['requirement_ids'])
        self.assertNotIn(rid,self.measures['K']['requirement_ids'])
        fact=self.reqs[rid]['structured']['facts'][0]
        self.assertEqual((fact['value'],fact['unit']),(.15,'gv/head'))


class SpeciesAndDefinitionTests(AuditData, unittest.TestCase):
    def test_k2_landscape_alternative_is_not_an_unconditional_location_requirement(self):
        requirement = self.reqs['req-th-p02-k-04-2023']
        fact = next(f for f in requirement['structured']['facts']
                    if f['id'] == 'fact-th-p02-k-k2-kulisse-forderung-2023')
        self.assertEqual((fact['kind'], fact['operator'], fact['modality']),
                         ('category', 'in', 'condition'))
        self.assertEqual(len(fact['value']), 2)
        self.assertIn('Kulissenbezug bei Antragstellung und', fact['value'][0])
        self.assertEqual(fact['value'][1],
                         'Bestätigung der Förderwürdigkeit der Fläche durch die UNB')
        self.assertIn('oder Bestätigung', fact['evidence']['quote'])
        self.assertEqual(fact['scope']['applies_when'], 'K2, nicht K1')
        payment = next(p for p in self.measures['K']['payments'] if p['id'] == 'pay-th-p02-k2-2023')
        self.assertNotIn('innerhalb der nachgewiesenen Kulisse', payment['conditions'])
        self.assertIn('oder UNB-Bestätigung', payment['conditions'])

    def test_kennarten_lists_preserve_numbered_groups_and_variant_membership(self):
        requirement_id = self.request('kennartenkatalog-anlage8')
        self.assertIn(requirement_id, self.measures['K']['requirement_ids'])
        facts = self.reqs[requirement_id]['structured']['facts']
        lists = {fact['scope']['variant']: fact for fact in facts}
        self.assertEqual(set(lists), {'K1', 'K2'})
        self.assertEqual(len(lists['K1']['value']), 30)
        self.assertEqual(len(lists['K2']['value']), 42)
        row_numbers = {
            variant: {int(value.split('.', 1)[0]) for value in fact['value']}
            for variant, fact in lists.items()
        }
        self.assertEqual(row_numbers['K2'], set(range(1, 43)))
        self.assertEqual(row_numbers['K2'] - row_numbers['K1'],
                         {3, 6, 13, 15, 17, 20, 22, 28, 30, 31, 34, 41})
        for fact in facts:
            self.assertEqual(fact['modality'], 'definition')
            self.assertFalse(any('Standorten' in name for name in fact['value']))
            self.assertIn('10. Thymian-Arten — Thymus spec.', fact['value'])
            self.assertIn('33. Zaun- und Vogel-Wicke — Vicia sepium, V. cracca', fact['value'])
            clover = [name for name in fact['value'] if name.startswith('5.')]
            self.assertEqual(len(clover), 1)
            self.assertIn('Trifolium campestre', clover[0])

    def test_grassland_definitions_keep_strict_thresholds_and_limited_scope(self):
        cases = [
            ('intensive-portionsweide', [(1, 'day')], {'W', 'H'}),
            ('schonflaeche', [(50, '%')], {'M'}),
            ('splitterflaeche', [(2, 'ha'), (5, 'ha')], {'M'}),
        ]
        for name, expected, families in cases:
            with self.subTest(definition=name):
                requirement_id = self.request('definition-' + name + '-anlage9')
                requirement = self.reqs[requirement_id]
                actual_families = {code for code, measure in self.measures.items()
                                   if requirement_id in measure['requirement_ids']}
                self.assertEqual(actual_families, families)
                facts = requirement['structured']['facts']
                self.assertEqual([(f['value'], f['unit']) for f in facts], expected)
                self.assertTrue(all(f['operator'] == 'lt' for f in facts))
                self.assertTrue(all(f['modality'] == 'definition' for f in facts))
        split = self.reqs[self.request('definition-splitterflaeche-anlage9')]['structured']['facts']
        self.assertEqual([fact['scope']['management'] for fact in split], ['Mahd', 'Weide'])
        self.assertTrue(all('isolierter Lage' in f['scope']['condition'] for f in split))


if __name__ == '__main__':
    unittest.main()
