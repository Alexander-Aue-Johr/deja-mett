"""Arable and special-procedure regressions."""
import unittest
from th_kulap_2023_arable_support import ArableData, normalized
from th_kulap_2023_support import AuditData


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

    def test_hamster_sections_have_complete_nonduplicated_documentation(self):
        for family, point in [('f1', '5.'), ('f2', '9.'), ('f3', '6.')]:
            with self.subTest(family=family):
                requirement_id = f'req-th-p01-{family}-dokumentation-2023'
                self.assertIn(requirement_id, self.measures[family]['requirement_ids'])
                requirement = self.requirements[requirement_id]
                self.assertTrue(requirement['text'].startswith(point + ' Dokumentation'))
                self.assertIn('Freigabe zum Zweck', requirement['text'])
                self.assertNotIn('Fachliche Auswahlkriterien', requirement['text'])
                self.assertEqual(
                    sum('Dokumentation von Art und Datum' in row['text']
                        for row in self.requirements.values()
                        if row['id'].startswith(f'req-th-p01-{family}-')),
                    1,
                )
                for source_id in requirement['source_refs']:
                    self.assertIn('Dokumentation', self.annotations[source_id]['quote'])

    def test_f1_slurry_and_f3_rest_ids_cite_the_named_obligations(self):
        slurry = self.requirements['req-th-p01-f1-guelle-2023']
        self.assertEqual(slurry['text'], '4. Verzicht auf die Ausbringung von Gülle und Jauche.')
        self.assertEqual(slurry['structured']['facts'][0]['operator'], 'prohibited')
        stubble = self.requirements['req-th-p01-f1-stoppelruhe-2023']['text']
        self.assertIn('Alternativ ist die Schwad-', stubble)
        self.assertNotIn('Gülle', stubble)
        rest = self.requirements['req-th-p01-f3-bewirtschaftungsruhe-2023']
        self.assertTrue(rest['text'].startswith('5. Bewirtschaftungsruhe'))
        window = self.assert_fact('f3-ruhefenster', 'between', '04-21', 'month_day', 23,
                                  maximum='01-31')
        self.assertTrue(window['temporal']['wraps_year'])
        self.assertEqual(window['temporal']['recurrence'], 'year')
        renewal = self.requirements['req-th-p01-f3-wechselhalbe-2023']['text']
        self.assertTrue(renewal.startswith('4. Im Verp'))
        self.assertNotIn('Bewirtschaftungsruhe', renewal)

    def test_main_crop_context_reaches_part_two_without_globalising_its_dates(self):
        requirement_id = 'req-th-kultur-hauptfruchtstellung-2023'
        for family in ['f1', 'f2', 'f3']:
            self.assertIn(requirement_id, self.measures[family]['requirement_ids'])
        requirement = self.requirements[requirement_id]
        self.assertIn('Maßnahmen des Teils 2', requirement['text'])
        self.assertIn('1. Juni bis 15. Juli', requirement['text'])
        self.assertFalse(requirement['structured']['facts'])



