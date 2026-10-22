"""Historical NAU/BAU 2010: source edition, scope, local alternatives and sanctions.

These regressions protect the authored 2010 source distinctions, not today's
eligibility and not a complete grant-decision engine.
"""
import hashlib
import json
from pathlib import Path
import unittest

from tools.relation_contexts import expand_relations

ROOT = Path(__file__).resolve().parents[1]
DOC = 'doc-ni-nau-bau-2010-fassung-2010'
CODES = {'A2', 'A3', 'A5', 'A6', 'A7', 'B0', 'B1', 'B2', 'B3', 'C', 'W2', 'W3', 'W4', 'W5'}


def read(path):
    return json.loads((ROOT / 'data' / path).read_text(encoding='utf-8'))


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


class NAUBAU2010Common(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.requirements = {r['id']: r for r in read('requirements.json')}
        cls.annotations = {a['id']: a for a in read('annotations.json')}
        cls.docs = {d['id']: d for d in read('documents.json')}
        cls.assignments = read('requirement_applicability.json')['assignments']
        cls.assertions = read('classification_assertions.json')['assertions']
        cls.measures = [json.loads(p.read_text(encoding='utf-8'))
                        for p in (ROOT / 'data/measures').glob('ni-2007-nau-*-2010.json')]
        cls.codes = {m['id']: m['code'] for m in cls.measures}

    def req(self, slug):
        return self.requirements['req-ni-nau-2010-common-' + slug]

    def fact(self, slug, key):
        return next(f for f in self.req(slug)['structured']['facts'] if f['subject']['id'] == key)

    def facts(self, slug, *keys):
        return {self.fact(slug, key)['id'] for key in keys}

    def rule(self, slug, key):
        return next(r for r in self.req(slug)['structured']['rules'] if r['id'].endswith('-' + key))

    def effective_codes(self, slug, key=None):
        requirement = self.req(slug)
        codes = {self.codes[mid] for row in self.assignments
                 if row['requirement_id'] == requirement['id']
                 for mid in row['measure_ids'] if mid in self.codes}
        applies = self.fact(slug, key).get('applies_to', {}) if key else {}
        if 'measure_codes' in applies:
            codes &= set(applies['measure_codes'])
        return codes - set(applies.get('excluded_measure_codes', []))

    def test_fourteen_real_measures_two_explicit_regions_no_number_sequence_invention(self):
        self.assertEqual(len(self.measures), 14)
        self.assertEqual(set(self.codes.values()), CODES)
        for measure in self.measures:
            self.assertEqual(measure['region'], 'NI')
            self.assertEqual(set(measure['region_ids']), {'NI', 'HB'})
            self.assertEqual(measure['period_id'], 'p2007')
            self.assertEqual(measure['record_scope'], 'measure')
            self.assertIn('02.12.2010', measure['edition'].replace(' ', ''))
            self.assertNotIn('classifications', measure)
        own = set(self.codes)
        self.assertFalse(any(r['type'] in {'same_measure', 'successor'} and
                             (r.get('from') in own or r.get('to') in own)
                             for r in expand_relations(read('relations.json'), read('relation_contexts.json'))))

    def test_source_bytes_edition_effective_dates_and_annex_gap_are_distinct(self):
        doc = self.docs[DOC]
        self.assertEqual(doc['page_count'], 49)
        self.assertEqual(doc['versions'], [{'pages': [1, 49],
            'label': 'RdErl. 01.10.2010 in der vorliegenden geänderten Lesefassung 02.12.2010'}])
        self.assertNotIn('provenance', doc, 'Supplied original bytes do not justify invented download URLs.')
        self.assertEqual(hashlib.sha256((ROOT / 'web' / doc['url']).read_bytes()).hexdigest(),
                         'bbfa44be2b3e100443b1079cef28a2eb9542719a27dd51a170cc647ab907a573')
        self.assertIn('2. 12. 2010', self.req('edition')['text'])
        self.assertEqual(self.fact('validity', 'starts')['value'], '2010-03-01')
        self.assertEqual(self.fact('validity', 'ends')['value'], '2015-12-31')
        self.assertIn('Anlage 4', self.req('annex4-sanction-categories')['text'])
        self.assertEqual({self.annotations[a]['page'] for a in self.req('annex4-sanction-categories')['source_refs']}, {39})
        self.assertFalse(any('anlage 3' in r['text'].lower() for rid, r in self.requirements.items()
                             if rid.startswith('req-ni-nau-2010')))

    def test_minimum_payment_boundaries_are_strict_annual_amounts(self):
        for key, amount in [('new', 500), ('extension', 250)]:
            fact = self.fact('minimum-payments', key)
            self.assertEqual((fact['operator'], fact['value'], fact['unit']), ('gt', amount, 'EUR'))
            self.assertIn('Jahr', fact['evidence']['quote'])
        self.assertFalse(any(p.get('amount') in {500, 250} and p.get('kind') == 'cap'
                             for m in self.measures for p in m['payments']))

    def test_start_dates_have_exclusive_measure_applicability(self):
        self.assertEqual(self.effective_codes('start', 'autumn'), {'A2', 'A7', 'W2'})
        self.assertEqual(self.effective_codes('start', 'january'), CODES - {'A2', 'A7', 'W2'})
        self.assertEqual(self.fact('start', 'january')['temporal']['year_offset'], 1)
        self.assertEqual(self.effective_codes('nitrogen-derogation'), {'A3', 'B0', 'B1', 'B2', 'B3', 'C'})
        self.assertEqual(self.effective_codes('nitrogen-derogation', 'exclusion'), {'A3', 'B0', 'B1', 'B2', 'B3'})
        self.assertEqual(self.effective_codes('nitrogen-derogation', 'exclusion-c-grassland'), {'C'})
        self.assertEqual(self.fact('nitrogen-derogation', 'exclusion-c-grassland')['subject']['normalized']['object'], 'grassland')

    def test_extension_is_new_term_or_four_combined_remaining_term_conditions(self):
        rule = self.rule('extension', 'choices')
        self.assertTrue(holds(rule, self.facts('extension', 'renew')))
        remaining = self.facts('extension', 'remaining', 'benefit', 'remaining-years', 'smaller', 'control')
        self.assertTrue(holds(rule, remaining))
        for missing in ('remaining', 'benefit', 'remaining-years', 'smaller', 'control'):
            self.assertFalse(holds(rule, remaining - self.facts('extension', missing)), missing)
        self.assertEqual(self.fact('extension', 'remaining-years')['value'], 2)
        self.assertNotIn('value', self.fact('extension', 'smaller'))

    def test_transfer_exceptions_are_alternatives_with_local_conjunctions(self):
        rule = self.rule('transfer', 'exceptions')
        self.assertFalse(holds(rule, set()))
        for key in ('repayment', 'force-majeure', 'assumed', 'expropriation', 'treuhand', 'neuhaus', 'protection'):
            self.assertTrue(holds(rule, self.facts('transfer', key)), key)
        retirement = self.facts('transfer', 'three-years', 'cease', 'impossible')
        self.assertTrue(holds(rule, retirement))
        for key in ('three-years', 'cease', 'impossible'):
            self.assertFalse(holds(rule, retirement - self.facts('transfer', key)))
        self.assertFalse(holds(rule, self.facts('transfer', 'small-area')))
        self.assertTrue(holds(rule, self.facts('transfer', 'small-area', 'no-fault')))
        self.assertEqual(self.fact('transfer', 'small-area')['operator'], 'lt')
        for branch in ('continued', 'purpose-unavailable'):
            self.assertTrue(holds(rule, self.facts('transfer', 'reordering', 'equal-land', branch)))
        self.assertEqual(self.fact('transfer', 'may-deadline')['value'], '05-31')

    def test_force_majeure_uses_workdays_from_ability_and_late_payment_uses_calendar_days(self):
        fact = self.fact('force-majeure', 'notice-days')
        self.assertEqual((fact['value'], fact['unit']), (10, 'workday'))
        self.assertIn('Handlungsfähigkeit', fact['temporal']['relative_to'])
        late = self.fact('payment-application', 'daily-reduction')
        self.assertEqual((late['value'], late['unit']), (1, 'percent'))
        self.assertIn('Werktag', late['aggregation'])
        limit = self.fact('payment-application', 'late-limit')
        self.assertEqual((limit['operator'], limit['value'], limit['unit']), ('gt', 25, 'day'))
        self.assertEqual(self.fact('payment-application', 'payment-after')['operator'], 'gt')
        self.assertEqual(self.fact('payment-application', 'payment-until')['value'], '02-28')

    def test_conversion_keeps_environment_or_welfare_and_other_two_conditions(self):
        rule = self.rule('conversion', 'conversion-conditions')
        for benefit in ('environment', 'animal-welfare'):
            good = self.facts('conversion', 'request', benefit, 'expanded', 'programme')
            self.assertTrue(holds(rule, good))
            for missing in (benefit, 'expanded', 'programme'):
                self.assertFalse(holds(rule, good - self.facts('conversion', missing)))

    def test_eu_purchase_exception_does_not_waive_nonproduction_rule(self):
        self.assertEqual(self.effective_codes('land-exclusions', 'non-production'), {'B0', 'B1', 'B2', 'B3', 'C'})
        rule = self.rule('land-exclusions', 'purchase-exception')
        for choice in ('no-management-duties', 'no-matching-goals'):
            self.assertTrue(holds(rule, self.facts('land-exclusions', 'single-case', choice)))
            self.assertFalse(holds(rule, self.facts('land-exclusions', choice)))
        target = self.fact('land-exclusions', 'eu-purchased')
        self.assertEqual(target['exceptions'][0]['applies_to'], [target['subject']['id']])

    def test_area_sanctions_keep_or_trigger_and_twenty_percent_upper_bound(self):
        rule = self.rule('area-sanctions', 'double')
        for threshold in ('over-three', 'over-two-ha'):
            inputs = self.facts('area-sanctions', threshold, 'up-to-twenty')
            self.assertFalse(holds(rule, inputs))
            self.assertTrue(holds(rule, inputs | self.facts('area-sanctions', 'double-difference')))
            self.assertTrue(holds(rule, inputs | self.facts('area-sanctions', 'force')))
        self.assertEqual(self.fact('area-sanctions', 'up-to-twenty')['operator'], 'lte')
        self.assertEqual(self.fact('area-sanctions', 'entry-thirty')['scope']['denominator'],
                         'gesamte Antragsfläche innerhalb der Fördermaßnahme')
        self.assertEqual(self.fact('area-sanctions', 'over-twenty')['scope']['denominator'], 'ermittelte Fläche')

    def test_management_sanction_alternatives_do_not_become_cumulative_counts(self):
        for result, cases, amount in [('thirty', ['c2-1', 'c1-3'], 30), ('fifty', ['c2-2', 'c1-4'], 50),
                                     ('hundred', ['c3-1', 'c2-3'], 100),
                                     ('recovery-all', ['c3-2', 'c2-4', 'c1-5'], 100)]:
            rule = self.rule('management-sanctions', 'stage-' + result)
            self.assertEqual(self.fact('management-sanctions', result)['value'], amount)
            for case in cases:
                condition = self.facts('management-sanctions', case)
                self.assertFalse(holds(rule, condition))
                self.assertTrue(holds(rule, condition | self.facts('management-sanctions', result)))

    def test_common_requirements_are_singletons_and_source_spans_are_current(self):
        counts = {}
        for measure in self.measures:
            self.assertEqual(len(measure['requirement_ids']), len(set(measure['requirement_ids'])))
            for rid in measure['requirement_ids']:
                counts[rid] = counts.get(rid, 0) + 1
        self.assertEqual(counts[self.req('duration')['id']], 14)
        for rid, requirement in self.requirements.items():
            if not rid.startswith('req-ni-nau-2010-common-'):
                continue
            for fact in requirement['structured']['facts']:
                evidence = fact['evidence']; span = evidence['source_span']
                self.assertEqual(requirement['text'][span['start']:span['end']], evidence['quote'])
                self.assertTrue(all(self.annotations[a]['doc'] == DOC for a in evidence['source_refs']))
        selected = [a for a in self.assertions if a['id'].startswith('cla-ni-nau-2010-common-')]
        self.assertTrue(selected)
        self.assertTrue(all(a['context']['review']['human'] == 'not_reviewed' for a in selected))


if __name__ == '__main__':
    unittest.main()
