"""Validate derived viewer PDFs while retaining their immutable source bytes."""
import hashlib
from pathlib import Path
import re


def validate_document_representation(document, root, verify_pdf=False):
    representation = document.get('representation')
    if representation is None:
        return []
    label = document['id'] + ': representation: '
    if not isinstance(representation, dict):
        return [label + 'must be an object']
    errors = []
    if representation.get('kind') != 'text_reconstruction':
        errors.append(label + 'unknown representation kind')
    relative = representation.get('archive_path', '')
    if not isinstance(relative, str) or not re.fullmatch(r'source_archive/[a-z0-9-]+/original\.pdf', relative):
        return errors + [label + 'unsafe original archive path']
    root = Path(root).resolve()
    archive = (root / relative).resolve()
    if root / 'source_archive' not in archive.parents:
        return errors + [label + 'original archive escapes source_archive']
    original_hash = representation.get('original_sha256', '')
    if not re.fullmatch(r'[a-f0-9]{64}', str(original_hash)):
        errors.append(label + 'invalid original checksum')
    if original_hash == document.get('sha256'):
        errors.append(label + 'original and derived checksums must differ')
    if not archive.is_file() and not document.get('pdf_files'):
        errors.append(label + 'original archive missing')
    elif archive.is_file():
        if archive.stat().st_size != representation.get('original_bytes'):
            errors.append(label + 'original byte count mismatch')
        if verify_pdf and hashlib.sha256(archive.read_bytes()).hexdigest() != original_hash:
            errors.append(label + 'original archive checksum mismatch')
    active = (root / 'sources/pdf' / Path(document['url']).name
              if document.get('pdf_files') else root / 'web' / document['url'])
    if active.is_file() and active.stat().st_size != representation.get('derived_bytes'):
        errors.append(label + 'derived byte count mismatch')
    pages = representation.get('changed_pages', [])
    if not isinstance(pages, list) or any(type(page) is not int or not 1 <= page <= document['page_count'] for page in pages):
        errors.append(label + 'changed page outside document')
    elif len(pages) != len(set(pages)):
        errors.append(label + 'duplicate changed page')
    return errors
