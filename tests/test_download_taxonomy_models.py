"""Audited model downloads must stay local, complete and non-destructive."""
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from download_taxonomy_models import (ArchiveDownloads, CheckedRedirect, install_asset,
                                      select_assets, target_path)


def glb(model=None):
    data = json.dumps(model or {'asset': {'version': '2.0'}, 'scenes': [{'nodes': []}]}).encode()
    data += b' ' * (-len(data) % 4)
    return struct.pack('<4sII', b'glTF', 2, 20+len(data)) + struct.pack('<I4s', len(data), b'JSON') + data


def asset(payload=None, suffix='.glb'):
    payload = glb() if payload is None else payload
    path = 'assets/taxonomy-models/wheat/model' + suffix
    return {'id': 'wheat', 'title': 'Wheat', 'author': 'Creator', 'source_url': 'https://example.org/wheat',
            'license': {'id': 'CC0-1.0', 'url': 'https://creativecommons.org/publicdomain/zero/1.0/',
                        'attribution': 'Wheat by Creator (CC0).'},
            'entry_path': path, 'animation_clip': None,
            'files': [{'path': path, 'download_url': 'https://example.org/model'+suffix,
                       'sha256': hashlib.sha256(payload).hexdigest(), 'bytes': len(payload)}]}


class Response(io.BytesIO):
    status = 200
    def __init__(self, content):
        super().__init__(content)
        self.headers = {'Content-Length': str(len(content)), 'Content-Type': 'model/gltf-binary'}
    def geturl(self):
        return 'https://example.org/model.glb'


class TaxonomyModelDownloadTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)/'web'; self.asset = asset()

    def symlink(self, link, target, *, directory=False):
        try:
            link.symlink_to(target, target_is_directory=directory)
        except OSError as error:
            if os.name == 'nt' and error.winerror == 1314:
                self.skipTest('Windows does not grant permission to create symbolic links')
            raise

    def download(self, payload, **kwargs):
        return install_asset(self.asset, self.root, attempts=1,
                             opener=lambda *_args, **_kwargs: Response(payload), **kwargs)

    def test_static_model_download_repeat_and_check_use_exact_audited_bytes(self):
        payload = glb()
        self.assertEqual('downloaded', self.download(payload))
        target = target_path(self.root, self.asset['entry_path'])
        self.assertEqual(payload, target.read_bytes()); before = target.stat().st_mtime_ns
        if os.name == 'posix':
            self.assertEqual(0o644, target.stat().st_mode & 0o777, 'Public assets must be readable by the static server')
        def no_network(*_args, **_kwargs): self.fail('Valid existing files need no network')
        self.assertEqual('verified', install_asset(self.asset, self.root, opener=no_network))
        self.assertEqual('verified', install_asset(self.asset, self.root, opener=no_network, check_only=True))
        self.assertEqual(before, target.stat().st_mtime_ns)
        self.assertEqual([target], list(target.parent.iterdir()))

    def test_existing_different_file_is_never_overwritten(self):
        target = target_path(self.root, self.asset['entry_path']); target.parent.mkdir(parents=True)
        target.write_bytes(b'locally supplied original')
        with self.assertRaisesRegex(ValueError, 'Dateigröße'):
            self.download(glb())
        self.assertEqual(b'locally supplied original', target.read_bytes())

    def test_missing_check_is_offline_and_does_not_create_directories(self):
        def no_network(*_args, **_kwargs): self.fail('Offline check must not download')
        with self.assertRaisesRegex(ValueError, 'Fehlende Dateien'):
            install_asset(self.asset, self.root, check_only=True, opener=no_network)
        self.assertFalse(self.root.exists())

    def test_html_wrong_hash_and_glb_header_never_publish(self):
        bad = glb().replace(b'glTF', b'HTML', 1)
        for payload, matching_hash in [(b'<html>Error</html>', True), (bad, True), (bad, False)]:
            with self.subTest(payload=payload, matching_hash=matching_hash):
                self.asset = asset(payload) if matching_hash else asset()
                with self.assertRaises(ValueError): self.download(payload)
                self.assertEqual([], list(self.root.rglob('*.glb')))
                self.assertEqual([], list(self.root.rglob('*.tmp')))

    def test_truncated_transport_retries_before_publication(self):
        payload = glb(); calls = []
        def opener(request, **kwargs):
            calls.append(request)
            response = Response(payload[:22] if len(calls) == 1 else payload)
            response.headers['Content-Length'] = str(len(payload))
            return response
        self.assertEqual('downloaded', install_asset(self.asset, self.root, opener=opener, attempts=2))
        self.assertEqual(2, len(calls))
        self.assertIn('Mozilla/5.0', calls[0].get_header('User-agent'))
        self.assertEqual(payload, target_path(self.root, self.asset['entry_path']).read_bytes())
        self.assertEqual([], list(self.root.rglob('*.tmp')))

    def test_animated_metadata_must_match_real_clip_but_static_is_supported(self):
        self.asset['animation_clip'] = 'Idle'
        with self.assertRaisesRegex(ValueError, 'Animationsclip'):
            self.download(glb())
        payload = glb({'asset': {'version': '2.0'}, 'animations': [{'name': 'Idle', 'channels': [], 'samplers': []}]})
        self.asset = asset(payload); self.asset['animation_clip'] = 'Idle'
        self.assertEqual('downloaded', self.download(payload))

    def test_declared_local_gltf_resource_downloads_before_entry(self):
        binary = b'\x00\x00\x80\x3f'
        payload = json.dumps({'asset': {'version': '2.0'}, 'buffers': [{'uri': 'mesh.bin', 'byteLength': 4}]}).encode()
        self.asset = asset(payload, '.gltf')
        resource = {'path': 'assets/taxonomy-models/wheat/mesh.bin', 'download_url': 'https://example.org/mesh.bin',
                    'sha256': hashlib.sha256(binary).hexdigest(), 'bytes': len(binary)}
        self.asset['files'].append(resource)
        publications = []
        original = os.link
        def publish(source, destination):
            publications.append(Path(destination).name)
            return original(source, destination)
        def opener(request, **kwargs):
            return Response(binary if request.full_url.endswith('.bin') else payload)
        with patch('download_taxonomy_models.os.link', side_effect=publish):
            self.assertEqual('downloaded', install_asset(self.asset, self.root, opener=opener))
        self.assertEqual(['mesh.bin', 'model.gltf'], publications)
        self.assertEqual('verified', install_asset(self.asset, self.root, check_only=True))

    def test_remote_undeclared_or_traversing_gltf_resources_are_rejected(self):
        for uri in ['https://example.org/remote.bin', '//example.org/remote.bin', '../escape.bin',
                    '%2e%2e/escape.bin', 'undeclared.bin']:
            payload = json.dumps({'asset': {'version': '2.0'}, 'buffers': [{'uri': uri, 'byteLength': 4}]}).encode()
            self.asset = asset(payload, '.gltf')
            with self.subTest(uri=uri), self.assertRaises(ValueError): self.download(payload)
            self.assertEqual([], list(self.root.rglob('*.gltf')))
            self.assertEqual([], list(self.root.rglob('*.tmp')))

    def test_missing_legacy_is_not_selected_by_default_or_overwritten(self):
        legacy = copy.deepcopy(self.asset); legacy['id'] = 'old-wheat'; legacy['legacy'] = True
        legacy['entry_path'] = legacy['files'][0]['path'] = 'assets/animals/gobkit/wheat.glb'
        legacy['files'][0].pop('download_url')
        table = {'schema_version': '1.0', 'assets': [self.asset, legacy]}
        self.assertEqual([self.asset], select_assets(table))
        self.assertEqual([legacy], select_assets(table, ['old-wheat'], True))
        with self.assertRaisesRegex(ValueError, 'include-legacy'): select_assets(table, ['old-wheat'])
        with self.assertRaisesRegex(ValueError, 'Unbekannte'): select_assets(table, ['invented'])
        with self.assertRaisesRegex(ValueError, 'Originalmodell erforderlich'):
            install_asset(legacy, self.root)

    def test_symlink_directory_cannot_write_outside_web(self):
        outside = self.root.parent/'outside'; outside.mkdir()
        (self.root/'assets').mkdir(parents=True)
        self.symlink(self.root/'assets/taxonomy-models', outside, directory=True)
        with self.assertRaisesRegex(ValueError, 'Symlink'): self.download(glb())
        self.assertEqual([], list(outside.iterdir()))

    def test_path_escape_cannot_write_outside_web(self):
        for path in ['../escape.glb', '/tmp/escape.glb', 'assets/../escape.glb', 'assets/%2e%2e/escape.glb']:
            with self.assertRaises(ValueError): target_path(self.root, path)

    def test_final_file_symlink_is_rejected_even_if_bytes_match(self):
        outside = self.root.parent/'original.glb'; outside.write_bytes(glb())
        target = target_path(self.root, self.asset['entry_path']); target.parent.mkdir(parents=True)
        self.symlink(target, outside)
        with self.assertRaisesRegex(ValueError, 'Symlink'): self.download(glb())
        self.assertEqual(glb(), outside.read_bytes())

    def test_redirect_cannot_downgrade_or_target_private_address(self):
        handler = CheckedRedirect()
        for url in ['http://example.org/a.glb', 'https://127.0.0.1/a.glb']:
            with self.assertRaises(ValueError):
                handler.redirect_request(None, None, 302, 'Found', {}, url)

    def test_local_parent_resource_within_asset_directory_is_permitted(self):
        binary = b'\x00\x00\x80\x3f'
        payload = json.dumps({'asset': {'version': '2.0'},
                              'buffers': [{'uri': '../resources/mesh.bin', 'byteLength': 4}]}).encode()
        self.asset = asset(payload, '.gltf')
        self.asset['entry_path'] = self.asset['files'][0]['path'] = 'assets/taxonomy-models/wheat/glb/model.gltf'
        self.asset['files'].append({'path': 'assets/taxonomy-models/wheat/resources/mesh.bin',
                                   'download_url': 'https://example.org/mesh.bin',
                                   'sha256': hashlib.sha256(binary).hexdigest(), 'bytes': len(binary)})
        def opener(request, **kwargs):
            return Response(binary if request.full_url.endswith('.bin') else payload)
        self.assertEqual('downloaded', install_asset(self.asset, self.root, opener=opener))

    def test_public_itch_archive_is_verified_once_and_only_requested_member_installed(self):
        payload = glb(); package = io.BytesIO()
        with zipfile.ZipFile(package, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr('free-pack/model.glb', payload)
            archive.writestr('../must-not-extract.txt', 'Not an allowed project file')
        package = package.getvalue()
        descriptor = {'provider': 'itch-zip', 'page_url': 'https://creator.itch.io/free-pack',
                      'upload_id': 123, 'member': 'free-pack/model.glb',
                      'sha256': hashlib.sha256(package).hexdigest(), 'bytes': len(package)}
        self.asset['files'][0].pop('download_url'); self.asset['files'][0]['archive'] = descriptor
        calls = []
        def opener(request, **kwargs):
            calls.append(request)
            if request.get_method() == 'POST':
                self.assertEqual(b'csrf_token=dynamic-token', request.data)
                self.assertEqual('https://creator.itch.io/free-pack', request.get_header('Referer'))
                return Response(b'{"url":"https://cdn.example.org/fresh-download.zip"}')
            if request.full_url.endswith('free-pack'):
                return Response(b'<meta name="csrf_token" value="dynamic-token" />')
            return Response(package)
        cache = ArchiveDownloads(opener)
        self.assertEqual('downloaded', install_asset(self.asset, self.root, archives=cache))
        second = copy.deepcopy(self.asset); second['id'] = 'another'
        second['entry_path'] = second['files'][0]['path'] = 'assets/taxonomy-models/another/model.glb'
        self.assertEqual('downloaded', install_asset(second, self.root, archives=cache))
        self.assertEqual(3, len(calls), 'One page, one public file request and one ZIP download')
        self.assertEqual(2, len(list(self.root.rglob('*.glb'))))
        self.assertFalse((self.root.parent/'must-not-extract.txt').exists())
        self.assertEqual([], list(self.root.rglob('*.zip')))

    def test_changed_archive_or_changed_member_never_publishes(self):
        payload = glb(); package = io.BytesIO()
        with zipfile.ZipFile(package, 'w') as archive:
            archive.writestr('model.glb', payload)
        package = package.getvalue()
        descriptor = {'provider': 'itch-zip', 'page_url': 'https://creator.itch.io/free-pack',
                      'upload_id': 123, 'member': 'model.glb',
                      'sha256': hashlib.sha256(package).hexdigest(), 'bytes': len(package)}
        for changed in ('archive', 'member'):
            self.asset = asset(payload); self.asset['files'][0].pop('download_url')
            self.asset['files'][0]['archive'] = copy.deepcopy(descriptor)
            if changed == 'archive': self.asset['files'][0]['archive']['sha256'] = '0'*64
            else: self.asset['files'][0]['sha256'] = '0'*64
            def opener(request, **kwargs):
                if request.get_method() == 'POST':
                    return Response(b'{"url":"https://cdn.example.org/fresh-download.zip"}')
                return Response(b'<meta name="csrf_token" value="token">' if request.full_url.endswith('free-pack') else package)
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                install_asset(self.asset, self.root, archives=ArchiveDownloads(opener))
            self.assertEqual([], list(self.root.rglob('*.glb')))
            self.assertEqual([], list(self.root.rglob('*.tmp')))

    def test_archive_member_crc_is_checked_even_with_matching_archive_hash(self):
        payload = glb(); package = io.BytesIO()
        with zipfile.ZipFile(package, 'w', compression=zipfile.ZIP_STORED) as archive:
            archive.writestr('model.glb', payload)
        # Corrupt the member while retaining its original CRC in both ZIP headers.
        package = package.getvalue().replace(payload, payload[:-1]+b'!', 1)
        descriptor = {'provider': 'itch-zip', 'page_url': 'https://creator.itch.io/free-pack',
                      'upload_id': 123, 'member': 'model.glb',
                      'sha256': hashlib.sha256(package).hexdigest(), 'bytes': len(package)}
        metadata = self.asset['files'][0]; metadata.pop('download_url'); metadata['archive'] = descriptor
        cache = ArchiveDownloads()
        key = (descriptor['provider'], descriptor['page_url'], descriptor['upload_id'],
               descriptor['sha256'], descriptor['bytes'])
        cache._cache[key] = package
        with self.assertRaisesRegex(ValueError, 'CRC'):
            install_asset(self.asset, self.root, archives=cache)
        self.assertEqual([], list(self.root.rglob('*.glb')))


if __name__ == '__main__':
    unittest.main()
