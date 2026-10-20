"""Supplemental editions must remain an inventory, with verifiable provenance."""
import copy
import unittest

from tools.source_supplements import validate_source_supplements


def fixture():
    return {
        'documents': [{'id': 'doc-supp-test', 'url': 'pdf/doc-supp-test.pdf', 'page_count': 4,
                       'sha256': 'a' * 64,
                       'provenance': {'publisher': 'Ministerium', 'original_title': 'Merkblatt',
                                      'edition': '2023', 'original_url': 'https://example.org/source.pdf',
                                      'download_url': 'https://example.org/source.pdf', 'retrieved_at': '2026-10-20'}}],
        'measures': [{'id': 'known-edition', 'edition': '2023'}],
        'source_supplements': {'schema_version': '1.0.0', 'sources': [{
            'document_id': 'doc-supp-test', 'purpose': 'Konkrete Teilnahmebedingung prüfen.',
            'measure_ids': ['known-edition'], 'inventory': [
                {'code': 'A1', 'title': 'Weitere Maßnahme', 'edition': '2024', 'pages': [3, 4],
                 'status': 'not_imported'},
                {'code': 'A2', 'title': 'Erfasste Maßnahme', 'edition': '2023', 'pages': [2],
                 'status': 'already_present', 'existing_measure_ids': ['known-edition']},
            ]}]},
    }


class SourceSupplementTests(unittest.TestCase):
    def test_inventory_is_valid_without_creating_a_measure(self):
        data = fixture()
        before = copy.deepcopy(data['measures'])
        self.assertEqual([], validate_source_supplements(data))
        self.assertEqual(before, data['measures'])

    def test_missing_provenance_and_out_of_document_page_are_rejected(self):
        data = fixture(); data['documents'][0]['provenance'].pop('edition')
        self.assertTrue(any('missing edition' in e for e in validate_source_supplements(data)))
        data = fixture(); data['source_supplements']['sources'][0]['inventory'][0]['pages'] = [5]
        self.assertTrue(any('inventory page' in e for e in validate_source_supplements(data)))

    def test_existing_edition_cannot_be_counted_as_new(self):
        data = fixture()
        data['source_supplements']['sources'][0]['inventory'][1]['status'] = 'not_imported'
        self.assertTrue(any('unimported edition' in e for e in validate_source_supplements(data)))
        data = fixture()
        data['source_supplements']['sources'][0]['inventory'][1]['existing_measure_ids'] = []
        self.assertTrue(any('needs measure reference' in e for e in validate_source_supplements(data)))

    def test_unknown_target_or_duplicate_source_is_rejected(self):
        data = fixture(); data['source_supplements']['sources'][0]['measure_ids'] = ['invented']
        self.assertTrue(any('target measures' in e for e in validate_source_supplements(data)))
        data = fixture(); data['source_supplements']['sources'] *= 2
        self.assertTrue(any('duplicate document' in e for e in validate_source_supplements(data)))

    def test_original_pdf_bytes_and_paths_cannot_be_added_twice(self):
        data = fixture()
        data['documents'].append({'id': 'existing', 'url': 'pdf/doc-01.pdf', 'sha256': 'a' * 64})
        self.assertTrue(any('duplicate PDF bytes' in e for e in validate_source_supplements(data)))
        data['documents'][-1]['sha256'] = 'b' * 64
        data['documents'][-1]['url'] = 'pdf/doc-supp-test.pdf'
        self.assertTrue(any('path collides' in e for e in validate_source_supplements(data)))


if __name__ == '__main__':
    unittest.main()
