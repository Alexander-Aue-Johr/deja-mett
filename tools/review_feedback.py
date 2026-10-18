"""Small same-origin feedback API. Catalogue files are never writable through this API.

Only the latest comments leave the server. Previous saved revisions stay in the
private JSON file, outside web/. Anonymous writer keys isolate colleagues' drafts;
they are not an institutional authentication system.
"""
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import copy
import json
import os
from pathlib import Path
import re
import tempfile
import threading
from urllib.parse import urlsplit

_TOKEN = re.compile(r'^[a-f0-9]{64}$')
_CLUSTER = re.compile(r'^[a-z0-9_-]{1,150}$')

class FeedbackError(Exception):
    def __init__(self, status, message):
        self.status, self.message = status, message
        super().__init__(message)

class FeedbackStore:
    def __init__(self, path, allowed_clusters, cluster_aliases=None):
        self.path = Path(path).resolve()
        self.allowed_clusters = frozenset(allowed_clusters)
        self.cluster_aliases = dict(cluster_aliases or {})
        self.lock = threading.RLock()

    @contextmanager
    def _locked(self):
        with self.lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            fd = os.open(str(self.path) + '.lock', os.O_CREAT | os.O_RDWR, 0o600)
            try:
                if os.name == 'nt':
                    import msvcrt
                    if os.fstat(fd).st_size == 0: os.write(fd, b'0')
                    os.lseek(fd, 0, 0); msvcrt.locking(fd, msvcrt.LK_LOCK, 1)
                else:
                    import fcntl
                    fcntl.flock(fd, fcntl.LOCK_EX)
                yield
            finally:
                if os.name == 'nt':
                    os.lseek(fd, 0, 0); msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
                else:
                    fcntl.flock(fd, fcntl.LOCK_UN)
                os.close(fd)

    def _load(self):
        if not self.path.exists(): return {'schema_version': 1, 'clusters': {}}
        try:
            data = json.loads(self.path.read_text(encoding='utf-8'))
            if data.get('schema_version') != 1 or not isinstance(data.get('clusters'), dict):
                raise ValueError('unknown schema')
            # Existing feedback belongs to the former shared topic. Preserve its
            # versions when displaying separately reviewed subsets. No overwrite
            # of edits already made to either new cluster.
            for new_id, old_id in self.cluster_aliases.items():
                if new_id in self.allowed_clusters and new_id not in data['clusters'] and old_id in data['clusters']:
                    data['clusters'][new_id] = copy.deepcopy(data['clusters'][old_id])
                    for record in data['clusters'][new_id].values():
                        record['inherited_from_cluster'] = old_id
            return data
        except (ValueError, UnicodeError) as exc:
            # Never replace a corrupt file with an empty one.
            raise FeedbackError(500, 'Kommentardatei konnte nicht sicher gelesen werden.') from exc

    @staticmethod
    def writer_id(key):
        if not isinstance(key, str) or not _TOKEN.fullmatch(key):
            raise FeedbackError(400, 'Ungültiger Browser-Schlüssel.')
        return hashlib.sha256(key.encode('ascii')).hexdigest()

    def current(self, key=None):
        mine = self.writer_id(key) if key else None
        with self._locked():
            data = self._load()
            return {'clusters': {cluster: [dict(record['current'], id=author, mine=author == mine)
                for author, record in writers.items()]
                for cluster, writers in data['clusters'].items() if cluster in self.allowed_clusters}}

    def save(self, body):
        if not isinstance(body, dict): raise FeedbackError(400, 'JSON-Objekt erwartet.')
        cluster = body.get('cluster_id')
        if not isinstance(cluster, str) or not _CLUSTER.fullmatch(cluster) or cluster not in self.allowed_clusters:
            raise FeedbackError(400, 'Unbekannter Cluster.')
        writer = self.writer_id(body.get('writer_key'))
        author, comment = body.get('author'), body.get('comment')
        if not isinstance(author, str) or not 1 <= len(author.strip()) <= 100:
            raise FeedbackError(400, 'Bitte einen Namen mit höchstens 100 Zeichen angeben.')
        if not isinstance(comment, str) or len(comment) > 10000:
            raise FeedbackError(400, 'Der Kommentar darf höchstens 10.000 Zeichen enthalten.')
        revision = body.get('revision')
        if type(revision) is not int or revision < 0:
            raise FeedbackError(400, 'Ungültiger Revisionsstand.')
        author = author.strip()
        with self._locked():
            data = self._load()
            writers = data['clusters'].setdefault(cluster, {})
            record = writers.get(writer, {'current': None, 'history': []})
            old = record['current']
            # Safe retries after a lost response, without creating duplicate versions.
            if old and old['author'] == author and old['comment'] == comment:
                return dict(old, id=writer, mine=True, changed=False)
            actual = old['revision'] if old else 0
            if revision != actual:
                raise FeedbackError(409, 'Der Kommentar wurde in einem anderen Tab geändert. Entwurf bleibt erhalten; bitte neu laden und abgleichen.')
            new = {'author': author, 'comment': comment, 'revision': actual+1,
                   'updated_at': datetime.now(timezone.utc).isoformat(timespec='milliseconds')}
            if old: record['history'].append(old)
            record['current'] = new
            writers[writer] = record
            fd, tmp = tempfile.mkstemp(prefix='.' + self.path.name + '.', suffix='.tmp', dir=self.path.parent)
            try:
                with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2); f.write('\n')
                    f.flush(); os.fsync(f.fileno())
                os.replace(tmp, self.path)
                if os.name != 'nt':
                    dfd = os.open(self.path.parent, os.O_RDONLY)
                    try: os.fsync(dfd)
                    finally: os.close(dfd)
            finally:
                if os.path.exists(tmp): os.unlink(tmp)
            return dict(new, id=writer, mine=True, changed=True)

