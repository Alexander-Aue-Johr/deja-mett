"""Regression checks for the new role-safe, source-bound compact statements."""
import copy
import unittest

from tools.build_catalog import load_catalogue
from tools.validate_compact_facts import validate_compact_facts
from tools.validate_classification_filter_policy import validate_classification_filter_policy
from tools.validate_classification_assertions import validate_classification_assertions


class CompactFactsV10Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load_catalogue()

    def sample(self):
        data = {'annotations':self.catalogue['annotations'], 'requirements':copy.deepcopy(self.catalogue['requirements'])}
        requirement = next(r for r in data['requirements'] if r['id']=='req-9020741d4d3e7da7')
        return data, requirement['structured']['facts'][0]

    def test_complete_catalogue_compact_statements_are_valid(self):
        self.assertEqual(validate_compact_facts(self.catalogue), [])
        self.assertEqual(validate_classification_filter_policy(self.catalogue), [])

    def test_group_cannot_misuse_item_as_operator_or_group_id(self):
        data, fact = self.sample()
        fact['subject']['items'][0]['operator']='permitted'
        fact['subject']['id']=fact['subject']['items'][0]['id']
        errors=validate_compact_facts(data)
        self.assertTrue(any('modality belongs' in error for error in errors))
        self.assertTrue(any('impersonate' in error for error in errors))

    def test_exception_target_is_local_and_conditional_is_not_a_string(self):
        data, fact = self.sample()
        fact['exceptions'][0]['applies_to']=['other_measure']
        fact['exceptions'][1]['conditional']='true'
        errors=validate_compact_facts(data)
        self.assertTrue(any('applies_to must reference' in error for error in errors))
        self.assertTrue(any('conditional boolean' in error for error in errors))

    def test_missing_review_cannot_claim_absence_of_exceptions(self):
        data, fact = self.sample()
        fact['exception_status']='reviewed_none'
        self.assertTrue(any('cannot contain' in error for error in validate_compact_facts(data)))
        fact['exception_status']='unreviewed'
        self.assertTrue(any('require documented status' in error for error in validate_compact_facts(data)))

    def test_exception_evidence_must_match_exact_unchanged_source(self):
        data, fact = self.sample()
        fact['exceptions'][0]['evidence']['quote']='Unbelegter Zusatz'
        self.assertTrue(any('quote differs' in error for error in validate_compact_facts(data)))

    def test_cross_requirement_evidence_requires_actual_other_text_and_reference(self):
        data, _ = self.sample()
        fact=next(r for r in data['requirements'] if r['id']=='req-2eb7b4ff514c664d')['structured']['facts'][0]
        exception=next(e for e in fact['exceptions'] if e['label']=='Schwefeldüngung')
        self.assertEqual(validate_compact_facts(data), [])
        exception['evidence']['requirement_id']='req-9020741d4d3e7da7'
        self.assertTrue(any('cross-requirement' in error or 'quote differs' in error for error in validate_compact_facts(data)))

    def test_v10_cannot_silently_fall_back_to_unreviewed_facet_policy(self):
        data={**self.catalogue,'release_version':'10.0.0'}
        data.pop('classification_filter_policy')
        self.assertTrue(validate_classification_filter_policy(data))
        data={**self.catalogue,'classification_filter_policy':copy.deepcopy(self.catalogue['classification_filter_policy'])}
        data['classification_filter_policy']['hierarchy']['jrc']['nodes'][0]['parent']=data['classification_filter_policy']['hierarchy']['jrc']['nodes'][0]['id']
        self.assertTrue(any('cyclic' in error for error in validate_classification_filter_policy(data)))

    def test_bundle_cannot_join_different_meanings_or_unrelated_source_facts(self):
        data={**self.catalogue,'classification_assertions':copy.deepcopy(self.catalogue['classification_assertions'])}
        bundle=data['classification_assertions']['reviewed_fact_bundles'][0]
        bundle['fact_ids'].append('unknown-fact')
        self.assertTrue(validate_classification_assertions(data))


if __name__ == '__main__':
    unittest.main()
