#!/usr/bin/env python3
"""Download the supplementary original PDFs into this Deja-METT project.

Run: python download_source_pdfs.py
Requires only Python 3's standard library. Metadata and SHA-256 checksums come
from data/documents.json; data/source_supplements.json selects the added sources.
Existing originals are never selected. A different existing file is never
overwritten. Downloaded bytes are published only after PDF and hash checks.
"""
import argparse
import hashlib
import http.client
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
import tempfile
import time
import urllib.error
import urllib.request
from urllib.parse import urlparse

MAX_PDF_BYTES = 100 * 1024 * 1024
CHUNK_BYTES = 128 * 1024
RANGE_BYTES = 1024 * 1024


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(CHUNK_BYTES), b''):
            digest.update(chunk)
    return digest.hexdigest()


def public_https_url(value):
    parsed = urlparse(value)
    if parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError('Download-URL muss eine öffentliche HTTPS-Adresse sein: ' + value)
    return value


def target_path(root, document):
    relative = document.get('url', '')
    if not re.fullmatch(r'pdf/doc-supp-[a-z0-9-]+\.pdf', relative):
        raise ValueError('Ungültiger Ergänzungs-PDF-Pfad: ' + relative)
    if document.get('pdf_files'):
        from tools.pdf_files import source_path
        variant = 'viewer' if document['pdf_files'].get('viewer') else 'source'
        target = source_path(root, document, variant)
        parts = (root/'sources', target.parent, target)
    else:
        target = root / 'web' / PurePosixPath(relative)
        parts = (root/'web', root/'web/pdf', target)
    for part in parts:
        if part.is_symlink():
            raise ValueError('Symbolischer Link wird nicht beschrieben: ' + str(part))
    if not re.fullmatch(r'[a-f0-9]{64}', document.get('sha256', '')):
        raise ValueError('Ungültiger erwarteter SHA-256: ' + document.get('id', '?'))
    return target


def download_checksum(document):
    files = document.get('pdf_files', {})
    return files.get('viewer', files.get('source', {})).get('sha256', document['sha256'])


def source_documents(root, selected=()):
    documents = json.loads((root / 'data/documents.json').read_text(encoding='utf-8'))
    supplements = json.loads((root / 'data/source_supplements.json').read_text(encoding='utf-8'))
    by_id = {document['id']: document for document in documents}
    ids = [row['document_id'] for row in supplements['sources']]
    if len(set(ids)) != len(ids) or len(by_id) != len(documents):
        raise ValueError('Doppelte Dokument-ID in den Metadaten')
    unknown = set(selected) - set(ids)
    if unknown:
        raise ValueError('Keine ergänzte Quelle: ' + ', '.join(sorted(unknown)))
    result = [by_id[did] for did in ids if not selected or did in selected]
    for document in result:
        target_path(root, document)
        provenance = document['provenance']
        for url in [provenance['download_url'], *provenance.get('alternative_urls', [])]:
            public_https_url(url)
    return result


def verify_existing(target, expected):
    if target.exists():
        if not target.is_file() or sha256_file(target) != expected:
            raise ValueError('Vorhandene Datei hat einen anderen Inhalt; bleibt unverändert: ' + str(target))
        return True
    return False