class ArableDefinitionAndScopeTests(AuditData, unittest.TestCase):
    def test_part_two_conservation_confirmation_stays_a_narrow_source_context(self):
        requirement_id = self.request('unb-naturschutzkonzept-teil2')
        requirement = self.reqs[requirement_id]
        families = {code for code, measure in self.measures.items()
                    if requirement_id in measure['requirement_ids']}
        self.assertEqual(families, {'F1', 'F2', 'F3', 'S'})
        self.assertIn('Konzeptes oder einer entsprechenden Fachplanung', requirement['text'])
        self.assertIn('GAK-Rahmenplans', requirement['text'])
        self.assertFalse(requirement['structured']['facts'])
        self.assertEqual(requirement['review']['status'], 'reviewed_context')
        self.assertTrue(requirement['text'].startswith('Des Weiteren'))
        self.assertFalse(self.reqs['req-th-unb-beweidung-2023']['text'].endswith(' Des'))

    def test_exception_procedure_has_necessary_conditions_without_automatic_permission(self):
        requirement = self.reqs['req-th-ausnahmeverfahren-2023']
        facts = {fact['id']: fact for fact in requirement['structured']['facts']}
        rule = requirement['structured']['rules'][0]
        permission = 'fact-th-ausnahme-durchfuehrung-2023'
        self.assertEqual(rule['condition'], {'op': 'fact', 'fact_id': permission})
        self.assertEqual(rule['implication'], 'necessary_condition')
        self.assertEqual(rule['evaluation'], 'requires_context')
        self.assertEqual(rule['then']['op'], 'all')
        self.assertEqual({term['fact_id'] for term in rule['then']['args']}, {
            'fact-th-ausnahme-anlage2-tatbestand-2023',
            'fact-th-ausnahme-portia-2023',
            'fact-th-ausnahme-unb-genehmigung-2023',
            'fact-th-ausnahme-anzeige-eingegangen-2023',
            'fact-th-ausnahme-zehn-tage-2023',
        })
        waiting = facts['fact-th-ausnahme-zehn-tage-2023']
        self.assertEqual((waiting['operator'], waiting['value'], waiting['unit']),
                         ('gte', 10, 'day'))
        self.assertIn('Eingang', waiting['evidence']['quote'])
        self.assertIn('Anzeige', waiting['evidence']['quote'])
        for fact in facts.values():
            self.assertTrue(fact['conditional'])
            self.assertIn('genau die betreffende Maßnahme', fact['scope']['applies_when'])

    def test_common_area_constancy_keeps_ra_and_f1_authority_exceptions(self):
        requirement_id = 'req-th-flaechenkonstanz-b-u-2023'
        requirement = self.reqs[requirement_id]
        facts = {fact['id']: fact for fact in requirement['structured']['facts']}
        prohibition = facts['fact-th-b-u-flaechenkonstanz-2023']
        self.assertEqual(prohibition['operator'], 'prohibited')
        self.assertEqual(prohibition['exception_status'], 'documented')
        self.assertTrue(prohibition['conditional'])
        self.assertEqual(len(prohibition['exceptions']), 2)
        rule = requirement['structured']['rules'][0]
        self.assertEqual(rule['kind'], 'unless')
        self.assertEqual(rule['body']['fact_id'], prohibition['id'])
        self.assertEqual(rule['exception']['op'], 'any')
        expected = {f'fact-th-{code}-flaechenwechsel-unb-ausnahme-2023' for code in ['ra', 'f1']}
        self.assertEqual({term['fact_id'] for term in rule['exception']['args']}, expected)
        for code in ['RA', 'F1']:
            fact = facts[f'fact-th-{code.lower()}-flaechenwechsel-unb-ausnahme-2023']
            self.assertEqual(fact['applies_to']['measure_ids'], [self.measures[code]['id']])
            self.assertEqual(fact['modality'], 'condition')
            self.assertIn('UNB', fact['evidence']['quote'])
        for code in ['SG', 'E2', 'ÖL1', 'ÖL2']:
            self.assertNotIn(requirement_id, self.measures[code]['requirement_ids'])

    def test_annex12_uncertain_links_do_not_create_unqualified_obligations(self):
        requirement_id = 'req-th-dokumentation-acker-2023'
        assignments = [row for row in self.assignments
                       if row['requirement_id'] == requirement_id]
        self.assertEqual(len(assignments), 2)
        unresolved = next(row for row in assignments if row['scope'] == 'unresolved')
        common = next(row for row in assignments if row['scope'] == 'common')
        expected_unresolved = {self.measures[code]['id'] for code in ['E1', 'E2', 'ÖL1', 'ÖL2']}
        expected_obligated = {self.measures[code]['id']
                              for code in ['B', 'RA', 'ST', 'SG', 'R', 'U', 'F1', 'F2', 'F3']}
        self.assertEqual(set(unresolved['measure_ids']), expected_unresolved)
        self.assertEqual(set(common['measure_ids']), expected_obligated)
        for fact in self.reqs[requirement_id]['structured']['facts']:
            self.assertEqual(fact['modality'], 'obligation')
            self.assertEqual(set(fact['applies_to']['measure_ids']), expected_obligated)
            self.assertFalse(expected_unresolved.intersection(fact['applies_to']['measure_ids']))

    def test_maize_definition_is_a_strict_option_boundary_not_a_general_duty(self):
        requirement_id = self.request('definition-maiseng-breitsaat-anlage9')
        requirement = self.reqs[requirement_id]
        fact = requirement['structured']['facts'][0]
        self.assertEqual((fact['operator'], fact['value'], fact['unit']), ('lt', 45, 'cm'))
        self.assertEqual(fact['modality'], 'definition')
        self.assertEqual(fact['scope']['variant'], 'Maisengsaat')
        self.assertIn('nicht in Reihen', fact['scope']['interpretation'])
        self.assertEqual({code for code, measure in self.measures.items()
                          if requirement_id in measure['requirement_ids']}, {'E1', 'E2'})


if __name__ == '__main__':
    unittest.main()
