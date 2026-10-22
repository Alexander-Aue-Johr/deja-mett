"""NiB-AUM 2021 general-rule regressions grounded in physical pages 6–21.

Reads canonical project data by default. DEJA_METT_COMMON_FRAGMENT enables the
same tests on the private staging fragment before integration. The assertions
exercise boundary values, counterexamples, paragraph-specific consequences and
the effective scope of individual facts, rather than counting generated rows.
"""
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get('DEJA_METT_PROJECT_ROOT', Path(__file__).resolve().parents[1]))
DOC = 'doc-ni-nib-aum-2014-fassung-2021'
PREFIX = 'req-ni-nib-2021-common-'
CODES = {
    'BV1', 'BV2', 'BV3', 'AL1', 'AL2', 'AL2.1', 'AL2.2', 'AL3', 'AL4', 'AL5',
    'BS1', 'BS1.1', 'BS1.2', 'BS2', 'BS3', 'BS4', 'BS5', 'BS6',
    'BS7', 'BS7.1', 'BS7.2', 'BS8', 'BS9',
    'GL1', 'GL1.1', 'GL1.2', 'GL2', 'GL2.1', 'GL2.2',
    'GL3', 'GL3.1', 'GL3.2', 'GL4', 'GL5', 'GL5.1', 'GL5.2', 'GL5.3',
    'BB1', 'BB2', 'NG1', 'NG2', 'NG3', 'NG4',
}


def mid(code):
    return 'ni-2014-nib-aum-' + code.lower().replace('.', '-') + '-2021'


def evaluate(node, true_facts):
    if node['op'] == 'fact':
        return node['fact_id'] in true_facts
    if node['op'] == 'not':
        return not evaluate(node['arg'], true_facts)
    values = [evaluate(child, true_facts) for child in node['args']]
    return all(values) if node['op'] == 'all' else any(values)


def holds(rule, true_facts):
    if rule['kind'] == 'if':
        return not evaluate(rule['condition'], true_facts) or evaluate(rule['then'], true_facts)
    if rule['kind'] == 'unless':
        return evaluate(rule['exception'], true_facts) or evaluate(rule['body'], true_facts)
    return evaluate(rule['body'], true_facts)


def leaves(node):
    if not isinstance(node, dict):
        return set()
    if node.get('op') == 'fact':
        return {node['fact_id']}
    return set().union(*(leaves(child) for child in node.get('args', [])), leaves(node.get('arg')))


