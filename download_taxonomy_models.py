#!/usr/bin/env python3
"""Install the audited, optional 3D assets into this project's web directory.

Usage:
  python download_taxonomy_models.py                 # new assets only
  python download_taxonomy_models.py --asset wheat   # one asset ID
  python download_taxonomy_models.py --check         # offline verification
  python download_taxonomy_models.py --list

Only declared public URLs are fetched. Original animal assets are left alone by
default. Existing differing files are never overwritten, including when a remote
provider changes a file. No third-party Python packages are required.
"""
import argparse
import base64
import hashlib
import http.client
import http.cookiejar
from html.parser import HTMLParser
import io
import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import struct
import sys
import tempfile
import urllib.error
from urllib.parse import unquote, urlencode, urlparse
import urllib.request
import zipfile

from tools.taxonomy_models import (SCHEMA_VERSION, public_https_url, safe_archive_member,
                                   safe_asset_path, validate_model_assets)

ROOT = Path(__file__).resolve().parent
CHUNK_SIZE = 128 * 1024
HEADERS = {'User-Agent': 'Mozilla/5.0 (compatible; Deja-METT-asset-installer/1.0)',
           'Accept': '*/*', 'Accept-Encoding': 'identity'}


class CheckedRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not public_https_url(newurl):
            raise ValueError('Redirect auf eine nicht öffentliche HTTPS-Adresse verweigert')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def open_public_url(request, timeout=60):
    return urllib.request.build_opener(CheckedRedirect()).open(request, timeout=timeout)


def target_path(web_root, relative):
    """Reject traversal and every existing symlink, including broken links."""
    root = Path(web_root).absolute()
    if not isinstance(relative, str) or '\\' in relative or '%' in relative:
        raise ValueError(f'Unsicherer Modellpfad: {relative!r}')
    path = PurePosixPath(relative)
    if path.is_absolute() or path.as_posix() != relative or any(p in ('.', '..') for p in path.parts):
        raise ValueError(f'Unsicherer Modellpfad: {relative!r}')
    current = root
    # Do not let a symlinked web directory or ancestor redirect writes elsewhere.
    for ancestor in [root, *root.parents]:
        if ancestor.is_symlink():
            raise ValueError(f'Symlink im Zielpfad: {ancestor}')
    for part in path.parts:
        current = current / part
        if current.is_symlink():
            raise ValueError(f'Symlink im Zielpfad: {current}')
    return current


def verify_file(path, metadata):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError(f'Datei fehlt oder ist keine reguläre Datei: {metadata["path"]}')
    if path.stat().st_size != metadata['bytes']:
        raise ValueError(f'Abweichende Dateigröße: {metadata["path"]}')
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(CHUNK_SIZE), b''):
            digest.update(chunk)
    if digest.hexdigest() != metadata['sha256']:
        raise ValueError(f'Abweichende SHA-256-Prüfsumme: {metadata["path"]}')


def _image_format(content, suffix):
    if suffix == '.png':
        return len(content) >= 24 and content.startswith(b'\x89PNG\r\n\x1a\n') and content[12:16] == b'IHDR'
    return len(content) >= 4 and content.startswith(b'\xff\xd8\xff') and content.endswith(b'\xff\xd9')


