"""Download failure must never corrupt or replace an existing original."""
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from download_source_pdfs import download_document, source_documents, target_path

PDF = b'%PDF-1.7\nfixture bytes for transport validation\n%%EOF\n'


def document():
    return {'id': 'doc-supp-test', 'url': 'pdf/doc-supp-test.pdf',
            'sha256': hashlib.sha256(PDF).hexdigest(),
            'provenance': {'download_url': 'https://example.org/original.pdf'}}


class Response(io.BytesIO):
    status = 200

    def __init__(self, content):
        super().__init__(content)
        self.headers = {'Content-Length': str(len(content))}

    def geturl(self):
        return 'https://example.org/original.pdf'


class PdfDownloadTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.doc = document()

    def download(self, content, **kwargs):
        return download_document(self.root, self.doc, opener=lambda *_args, **_kwargs: Response(content),
                                 attempts=1, sleep=lambda _seconds: None, **kwargs)

    def test_original_download_targets_optional_viewer_not_compressed_source(self):
        small = b'%PDF-small working copy'
        self.doc['sha256'] = hashlib.sha256(small).hexdigest()
        self.doc['pdf_files'] = {
            'source': {'sha256': self.doc['sha256'], 'bytes': len(small), 'kind': 'compressed'},
            'viewer': {'sha256': hashlib.sha256(PDF).hexdigest(), 'bytes': len(PDF),
                       'kind': 'original', 'compatible_with': self.doc['sha256']}}
        source = self.root/'sources/pdf/doc-supp-test.pdf'
        source.parent.mkdir(parents=True)
        source.write_bytes(small)
        self.assertEqual(self.download(PDF), 'geladen')
        self.assertEqual(source.read_bytes(), small)
        self.assertEqual((self.root/'sources/pdf-viewer/doc-supp-test.pdf').read_bytes(), PDF)

    def test_verified_download_and_repeat_use_exact_same_bytes(self):
        self.assertEqual('geladen', self.download(PDF))
        self.assertEqual(PDF, target_path(self.root, self.doc).read_bytes())
        def forbidden(*_args, **_kwargs):
            self.fail('Matching existing PDF must not be downloaded again')
        self.assertEqual('vorhanden', download_document(self.root, self.doc, opener=forbidden))
        self.assertEqual(['doc-supp-test.pdf'], [p.name for p in (self.root / 'web/pdf').iterdir()])

    def test_html_http_200_and_changed_pdf_are_rejected_without_leftovers(self):
        for payload in (b'<html>rate limit</html>', b'%PDF-1.7 changed original'):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                self.download(payload)
            self.assertFalse(target_path(self.root, self.doc).exists())
            self.assertEqual([], list((self.root / 'web/pdf').iterdir()))

    def test_existing_different_file_is_not_overwritten(self):
        target = target_path(self.root, self.doc)
        target.parent.mkdir(parents=True)
        target.write_bytes(b'local original')
        with self.assertRaisesRegex(ValueError, 'bleibt unverändert'):
            self.download(PDF)
        self.assertEqual(b'local original', target.read_bytes())

    def test_transient_incomplete_response_is_retried_before_publication(self):
        calls = []
        def opener(*_args, **_kwargs):
            calls.append(1)
            return Response(PDF[:12] if len(calls) == 1 else PDF)
        self.assertEqual('geladen', download_document(self.root, self.doc, attempts=2, opener=opener,
                                                      sleep=lambda _seconds: None))
        self.assertEqual(2, len(calls))
        self.assertEqual(PDF, target_path(self.root, self.doc).read_bytes())

    def test_truncated_response_continues_at_exact_byte_offset(self):
        calls = []
        def opener(request, **_kwargs):
            calls.append(request)
            if len(calls) == 1:
                response = Response(PDF[:17])
                response.headers['Content-Length'] = str(len(PDF))
                return response
            self.assertEqual('bytes=17-1048592', request.get_header('Range'))
            response = Response(PDF[17:]); response.status = 206
            response.headers['Content-Range'] = f'bytes 17-{len(PDF)-1}/{len(PDF)}'
            return response
        self.assertEqual('geladen', download_document(self.root, self.doc, attempts=1, opener=opener))
        self.assertEqual(PDF, target_path(self.root, self.doc).read_bytes())

    def test_wrong_range_is_rejected_without_publishing_partial_bytes(self):
        calls = []
        def opener(*_args, **_kwargs):
            calls.append(1)
            if len(calls) == 1:
                response = Response(PDF[:17]); response.headers['Content-Length'] = str(len(PDF))
            else:
                response = Response(PDF[17:]); response.status = 206
                response.headers['Content-Range'] = f'bytes 18-{len(PDF)-1}/{len(PDF)}'
            return response
        with self.assertRaisesRegex(ValueError, 'Bytebereich'):
            download_document(self.root, self.doc, attempts=1, opener=opener)
        self.assertFalse(target_path(self.root, self.doc).exists())

    def test_old_originals_are_not_selected_and_paths_cannot_escape_pdf_folder(self):
        data = self.root / 'data'; data.mkdir()
        (data / 'documents.json').write_text(json.dumps([
            {'id': 'doc-01', 'url': 'pdf/doc-01.pdf'}, self.doc]), encoding='utf-8')
        (data / 'source_supplements.json').write_text(json.dumps({
            'sources': [{'document_id': self.doc['id']}]}), encoding='utf-8')
        self.assertEqual([self.doc], source_documents(self.root))
        with self.assertRaises(ValueError):
            source_documents(self.root, ['doc-01'])
        for path in ('pdf/../../outside.pdf', '/absolute.pdf', 'pdf/doc-01.pdf'):
            with self.subTest(path=path), self.assertRaises(ValueError):
                target_path(self.root, {**self.doc, 'url': path})


if __name__ == '__main__':
    unittest.main()
