"""Regression safeguards for the individually reviewed doc-01/doc-02 patch."""
import copy
import hashlib
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result

review = module('tools/review_v3_a.py', 'review_v3_a')
structure = module('tools/structure_requirements.py', 'structure_requirements')

class IndividualReviewPatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.patch = review.build_patch()
        cls.by_id = {p['requirement_id']: p for p in cls.patch}
        cls.by_number = {r['n']: cls.by_id[r['id']] for r in review.ROWS}

    def test_all_original_rows_have_exactly_one_audited_decision(self):
        self.assertEqual(len(self.patch), 683)
        self.assertEqual(set(self.by_id), {r['id'] for r in review.ROWS})
        for row in review.ROWS:
            p = self.by_id[row['id']]
            self.assertEqual(p['input_sha256'], hashlib.sha256(row['text'].encode()).hexdigest())
            self.assertEqual(p['review']['method'], 'individual_text_review_v3')
            self.assertGreater(len(p['review']['reason']), 35)
            self.assertEqual(bool(p['facts']), p['review']['status'] == 'reviewed_structured')

    def test_existing_schema_accepts_evidence_and_rule_links(self):
        reconstructed=[]
        for row in review.ROWS:
            p=self.by_id[row['id']]
            reconstructed.append({'id':row['id'],'text':row['text'],'source_refs':row['source_refs'],
                                  'constraints':[], 'structured':{'facts':p['facts'],'rules':p['rules']}})
        self.assertEqual(structure.validate(reconstructed), [])

    def test_build_is_idempotent_without_mutating_decisions(self):
        before=copy.deepcopy(review.DECISIONS)
        self.assertEqual(self.patch,review.build_patch())
        self.assertEqual(before,review.DECISIONS)
        self.assertEqual(json.loads((ROOT/'data/review_v3_a.json').read_text(encoding='utf-8')),self.patch)

    def test_summer_pond_limit_is_real_share_with_first_year_scope(self):
        facts=self.by_number[339]['facts']
        limit=next(f for f in facts if f['kind']=='quantity')
        self.assertEqual((limit['operator'],limit['value'],limit['unit']),('lte',50,'percent'))
        self.assertIn('ersten Verpflichtungsjahr',limit['temporal']['within'])
        window=next(f for f in facts if f['kind']=='date')
        self.assertEqual((window['value'],window['max_value']),('05-01','09-01'))

    def test_references_tariffs_and_fragments_do_not_become_numeric_obligations(self):
        for row in [15,510,519,573,606,621,641,674]:
            self.assertEqual(self.by_number[row]['facts'],[])
            self.assertEqual(self.by_number[row]['review']['status'],'reviewed_no_fact')
        for row in [672,678]:
            self.assertEqual(self.by_number[row]['facts'],[])
            self.assertEqual(self.by_number[row]['review']['status'],'reviewed_ambiguous')
        self.assertEqual(self.by_number[224]['review']['status'],'reviewed_context')
        self.assertTrue(all(f['kind']=='action' for f in self.by_number[474]['facts']))
        self.assertEqual(self.by_number[295]['facts'][0]['value'],4000)

    def test_documentation_cost_is_not_a_documentation_duty(self):
        facts=self.by_number[438]['facts']
        self.assertEqual(len(facts),1)
        self.assertEqual((facts[0]['kind'],facts[0]['modality']),('category','definition'))
        self.assertEqual(facts[0]['value'],'Dokumentation')

    def test_prior_use_is_a_minimum_and_winter_crop_is_frequency_not_diversity(self):
        for row in [134,177,232,238,556,570]:
            fact=next(f for f in self.by_number[row]['facts'] if f['kind']=='duration')
            self.assertEqual((fact['operator'],fact['value'],fact['unit']),('gte',2,'year'))
        winter=self.by_number[188]['facts'][0]
        self.assertEqual((winter['kind'],winter['dimension'],winter['value']),('frequency','frequency',2))
        diversity=self.by_number[526]['facts'][0]
        self.assertEqual((diversity['kind'],diversity['dimension'],diversity['value']),('quantity','crop_count',5))

    def test_alternative_management_keeps_any_instead_of_all(self):
        rule=self.by_number[563]['rules'][0]
        self.assertEqual(rule['body']['op'],'all')
        self.assertEqual(rule['body']['args'][0]['op'],'any')
        self.assertEqual(len(rule['body']['args'][0]['args']),3)
        self.assertEqual(self.by_number[102]['rules'][0]['body']['op'],'any')

if __name__=='__main__':
    unittest.main()