def _read_gltf(content, suffix):
    """Check GLB framing and read its real JSON; never accept an HTML response."""
    binary = None
    if suffix == '.glb':
        if len(content) < 20:
            raise ValueError('Unvollständiger GLB-Header')
        magic, version, length = struct.unpack_from('<4sII', content)
        if magic != b'glTF' or version != 2 or length != len(content):
            raise ValueError('Keine vollständige GLB-2.0-Datei')
        offset, chunks = 12, []
        while offset < len(content):
            if offset + 8 > len(content):
                raise ValueError('Unvollständiger GLB-Chunkheader')
            size, kind = struct.unpack_from('<I4s', content, offset)
            offset += 8
            if size % 4 or offset + size > len(content):
                raise ValueError('Ungültige GLB-Chunklänge')
            chunks.append((kind, content[offset:offset+size])); offset += size
        if not chunks or chunks[0][0] != b'JSON' or sum(kind == b'JSON' for kind, _ in chunks) != 1:
            raise ValueError('GLB enthält keinen eindeutigen ersten JSON-Chunk')
        binaries = [value for kind, value in chunks if kind == b'BIN\x00']
        if len(binaries) > 1:
            raise ValueError('GLB enthält mehrere BIN-Chunks')
        binary = binaries[0] if binaries else None
        content = chunks[0][1]
    try:
        model = json.loads(content.decode('utf-8'))
    except (ValueError, UnicodeDecodeError) as error:
        raise ValueError('Keine lesbare glTF-JSON-Datei') from error
    if (not isinstance(model, dict) or not isinstance(model.get('asset'), dict)
            or model['asset'].get('version') != '2.0'):
        raise ValueError('Kein glTF-2.0-Modell')
    return model, binary


def verify_asset_format(asset, files):
    """Require self-contained glTF resources and a real optional animation clip.

    ``files`` maps each declared web-relative path to its downloaded staging file
    or already installed file. No network request is needed for this check.
    """
    entry = asset['entry_path']
    model, binary = _read_gltf(Path(files[entry]).read_bytes(), PurePosixPath(entry).suffix.lower())
    for relative, filename in files.items():
        suffix = PurePosixPath(relative).suffix.lower()
        if suffix in ('.png', '.jpg', '.jpeg') and not _image_format(Path(filename).read_bytes(), suffix):
            raise ValueError(f'Kein gültiger Bildheader: {relative}')

    def resource(uri):
        if not isinstance(uri, str):
            raise ValueError('Ungültige glTF-Ressourcenadresse')
        if uri.startswith('data:'):
            try:
                prefix, encoded = uri.split(',', 1)
                if prefix not in ('data:application/octet-stream;base64', 'data:application/gltf-buffer;base64',
                                  'data:image/png;base64', 'data:image/jpeg;base64'):
                    raise ValueError('Nicht unterstützte eingebettete Ressource')
                return base64.b64decode(encoded, validate=True)
            except (ValueError, TypeError) as error:
                raise ValueError('Ungültige eingebettete glTF-Ressource') from error
        parsed = urlparse(uri)
        decoded = unquote(uri)
        path = PurePosixPath(decoded)
        if (parsed.scheme or parsed.netloc or parsed.query or parsed.fragment or '\\' in decoded
                or '%' in decoded or path.is_absolute() or path.as_posix() != decoded):
            raise ValueError(f'Externe oder unsichere glTF-Ressource: {uri}')
        relative = posixpath.normpath((PurePosixPath(entry).parent / path).as_posix())
        prefix = (PurePosixPath(entry).parent.as_posix() if asset.get('legacy')
                  else f'assets/taxonomy-models/{asset["id"]}')
        if not relative.startswith(prefix + '/') or relative not in files:
            raise ValueError(f'Nicht im Manifest verzeichnete glTF-Ressource: {relative}')
        return Path(files[relative]).read_bytes()

    if not isinstance(model.get('buffers', []), list) or not isinstance(model.get('images', []), list):
        raise ValueError('Ungültige glTF-Ressourcenlisten')
    for index, buffer in enumerate(model.get('buffers', [])):
        if not isinstance(buffer, dict) or type(buffer.get('byteLength')) is not int or buffer['byteLength'] < 1:
            raise ValueError('Ungültige glTF-Bufferdefinition')
        content = resource(buffer['uri']) if 'uri' in buffer else binary if index == 0 else None
        if content is None or len(content) < buffer['byteLength']:
            raise ValueError('glTF-Buffer fehlt oder ist abgeschnitten')
    for image in model.get('images', []):
        if not isinstance(image, dict):
            raise ValueError('Ungültige glTF-Bilddefinition')
        if 'uri' in image:
            content = resource(image['uri'])
            if not _image_format(content, '.png') and not _image_format(content, '.jpg'):
                raise ValueError('glTF-Bild ist weder PNG noch JPEG')
        elif 'bufferView' not in image:
            raise ValueError('glTF-Bild ohne Ressource')
    clip = asset.get('animation_clip')
    if clip is not None and not any(a.get('name') == clip for a in model.get('animations', []) if isinstance(a, dict)):
        raise ValueError(f'Deklarierter Animationsclip fehlt: {clip}')


