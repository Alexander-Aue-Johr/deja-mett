"""Source-derived counterexamples for MV DGL rule alternatives and exceptions.

The source is the 14 December 2023 directive: 6.2.4.6/6.2.5 (PDF p. 8),
6.3.12 (p. 10), 6.5.2 (p. 11), 6.6 (p. 12), and 7.1.3 (p. 19).
These tests validate the stored rule AST, not an individual eligibility decision.
"""
import json
import os
from pathlib import Path
import unittest

ROOT = Path(os.environ.get('DEJAMETT_TEST_ROOT', Path(__file__).resolve().parents[1]))
REQUIREMENTS_FILE = Path(os.environ.get('MV_DGL_REQUIREMENTS_FILE', ROOT / 'data/requirements.json'))
REQUIREMENTS = {r['id']: r for r in json.loads(REQUIREMENTS_FILE.read_text(encoding='utf-8'))}


def requirement(tag):
    return REQUIREMENTS[f'req-mv-dgl-{tag}-2026']


def fact(row, name):
    return next(f for f in row['structured']['facts'] if f['subject']['id'] == name)


def values(row, **assignments):
    return {fact(row, name)['id']: value for name, value in assignments.items()}


def expression_holds(node, assignment):
    if node['op'] == 'fact':
        return assignment.get(node['fact_id'], False)
    if node['op'] == 'not':
        return not expression_holds(node['arg'], assignment)
    outcomes = [expression_holds(child, assignment) for child in node['args']]
    return all(outcomes) if node['op'] == 'all' else any(outcomes)


def rule_holds(rule, assignment):
    kind = rule['kind']
    if kind == 'if':
        return not expression_holds(rule['condition'], assignment) or expression_holds(rule['then'], assignment)
    if kind == 'unless':
        return expression_holds(rule['exception'], assignment) or expression_holds(rule['body'], assignment)
    if kind == 'require':
        return expression_holds(rule['body'], assignment)
    return expression_holds({'op': kind, 'args': rule['args']}, assignment)


def all_rules_hold(row, assignment):
    return all(rule_holds(rule, assignment) for rule in row['structured']['rules'])


