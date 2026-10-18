#!/usr/bin/env python3
"""Exercise the configured VS Code process arguments and real local HTTP server.

This substitutes the same two task variables as VS Code, then runs the actual
starter from a project path containing spaces. It does not simulate the VS Code
input UI or certify browser layout. No third-party packages are required.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import queue
import socket
import subprocess
import tempfile
import threading
import time
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
SIDEBAR_SHA = 'e98b58afb3d46cc145f67e190c7fd928edaf18f93109c2514823f6e03a363049'


def task_command(task, workspace, port):
    def expand(value):
        return value.replace('${workspaceFolder}', str(workspace)).replace('${input:dejaMettPort}', str(port))
    command = [expand(task['command']), *(expand(a) for a in task['args'])]
    assert all('${' not in a for a in command), command
    return command + ['--no-browser']


def verify(root=ROOT, extra_static_files=()):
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
    with tempfile.TemporaryDirectory(prefix='deja-mett-task-') as temporary:
        workspace = Path(temporary) / 'Projekt mit Leerzeichen'
        workspace.symlink_to(root, target_is_directory=True)
        with socket.socket() as probe:
            probe.bind(('127.0.0.1', 0))
            port = probe.getsockname()[1]
        process = subprocess.Popen(task_command(task, workspace, port), cwd=workspace,
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                   text=True, encoding='utf-8')
        lines = queue.Queue()
        log = []

        def collect():
            for line in process.stdout:
                lines.put(line.rstrip())

        threading.Thread(target=collect, daemon=True).start()
        try:
            url = None
            deadline = time.monotonic() + 25
            while time.monotonic() < deadline:
                try:
                    line = lines.get(timeout=.1)
                except queue.Empty:
                    if process.poll() is not None:
                        raise RuntimeError('\n'.join(log))
                    continue
                log.append(line)
                if line.startswith('Dashboard: '):
                    url = line.split(' ', 1)[1]
                    break
            assert url, log
            assert urllib.parse.urlparse(url).port == port, (url, port)

            def get(path):
                with urllib.request.urlopen(url + path, timeout=15) as response:
                    content = response.read()
                    ctype = response.headers.get('Content-Type', '')
                    assert response.status == 200, path
                    checks.append({'path': path, 'status': response.status, 'content_type': ctype, 'bytes': len(content)})
                    return content, ctype

            for path in ['', 'styles.css', 'deja-mett.css', 'source-workspace.css',
                         'js/app.js', 'js/model.js', 'js/semantics.js', 'js/detail-locator.js', 'js/requirement-scope.js',
                         'js/source-workspace.js', 'js/json-viewer.js', *extra_static_files]:
                content, ctype = get(path)
                assert 'charset=utf-8' in ctype.lower(), (path, ctype)
                content.decode('utf-8')
            picture, ctype = get('assets/deja-mett-sidebar.png')
            assert ctype == 'image/png' and hashlib.sha256(picture).hexdigest() == SIDEBAR_SHA
            texture, ctype = get('assets/slate-texture.png')
            assert ctype == 'image/png' and texture == (root / 'web/assets/slate-texture.png').read_bytes()
            catalog = json.loads(get('data/catalog.json')[0])
            files = catalog['canonicalFiles']
            assert len(files) == len(catalog['canonicalFileIntegrity'])
            for relative in files:
                content = (root / relative).read_bytes()
                target = root / 'web/data/canonical' / Path(relative).relative_to('data')
                info = catalog['canonicalFileIntegrity'][relative]
                assert content == target.read_bytes(), relative
                assert len(content) == info['bytes'] and hashlib.sha256(content).hexdigest() == info['sha256']
            for relative in ['data/requirements.json', 'data/relations.json', 'data/annotations.json',
                             'data/metadata.json', 'data/documents.json', 'data/requirement_applicability.json', 'data/measures/by-2023-t10.json']:
                content, ctype = get('data/canonical/' + Path(relative).relative_to('data').as_posix())
                assert 'charset=utf-8' in ctype.lower() and content == (root / relative).read_bytes()
            document = catalog['documents'][0]
            content, ctype = get(document['url'])
            assert ctype == 'application/pdf' and hashlib.sha256(content).hexdigest() == document['sha256']
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        rejected = []
        for value in ['kein-port', '65536', '-1']:
            result = subprocess.run(task_command(task, workspace, value), cwd=workspace,
                                    capture_output=True, text=True, encoding='utf-8', timeout=10)
            assert result.returncode != 0 and 'Dashboard:' not in result.stdout, value
            rejected.append(value)
    environment_check = verify_environment_port(root)
    return {
        'environment_port': environment_check,
        'release': catalog.get('release_version'), 'result': 'passed',
        'task_configuration': '.vscode/tasks.json', 'configured_port_applied': True,
        'workspace_path_with_spaces': True, 'invalid_ports_rejected': rejected,
        'canonical_files_byte_verified': len(files), 'original_sidebar_bytes_verified': True,
        'pdf_hashes': 'All 18 verified by actual starter; doc-01 additionally retrieved in full over HTTP',
        'http_checks': checks,
        'limitations': ['Linux task command and the Windows-style environment port handoff executed with --no-browser for automation.',
                       'Windows override checked as configuration; no Windows runtime available.',
                       'VS Code input dialog and browser layout not exercised.',
                       'Rendered PDF/annotation checks are documented separately; they do not certify the browser layout.']
    }



def verify_environment_port(root):
    """Exercise the same data handoff as START.bat, without a shell on Linux."""
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', 0))
        port = probe.getsockname()[1]
    environment = os.environ.copy()
    environment['DEJA_METT_PORT'] = str(port)
    command = ['python3', '-u', str(root / 'start.py'), '--no-browser']
    process = subprocess.Popen(command, cwd=root, env=environment, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, text=True, encoding='utf-8')
    lines = queue.Queue()
    def collect():
        for line in process.stdout:
            lines.put(line.rstrip())
    threading.Thread(target=collect, daemon=True).start()
    try:
        deadline = time.monotonic() + 25
        url = None
        log = []
        while time.monotonic() < deadline:
            try:
                line = lines.get(timeout=.1)
            except queue.Empty:
                if process.poll() is not None:
                    raise RuntimeError('\n'.join(log))
                continue
            log.append(line)
            if line.startswith('Dashboard: '):
                url = line.split(' ', 1)[1]
                break
        assert url and urllib.parse.urlparse(url).port == port, log
        with urllib.request.urlopen(url, timeout=10) as response:
            assert response.status == 200
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill(); process.wait()
    rejected = []
    for value in ['kein-port', '-1', '65536', '12 & echo invalid']:
        environment['DEJA_METT_PORT'] = value
        outcome = subprocess.run(command, cwd=root, env=environment, capture_output=True,
                                 text=True, encoding='utf-8', timeout=10)
        assert outcome.returncode == 2 and 'Dashboard:' not in outcome.stdout, value
        rejected.append(value)
    outcome = subprocess.run(command + ['--port', '12345', '--check'], cwd=root,
                             env=environment, capture_output=True, text=True,
                             encoding='utf-8', timeout=15)
    assert outcome.returncode == 0, outcome.stderr
    return {'configured_environment_port_applied': True, 'invalid_values_rejected': rejected,
            'cli_port_overrides_environment': True,
            'scope': 'Actual Python starter with the environment handoff used by START.bat; this is not execution of cmd.exe or VS Code on Windows.'}

if __name__ == '__main__':
    report = verify()
    target = ROOT / 'docs/qa/http-runtime-v5.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in report.items() if k != 'http_checks'}, ensure_ascii=False, indent=2))