def _download_to_temp(metadata, destination, opener, timeout, attempts):
    url = metadata.get('download_url')
    if not public_https_url(url):
        raise ValueError(f'Kein reproduzierbarer öffentlicher Download für {metadata["path"]}; bestehendes Originalmodell erforderlich')
    last_error = None
    for attempt in range(attempts):
        temp = None
        verified = False
        try:
            request = urllib.request.Request(url, headers=HEADERS)
            with opener(request, timeout=timeout) as response:
                if getattr(response, 'status', 200) != 200 or not public_https_url(response.geturl()):
                    raise ValueError(f'Kein öffentlicher HTTP-200-Download: {metadata["path"]}')
                content_type = response.headers.get('Content-Type', '').lower()
                if 'text/html' in content_type:
                    raise ValueError(f'HTML statt Modelldatei: {metadata["path"]}')
                declared = response.headers.get('Content-Length')
                if declared is not None and int(declared) != metadata['bytes']:
                    raise ValueError(f'Abweichende Downloadgröße: {metadata["path"]}')
                with tempfile.NamedTemporaryFile(prefix='.model-download-', suffix='.tmp',
                                                 dir=destination.parent, delete=False) as output:
                    temp = Path(output.name)
                    count = 0
                    for chunk in iter(lambda: response.read(CHUNK_SIZE), b''):
                        count += len(chunk)
                        if count > metadata['bytes']:
                            raise ValueError(f'Download größer als freigegebene Datei: {metadata["path"]}')
                        output.write(chunk)
                    output.flush(); os.fsync(output.fileno())
                if count < metadata['bytes']:
                    raise http.client.IncompleteRead(b'', metadata['bytes'] - count)
                verify_file(temp, metadata)
                verified = True
                return temp
        except (urllib.error.URLError, OSError, http.client.HTTPException) as error:
            last_error = error
        finally:
            # A successful return keeps its staging file for whole-asset checks.
            if temp is not None and not verified:
                temp.unlink(missing_ok=True)
        # Retry only transport failures. Wrong hashes, HTML, redirects and file
        # conflicts are deliberate errors rather than a reason to trust new bytes.
        if attempt + 1 == attempts:
            raise OSError(f'Download nach {attempts} Versuchen fehlgeschlagen: {metadata["path"]}: {last_error}') from last_error
    raise ValueError('Mindestens ein Downloadversuch erforderlich')


class _CsrfToken(HTMLParser):
    def __init__(self):
        super().__init__(); self.token = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'meta' and attrs.get('name') == 'csrf_token':
            self.token = attrs.get('value') or attrs.get('content')


