"""PDF selection must work both locally and with only SCE source files."""
import copy
import hashlib
from pathlib import Path
import tempfile
import unittest

from tools.pdf_files import publish_pdfs, source_path, validate_pdf_files


class PdfFileTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.small = b'%PDF-small source'
        self.large = b'%PDF-high quality original'
        self.doc = {'id': 'doc-example', 'url': 'pdf/doc-example.pdf',
                    'sha256': self.digest(self.small), 'pdf_files': {
                        'source': self.metadata(self.small, 'compressed'),
                        'viewer': dict(self.metadata(self.large, 'original'),
                                       compatible_with=self.digest(self.small))}}
        self.write('source', self.small)

    @staticmethod
    def digest(value):
        return hashlib.sha256(value).hexdigest()

    def metadata(self, value, kind):
        return {'sha256': self.digest(value), 'bytes': len(value), 'kind': kind}

    def write(self, variant, value):
        path = source_path(self.root, self.doc, variant)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(value)
        return path

    def test_export_with_no_viewer_or_web_directory_builds_from_small_source(self):
        self.assertEqual(validate_pdf_files(self.doc, self.root, True), [])
        publish_pdfs(self.root, [self.doc])
        self.assertEqual((self.root/'web/pdf/doc-example.pdf').read_bytes(), self.small)
        self.assertEqual(self.doc['pdf_variant'], 'source')
        self.assertEqual(self.doc['sha256'], self.digest(self.small))

    def test_viewer_is_preferred_and_only_projection_identity_changes(self):
        self.write('viewer', self.large)
        canonical = copy.deepcopy(self.doc)
        publish_pdfs(self.root, [self.doc])
        self.assertEqual((self.root/'web/pdf/doc-example.pdf').read_bytes(), self.large)
        self.assertEqual(self.doc['sha256'], self.digest(self.large))
        self.assertEqual(canonical['sha256'], self.digest(self.small))
        self.assertEqual(self.doc['pdf_variant'], 'viewer')
        self.assertEqual(validate_pdf_files(self.doc, self.root, True), [])

    def test_removing_optional_viewer_replaces_stale_high_quality_cache(self):
        viewer = self.write('viewer', self.large)
        canonical = copy.deepcopy(self.doc)
        publish_pdfs(self.root, [self.doc])
        viewer.unlink()
        publish_pdfs(self.root, [canonical])
        self.assertEqual((self.root/'web/pdf/doc-example.pdf').read_bytes(), self.small)

    def test_corrupt_or_incompatible_viewer_does_not_overwrite_existing_cache(self):
        publish_pdfs(self.root, [copy.deepcopy(self.doc)])
        path = self.write('viewer', b'bad')
        for compatible in [False, True]:
            with self.subTest(compatible=compatible):
                path.write_bytes(self.large if not compatible else b'bad')
                self.doc['pdf_files']['viewer']['compatible_with'] = (
                    self.digest(self.small) if compatible else '0'*64)
                with self.assertRaises(ValueError):
                    publish_pdfs(self.root, [self.doc])
                self.assertEqual((self.root/'web/pdf/doc-example.pdf').read_bytes(), self.small)

    def test_generated_pdf_never_substitutes_for_missing_canonical_source(self):
        publish_pdfs(self.root, [copy.deepcopy(self.doc)])
        source_path(self.root, self.doc).unlink()
        with self.assertRaises(ValueError):
            publish_pdfs(self.root, [self.doc])

    def test_undeclared_viewer_and_unsafe_paths_are_rejected(self):
        self.write('viewer', self.large)
        del self.doc['pdf_files']['viewer']
        self.assertIn('undeclared viewer', ' '.join(validate_pdf_files(self.doc, self.root)))
        self.doc['url'] = 'pdf/../../outside.pdf'
        with self.assertRaises(ValueError):
            source_path(self.root, self.doc)

    def test_check_does_not_create_generated_files_and_hashes_small_source(self):
        self.write('source', b'corrupt')
        self.assertTrue(validate_pdf_files(self.doc, self.root, True))
        self.assertFalse((self.root/'web').exists())

    def test_only_obsolete_generated_pdfs_are_removed(self):
        target = self.root/'web/pdf'
        target.mkdir(parents=True)
        (target/'old.pdf').write_bytes(b'old')
        (target/'keep.txt').write_text('keep', encoding='utf-8')
        publish_pdfs(self.root, [self.doc])
        self.assertFalse((target/'old.pdf').exists())
        self.assertTrue((target/'keep.txt').exists())


if __name__ == '__main__':
    unittest.main()