def transfer_pdf(url, output, *, opener, timeout):
    """Resume a truncated response without trusting HTTP status or file suffix.

    Some publication servers close large responses prematurely. Each resumed
    range must start at the actual written byte and retain the same total size.
    A server ignoring Range may only restart from byte zero. Final SHA-256 is
    always checked by the caller, including across independently served ranges.
    """
    received, total, validator = 0, None, None
    for _request_number in range(MAX_PDF_BYTES // RANGE_BYTES + 10):
        headers = {'User-Agent': 'Deja-METT-source-downloader/1.0',
                   'Accept': 'application/pdf, application/octet-stream;q=0.9',
                   'Accept-Encoding': 'identity'}
        if received:
            headers['Range'] = f'bytes={received}-{received + RANGE_BYTES - 1}'
            if validator:
                headers['If-Range'] = validator
        request = urllib.request.Request(url, headers=headers)
        with opener(request, timeout=timeout) as response:
            resume_start = received
            public_https_url(response.geturl())
            status = getattr(response, 'status', 200)
            declared = response.headers.get('Content-Length')
            length = int(declared) if declared else None
            if status == 206:
                match = re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)', response.headers.get('Content-Range', ''))
                if not match:
                    raise ValueError('Unvollständiger oder ungültiger Content-Range-Header')
                start, end, current_total = map(int, match.groups())
                if start != received or end < start or end >= current_total:
                    raise ValueError('Bytebereich setzt die vorhandene PDF nicht korrekt fort')
                if length is not None and length != end - start + 1:
                    raise ValueError('Länge und Bytebereich widersprechen sich')
                if total is not None and total != current_total:
                    raise ValueError('Gesamtgröße änderte sich während der Übertragung')
                total = current_total
                segment_end = end + 1
            elif status == 200:
                if received:
                    output.seek(0); output.truncate(); received = 0
                total = length
                segment_end = total
                validator = response.headers.get('ETag') or response.headers.get('Last-Modified')
            else:
                raise ValueError('HTTP-Status ' + str(status))
            if total is not None and (total <= 0 or total > MAX_PDF_BYTES):
                raise ValueError('PDF-Gesamtgröße außerhalb der Downloadgrenze von 100 MiB')
            before = received
            while True:
                incomplete = False
                try:
                    chunk = response.read(CHUNK_BYTES)
                except http.client.IncompleteRead as error:
                    chunk = error.partial
                    incomplete = True
                if not chunk:
                    break
                if received + len(chunk) > MAX_PDF_BYTES or segment_end is not None and received + len(chunk) > segment_end:
                    raise ValueError('Antwort überschreitet die angekündigte PDF-Größe')
                if received == 0 and not chunk.startswith(b'%PDF-'):
                    raise ValueError('Antwort ist keine PDF-Datei (PDF-Kennung fehlt)')
                output.write(chunk); received += len(chunk)
                if incomplete:
                    break
            if received <= before:
                raise ValueError('Download macht keinen Fortschritt')
            if total is None or received == total:
                output.flush(); os.fsync(output.fileno())
                return
            if resume_start and status == 200 and received <= resume_start:
                raise ValueError('Server ignoriert Bytebereich und liefert erneut nur den gleichen unvollständigen Anfang')
    raise ValueError('Zu viele unvollständige Teilübertragungen')


def download_document(root, document, *, attempts=3, opener=urllib.request.urlopen,
                      sleep=time.sleep, timeout=45):
    target = target_path(root, document)
    expected = download_checksum(document)
    if verify_existing(target, expected):
        return 'vorhanden'
    provenance = document['provenance']
    urls = list(dict.fromkeys([provenance['download_url'], *provenance.get('alternative_urls', [])]))
    target.parent.mkdir(parents=True, exist_ok=True)
    failures = []
    for url in urls:
        public_https_url(url)
        for attempt in range(attempts):
            temporary = None
            try:
                with tempfile.NamedTemporaryFile(prefix='.' + target.stem + '-', suffix='.part',
                                                 dir=target.parent, delete=False) as output:
                    temporary = Path(output.name)
                    transfer_pdf(url, output, opener=opener, timeout=timeout)
                if sha256_file(temporary) != expected:
                    raise ValueError('SHA-256 stimmt nicht: öffentliche Quelle wurde geändert oder unvollständig übertragen')
                # Linking a verified temporary file publishes atomically and refuses
                # to overwrite a file created concurrently by another process.
                try:
                    os.link(temporary, target)
                except FileExistsError:
                    if verify_existing(target, expected):
                        return 'vorhanden'
                return 'geladen'
            except (OSError, ValueError, http.client.HTTPException, urllib.error.URLError) as error:
                failures.append(f'{url}: {error}')
                if attempt + 1 < attempts:
                    sleep(min(2 ** attempt, 4))
            finally:
                if temporary is not None:
                    temporary.unlink(missing_ok=True)
    raise ValueError(f'{document["id"]}: Download fehlgeschlagen; keine Datei ersetzt.\n' + '\n'.join(dict.fromkeys(failures)))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent,
                        help='Projektordner (Standard: Ordner dieses Skripts)')
    parser.add_argument('--document', action='append', default=[], metavar='ID',
                        help='Nur diese ergänzte Quelle laden; wiederholbar')
    parser.add_argument('--check', action='store_true', help='Nur vorhandene PDFs prüfen, nichts herunterladen')
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        documents = source_documents(root, args.document)
    except (OSError, ValueError, KeyError) as error:
        print('Metadatenfehler: ' + str(error), file=sys.stderr)
        return 1
    failures = 0
    for document in documents:
        try:
            if args.check:
                if not verify_existing(target_path(root, document), download_checksum(document)):
                    raise ValueError('PDF fehlt: ' + document['url'])
                result = 'geprüft'
            else:
                result = download_document(root, document)
            print(f'{document["id"]}: {result} · SHA-256 stimmt')
        except (OSError, ValueError) as error:
            failures += 1
            print(str(error), file=sys.stderr)
    print(f'{len(documents) - failures}/{len(documents)} ergänzte Quellen verfügbar und geprüft.')
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