class ArchiveDownloads:
    """Fetch a public itch upload once, reusing its short-lived URL immediately.

    Public free downloads use the same cookie/CSRF flow as the download page.
    No account, purchase or guessed CDN URL is involved. Cached archive bytes
    never become project files; only individually verified members are installed.
    """
    def __init__(self, opener=None):
        self._cache = {}
        self.opener = opener or urllib.request.build_opener(
            CheckedRedirect(), urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())).open

    def _response_bytes(self, request, limit, timeout):
        with self.opener(request, timeout=timeout) as response:
            if getattr(response, 'status', 200) != 200 or not public_https_url(response.geturl()):
                raise ValueError('Keine öffentliche itch.io-Downloadantwort')
            result = response.read(limit+1)
            if len(result) > limit:
                raise ValueError('Unerwartet große itch.io-Downloadantwort')
            return result

    def _download_url(self, archive, timeout):
        page = archive['page_url']
        parser = _CsrfToken()
        parser.feed(self._response_bytes(urllib.request.Request(page, headers=HEADERS),
                                         2*1024*1024, timeout).decode('utf-8'))
        if not parser.token:
            raise ValueError('Öffentliche itch.io-Seite enthält kein Download-Token; keine Anmeldung wird versucht')
        endpoint = page.rstrip('/') + f'/file/{archive["upload_id"]}?source=view_game&as_props=1'
        request = urllib.request.Request(endpoint,
                    data=urlencode({'csrf_token': parser.token}).encode('ascii'),
                    headers={**HEADERS, 'Content-Type': 'application/x-www-form-urlencoded', 'Referer': page})
        result = json.loads(self._response_bytes(request, 128*1024, timeout).decode('utf-8'))
        url = result.get('url') if isinstance(result, dict) else None
        if not public_https_url(url):
            raise ValueError('Öffentlicher itch.io-Download lieferte keine gültige HTTPS-Adresse')
        return url

    def member_bytes(self, metadata, *, timeout=60, attempts=3):
        archive = metadata['archive']
        key = (archive['provider'], archive['page_url'], archive['upload_id'], archive['sha256'], archive['bytes'])
        if key not in self._cache:
            url = self._download_url(archive, timeout)
            archive_file = {'path': f'itch-upload-{archive["upload_id"]}.zip', 'download_url': url,
                            'sha256': archive['sha256'], 'bytes': archive['bytes']}
            with tempfile.TemporaryDirectory(prefix='deja-mett-model-archive-') as directory:
                downloaded = _download_to_temp(archive_file, Path(directory)/'archive.zip',
                                              self.opener, timeout, attempts)
                self._cache[key] = downloaded.read_bytes()
        member = archive['member']
        if not safe_archive_member(member):
            raise ValueError(f'Unsicheres ZIP-Mitglied: {member}')
        try:
            with zipfile.ZipFile(io.BytesIO(self._cache[key])) as package:
                matches = [info for info in package.infolist() if info.filename == member]
                if len(matches) != 1:
                    raise ValueError(f'ZIP-Mitglied fehlt oder ist doppelt: {member}')
                info = matches[0]
                if (info.is_dir() or info.flag_bits & 1 or (info.external_attr >> 16) & 0o170000 == 0o120000
                        or info.file_size != metadata['bytes']):
                    raise ValueError(f'Ungültiges ZIP-Mitglied oder abweichende Größe: {member}')
                with package.open(info) as stream:
                    result = stream.read(metadata['bytes']+1)
                if len(result) != metadata['bytes'] or hashlib.sha256(result).hexdigest() != metadata['sha256']:
                    raise ValueError(f'Abweichendes entpacktes ZIP-Mitglied: {member}')
                return result
        except (zipfile.BadZipFile, RuntimeError) as error:
            raise ValueError(f'ZIP-Inhalt oder CRC ungültig: {member}') from error


