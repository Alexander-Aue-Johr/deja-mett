"""The review ledger must remain tied to the actual source edition and contexts."""
import copy
import unittest

from tools.build_catalog import load_catalogue
from tools.validate_animal_review import validate_animal_review


class AnimalReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_catalogue()

    def test_complete_review_covers_each_physical_source_and_measure_once(self):
        self.assertEqual([], validate_animal_review(self.data))
        review = self.data['animal_review']
        self.assertEqual(306, sum(end-start+1 for doc in review['documents']
                                  for start, end in doc['text_reviewed_ranges']))
        self.assertEqual(49, sum(len(doc['layout_reviewed_pages']) for doc in review['documents']))
        self.assertEqual(458, sum(len(group['measure_ids']) for group in review['measure_contexts']))
        limited = [mid for group in review['measure_contexts']
                   if group['status'] == 'reviewed_available_context_only' for mid in group['measure_ids']]
        self.assertEqual(90, len(limited))
        self.assertEqual('machine_reviewed', review['review_status'])

    def mutation_errors(self, change):
        data = copy.deepcopy(self.data)
        change(data['animal_review'])
        return validate_animal_review(data)

    def test_wrong_source_edition_and_out_of_range_pages_are_rejected(self):
        self.assertTrue(any('checksum' in error for error in self.mutation_errors(
            lambda r: r['documents'][0].update(source_sha256='0'*64))))
        self.assertTrue(any('invalid reviewed range' in error for error in self.mutation_errors(
            lambda r: r['documents'][0].update(text_reviewed_ranges=[[1, 999]]))))
        self.assertTrue(any('overlapping' in error for error in self.mutation_errors(
            lambda r: r['documents'][0]['text_reviewed_ranges'].append([1, 2]))))

    def test_missing_or_duplicate_measure_context_cannot_claim_complete_coverage(self):
        self.assertTrue(any('each measure context' in error for error in self.mutation_errors(
            lambda r: r['measure_contexts'][0]['measure_ids'].pop())))
        self.assertTrue(any('each measure context' in error for error in self.mutation_errors(
            lambda r: r['measure_contexts'][1]['measure_ids'].append(r['measure_contexts'][0]['measure_ids'][0]))))

    def test_open_cases_need_reachable_evidence_and_matching_taxonomy_version(self):
        self.assertTrue(any('unknown open-context evidence' in error for error in self.mutation_errors(
            lambda r: r['open_contexts'][0].update(source_refs=['unavailable-source']))))
        self.assertTrue(any('taxonomy version' in error for error in self.mutation_errors(
            lambda r: r.update(taxonomy_version='unverified-latest'))))

    def test_missing_review_is_allowed_only_without_animal_assertions(self):
        data = copy.deepcopy(self.data)
        data.pop('animal_review')
        self.assertTrue(validate_animal_review(data))
        data['classification_assertions']['assertions'] = [a for a in data['classification_assertions']['assertions']
                                                         if a['scheme'] != 'eurostat_animals']
        self.assertEqual([], validate_animal_review(data))


if __name__ == '__main__':
    unittest.main()
