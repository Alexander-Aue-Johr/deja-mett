#!/usr/bin/env python3
"""Exercise the actual starter and byte-verify V10 HTTP assets; no browser fixture."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import queue
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request

try:
    from .verify_runtime_v5 import task_command, verify_environment_port
except ImportError:
    from verify_runtime_v5 import task_command, verify_environment_port

ROOT = Path(__file__).resolve().parents[1]
# The shared sidebar image is part of the visual identity from version 1.
V9_SIDEBAR_SHA = 'e98b58afb3d46cc145f67e190c7fd928edaf18f93109c2514823f6e03a363049'
STATIC_FILES = (
    'index.html', 'styles.css', 'deja-mett.css', 'source-workspace.css',
    'fact-segments.css', 'classification-controls.css',
    'js/app.js', 'js/model.js', 'js/semantics.js', 'js/detail-locator.js',
    'js/requirement-scope.js', 'js/requirement-lifecycle.js', 'js/source-workspace.js',
    'js/json-viewer.js', 'js/fact-segments.js', 'js/pdf-viewer.js',
    'js/pdf-highlight-index.js', 'js/filter-model.js', 'js/classification-model.js',
    'js/csv-export.js', 'data/canonical/classification_filter_policy.json',
)


@contextmanager
def running_application(root, *, port=0, command=None, timeout=90):
    """Parent and client share one loopback context; always terminate the child."""
    root = Path(root)
    command = command or [sys.executable, '-u', str(root / 'start.py'), '--no-browser', '--port', str(port)]
    process = subprocess.Popen(command, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               text=True, encoding='utf-8', errors='replace')
    lines, log = queue.Queue(), []

    def collect():
        for line in process.stdout:
            lines.put(line.rstrip())

    threading.Thread(target=collect, daemon=True).start()
    try:
        deadline, url = time.monotonic() + timeout, None
        while time.monotonic() < deadline:
            try:
                line = lines.get(timeout=.1)
            except queue.Empty:
                if process.poll() is not None:
                    raise RuntimeError('Application starter stopped:\n' + '\n'.join(log))
                continue
            log.append(line)
            if line.startswith('Dashboard: '):
                url = line.split(' ', 1)[1].strip()
                break
        if not url:
            raise RuntimeError('Application starter did not start its HTTP server:\n' + '\n'.join(log))
        yield url, log
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill(); process.wait()


def verify(root=ROOT, *, expected_release='10.0.0', extra_static=(), extra_stylesheets=(),
           validate_catalogue=None):
    root = Path(root).resolve()
    config = json.loads((root / '.vscode/tasks.json').read_text(encoding='utf-8'))
    task = next(t for t in config['tasks'] if t['label'] == 'Deja METT: Linux lokal starten (Port wählen)')
    windows_task = next(t for t in config['tasks'] if t['label'] == 'Deja METT: Windows lokal starten (Port wählen)')
    prompt = next(t for t in config['inputs'] if t['id'] == 'dejaMettPort')
    assert config['version'] == '2.0.0' and len(config['tasks']) == 7
    assert task['type'] == 'process' and task['command'] == 'python3'
    assert windows_task['command'] == r'${env:SystemRoot}\System32\cmd.exe'
    assert windows_task['args'] == ['/d', '/c', 'START.bat']
    assert windows_task['options']['env']['DEJA_METT_PORT'] == '${input:dejaMettPort}'
    assert prompt['type'] == 'promptString' and prompt['default'] == '8766'
    assert '${input:dejaMettPort}' in task['args'] and '--strict-port' in task['args']
    checks = []
    with tempfile.TemporaryDirectory(prefix='deja-mett-v10-task-') as temporary:
        workspace = Path(temporary) / 'Projekt mit Leerzeichen'
        workspace.symlink_to(root, target_is_directory=True)
        with socket.socket() as probe:
            probe.bind(('127.0.0.1', 0)); port = probe.getsockname()[1]
        with running_application(workspace, command=task_command(task, workspace, port)) as (url, log):
            assert urllib.parse.urlparse(url).port == port

            def get(relative, expected=None):
                with urllib.request.urlopen(url + relative, timeout=30) as response:
                    content = response.read(); ctype = response.headers.get('Content-Type', '')
                    assert response.status == 200, relative
                    if expected is not None:
                        assert content == expected, f'HTTP bytes differ: {relative}'
                    checks.append({'path': relative, 'status': response.status, 'content_type': ctype,
                                   'bytes': len(content), 'sha256': hashlib.sha256(content).hexdigest(),
                                   'matches_local_bytes': expected is not None})
                    return content, ctype

            for relative in dict.fromkeys((*STATIC_FILES, *extra_static)):
                content, ctype = get(relative, (root / 'web' / relative).read_bytes())
                assert 'charset=utf-8' in ctype.lower(), (relative, ctype)
                content.decode('utf-8')
            index = (root / 'web/index.html').read_text(encoding='utf-8')
            for stylesheet in ('fact-segments.css', 'classification-controls.css', *extra_stylesheets):
                assert f'href="{stylesheet}"' in index
            picture, ctype = get('assets/deja-mett-sidebar.png', (root / 'web/assets/deja-mett-sidebar.png').read_bytes())
            assert ctype == 'image/png' and hashlib.sha256(picture).hexdigest() == V9_SIDEBAR_SHA
            texture, ctype = get('assets/slate-texture.png', (root / 'web/assets/slate-texture.png').read_bytes())
            assert ctype == 'image/png'
            catalogue = json.loads(get('data/catalog.json', (root / 'web/data/catalog.json').read_bytes())[0])
            assert catalogue['release_version'] == expected_release
            extension_checks = validate_catalogue(catalogue, root) if validate_catalogue else None
            files = catalogue['canonicalFiles']
            assert 'data/classification_filter_policy.json' in files
            assert len(files) == len(catalogue['canonicalFileIntegrity'])
            for relative in files:
                content = (root / relative).read_bytes()
                copied = root / 'web/data/canonical' / Path(relative).relative_to('data')
                info = catalogue['canonicalFileIntegrity'][relative]
                assert content == copied.read_bytes(), relative
                assert len(content) == info['bytes'] and hashlib.sha256(content).hexdigest() == info['sha256']
            for relative in ('requirements.json', 'annotations.json', 'classification_assertions.json',
                             'metadata.json', 'requirement_applicability.json', 'measures/by-2023-p22.json'):
                get('data/canonical/' + relative, (root / 'data' / relative).read_bytes())
            document = catalogue['documents'][0]
            pdf, ctype = get(document['url'], (root / 'web' / document['url']).read_bytes())
            assert ctype == 'application/pdf' and hashlib.sha256(pdf).hexdigest() == document['sha256']
        rejected = []
        for value in ('kein-port', '65536', '-1'):
            result = subprocess.run(task_command(task, workspace, value), cwd=workspace,
                                    capture_output=True, text=True, encoding='utf-8', timeout=10)
            assert result.returncode != 0 and 'Dashboard:' not in result.stdout
            rejected.append(value)
    report = {'release': catalogue['release_version'], 'result': 'passed',
              'task_configuration': '.vscode/tasks.json', 'configured_port_applied': True,
              'workspace_path_with_spaces': True, 'invalid_ports_rejected': rejected,
              'environment_port': verify_environment_port(root),
              'canonical_files_byte_verified': len(files),
              'new_fact_modules_styles_and_policy_http_byte_verified': True,
              'original_sidebar_bytes_verified': True,
              'pdf_hashes': 'All original PDFs verified by actual starter; doc-01 also retrieved byte-for-byte over HTTP.',
              'requirements_sha256': catalogue['canonicalFileIntegrity']['data/requirements.json']['sha256'],
              'http_checks': checks,
              'limitations': ['Real Linux process and HTTP delivery; Windows task override checked as configuration only.',
                              'Environment port handoff used by START.bat executed with the real Python starter.',
                              'No native browser, VS Code input-dialog automation or visual PDF/layout certification.']}
    if extension_checks is not None:
        report['extension_checks'] = extension_checks
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--report', type=Path, help='Default: <root>/docs/qa/http-runtime-v10.json')
    args = parser.parse_args()
    report = verify(args.root)
    target = args.report or args.root / 'docs/qa/http-runtime-v10.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in report.items() if key != 'http_checks'}, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