class MVDGLRuleReview(unittest.TestCase):
    def test_approved_lower_density_is_not_reimposed_by_parallel_if(self):
        for tag in ['6-3-12', '6-6-inherits-6-3-12']:
            row = requirement(tag)
            case = {'selected': True, 'minimum': False, 'lower-approved-for-minimum': True}
            if 'inherits' in tag:
                case['inherited-branch'] = True
            self.assertTrue(all_rules_hold(row, values(row, **case)), tag)
            case['lower-approved-for-minimum'] = False
            self.assertFalse(all_rules_hold(row, values(row, **case)), tag)
            case['selected'] = False
            self.assertTrue(all_rules_hold(row, values(row, **case)), tag)
            if 'inherits' in tag:
                case.update({'selected': True, 'inherited-branch': False})
                self.assertTrue(all_rules_hold(row, values(row, **case)), tag)

    def test_care_exception_only_relaxes_the_applicable_prohibition(self):
        row = requirement('6-2-4-6')
        case = {'care-window': True, 'care': False, 'care-exception-for-care': True}
        self.assertTrue(all_rules_hold(row, values(row, **case)))
        case['care-exception-for-care'] = False
        self.assertFalse(all_rules_hold(row, values(row, **case)))
        case['care-window'] = False
        self.assertTrue(all_rules_hold(row, values(row, **case)))

    def test_either_first_mowing_exception_suffices(self):
        for tag in ['6-5-2', '6-6-inherits-6-5-2']:
            row = requirement(tag)
            for fence, late in [(True, False), (False, True), (True, True), (False, False)]:
                case = {'mowing-use': True, 'mow-start': True, 'first-mow-end': False,
                        'fence-clear-for-first-mow-end': fence,
                        'later-approved-for-first-mow-end': late}
                if 'inherits' in tag:
                    case['inherited-branch'] = True
                self.assertEqual(all_rules_hold(row, values(row, **case)), fence or late, (tag, fence, late))

    def test_july_first_is_attached_to_whole_area_recognition(self):
        row = requirement('6-2-5')
        rule = next(r for r in row['structured']['rules'] if r['id'].endswith('-single-cut'))
        self.assertEqual(rule.get('implication'), 'necessary_condition')
        case = {'single-cut': True, 'single-cut-date': False, 'whole-area-refuge-recognition': False}
        self.assertTrue(rule_holds(rule, values(row, **case)))
        case['whole-area-refuge-recognition'] = True
        self.assertFalse(rule_holds(rule, values(row, **case)))
        case['single-cut-date'] = True
        self.assertTrue(rule_holds(rule, values(row, **case)))
        case['single-cut'] = False
        self.assertFalse(rule_holds(rule, values(row, **case)))
        self.assertEqual(fact(row, 'single-cut-date')['modality'], 'condition')

    def test_same_parcel_uses_exactly_one_foundation(self):
        for tag, a, b in [
            ('6-6-1', 'branch-6-3', 'branch-6-5'),
            ('salz-variante-antrag', 'choice-6-3-12', 'choice-6-3-14'),
            ('6-6-inherits-salz-variante-antrag', 'choice-6-3-12', 'choice-6-3-14'),
        ]:
            row = requirement(tag)
            for x, y in [(True, False), (False, True), (True, True), (False, False)]:
                case = {a: x, b: y}
                if 'inherits' in tag:
                    case['inherited-branch'] = True
                self.assertEqual(all_rules_hold(row, values(row, **case)), x != y, (tag, x, y))
            self.assertEqual(fact(row, a)['scope']['area_basis'], 'land_use_parcel')
            if 'inherits' in tag:
                case = {a: False, b: False, 'inherited-branch': False}
                self.assertTrue(all_rules_hold(row, values(row, **case)))

    def test_real_date_agreement_does_not_cancel_additional_mowing_or_removal(self):
        row = requirement('6-6-inherits-6-3-14')
        case = {'inherited-branch': True, 'selected': True, 'range': True,
                'additional-mow': True, 'mow-date': False, 'remove-days': True,
                'agreed-use-date-deviation': True}
        self.assertTrue(all_rules_hold(row, values(row, **case)))
        case['agreed-use-date-deviation'] = False
        self.assertFalse(all_rules_hold(row, values(row, **case)))
        case['agreed-use-date-deviation'] = True
        for still_required in ['range', 'additional-mow', 'remove-days']:
            altered = {**case, still_required: False}
            self.assertFalse(all_rules_hold(row, values(row, **altered)), still_required)

    def test_date_exceptions_do_not_make_optional_mowing_compulsory(self):
        for tag, name in [
            ('6-6-inherits-6-3-1', 'aftermow-start'),
            ('6-6-inherits-6-3-8', 'continuous-period'),
            ('6-6-inherits-6-5-4', 'strict-start'),
        ]:
            row = requirement(tag)
            f = fact(row, name)
            self.assertTrue(any(fact(row, 'agreed-use-date-deviation')['id'] in e.get('condition_fact_ids', [])
                                for e in f['exceptions']), tag)
            # These requirements had no AST obligation path. Attaching an exception
            # must not introduce one that now forces an optional mowing event.
            self.assertEqual(row['structured']['rules'], [], tag)
        for tag in ['6-5-2', '6-6-inherits-6-5-2']:
            row = requirement(tag)
            case = {'mowing-use': False, 'mow-start': False, 'first-mow-end': False}
            if 'inherits' in tag:
                case['inherited-branch'] = True
            self.assertTrue(all_rules_hold(row, values(row, **case)), tag)
            case['mowing-use'] = True
            self.assertFalse(all_rules_hold(row, values(row, **case)), tag)
            if 'inherits' in tag:
                case['agreed-use-date-deviation'] = True
                self.assertTrue(all_rules_hold(row, values(row, **case)), tag)
        row = requirement('6-6-inherits-6-3-14')
        case = {'inherited-branch': True, 'selected': False, 'mow-date': False,
                'agreed-use-date-deviation': False}
        self.assertTrue(all_rules_hold(row, values(row, **case)))


if __name__ == '__main__':
    unittest.main()