class NiBNib2021Common(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.codes = {mid(c): c for c in CODES}
        fragment_path = os.environ.get('DEJA_METT_COMMON_FRAGMENT')
        if fragment_path:
            fragment = json.loads(Path(fragment_path).read_text(encoding='utf-8'))
            cls.requirements = {r['id']: r for r in fragment['requirements']}
            cls.annotations = {a['id']: a for a in fragment['annotations']}
            cls.assignments = fragment['assignments']
            cls.payments = [(cls.codes[row['measure_id']], row['payment'])
                            for row in fragment['payment_additions']]
        else:
            read = lambda name: json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))
            cls.requirements = {r['id']: r for r in read('requirements.json')}
            cls.annotations = {a['id']: a for a in read('annotations.json')}
            cls.assignments = read('requirement_applicability.json')['assignments']
            cls.payments = [(code, p) for code in CODES
                            for p in read('measures/' + mid(code) + '.json')['payments']
                            if p['id'].endswith('-oevf-deduction')]

    def req(self, slug):
        return self.requirements[PREFIX + slug]

    def fact(self, slug, key):
        return next(f for f in self.req(slug)['structured']['facts'] if f['subject']['id'] == key)

    def facts(self, slug, *keys):
        return {self.fact(slug, key)['id'] for key in keys}

    def rule(self, slug, key):
        return next(r for r in self.req(slug)['structured']['rules']
                    if r['id'] == 'rule-ni-nib-2021-common-' + slug + '-' + key)

    def effective_codes(self, slug, key=None):
        codes = {self.codes[m] for a in self.assignments
                 if a['requirement_id'] == self.req(slug)['id']
                 for m in a['measure_ids'] if m in self.codes}
        applies = self.fact(slug, key).get('applies_to', {}) if key else {}
        if 'measure_codes' in applies:
            codes &= set(applies['measure_codes'])
        return codes - set(applies.get('excluded_measure_codes', []))

    def all_rules_hold(self, slug, *keys):
        facts = self.facts(slug, *keys)
        return all(holds(rule, facts) for rule in self.req(slug)['structured']['rules'])

    def test_nature_rules_have_explicit_scopes_and_split_al2_authorities(self):
        for slug in ['conservation-area', 'revision', 'regional-strategy', 'nature-authorities']:
            self.assertEqual(self.effective_codes(slug),
                             {'BS3', 'BS4', 'BS5', 'BS6', 'GL1.2', 'GL2.2', 'GL3.2', 'GL4',
                              'BB1', 'BB2', 'NG1', 'NG2', 'NG3', 'NG4'})
        self.assertEqual(self.effective_codes('nature-evaluation'),
                         {'BS1', 'BS1.1', 'BS1.2', 'BS2', 'BS3', 'BS4', 'BS5', 'BS6'} |
                         {code for code in CODES if code.startswith(('GL', 'BB', 'NG'))})
        self.assertEqual(self.fact('nature-evaluation', 'observation')['scope']['area'], 'Niedersachsen')
        self.assertIn('AL2.1', self.effective_codes('authorities', 'ml'))
        self.assertIn('AL2.2', self.effective_codes('authorities', 'mu'))
        self.assertNotIn('AL2', self.effective_codes('authorities', 'ml'))
        self.assertNotIn('AL2.2', self.effective_codes('authorities', 'ml'))

    def test_bremen_holding_definition_and_bv2_manure_origin_are_distinct(self):
        self.assertEqual(set(self.fact('bremen', 'territory')['value']), {'NI', 'HB'})
        self.assertIn('Germany', self.fact('holding', 'definition')['value'])
        self.assertEqual(self.effective_codes('eligibility', 'territory-area'), CODES - {'BV2'})
        self.assertEqual(self.effective_codes('eligibility', 'territory-slurry'), {'BV2'})
        self.assertEqual(self.fact('eligibility', 'territory-slurry')['scope']['object'],
                         'produced_manure_quantity')
        self.assertEqual(self.effective_codes('beneficiaries', 'active'), {'BV1'})
        self.assertEqual(self.effective_codes('payment-basis', 'quantity'), {'BV2'})
        self.assertEqual(self.effective_codes('payment-basis', 'area'), CODES - {'BV2'})

    def test_eu_purchase_exception_requires_individual_case_and_one_ground(self):
        rule = self.rule('excluded-eu-purchase', 'purchase-exception')
        for ground in ('no-obligation', 'no-overlap'):
            self.assertTrue(holds(rule, self.facts('excluded-eu-purchase', 'individual', ground)))
            self.assertFalse(holds(rule, self.facts('excluded-eu-purchase', ground)))
        self.assertFalse(holds(rule, self.facts('excluded-eu-purchase', 'individual')))
        self.assertEqual(self.effective_codes('excluded-eu-purchase'), CODES - {'BV2'})

    def test_funding_exclusions_are_alternatives_but_baseline_duties_cumulative(self):
        rule = self.rule('excluded-measures', 'any-exclusion')
        for exclusion in ('law', 'compensation', 'public-body', 'public-duplicate'):
            self.assertFalse(holds(rule, self.facts('excluded-measures', exclusion)))
            self.assertTrue(holds(rule, self.facts('excluded-measures', exclusion, 'excluded')))
        baseline = ('cross-compliance', 'minimum-activities', 'fertiliser-pesticides', 'national')
        all_baseline = self.facts('baseline', *baseline)
        rule = self.rule('baseline', 'all-baseline')
        self.assertTrue(holds(rule, all_baseline))
        for key in baseline:
            self.assertFalse(holds(rule, all_baseline - self.facts('baseline', key)))
            self.assertEqual(self.fact('baseline', key)['scope']['holding'], 'entire_holding')

    def test_minimum_payment_is_strict_and_parallel_commitment_exception_is_local(self):
        for key in ('new', 'increase'):
            fact = self.fact('minimum-payments', key)
            self.assertEqual((fact['operator'], fact['value'], fact['unit']), ('gt', 250, 'EUR'))
            self.assertEqual(fact['temporal']['recurrence'], 'annual')
        self.assertEqual(self.effective_codes('single-commitment'), CODES - {'BS8', 'BS9'})
        self.assertFalse(any(rid.startswith(PREFIX) and '4.5' in r.get('text', '')[:5]
                             for rid, r in self.requirements.items()))

    def test_ecological_focus_deductions_are_conditional_and_do_not_pay_parents(self):
        expected = {
            'winter': (75, {'AL2', 'AL2.1', 'AL2.2', 'NG2'}),
            'strip': (380, {'BS1', 'BS1.1', 'BS1.2', 'BS2', 'BS7', 'BS7.1', 'BS7.2'}),
            'hedge': (510, {'BS8', 'BS9'}),
        }
        for key, (amount, codes) in expected.items():
            fact = self.fact('ecological-focus-deduction', key)
            self.assertEqual((fact['value'], fact['unit'], fact['modality']),
                             (amount, 'EUR/ha', 'consequence'))
            self.assertEqual(self.effective_codes('ecological-focus-deduction', key), codes)
            rule = self.rule('ecological-focus-deduction', key)
            self.assertTrue(holds(rule, set()))
            self.assertFalse(holds(rule, self.facts('ecological-focus-deduction', 'condition')))
            self.assertTrue(holds(rule, self.facts('ecological-focus-deduction', 'condition', key)))
        self.assertEqual({c for c, p in self.payments},
                         {'AL2.1', 'AL2.2', 'BS1.1', 'BS1.2', 'BS2', 'BS7.1', 'BS7.2', 'BS8', 'BS9', 'NG2'})
        self.assertTrue(all(p['kind'] == 'reduction' for c, p in self.payments))
        ng2 = next(p for code, p in self.payments if code == 'NG2')
        self.assertEqual((ng2['amount'], ng2['unit'], ng2['basis'], ng2['period']),
                         (75, 'ha', 'area', 'year'))
        self.assertEqual(ng2['source_refs'],
                         self.fact('ecological-focus-deduction', 'winter')['evidence']['source_refs'])

    def test_term_is_five_years_with_authorised_transition_exception(self):
        fact = self.fact('duration', 'minimum')
        self.assertEqual((fact['operator'], fact['value'], fact['unit']), ('gte', 5, 'year'))
        self.assertEqual(self.fact('duration', 'transition')['scope']['applies_when'],
                         'application_procedure_from_2020')
        rule = self.rule('duration', 'transitional-exception')
        self.assertTrue(holds(rule, self.facts('duration', 'minimum')))
        self.assertTrue(holds(rule, self.facts('duration', 'transition')))
        self.assertFalse(holds(rule, set()))

    def test_start_events_keep_application_year_and_deadline_year_separate(self):
        scopes = [self.effective_codes('start', k) for k in ('al2', 'al3', 'al45', 'default', 'ng12', 'ng34')]
        self.assertEqual(set.union(*scopes), CODES)
        self.assertEqual(sum(map(len, scopes)), len(CODES))
        self.assertEqual(self.fact('start', 'al2')['temporal']['year_offset'], 1)
        al3 = self.fact('start', 'al3')
        self.assertEqual((al3['value'], al3['temporal']['start_event'], al3['temporal']['year_offset']),
                         ('winter_crop_sowing', 'winter_crop_sowing', 0))
        latest = self.fact('start', 'al3-latest')
        self.assertEqual((latest['operator'], latest['value'], latest['temporal']['year_offset']),
                         ('lte', '01-01', 1))
        self.assertEqual(self.effective_codes('start', 'al3-latest'), {'AL3'})
        self.assertEqual(self.fact('start', 'al45')['value'], '03-01')
        self.assertEqual(self.fact('start', 'default')['value'], '01-01')
        for key, codes, date in [('ng12', {'NG1', 'NG2'}, '10-15'),
                                 ('ng34', {'NG3', 'NG4'}, '11-01')]:
            self.assertEqual(self.effective_codes('start', key), codes)
            self.assertEqual((self.fact('start', key)['value'],
                              self.fact('start', key)['temporal']['year_offset']), (date, 0))

    def test_extension_is_new_commitment_or_all_four_remaining_term_conditions(self):
        rule = self.rule('extension', 'alternatives')
        self.assertTrue(holds(rule, self.facts('extension', 'renew')))
        for term in ('term-other', 'term-bv1'):
            valid = self.facts('extension', 'remaining', 'benefit', term, 'limit', 'control')
            self.assertTrue(holds(rule, valid))
            for missing in ('remaining', 'benefit', term, 'limit', 'control'):
                self.assertFalse(holds(rule, valid - self.facts('extension', missing)), missing)
        self.assertEqual(self.effective_codes('extension', 'term-bv1'), {'BV1'})
        self.assertEqual(self.effective_codes('extension', 'term-other'), CODES - {'BV1'})
        self.assertEqual(self.fact('extension', 'term-bv1')['value'], 1)
        self.assertEqual(self.fact('extension', 'term-other')['value'], 2)
        limit = self.fact('extension', 'limit')
        self.assertEqual((limit['operator'], limit['value'], limit['unit']), ('lte', 50, 'percent'))
        self.assertEqual(limit['scope']['denominator'], 'existing_commitment_extent')

    def test_conversion_preserves_environment_or_welfare_inside_conjunction(self):
        rule = self.rule('conversion', 'necessary')
        for benefit in ('environment', 'animal-welfare'):
            valid = self.facts('conversion', 'request', benefit, 'expanded', 'programme')
            self.assertTrue(holds(rule, valid))
            for missing in (benefit, 'expanded', 'programme'):
                self.assertFalse(holds(rule, valid - self.facts('conversion', missing)), missing)
        self.assertEqual(self.fact('renewal-term', 'new-period')['value'], 'entire_new_commitment_period')

    def test_transfer_during_commitment_and_early_succession_require_different_confirmations(self):
        normal = ('during-term', 'takeover', 'notify', 'recipient-confirm', 'sender-confirm')
        self.assertTrue(self.all_rules_hold('transfer', *normal))
        self.assertFalse(self.all_rules_hold('transfer', *[k for k in normal if k != 'sender-confirm']))
        early = ('before-start', 'early-succession', 'notify', 'recipient-confirm')
        self.assertTrue(self.all_rules_hold('transfer', *early), 'Early succession does not require sender declaration.')
        self.assertFalse(self.all_rules_hold('transfer', 'before-start', 'early-succession', 'notify'))
        early_leaves = leaves(self.rule('transfer', 'early-confirmations')['then'])
        self.assertNotIn(self.fact('transfer', 'sender-confirm')['id'], early_leaves)
        self.assertEqual(self.fact('transfer', 'before-start')['temporal']['start_event'], 'application')
        self.assertEqual(self.fact('transfer', 'before-start')['temporal']['end_event'], 'commitment_start')

    def test_transfer_may_deadline_and_existing_term_are_conditional(self):
        may = self.fact('transfer', 'may-transfer')
        self.assertEqual((may['value'], may['max_value']), ('05-15', '05-31'))
        self.assertTrue(may['temporal']['inclusive'])
        self.assertTrue(may['temporal']['end_inclusive'])
        self.assertFalse(self.all_rules_hold('transfer', 'may-transfer'))
        self.assertTrue(self.all_rules_hold('transfer', 'may-transfer', 'may-deadline'))
        self.assertEqual(self.fact('transfer', 'may-deadline')['temporal']['year_offset'], 0)
        self.assertTrue(self.all_rules_hold('transfer', 'authority', 'grant-transferred'))
        self.assertFalse(self.all_rules_hold('transfer', 'authority', 'grant-transferred', 'same-measure'))
        self.assertTrue(self.all_rules_hold('transfer', 'authority', 'grant-transferred', 'same-measure', 'term-existing'))
        self.assertFalse(self.all_rules_hold('transfer', 'departing-area'))
        self.assertTrue(self.all_rules_hold('transfer', 'departing-area', 'reduction'))

    def test_force_majeure_uses_fifteen_workdays_from_ability_to_notify(self):
        fact = self.fact('force-majeure', 'days')
        self.assertEqual((fact['operator'], fact['value'], fact['unit']), ('lte', 15, 'workday'))
        self.assertEqual(fact['temporal']['start_event'], 'beneficiary_able_to_notify')
        self.assertFalse(self.all_rules_hold('force-majeure', 'exception', 'days'))
        self.assertTrue(self.all_rules_hold('force-majeure', 'exception', 'days', 'written'))
        retain = self.fact('notification-retention-access', 'retain')
        self.assertEqual((retain['temporal']['relative_to'], retain['temporal']['year_offset']),
                         ('commitment_end', 6))

    def test_temporary_deviation_requires_prior_permission_and_oral_confirmation(self):
        self.assertFalse(self.all_rules_hold('temporary-authorisation', 'deviation'))
        self.assertTrue(self.all_rules_hold('temporary-authorisation', 'deviation', 'prior'))
        self.assertFalse(self.all_rules_hold('temporary-authorisation', 'deviation', 'prior', 'oral'))
        self.assertTrue(self.all_rules_hold('temporary-authorisation', 'deviation', 'prior', 'oral', 'written'))
        self.assertEqual(self.fact('temporary-authorisation', 'prior')['temporal']['direction'], 'before')

    def test_baseline_and_greening_have_different_adjustment_targets(self):
        self.assertFalse(self.all_rules_hold('baseline-adjustment', 'baseline-change', 'adjust-payment'))
        self.assertTrue(self.all_rules_hold('baseline-adjustment', 'baseline-change', 'adjust-payment', 'adjust-commitments'))
        self.assertTrue(self.all_rules_hold('baseline-adjustment', 'greening-change', 'adjust-payment'))
        self.assertEqual(leaves(self.rule('baseline-adjustment', 'greening')['then']),
                         self.facts('baseline-adjustment', 'adjust-payment'))
        self.assertFalse(self.all_rules_hold('baseline-adjustment', 'greening-change', 'adjust-payment', 'rejected'))
        self.assertTrue(self.all_rules_hold('baseline-adjustment', 'greening-change', 'adjust-payment', 'rejected', 'end'))

    def test_exit_without_repayment_does_not_spill_into_control_or_programme_paragraph(self):
        self.assertTrue(self.all_rules_hold('baseline-adjustment', 'rejected'))
        for trigger in ('control-trigger', 'programme-trigger'):
            self.assertTrue(self.all_rules_hold('baseline-adjustment', trigger, 'control-commitments', 'control-payment', 'rejected'))
        framework = ('framework-change', 'framework-term', 'framework-demanded', 'framework-rejected')
        self.assertFalse(self.all_rules_hold('baseline-adjustment', *framework))
        self.assertTrue(self.all_rules_hold('baseline-adjustment', *framework, 'framework-end'))
        self.assertEqual(self.fact('baseline-adjustment', 'end')['scope']['source_paragraph'], 1)
        self.assertEqual(self.fact('baseline-adjustment', 'framework-end')['scope']['source_paragraph'], 2)
        self.assertEqual(self.fact('baseline-adjustment', 'control-payment')['scope']['source_paragraph'], 3)

    def test_payment_window_and_missing_or_uncontrollably_late_application_are_distinct(self):
        start = self.fact('payment-application', 'from')
        end = self.fact('payment-application', 'until')
        self.assertEqual((start['operator'], start['value'], start['temporal']['year_offset']), ('gt', '12-01', 1))
        self.assertEqual((end['operator'], end['value'], end['temporal']['year_offset']), ('lte', '06-30', 2))
        for trigger in ('absent', 'uncontrollable-late'):
            self.assertFalse(self.all_rules_hold('payment-application', trigger))
            self.assertTrue(self.all_rules_hold('payment-application', trigger, 'withdraw'))
        self.assertTrue(self.all_rules_hold('payment-application', 'late-trigger', 'late'))
        self.assertFalse(self.all_rules_hold('payment-application', 'late-trigger'))

    def test_common_recordkeeping_only_applies_where_special_rules_prescribe_it(self):
        expected = CODES - {'BV1', 'AL1', 'BS8', 'BS9'}
        self.assertEqual(self.effective_codes('controls', 'records'), expected)
        self.assertEqual(self.effective_codes('controls', 'records-prescribed'), expected)
        self.assertEqual(self.effective_codes('controls', 'authority'), CODES)
        self.assertTrue(self.all_rules_hold('controls'))
        self.assertFalse(self.all_rules_hold('controls', 'records-prescribed'))
        self.assertTrue(self.all_rules_hold('controls', 'records-prescribed', 'records'))

    def test_area_sanctions_preserve_or_trigger_and_twenty_percent_upper_bound(self):
        rule = self.rule('area-sanctions', 'double')
        for threshold in ('over3', 'over2ha'):
            trigger = self.facts('area-sanctions', threshold, 'up20')
            self.assertFalse(holds(rule, trigger))
            self.assertTrue(holds(rule, trigger | self.facts('area-sanctions', 'double')))
            self.assertTrue(holds(rule, trigger | self.facts('area-sanctions', 'force')))
            self.assertTrue(holds(rule, self.facts('area-sanctions', threshold)))
        self.assertEqual(self.fact('area-sanctions', 'up20')['operator'], 'lte')
        for threshold, result in [('over20', 'zero'), ('over50', 'extra')]:
            rule = self.rule('area-sanctions', result)
            self.assertFalse(holds(rule, self.facts('area-sanctions', threshold)))
            self.assertTrue(holds(rule, self.facts('area-sanctions', threshold, result)))
            self.assertTrue(holds(rule, self.facts('area-sanctions', threshold, 'force')))
        self.assertEqual(self.fact('area-sanctions', 'application30')['scope']['aggregation'],
                         'all_crop_groups_of_measure')
        self.assertEqual(self.effective_codes('area-sanctions'), CODES - {'BV2'})

    def test_unreported_area_uses_reported_area_denominator_and_separate_payment_cap(self):
        threshold = self.fact('unreported-areas', 'threshold')
        reduction = self.fact('unreported-areas', 'reduction')
        self.assertEqual((threshold['operator'], threshold['value']), ('gt', 3))
        self.assertEqual(threshold['scope']['denominator'], 'reported_total_area')
        self.assertEqual((reduction['operator'], reduction['value']), ('lte', 3))
        self.assertEqual(reduction['scope']['basis'], 'total_area_related_annual_payments')
        self.assertFalse(self.all_rules_hold('unreported-areas', 'omitted', 'threshold'))
        self.assertTrue(self.all_rules_hold('unreported-areas', 'omitted', 'threshold', 'reduction'))

    def test_general_validity_is_not_the_edition_or_programme_year(self):
        self.assertEqual(self.fact('validity', 'starts')['value'], '2015-01-01')
        self.assertEqual(self.fact('validity', 'ends')['value'], '2023-12-31')
        self.assertNotEqual(self.fact('validity', 'starts')['value'], '2021-03-01')
        self.assertNotEqual(self.fact('validity', 'starts')['value'], '2014-01-01')

    def test_original_hyphens_source_spans_and_common_scope_remain_intact(self):
        self.assertIn('Arten- und Biotopschutz', self.req('conservation-area')['text'])
        self.assertNotIn('Artenund', self.req('conservation-area')['text'])
        own = {a['requirement_id'] for a in self.assignments if a.get('group_id') == 'ni-nib-2021-common'}
        for rid in own:
            requirement = self.requirements[rid]
            facts = {f['id'] for f in requirement['structured']['facts']}
            for item in requirement['structured']['facts'] + requirement['structured']['rules']:
                ev = item['evidence']; span = ev['source_span']
                self.assertEqual(requirement['text'][span['start']:span['end']], ev['quote'])
                for ref in ev['source_refs']:
                    # Edition metadata and the annex amendment chain share this
                    # common group, but retain their own physical source pages.
                    if requirement.get('role') != 'source_context':
                        self.assertEqual(self.annotations[ref]['doc'], DOC)
                        self.assertIn(self.annotations[ref]['page'], range(6, 22))
            for rule in requirement['structured']['rules']:
                used = set().union(*(leaves(rule.get(k)) for k in ('condition', 'then', 'body', 'exception')))
                self.assertLessEqual(used, facts)
        for assignment in self.assignments:
            if assignment['requirement_id'] in own:
                self.assertEqual(assignment['scope'], 'common')
                self.assertLessEqual(set(assignment['measure_ids']), set(self.codes))


if __name__ == '__main__':
    unittest.main()
