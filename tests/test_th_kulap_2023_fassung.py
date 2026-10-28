"""Shared inventory and edition contract for all twenty procedures."""
import unittest
import hashlib
from th_kulap_2023_support import FAMILIES, DOC, PDF, TH_PDF_SHA256, read


class EditionTests(unittest.TestCase):
    def test_original_pdf_checksum(self):
        raw = PDF.read_bytes()
        self.assertEqual(len(raw), 694693)
        self.assertEqual(hashlib.sha256(raw).hexdigest(), TH_PDF_SHA256)
        document = next(row for row in read('documents.json') if row['id'] == DOC)
        self.assertEqual(document['sha256'], TH_PDF_SHA256)
        self.assertEqual(document['page_count'], 56)

    def test_all_twenty_procedures_retain_source_edition_and_scope(self):
        measures = [read(f'measures/th-2023-kulap-{slug}-2023.json') for slug in FAMILIES]
        self.assertEqual(len({m['id'] for m in measures}), 20)
        for slug, measure in zip(FAMILIES, measures):
            with self.subTest(measure=measure['id']):
                expected_code = {'oel1': 'ÖL1', 'oel2': 'ÖL2'}.get(slug, slug.upper())
                self.assertEqual(measure['code'], expected_code)
                self.assertEqual((measure['region'], measure['period_id']), ('TH', 'p2023'))
                self.assertEqual(measure['source_documents'], [DOC])
                self.assertEqual(measure['extraction_status'], 'partial')
                self.assertIn('Erstveröffentlichung 2023', measure['edition'])
                self.assertIn('21.12.2022', measure['edition'])
                self.assertIn('14.05.2024 nicht eingearbeitet', measure['edition'])
                self.assertTrue(measure['id'].endswith('-2023'))
                self.assertTrue(measure['code_source_refs'])


if __name__ == '__main__':
    unittest.main()
