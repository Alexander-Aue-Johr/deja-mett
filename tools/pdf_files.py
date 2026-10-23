"""Select verified PDF sources and publish disposable viewer assets."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import tempfile


KINDS = {'original', 'compressed', 'text_reconstruction'}


def source_path(root, document, variant='source'):
    if variant not in ('source', 'viewer'):
        raise ValueError('Unknown PDF variant: ' + variant)
    url = document.get('url', '')
    if not re.fullmatch(r'pdf/[a-zA-Z0-9_-]+\.pdf', url):
        raise ValueError(document['id'] + ': unsafe PDF filename')
    folder = 'pdf' if variant == 'source' else 'pdf-viewer'
    root = Path(root).resolve()
    path = root / 'sources' / folder / Path(url).name
    if any(part.is_symlink() for part in (root/'sources', path.parent, path)):
        raise ValueError(document['id'] + ': PDF source must not be a symbolic link')
    return path


def pdf_metadata(document, variant='source'):
    return document.get('pdf_files', {}).get(variant) or {
        'sha256': document['sha256'],
        'kind': document.get('representation', {}).get('kind', 'original'),
    }


def validate_pdf_files(document, root, verify=False):
    errors = []
    try:
        source = source_path(root, document)
        viewer = source_path(root, document, 'viewer')
    except ValueError as error:
        return [str(error)]
    declared = document.get('pdf_files', {})
    expected_source = pdf_metadata(document)['sha256']
    expected_active = pdf_metadata(document, document.get('pdf_variant', 'source'))['sha256']
    if expected_active != document['sha256']:
        errors.append(document['id'] + ': source checksum differs from document checksum')
    for variant, path in [('source', source), ('viewer', viewer)]:
        if not path.is_file():
            if variant == 'source':
                errors.append(document['id'] + ': required small PDF missing: ' + str(path))
            continue  # Viewer files may be absent in an SCE export.
        metadata = pdf_metadata(document, variant)
        if variant == 'viewer' and variant not in declared:
            errors.append(document['id'] + ': undeclared viewer PDF')
        if metadata.get('kind') not in KINDS:
            errors.append(document['id'] + ': unknown PDF representation kind')
        if variant == 'viewer' and metadata.get('compatible_with') != expected_source:
            errors.append(document['id'] + ': viewer compatibility belongs to another source')
        if metadata.get('bytes') is not None and path.stat().st_size != metadata['bytes']:
            errors.append(document['id'] + ': ' + variant + ' PDF size mismatch')
        if verify or variant == 'viewer':
            if hashlib.sha256(path.read_bytes()).hexdigest() != metadata.get('sha256'):
                errors.append(document['id'] + ': ' + variant + ' PDF checksum mismatch')
    return errors


def publish_pdfs(root, documents):
    """Validate the entire plan before replacing any generated assets."""
    root = Path(root)
    errors = [error for d in documents for error in validate_pdf_files(d, root, True)]
    if errors:
        raise ValueError('\n'.join(errors))
    target = root / 'web/pdf'
    if (root/'web').is_symlink() or target.is_symlink():
        raise ValueError('Generated PDF directory must not be a symbolic link')
    target.mkdir(parents=True, exist_ok=True)
    expected = set()
    for document in documents:
        variant = 'viewer' if source_path(root, document, 'viewer').is_file() else 'source'
        source = source_path(root, document, variant)
        dest = target / source.name
        if dest.is_symlink():
            raise ValueError('Generated PDF must not be a symbolic link: ' + str(dest))
        expected.add(dest.name)
        metadata = pdf_metadata(document, variant)
        if not dest.is_file() or hashlib.sha256(dest.read_bytes()).hexdigest() != metadata['sha256']:
            with tempfile.NamedTemporaryFile(dir=target, prefix='.'+dest.stem+'-', suffix='.tmp', delete=False) as stream:
                temporary = Path(stream.name)
            try:
                shutil.copyfile(source, temporary)
                os.replace(temporary, dest)
            finally:
                temporary.unlink(missing_ok=True)
        document['sha256'] = metadata['sha256']
        document['pdf_variant'] = variant
    for obsolete in target.glob('*.pdf'):
        if obsolete.name not in expected:
            obsolete.unlink()
