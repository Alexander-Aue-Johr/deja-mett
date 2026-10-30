"""MV DGL payment boundaries checked against the directive of 14 December 2023.

These tests inspect the stored source rules. They are not a funding calculator.
"""
from itertools import product
import json
import os
from pathlib import Path
import unittest


ROOT = Path(os.environ.get('DEJAMETT_TEST_ROOT', Path(__file__).resolve().parents[1]))


def load_json(relative):
    return json.loads((ROOT / relative).read_text(encoding='utf-8'))


def evaluate(expression, values):
    """Evaluate a rule premise with supplied, independently established facts."""
    operation = expression['op']
    if operation == 'fact':
        return values[expression['fact_id']]
    if operation == 'not':
        return not evaluate(expression['arg'], values)
    if operation == 'all':
        return all(evaluate(child, values) for child in expression['args'])
    if operation == 'any':
        return any(evaluate(child, values) for child in expression['args'])
    raise AssertionError(operation)


class MVDGLPaymentReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.requirements = {
            row['id']: row
            for row in load_json('data/requirements.json')
            if row['id'].startswith('req-mv-dgl-')
        }

    def requirement(self, suffix):
        return self.requirements['req-mv-dgl-' + suffix + '-2026']

    def test_deduction_triggers_respect_both_exceptions(self):
        """Nr. 5.3–5.5, PDF pp. 5–6: zero or one 30-EUR deduction per case."""
        requirement = self.requirement('abzuege')
        rules = {row['id']: row for row in requirement['structured']['rules']}
        organic_rule = rules['rule-mv-dgl-abzuege-2026-organic-reduction']
        protected_rule = rules['rule-mv-dgl-abzuege-2026-protected-reduction']
        prefix = 'fact-mv-dgl-abzuege-2026-'
        for organic, protected, natura in product([False, True], repeat=3):
            # Natura removes the qualified protection-area deduction. It does
            # not itself remove the separate organic-farming deduction.
            protection_deduction_applies = protected and not natura
            values = {
                prefix + 'organic': organic,
                prefix + 'protected': protected,
                prefix + 'natura2000-for-protected-deduction': protected and natura,
                prefix + 'no-double-deduction-for-organic-deduction': (
                    organic and protection_deduction_applies
                ),
            }
            with self.subTest(organic=organic, protected=protected, natura=natura):
                actual = (
                    evaluate(organic_rule['condition'], values),
                    evaluate(protected_rule['condition'], values),
                )
                expected = (
                    organic and not protection_deduction_applies,
                    protection_deduction_applies,
                )
                self.assertEqual(actual, expected)
                self.assertLessEqual(sum(actual), 1)
                consequences = {
                    **values,
                    prefix + 'organic-deduction': expected[0],
                    prefix + 'protected-deduction': expected[1],
                }
                # The parallel exception rules must also permit the deduction
                # to be absent when its participation/area trigger is absent.
                for rule in rules.values():
                    if rule['kind'] == 'unless':
                        self.assertTrue(
                            evaluate(rule['exception'], consequences)
                            or evaluate(rule['body'], consequences)
                        )

    def test_bagatelle_is_strict_and_refers_to_the_annual_application(self):
        """Nr. 5.10, PDF p. 6: 250 EUR is not below the rejection boundary."""
        requirement = self.requirement('bagatelle')
        threshold = next(
            fact for fact in requirement['structured']['facts']
            if fact['subject']['id'] == 'threshold'
        )
        self.assertEqual((threshold['operator'], threshold['value'], threshold['unit']),
                         ('lt', 250, 'EUR/year'))
        for annual_amount, rejected in [(249.99, True), (250, False), (250.01, False)]:
            with self.subTest(annual_amount=annual_amount):
                self.assertEqual(annual_amount < threshold['value'], rejected)
        self.assertIn('Antrag', requirement['text'])

    def test_payment_document_deadline_is_january_in_the_following_year(self):
        """Nr. 7.3.5, PDF p. 20; the cross-program March date is not DGL."""
        requirement = self.requirement('zahlungsnachweise')
        facts = {fact['subject']['id']: fact for fact in requirement['structured']['facts']}
        deadline = facts['deadline']
        self.assertEqual((deadline['operator'], deadline['value']), ('lte', '01-31'))
        self.assertEqual(deadline['scope']['time_basis'], 'Folgejahr des Verpflichtungsjahres')
        self.assertTrue(facts['grazing-diary']['conditional'])
        self.assertTrue(facts['predator-proof']['conditional'])
        self.assertIn('Vor-Ort-Kontrolle', facts['measure-diary']['scope']['applies_when'])
        self.assertIn('oder', facts['measure-diary']['scope']['applies_when'])

    def test_extension_requires_area_limit_and_remaining_term(self):
        """Nr. 6.16.1, PDF p. 16: both extension prerequisites are necessary."""
        requirement = self.requirement('erweiterung')
        rule = next(row for row in requirement['structured']['rules']
                    if row['id'].endswith('-extension'))
        self.assertEqual(rule['then']['op'], 'all')
        facts = {fact['subject']['id']: fact for fact in requirement['structured']['facts']}
        self.assertEqual((facts['limit']['operator'], facts['limit']['value']), ('lte', 20))
        self.assertEqual((facts['remaining']['operator'], facts['remaining']['value']), ('gte', 2))
        for growth, years, satisfies in [(20, 2, True), (20.01, 2, False), (20, 1.99, False)]:
            values = {
                facts['limit']['id']: growth <= facts['limit']['value'],
                facts['remaining']['id']: years >= facts['remaining']['value'],
            }
            with self.subTest(growth=growth, years=years):
                self.assertEqual(evaluate(rule['then'], values), satisfies)


if __name__ == '__main__':
    unittest.main()
