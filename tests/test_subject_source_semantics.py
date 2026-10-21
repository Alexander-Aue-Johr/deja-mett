"""Source regressions for typed exceptions and the denominators of proportions.

These cases protect substantive distinctions in the original provisions, rather
than the number of records or a generated normalization snapshot.
"""
import copy
import json
from pathlib import Path
import unittest

from tools.subject_vocabulary import BASES
from tools.classification_rules import fact_indexable
from tools.validate_compact_facts import validate_compact_facts


ROOT = Path(__file__).resolve().parents[1]


class SubjectSourceSemanticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.requirements = json.loads((ROOT / 'data/requirements.json').read_text())
        cls.annotations = json.loads((ROOT / 'data/annotations.json').read_text())
        cls.by_requirement = {r['id']: r for r in cls.requirements}
        cls.by_annotation = {a['id']: a for a in cls.annotations}
        cls.by_fact = {f['id']: (r, f) for r in cls.requirements
                       for f in r.get('structured', {}).get('facts', [])}

    def fact(self, identifier):
        return self.by_fact[identifier][1]

    def source_pages(self, requirement):
        return {(self.by_annotation[ref]['doc'], self.by_annotation[ref]['page'])
                for ref in requirement['source_refs']}

    def fixture(self, requirement_id):
        requirement = copy.deepcopy(self.by_requirement[requirement_id])
        return {'requirements': [requirement], 'annotations': self.annotations}, requirement

    def test_manure_arising_or_receipt_is_not_an_application_obligation(self):
        requirement, fact = self.by_fact['fact-ef8127e125288544']
        self.assertEqual(self.source_pages(requirement), {('doc-01', 67)})
        self.assertEqual((fact['kind'], fact['modality'], fact['operator'], fact['value']),
                         ('category', 'condition', 'eq', True))
        self.assertEqual(fact['temporal']['recurrence'], 'annual')
        self.assertEqual(fact['scope']['holding'], 'entire_farm')
        self.assertIn('Anfall oder Aufnahme', fact['subject']['label'])
        self.assertNotEqual(fact['subject'].get('normalized', {}).get('action'), 'fertilise')
        self.assertEqual(fact['subject']['normalized']['material'], 'organic_fertiliser')
        self.assertEqual(fact['subject']['normalized']['mapping_status'], 'partial')

    def test_g11_null_year_is_a_payment_consequence(self):
        requirement, fact = self.by_fact['fact-adf7232480e2a784']
        self.assertEqual(self.source_pages(requirement), {('doc-01', 75)})
        self.assertEqual((fact['kind'], fact['modality'], fact['value']),
                         ('category', 'consequence', False))
        self.assertEqual(fact['applies_to']['measure_codes'], ['P11', 'P12', 'Q01', 'Q05', 'Q24'])
        self.assertEqual(fact['scope']['crop_codes'], ['421', '422', '423', '425', '430'])
        self.assertIn(' oder ', fact['scope']['applies_when'])
        self.assertNotEqual(fact['subject'].get('normalized', {}).get('action'), 'fertilise')
        self.assertEqual(fact['subject']['normalized']['topic'], 'payments')
        self.assertEqual(fact['subject']['normalized']['object'], 'payment')

    def test_k18_reviewed_cattle_prohibition_remains_searchable_with_its_exception_text(self):
        requirement, fact = self.by_fact['fact-216db7b2eb535046']
        self.assertEqual(self.source_pages(requirement), {('doc-01', 65)})
        self.assertEqual((fact['operator'], fact['modality']), ('prohibited', 'prohibition'))
        self.assertEqual(fact['animal_types'], ['cattle'])
        self.assertIn('mit Rindern oder Pferchung', fact['evidence']['quote'])
        self.assertIn('vom AELF festgelegten Projektgebieten', fact['evidence']['quote'])
        self.assertEqual(fact_indexable(fact, requirement), (True, ''))
        self.assertEqual(fact['extraction']['method'], 'source_semantic_review')
        self.assertNotIn('review', requirement)  # This review grants no whole-requirement approval.
        self.assertTrue(requirement['structured']['residual_spans'])
        unreviewed = copy.deepcopy(fact)
        unreviewed['extraction']['method'] = 'pattern'
        self.assertFalse(fact_indexable(unreviewed, requirement)[0])

    def test_unb_spot_exception_does_not_become_blanket_application(self):
        requirement, fact = self.by_fact['fact-66250714f0a92808']
        self.assertEqual(self.source_pages(requirement), {('doc-01', 75)})
        self.assertEqual(fact['operator'], 'prohibited')
        self.assertIn('flächig', fact['subject']['label'])
        exception, = fact['exceptions']
        self.assertEqual(exception['concept'], {'role': 'method', 'id': 'spot_treatment'})
        self.assertTrue(exception['conditional'])
        self.assertIn('Zustimmung der uNB', exception['evidence']['quote'])
        self.assertNotIn('flächigen', exception['evidence']['quote'])
        # A boolean condition flag does not fabricate a structured approval fact.
        self.assertNotIn('condition_fact_ids', exception)

    def test_real_aelf_blanket_exception_keeps_its_existing_condition_and_rule(self):
        requirement, fact = self.by_fact['fact-6994c8f3b3e2f54a']
        self.assertEqual(self.source_pages(requirement), {('doc-04', 28)})
        exception, = fact['exceptions']
        self.assertEqual(exception['concept'], {'role': 'method', 'id': 'blanket_application'})
        self.assertEqual(exception['condition_fact_ids'], ['fact-952f8f648a486b48'])
        self.assertEqual(exception['rule_ids'], ['rule-3dd6094b810c7eb2'])

    def test_b34_liming_exception_is_canonical_and_source_bound(self):
        requirement, fact = self.by_fact['fact-2b2776feab673e59']
        self.assertEqual(self.source_pages(requirement), {('doc-04', 30)})
        exception, = fact['exceptions']
        self.assertEqual(fact['exception_status'], 'documented')
        self.assertEqual(exception['concept'], {'role': 'action', 'id': 'lime'})
        self.assertEqual(exception['applies_to'], [fact['subject']['id']])
        self.assertEqual(exception['evidence']['quote'], 'ausgenommen Kalkung')
        self.assertFalse(exception['conditional'])

    def test_exception_concepts_are_complete_and_validate_against_their_role(self):
        data = {'requirements': self.requirements, 'annotations': self.annotations}
        self.assertEqual(validate_compact_facts(data), [])
        self.assertTrue(any(f.get('exceptions') for _, f in self.by_fact.values()))
        for _, fact in self.by_fact.values():
            for exception in fact.get('exceptions', []):
                self.assertEqual(set(exception['concept']), {'role', 'id'})
        data, requirement = self.fixture('req-a864bb926562abef')
        requirement['structured']['facts'][0]['exceptions'][0]['concept']['role'] = 'material'
        self.assertTrue(any('wrong-role exception concept' in e for e in validate_compact_facts(data)))

    def test_material_identity_does_not_absorb_source_origin_or_approval(self):
        by_concept = {}
        for _, fact in self.by_fact.values():
            for exception in fact.get('exceptions', []):
                by_concept.setdefault(exception['concept']['id'], []).append(exception)
        solid = by_concept['solid_manure']
        self.assertTrue(any(e.get('qualifier') == 'almeigen' for e in solid))
        self.assertTrue(any(e.get('qualifier') == 'von Huf- und Klauentieren' for e in solid))
        for exception in by_concept['mineral_supplement']:
            self.assertEqual(exception['concept']['role'], 'material')
            self.assertTrue(exception['conditional'])
            self.assertIn('ökologischen Landbau', exception['qualifier'])

    def test_spot_treatment_keeps_the_source_specific_purpose(self):
        alpine = self.fact('fact-a2825bbcca9f9536')['exceptions'][0]
        self.assertTrue(alpine['conditional'])
        self.assertIn('zur Sicherung ökologisch wertvoller Bestände', alpine['qualifier'])
        strip = self.fact('fact-v10-dfd741ce5967965d')['exceptions'][0]
        self.assertEqual(strip['qualifier'], 'zur Unkrautbekämpfung')
        self.assertEqual(strip['concept'], {'role': 'method', 'id': 'spot_treatment'})

    def test_duplicate_canonical_exceptions_and_unqualified_self_exceptions_are_rejected(self):
        data, requirement = self.fixture('req-a864bb926562abef')
        fact = requirement['structured']['facts'][0]
        duplicate = copy.deepcopy(fact['exceptions'][0])
        duplicate['id'] = 'another_local_liming_id'
        fact['exceptions'].append(duplicate)
        self.assertTrue(any('duplicate canonical exception' in e for e in validate_compact_facts(data)))
        data, requirement = self.fixture('req-a864bb926562abef')
        fact = requirement['structured']['facts'][0]
        fact['exceptions'][0]['concept'] = {'role': 'action', 'id': 'fertilise'}
        self.assertTrue(any('cancels its own main action' in e for e in validate_compact_facts(data)))

    def test_links_cannot_point_to_another_requirement_or_unrelated_condition(self):
        data, requirement = self.fixture('req-d2ff226cb0b331a1')
        exception = next(f for f in requirement['structured']['facts'] if f.get('exceptions'))['exceptions'][0]
        exception['condition_fact_ids'] = ['fact-f7f6957ec422e33e']
        self.assertTrue(any('unique local IDs' in e for e in validate_compact_facts(data)))
        data, requirement = self.fixture('req-480f444f4a1b1c2d')
        exception = next(f for f in requirement['structured']['facts'] if f.get('exceptions'))['exceptions'][0]
        exception['condition_fact_ids'] = ['fact-ad53294d79fdf087']  # mowing date, not PSM approval
        self.assertTrue(any('do not belong' in e for e in validate_compact_facts(data)))

    def test_unless_rule_must_govern_the_same_main_fact(self):
        data, requirement = self.fixture('req-d2ff226cb0b331a1')
        requirement['structured']['rules'][0]['body']['fact_id'] = 'fact-952f8f648a486b48'
        self.assertTrue(any('govern this main fact' in e for e in validate_compact_facts(data)))

    def test_nrw_exception_preserves_all_existing_approval_and_purpose_conditions(self):
        requirement, fact = self.by_fact['fact-f9b26325238e5194']
        exception, = fact['exceptions']
        self.assertEqual(set(exception['condition_fact_ids']), {
            'fact-08c7d704a07df61b', 'fact-2ab7385730fc8a45',
            'fact-554ea6a4b26b14d6', 'fact-2587358a79b2894a',
        })
        rule = next(r for r in requirement['structured']['rules'] if r['id'] in exception['rule_ids'])
        self.assertEqual(rule['exception']['op'], 'all')

    def test_generic_percentage_subjects_have_explicit_denominators(self):
        for requirement, fact in self.by_fact.values():
            if fact['subject']['id'] != 'percentage':
                continue
            with self.subTest(fact=fact['id']):
                self.assertTrue(fact['scope']['numerator'])
                self.assertIn(fact['scope']['denominator'], BASES)
                self.assertNotEqual(fact['subject']['label'], 'Flächen- oder Bestandsanteil')
                constraint = next(c for c in requirement['constraints'] if c.get('fact_id') == fact['id'])
                for key in ('dimension', 'value', 'unit', 'modality', 'scope'):
                    self.assertEqual(constraint[key], fact[key])

    def test_seventy_percent_in_orchards_is_a_width_ratio(self):
        fact = self.fact('fact-e6621db0a6ce50a5')
        self.assertEqual((fact['dimension'], fact['value'], fact['unit']), ('width_ratio', 70, 'percent'))
        self.assertEqual(fact['scope']['denominator'], 'tree_row_spacing')
        self.assertNotIn('area_basis', fact['scope'])

    def test_pond_twenty_percent_limits_islands_not_the_whole_water_surface(self):
        for identifier in ('fact-20046b8cbf487dec', 'fact-53fcba6b5d407380'):
            fact = self.fact(identifier)
            self.assertEqual(fact['scope']['numerator'], 'Inselfläche')
            self.assertEqual(fact['scope']['denominator'], 'funded_area')
            self.assertEqual((fact['operator'], fact['value']), ('lte', 20))

    def test_annual_overrun_is_relative_to_the_requested_area(self):
        fact = self.fact('fact-46746fccece5e577')
        self.assertEqual(fact['scope']['denominator'], 'requested_area')
        self.assertEqual((fact['operator'], fact['value']), ('lte', 20))
        self.assertEqual(fact['modality'], 'condition')
        self.assertEqual(fact['temporal']['recurrence'], 'annual')
        # The separately existing absolute cap is still a different quantity.
        cap = self.fact('fact-31ef097da03a0b60')
        self.assertEqual((cap['value'], cap['unit']), (10, 'ha'))

    def test_seed_share_does_not_invent_a_mass_or_area_denominator(self):
        fact = self.fact('fact-565517ef10995d01')
        self.assertEqual(fact['scope']['denominator'], 'seed_mixture_total')
        self.assertEqual(fact['scope']['entity'], 'single_species')
        self.assertIn('jeweils einzeln', fact['scope']['numerator'])
        self.assertIn('keine Gewichts- oder Kornzahlbasis', fact['scope']['unresolved'])
        self.assertEqual((fact['value'], fact['max_value']), (0, 5))

    def test_winter_cover_separates_arable_and_conditional_permanent_crop_thresholds(self):
        requirement = self.by_requirement['req-c87ace137baef095']
        arable = self.fact('fact-58022dfa7ba2262a')
        permanent = self.fact('fact-da94498547e565f4')
        condition = self.fact('fact-854b9147f5150985')
        self.assertEqual(arable['scope']['denominator'], 'arable_area')
        self.assertEqual(permanent['scope']['denominator'], 'permanent_crop_area')
        self.assertEqual(arable['value'], permanent['value'])
        self.assertEqual((condition['kind'], condition['modality']), ('category', 'condition'))
        self.assertNotEqual(condition['subject'].get('normalized', {}).get('action'), 'apply_for_funding')
        self.assertEqual(permanent['scope']['crop_codes'], ['750', '811', '817', '819', '824', '825', '851', '852'])
        self.assertIn('außerhalb Bayerns', permanent['scope']['extent'])
        rule = next(r for r in requirement['structured']['rules'] if r['id'] == 'rule-d635122ae6598c9d')
        self.assertEqual(rule['condition'], {'op': 'fact', 'fact_id': condition['id']})
        self.assertEqual(rule['then'], {'op': 'fact', 'fact_id': permanent['id']})


if __name__ == '__main__':
    unittest.main()
