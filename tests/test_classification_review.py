"""Current review coverage includes all original editions without false claims."""
import copy
import unittest

from tools.build_catalog import load_catalogue
from tools.validate_classification_review import validate_classification_review, classification_coverage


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
        originals = [d for d in coverage['documents'] if d['document_id'] in {f'doc-{i:02d}' for i in range(1, 19)}]
        self.assertEqual(18, len(originals))
        self.assertEqual(len(self.data['documents']), len(coverage['documents']))
        self.assertEqual(len(self.data['measures']), len(coverage['measures']))
        self.assertEqual(306, sum(d['expected_pages'] for d in originals))
        self.assertEqual(306, sum(d['pdf_reviewed_pages'] for d in originals))
        self.assertEqual(sum(d['page_count'] for d in self.data['documents']), coverage['summary']['expected_pages'])
        self.assertTrue(all(d['pdf_reviewed_pages'] <= d['expected_pages'] for d in coverage['documents']))
        self.assertEqual(all(d['pdf_reviewed_pages'] == d['expected_pages'] for d in coverage['documents']),
                         coverage['summary']['original_pdf_review_complete'])
        self.assertEqual({m['id'] for m in self.data['measures']},
                         {m['measure_id'] for m in coverage['measures']})
        self.assertTrue(all(d['source_status']=='available_original' for d in coverage['documents']))
        self.assertTrue(all(d['review_status'] in {'pdf_text', 'pdf_text_and_layout'}
                            for d in coverage['documents']))
        full_docs = {d['document_id'] for d in coverage['documents'] if d['pdf_reviewed_pages'] == d['expected_pages']}
        for measure in coverage['measures']:
            self.assertEqual(set(measure['document_ids']) <= full_docs, measure['original_pdf_review_complete'])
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
        # A completed review may legitimately contain zero open questions.
        issue = {'id': 'test-open-context', 'status': 'mapping_open', 'scheme': 'jrc_csp',
                 'measure_ids': [self.data['measures'][0]['id']],
                 'source_refs': [self.data['annotations'][0]['id']],
                 'reason': 'Test question', 'secured': 'Document read',
                 'dependency': 'Exact definition', 'resolution': 'Verify definition'}
        self.assertTrue(any('unknown evidence' in e for e in self.mutation_errors(
            lambda r: r['open_contexts'].append({**issue, 'source_refs': ['unavailable-source']}))))
        self.assertTrue(any('unknown measure' in e for e in self.mutation_errors(
            lambda r: r['open_contexts'].append({**issue, 'measure_ids': ['invented']}))))

    def test_partial_supplement_reading_is_not_reported_as_full_pdf_review(self):
        data = copy.deepcopy(self.data)
        data['documents'].append({'id': 'test-partial-source', 'page_count': 10})
        data['classification_review']['documents'].append({
            'document_id': 'test-partial-source', 'source_status': 'available_original',
            'review_status': 'pdf_text', 'pdf_reviewed_ranges': [[3, 4]],
        })
        coverage = classification_coverage(data)
        row = next(d for d in coverage['documents'] if d['document_id'] == 'test-partial-source')
        self.assertEqual(2, row['pdf_reviewed_pages'])
        self.assertEqual(10, row['expected_pages'])
        self.assertFalse(coverage['summary']['original_pdf_review_complete'])

    def test_supplementary_assertion_anchors_are_on_actually_reviewed_pages(self):
        supplemental = {row['document_id'] for row in self.data.get('source_supplements', {}).get('sources', [])}
        reviews = {row['document_id']: row for row in self.data['classification_review']['documents']}
        annotations = {row['id']: row for row in self.data['annotations']}
        for assertion in self.data['classification_assertions']['assertions']:
            for ref in assertion['source_refs']:
                anchor = annotations[ref]
                if anchor['doc'] in supplemental:
                    self.assertTrue(any(start <= anchor['page'] <= end
                                        for start, end in reviews[anchor['doc']]['pdf_reviewed_ranges']),
                                    assertion['id'] + ': source page was not recorded as read')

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