class ReviewFeedbackMixin:
    """Route only the feedback endpoint; all existing static/TLS behavior survives."""
    feedback_route = '/api/review/comments'

    def _feedback_json(self, status, obj):
        raw = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(raw)

    def _feedback_store(self):
        store = getattr(self.server, 'feedback_store', None)
        if store is None: raise FeedbackError(503, 'Kommentarservice ist nicht eingerichtet.')
        return store

    def _origin_check(self):
        if self.headers.get('Sec-Fetch-Site') == 'cross-site':
            raise FeedbackError(403, 'Nur Anfragen aus diesem Dashboard sind erlaubt.')
        origin = self.headers.get('Origin')
        if origin:
            public = getattr(self.server, 'feedback_public_origin', '')
            scheme = 'https' if getattr(self.server, 'tls_context', None) else 'http'
            own = scheme + '://' + self.headers.get('Host', '')
            if origin.rstrip('/') not in {public.rstrip('/'), own.rstrip('/')}:
                raise FeedbackError(403, 'Die öffentliche Dashboard-Adresse ist noch nicht hinterlegt. DEJA_METT_PUBLIC_URL beim Benutzerdienst setzen.')

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == self.feedback_route:
            try:
                self._origin_check()
                obj = self._feedback_store().current(self.headers.get('X-Review-Writer'))
                self._feedback_json(200, obj)
            except FeedbackError as exc: self._feedback_json(exc.status, {'error': exc.message})
            except OSError: self._feedback_json(503, {'error': 'Kommentarspeicher ist nicht zugänglich.'})
        elif path.startswith('/api/review/'):
            self._feedback_json(404, {'error': 'Unbekannter Kommentar-Endpunkt.'})
        else: super().do_GET()

    def do_POST(self):
        if urlsplit(self.path).path != self.feedback_route:
            self._feedback_json(404, {'error': 'Unbekannter Kommentar-Endpunkt.'}); return
        try:
            self._origin_check()
            if self.headers.get('X-Deja-Mett-Write') != '1':
                raise FeedbackError(403, 'Schreibanfrage ohne Dashboard-Kennung.')
            if self.headers.get_content_type() != 'application/json':
                raise FeedbackError(415, 'application/json erforderlich.')
            if self.headers.get('Transfer-Encoding'):
                raise FeedbackError(400, 'Transfer-Encoding wird nicht unterstützt.')
            try: length = int(self.headers.get('Content-Length', '-1'))
            except ValueError: length = -1
            if length < 0 or length > 65536: raise FeedbackError(413, 'Ungültige oder zu große Anfrage.')
            try: body = json.loads(self.rfile.read(length).decode('utf-8'))
            except (ValueError, UnicodeError): raise FeedbackError(400, 'Ungültiges JSON.')
            saved = self._feedback_store().save(body)
            self._feedback_json(200, {'comment': saved})
        except FeedbackError as exc: self._feedback_json(exc.status, {'error': exc.message})
        except OSError: self._feedback_json(503, {'error': 'Kommentar konnte nicht auf dem Server gespeichert werden.'})
