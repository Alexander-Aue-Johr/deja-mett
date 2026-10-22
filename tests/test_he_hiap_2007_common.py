"""Historical Hessen rules: applicability, exceptions and annex source boundaries.

These tests evaluate the authored rule expressions against source-specific cases;
they do not make individual eligibility or payment decisions.
"""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
DOC = 'doc-he-hiap-agz-2007-fassung-2007'
COMMON = 'req-he-hiap-2007-common-'
ANNEX = 'req-he-hiap-2007-annex-'
CODES = {'B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'AGZ'}
STANDARD = CODES - {'B6', 'AGZ'}


def read(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))


def evaluate(tree, true_facts):
    op = tree['op']
    if op == 'fact':
        return tree['fact_id'] in true_facts
    if op == 'not':
        return not evaluate(tree['arg'], true_facts)
    values = [evaluate(child, true_facts) for child in tree['args']]
    return any(values) if op == 'any' else all(values)


def rules_hold(requirement, true_facts):
    for rule in requirement['structured']['rules']:
        if rule['kind'] == 'if':
            if evaluate(rule['condition'], true_facts) and not evaluate(rule['then'], true_facts):
                return False
        elif rule['kind'] == 'unless':
            if not (evaluate(rule['exception'], true_facts) or evaluate(rule['body'], true_facts)):
                return False
        elif rule['kind'] == 'require' and not evaluate(rule['body'], true_facts):
            return False
    return True


