"""Current review coverage includes all original editions without false claims."""
import copy
import unittest

from tools.build_catalog import load_catalogue
from tools.validate_classification_review import validate_classification_review


class ClassificationReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_catalogue()

    def mutation_errors(self, change):
        data = copy.deepcopy(self.data)
        change(data['classification_review'])
        return validate_classification_review(data)

    def test_current_inventory_covers_every_source_and_measure(self):
        self.assertEqual([], validate_classification_review(self.data))
        coverage = self.data['classification_coverage']
        self.assertEqual(18, len(coverage['documents']))
        self.assertEqual(458, len(coverage['measures']))
        self.assertEqual(306, coverage['summary']['expected_pages'])
        self.assertEqual(306, coverage['summary']['pdf_reviewed_pages'])
        self.assertTrue(coverage['summary']['original_pdf_review_complete'])
        self.assertEqual({m['id'] for m in self.data['measures']},
                         {m['measure_id'] for m in coverage['measures']})
        self.assertTrue(all(d['source_status']=='available_original' for d in coverage['documents']))
        self.assertTrue(all(d['review_status'] in {'pdf_text', 'pdf_text_and_layout'}
                            for d in coverage['documents']))
        self.assertTrue(all(m['original_pdf_review_complete'] for m in coverage['measures']))
        for assertion in self.data['classification_assertions']['assertions']:
            with self.subTest(assertion=assertion['id']):
                self.assertIn(assertion['context']['review']['source'],
                              {'pdf_text', 'pdf_text_and_layout'})
                self.assertEqual('not_reviewed', assertion['context']['review']['human'])

    def test_missing_and_duplicate_document_reviews_are_rejected(self):
        for change in (lambda r: r['documents'].pop(),
                       lambda r: r['documents'].append(copy.deepcopy(r['documents'][0]))):
            self.assertTrue(any('every original document' in e for e in self.mutation_errors(change)))

    def test_missing_original_never_claims_physical_review(self):
        self.assertTrue(any('missing PDF' in e for e in self.mutation_errors(
            lambda r: r['documents'][0].update(source_status='missing_original',
                                               review_status='pdf_text_and_layout'))))
        self.assertTrue(any('missing/unreadable' in e for e in self.mutation_errors(
            lambda r: r['documents'][0].update(source_status='missing_original',
                                               pdf_reviewed_ranges=[[1, 2]]))))
        self.assertTrue(any('invalid PDF review page range' in e for e in self.mutation_errors(
            lambda r: r['documents'][0].update(pdf_reviewed_ranges=[[1, 999]]))))

    def test_open_cases_need_current_reachable_evidence(self):
        self.assertTrue(any('unknown evidence' in e for e in self.mutation_errors(
            lambda r: r['open_contexts'][0].update(source_refs=['unavailable-source']))))
        self.assertTrue(any('unknown measure' in e for e in self.mutation_errors(
            lambda r: r['open_contexts'][0].update(measure_ids=['invented']))))

    def test_shared_context_contract_requires_shared_review(self):
        data = copy.deepcopy(self.data)
        data.pop('classification_review')
        self.assertTrue(validate_classification_review(data))
        self.assertNotIn('animal_review', self.data)

    def test_derived_coverage_cannot_silently_omit_a_measure(self):
        data = copy.deepcopy(self.data)
        data['classification_coverage']['measures'].pop()
        self.assertTrue(any('coverage differs' in e for e in validate_classification_review(data)))


if __name__ == '__main__':
    unittest.main()