def install_asset(asset, web_root, *, check_only=False, opener=open_public_url, timeout=60, attempts=3, archives=None):
    """Verify all resources before publishing; existing different files survive."""
    errors = validate_model_assets({'schema_version': SCHEMA_VERSION, 'assets': [asset]})
    if errors:
        raise ValueError('; '.join(errors))
    paths, stages, missing = {}, {}, []
    for metadata in asset['files']:
        relative = metadata['path']
        if not safe_asset_path(relative, asset['id'], asset.get('legacy') is True):
            raise ValueError(f'Unsicherer Modellpfad: {relative}')
        path = target_path(web_root, relative)
        if path.exists():
            verify_file(path, metadata)
            paths[relative] = path
        else:
            missing.append(metadata)
    if check_only and missing:
        raise ValueError('Fehlende Dateien: ' + ', '.join(m['path'] for m in missing))
    archives = archives or ArchiveDownloads(None if opener is open_public_url else opener)
    try:
        for metadata in missing:
            relative = metadata['path']
            destination = target_path(web_root, relative)
            destination.parent.mkdir(parents=True, exist_ok=True)
            target_path(web_root, relative)
            if 'archive' in metadata:
                content = archives.member_bytes(metadata, timeout=timeout, attempts=attempts)
                with tempfile.NamedTemporaryFile(prefix='.model-download-', suffix='.tmp',
                                                 dir=destination.parent, delete=False) as output:
                    stage = Path(output.name)
                    stages[relative] = stage
                    output.write(content); output.flush(); os.fsync(output.fileno())
                verify_file(stage, metadata)
            else:
                stage = _download_to_temp(metadata, destination, opener, timeout, attempts)
            stages[relative] = stage; paths[relative] = stage
        verify_asset_format(asset, paths)
        # Publish the entry last so a newly visible model has its dependencies.
        for relative in sorted(stages, key=lambda p: p == asset['entry_path']):
            destination = target_path(web_root, relative)
            # These are public web assets, not private temporary files. A static
            # web server may run under a different account from the installer.
            os.chmod(stages[relative], 0o644)
            try:
                os.link(stages[relative], destination)
            except FileExistsError:
                # A concurrent installer is harmless only if it installed the
                # exact same audited bytes. No replace()/overwrite path exists.
                metadata = next(m for m in asset['files'] if m['path'] == relative)
                verify_file(destination, metadata)
        return 'downloaded' if missing else 'verified'
    finally:
        for stage in stages.values():
            stage.unlink(missing_ok=True)


def select_assets(table, asset_ids=None, include_legacy=False):
    errors = validate_model_assets(table)
    if set(table) != {'schema_version', 'assets'}:
        errors.append('taxonomy_models: unknown or missing asset-table field')
    if errors:
        raise ValueError('\n'.join(errors))
    requested = set(asset_ids or [])
    known = {asset['id'] for asset in table['assets']}
    if requested - known:
        raise ValueError('Unbekannte Asset-ID: ' + ', '.join(sorted(requested - known)))
    if requested and not include_legacy:
        old = {a['id'] for a in table['assets'] if a.get('legacy')} & requested
        if old:
            raise ValueError('Bestandsmodelle benötigen --include-legacy: ' + ', '.join(sorted(old)))
    return [asset for asset in table['assets']
            if (not requested or asset['id'] in requested) and (include_legacy or not asset.get('legacy'))]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--root', type=Path, default=ROOT, help='Projektordner (Standard: Ordner dieses Skripts)')
    parser.add_argument('--asset', action='append', help='Asset-ID; wiederholbar, siehe --list')
    parser.add_argument('--include-legacy', action='store_true', help='Vorhandene Tiermodelle einbeziehen; ohne Download-URL ist nur die lokale Prüfung möglich')
    parser.add_argument('--check', action='store_true', help='Nur vorhandene Dateien prüfen; kein Download und keine Änderung')
    parser.add_argument('--list', action='store_true', help='Ausgewählte Modelle und Downloadumfang auflisten')
    args = parser.parse_args(argv)
    try:
        table = json.loads((args.root/'data/taxonomy_model_assets.json').read_text(encoding='utf-8'))
        assets = select_assets(table, args.asset, args.include_legacy)
    except (OSError, ValueError, TypeError) as error:
        parser.exit(2, str(error) + '\n')
    if args.list:
        for asset in assets:
            size = sum(file['bytes'] for file in asset['files'])
            print(f'{asset["id"]}\t{size:,} Bytes\t{asset["title"]}' + (' [Bestand]' if asset.get('legacy') else ''))
        return 0
    failures = 0
    archives = ArchiveDownloads()
    for asset in assets:
        try:
            status = install_asset(asset, args.root/'web', check_only=args.check, archives=archives)
            print(f'{asset["id"]}: ' + ('heruntergeladen und geprüft' if status == 'downloaded' else 'geprüft, unverändert'))
        except (OSError, ValueError, TypeError) as error:
            failures += 1
            print(f'{asset["id"]}: {error}', file=sys.stderr)
    print(f'{len(assets) - failures}/{len(assets)} Modelle vollständig geprüft; {failures} Fehler.')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