class HessenHIAP2007CommonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        records = [json.loads(p.read_text()) for p in (ROOT / 'data/measures').glob('he-2007-*.json')]
        cls.measures = [m for m in records if DOC in m.get('source_documents', [])]
        cls.codes_by_id = {m['id']: m['code'] for m in cls.measures}
        cls.raw_requirements = read('requirements.json')
        cls.requirements = {r['id']: r for r in cls.raw_requirements}
        cls.assignments = read('requirement_applicability.json')['assignments']
        cls.assertions = read('classification_assertions.json')['assertions']
        cls.annotations = {a['id']: a for a in read('annotations.json')}
        cls.relations = read('relations.json')

    def req(self, slug):
        return self.requirements[COMMON + slug]

    def fact(self, slug, key):
        return next(f for f in self.req(slug)['structured']['facts'] if f['subject']['id'] == key)

    def true_facts(self, slug, *keys):
        return {self.fact(slug, key)['id'] for key in keys}

    def effective_codes(self, requirement, fact=None):
        codes = {self.codes_by_id[mid] for a in self.assignments
                 if a['requirement_id'] == requirement['id']
                 for mid in a['measure_ids'] if mid in self.codes_by_id}
        scope = (fact or {}).get('applies_to', {})
        if 'measure_codes' in scope:
            codes &= set(scope['measure_codes'])
        return codes - set(scope.get('excluded_measure_codes', []))

    def test_eight_real_procedures_are_not_variants_or_inheritance_parents(self):
        self.assertEqual(len(self.measures), 8)
        self.assertEqual({m['code'] for m in self.measures}, CODES)
        self.assertTrue(all(m['record_scope'] == 'measure' for m in self.measures))
        own_ids = set(self.codes_by_id)
        self.assertFalse(any(r.get('type') == 'extends' and
                             ({r.get('from'), r.get('to')} & own_ids) for r in self.relations))
        self.assertFalse(any(a['scope'] == 'parent' and set(a['measure_ids']) & own_ids
                             for a in self.assignments))

    def test_canonical_duration_distinguishes_agz_hiaps_and_individual_b6(self):
        r = self.req('definition-commitment')
        self.assertEqual(sum(q['id'] == r['id'] for q in self.raw_requirements), 1)
        self.assertEqual(self.effective_codes(r), CODES)
        five = self.fact('definition-commitment', 'minimum-hiap')
        annual = self.fact('definition-commitment', 'agz-annual')
        individual = self.fact('definition-commitment', 'b6-exception')
        self.assertEqual((five['operator'], five['value'], five['unit']), ('gte', 5, 'year'))
        self.assertEqual(self.effective_codes(r, five), STANDARD)
        self.assertEqual((annual['operator'], annual['value'], annual['unit']), ('eq', 1, 'year'))
        self.assertEqual(self.effective_codes(r, annual), {'AGZ'})
        self.assertEqual(self.effective_codes(r, individual), {'B6'})
        self.assertNotIn('value', individual)
        self.assertIn('ein- und mehrjähriger', individual['evidence']['quote'])
        self.assertIn(11, {self.annotations[a]['page'] for a in individual['evidence']['source_refs']})

    def test_eu_approval_is_historical_and_only_for_b4_b6_b7(self):
        r = self.req('eu-approval-pending')
        self.assertEqual(self.effective_codes(r), {'B4', 'B6', 'B7'})
        self.assertEqual(self.fact('eu-approval-pending', 'pending')['value'], 'pending_in_source')
        self.assertEqual({self.annotations[a]['page'] for a in r['source_refs']}, {2})

    def test_b6_keeps_environmental_duties_without_standard_control_or_fnn_rules(self):
        for slug in ('control-scope', 'administrative-controls', 'on-site-controls',
                     'cross-compliance-controls', 'prevent-control', 'repayment-interest',
                     'hiap-application-types', 'hiap-participation-application',
                     'hiap-participation-area', 'hiap-payment-application',
                     'hiap-change-deadlines', 'hiap-conversion', 'hiap-expansion', 'hiap-term'):
            self.assertNotIn('B6', self.effective_codes(self.req(slug)), slug)
        r = self.req('hiap-obligations')
        self.assertIn('B6', self.effective_codes(r))
        self.assertEqual(self.effective_codes(r, self.fact('hiap-obligations', 'annual-fnn')), STANDARD)
        self.assertIn('B6', self.effective_codes(self.req('cross-compliance-baseline')))
        self.assertIn('B6', self.effective_codes(self.requirements['req-he-hiap-2007-b6-contract-controls']))

    def test_footnotes_support_selective_application_of_general_provisions(self):
        # The body headings alone do not establish these source-specific exceptions.
        # Keep the exception evidence with the assignment that limits each rule.
        cases = [
            ('control-scope', 6, '4 Gilt nicht', {'B6'}),
            ('management-breach-sanctions', 7, '5 Regelungen', {'B4', 'B7'}),
            ('hiap-participation-application', 10, '7 Gilt nicht', {'B6'}),
            ('hiap-payment-application', 11, '8 Regelungen', {'B4', 'B7'}),
            ('hiap-contract', 13, '10 Für Förderverfahren B6', {'B6'}),
        ]
        for slug, page, beginning, excluded in cases:
            with self.subTest(provision=slug):
                requirement = self.req(slug)
                references = {ref for assignment in self.assignments
                              if assignment['requirement_id'] == requirement['id']
                              for ref in assignment.get('source_refs', [])}
                self.assertTrue(any(self.annotations[ref]['page'] == page and
                                    self.annotations[ref]['quote'].startswith(beginning)
                                    for ref in references))
                self.assertTrue(excluded.isdisjoint(self.effective_codes(requirement)))
        # The B6 contract exception means individual contracts, not no contract.
        self.assertIn('Einzelverträge geschlossen', self.req('hiap-contract')['text'])

    def test_footnotes_preserve_cross_compliance_and_limitation_context(self):
        cases = [
            ('cross-compliance-baseline', 'standards', 2,
             '3 Insbesondere:', 'Direktzahlungen-Verpflichtungengesetz'),
            ('repayment-interest', 'good-faith', 9,
             '6 Verjährungszeitraum', '§§195 und 199 BGB'),
        ]
        for slug, key, page, beginning, wording in cases:
            with self.subTest(provision=slug):
                fact = self.fact(slug, key)
                references = fact['evidence'].get('context_source_refs', [])
                self.assertTrue(any(self.annotations[ref]['page'] == page and
                                    self.annotations[ref]['quote'].startswith(beginning) and
                                    wording in self.annotations[ref]['quote']
                                    for ref in references))
                self.assertIn(wording, self.req(slug)['text'])
        good_faith = self.fact('repayment-interest', 'good-faith')
        self.assertEqual((good_faith['value'], good_faith['unit']), (3, 'year'))

    def test_b6_duration_footnote_marks_its_exception_without_five_year_body(self):
        individual = self.fact('definition-commitment', 'b6-exception')
        self.assertTrue(any(self.annotations[ref]['page'] == 2 and
                            self.annotations[ref]['quote'].startswith('2 Für das Förderverfahren B6')
                            for ref in individual['evidence'].get('context_source_refs', [])))
        duration = self.annotations['a-he-hiap07-b6-specific-duration-footnote-p11']
        wine = self.annotations['a-he-hiap07-footnote-8-p11']
        self.assertEqual(duration['page'], 11)
        self.assertTrue(duration['quote'].endswith('ein oder mehrere Jahre'))
        self.assertNotIn('mindestens fünf Jahre', duration['quote'])
        self.assertNotIn('B4 und B7', duration['quote'])
        # Footnote 9 is below footnote 8 on this page. The mark must not include
        # the five-year body paragraph or the separate wine-procedure footnote.
        self.assertTrue(all(box[1] > max(other[3] for other in wine['boxes'])
                            for box in duration['boxes']))
        self.assertEqual(' '.join(run['text'] for run in duration['text_runs']),
                         duration['quote'])

    def test_recovery_waivers_are_ten_euros_generally_and_one_hundred_for_b6(self):
        r = self.req('small-balances-interest')
        small = self.fact('small-balances-interest', 'repayment-waiver')
        b6 = next(f for f in self.requirements['req-he-hiap-2007-b6-breach-consequences']['structured']['facts']
                  if f['id'].endswith('-repayment-de-minimis'))
        self.assertEqual((small['operator'], small['value'], small['unit']), ('lte', 10, 'EUR'))
        self.assertEqual(self.effective_codes(r, small), CODES - {'B6'})
        self.assertEqual((b6['operator'], b6['value'], b6['unit']), ('lte', 100, 'EUR'))
        self.assertIn('ausschließlich Zinsen', b6['evidence']['quote'])
        self.assertFalse(any(p.get('amount') == 100 for m in self.measures if m['code'] == 'B6'
                             for p in m.get('payments', [])))

    def test_conversion_requires_combined_criteria_and_distinct_programme_amounts(self):
        slug = 'hiap-conversion'; r = self.req(slug)
        self.assertEqual((self.fact(slug, 'area-expansion')['operator'],
                          self.fact(slug, 'area-expansion')['value']), ('gt', 50))
        for branch, amount, codes in [('organic', 500, {'B1'}), ('other', 50, STANDARD - {'B1'})]:
            volume = self.fact(slug, branch + '-volume')
            self.assertEqual((volume['operator'], volume['value']), ('gte', amount))
            self.assertEqual(self.effective_codes(r, volume), codes)
            required = {branch + '-case', branch + '-volume', 'area-expansion', 'approved-plan', 'new-duration'}
            for benefit in ('environment-benefit', 'animal-welfare-benefit'):
                good = self.true_facts(slug, *required, benefit)
                self.assertTrue(rules_hold(r, good))
                for missing in ('area-expansion', branch + '-volume', 'approved-plan', 'new-duration', benefit):
                    self.assertFalse(rules_hold(r, good - self.true_facts(slug, missing)), missing)
            # The afforestation exception expressly needs a+b, not c or a new five-year HIAP term.
            forest = self.true_facts(slug, branch + '-case', branch + '-volume',
                                     'area-expansion', 'environment-benefit', 'afforestation-case')
            self.assertTrue(rules_hold(r, forest))
            self.assertFalse(rules_hold(r, forest - self.true_facts(slug, 'area-expansion')))

    def test_expansion_timing_exception_does_not_erase_volume_or_area_limits(self):
        slug = 'hiap-expansion'; r = self.req(slug)
        self.assertEqual((self.fact(slug, 'latest-year')['operator'], self.fact(slug, 'latest-year')['value']), ('lte', 3))
        self.assertEqual((self.fact(slug, 'maximum')['operator'], self.fact(slug, 'maximum')['value']), ('lte', 50))
        for branch in ('organic', 'other'):
            base = self.true_facts(slug, branch + '-case', branch + '-volume', 'deadline', 'maximum')
            ordinary = base | self.true_facts(slug, 'latest-year', 'remaining')
            transferred = base | self.true_facts(slug, 'transfer-exception', 'transfer-remaining-term')
            self.assertTrue(rules_hold(r, ordinary))
            self.assertTrue(rules_hold(r, transferred))
            self.assertFalse(rules_hold(r, base))
            self.assertFalse(rules_hold(r, transferred - self.true_facts(slug, 'transfer-remaining-term')))
            for good in (ordinary, transferred):
                for missing in ('deadline', 'maximum', branch + '-volume'):
                    self.assertFalse(rules_hold(r, good - self.true_facts(slug, missing)), missing)

    def test_force_majeure_and_recovery_exceptions_bind_the_actual_fact(self):
        slug = 'hiap-payment-application'; r = self.req(slug)
        regular = self.true_facts(slug, 'late-reduction', 'late-days')
        self.assertTrue(rules_hold(r, regular))
        self.assertFalse(rules_hold(r, set()))
        self.assertTrue(rules_hold(r, self.true_facts(slug, 'force-majeure-case')))
        for key in ('late-reduction', 'late-days'):
            self.assertTrue(self.fact(slug, key)['conditional'])
        # Each independent exception must suffice on its own, not all four together.
        slug = 'transfer-commitment'; r = self.req(slug)
        self.assertFalse(rules_hold(r, set()))
        self.assertTrue(rules_hold(r, self.true_facts(slug, 'repayment')))
        for key in ('force-majeure', 'retirement', 'small-change', 'land-reordering'):
            self.assertTrue(rules_hold(r, self.true_facts(slug, key)), key)

    def test_management_breach_above_fifty_excludes_current_and_following_year(self):
        # I.5.2.2.2, physical page 8: "auch im Folgejahr" adds the next year
        # to the current-year exclusion. It does not replace the current year.
        slug = 'management-breach-sanctions'; r = self.req(slug)
        cases = [
            (5, {'low-effect'}),
            (10, {'low-effect'}),
            (10.01, {'middle-effect'}),
            (30, {'middle-effect'}),
            (30.01, {'high-effect'}),
            (50, {'high-effect'}),
            (50.01, {'high-effect', 'nextyear-effect'}),
            (60, {'high-effect', 'nextyear-effect'}),
        ]
        for deviation, consequences in cases:
            with self.subTest(deviation=deviation):
                conditions = set()
                for fact in r['structured']['facts']:
                    if fact.get('modality') != 'condition':
                        continue
                    self.assertIn(fact['operator'], {'gt', 'lte'})
                    matches = (deviation > fact['value'] if fact['operator'] == 'gt'
                               else deviation <= fact['value'])
                    if matches:
                        conditions.add(fact['id'])
                complete = conditions | self.true_facts(slug, *consequences)
                self.assertTrue(rules_hold(r, complete))
                for consequence in consequences:
                    self.assertFalse(rules_hold(
                        r, complete - self.true_facts(slug, consequence)), consequence)
        next_year = self.fact(slug, 'nextyear-effect')
        self.assertIn('auch im Folgejahr', next_year['evidence']['quote'])
        self.assertEqual({self.annotations[a]['page']
                          for a in next_year['evidence']['source_refs']}, {8})

    def matrix(self):
        return {r['id'].removeprefix(ANNEX + 'nc-'): r for r in self.raw_requirements
                if r['id'].startswith(ANNEX + 'nc-')}

    def marked(self, code):
        return {(f['applies_to']['measure_codes'][0], f['scope']['crop_group'])
                for f in self.matrix()[code]['structured']['facts']}

    def test_matrix_preserves_source_inventory_and_important_blank_cells(self):
        matrix = self.matrix()
        self.assertEqual(len(matrix), 84)
        self.assertEqual(sum(len(r['structured']['facts']) for r in matrix.values()), 214)
        self.assertNotIn('121', matrix); self.assertNotIn('451', matrix)
        expected = {
            '210': {('B1', 'AL1'), ('B3', 'S6'), ('B6', 'B6'), ('AGZ', 'AGZ')},
            '290': {('B1', 'AL1'), ('B2', 'B2'), ('B3', 'S6'), ('B6', 'B6'), ('AGZ', 'AGZ')},
            '390': {('B1', 'AL1'), ('B2', 'B2'), ('B3', 'S6'), ('B6', 'B6'), ('AGZ', 'AGZ')},
            '459': {('B1', 'DGL2'), ('B5', 'B5'), ('B6', 'B6'), ('AGZ', 'AGZ')},
            '770': {('B1', 'Gem.3'), ('B6', 'B6')},
            '812': {('B1', 'DK4'), ('B6', 'B6')},
            '850': {('B1', 'DK4'), ('B4', 'B4'), ('B6', 'B6')},
            '990': {('B6', 'B6')},
        }
        for code, cells in expected.items():
            self.assertEqual(self.marked(code), cells, code)
        for r in matrix.values():
            for f in r['structured']['facts']:
                self.assertEqual(f['modality'], 'condition')
                self.assertTrue(f['conditional'])
        for code in ('770', '812'):
            self.assertIn('Quellenabweichung', matrix[code]['structured']['coverage_note'])

    def test_protein_crop_conflict_is_preserved_not_harmonized_to_eligibility(self):
        for code in ('210', '220', '230'):
            matrix_fact = next(f for f in self.matrix()[code]['structured']['facts']
                               if f['applies_to']['measure_codes'] == ['B3'])
            self.assertIn('Widerspruch', matrix_fact['scope']['unresolved'])
            self.assertTrue(any(f.get('operator') == 'not_in' and isinstance(f.get('value'), list)
                                and code in f['value']
                                for r in self.raw_requirements if r['id'].startswith('req-he-hiap-2007-b3-')
                                for f in r.get('structured', {}).get('facts', [])))

    def test_livestock_table_is_calculation_only_and_habitats_are_not_livestock(self):
        r = self.requirements[ANNEX + 'rgv-gv']
        self.assertEqual(self.effective_codes(r), {'B1', 'B5'})
        rows = [a for a in self.assertions if a.get('requirement_id') == r['id']]
        self.assertTrue(rows)
        self.assertTrue(all(a['context']['role'] == 'calculation' and
                            a['context']['source_kind'] == 'linked_source' for a in rows))
        self.assertTrue(all(set(a['measure_ids']) <= set(self.codes_by_id) and
                            {self.codes_by_id[x] for x in a['measure_ids']} <= {'B1', 'B5'} for a in rows))
        self.assertFalse(any(a['scheme'] == 'eurostat_animals'
                             and a.get('requirement_id', '').startswith('req-he-hiap-2007-b6-annex-')
                             for a in self.assertions))
        self.assertFalse(any(a['class_id'] == 'eurostat:animals:A0011' for a in rows))
        # The five RGV dashes for pigs/poultry are not zero coefficients.
        self.assertFalse(any(f['unit'] == 'rgv' and f['value'] == 0 for f in r['structured']['facts']))

    def test_anonymous_gem3_codes_do_not_imply_fresh_vegetables_or_horticulture(self):
        gem_ids = {f['id'] for r in self.matrix().values() for f in r['structured']['facts']
                   if f['scope']['crop_group'] == 'Gem.3'}
        self.assertTrue(gem_ids)
        self.assertFalse(any(a.get('fact_id') in gem_ids and
                             a['class_id'] in {'capri:regio_row:VEGE', 'jrc-csp:HORT'}
                             for a in self.assertions))
        # Positive class definitions must also lead to the written-out source legend.
        for code, word in [('113', 'Ackerland'), ('459', 'Dauergrünland'), ('812', 'Dauerkulturen')]:
            f = next(f for f in self.matrix()[code]['structured']['facts']
                     if f['applies_to']['measure_codes'] == ['B1'])
            self.assertTrue(any(self.annotations[a]['page'] == 29 and word in self.annotations[a]['quote']
                                for a in f['evidence']['source_refs']))


if __name__ == '__main__':
    unittest.main()
