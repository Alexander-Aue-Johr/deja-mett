"""A derived viewer PDF must not lose or misidentify its source."""
import copy
import hashlib
import tempfile
import unittest
from pathlib import Path

from tools.document_representations import validate_document_representation


class DocumentRepresentationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        original, derived = b'%PDF-original', b'%PDF-derived'
        self.archive = self.root / 'source_archive/example/original.pdf'
        self.archive.parent.mkdir(parents=True)
        self.archive.write_bytes(original)
        active = self.root / 'web/pdf/example.pdf'
        active.parent.mkdir(parents=True)
        active.write_bytes(derived)
        self.document = {
            'id': 'example', 'url': 'pdf/example.pdf', 'page_count': 2,
            'sha256': hashlib.sha256(derived).hexdigest(),
            'representation': {
                'kind': 'text_reconstruction', 'archive_path': 'source_archive/example/original.pdf',
                'original_sha256': hashlib.sha256(original).hexdigest(),
                'original_bytes': len(original), 'derived_bytes': len(derived), 'changed_pages': [2],
            },
        }

    def test_original_and_working_copy_have_separate_identity(self):
        self.assertEqual([], validate_document_representation(self.document, self.root, True))
        legacy = copy.deepcopy(self.document)
        del legacy['representation']
        self.assertEqual([], validate_document_representation(legacy, self.root, True))

    def test_missing_or_changed_original_is_not_accepted(self):
        self.archive.write_bytes(b'%PDF-changed!')
        self.assertTrue(validate_document_representation(self.document, self.root, True))
        self.archive.unlink()
        self.assertTrue(validate_document_representation(self.document, self.root))

    def test_archive_cannot_escape_into_web_or_parent_directories(self):
        for path in ['../original.pdf', 'web/pdf/original.pdf', 'source_archive/../original.pdf']:
            self.document['representation']['archive_path'] = path
            self.assertTrue(validate_document_representation(self.document, self.root, True))

    def test_changed_pages_and_working_copy_size_are_checked(self):
        for pages in [[0], [3], [1, 1], [True]]:
            self.document['representation']['changed_pages'] = pages
            self.assertTrue(validate_document_representation(self.document, self.root))
        self.document['representation']['changed_pages'] = [2]
        self.document['representation']['derived_bytes'] += 1
        self.assertTrue(validate_document_representation(self.document, self.root))

    def test_source_only_export_can_omit_archive_but_never_ignore_present_corruption(self):
        source = self.root/'sources/pdf/example.pdf'
        source.parent.mkdir(parents=True)
        source.write_bytes(b'%PDF-derived')
        self.document['pdf_files'] = {'source': {'kind': 'text_reconstruction'}}
        self.archive.unlink()
        self.assertEqual([], validate_document_representation(self.document, self.root, True))
        self.archive.write_bytes(b'corrupted archive')
        self.assertTrue(validate_document_representation(self.document, self.root, True))
