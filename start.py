#!/usr/bin/env python3
"""Deja METT HTTP/HTTPS starter (Python standard library only).

For a shared/permanent deployment use the supplied nginx static site or reverse proxy. Direct
TLS is useful on an internal server or for development with a trusted certificate.
"""
import argparse
import errno
import functools
import http.server
import mimetypes
import os
import socket
import ssl
import sys
import threading
import webbrowser
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, unquote
from tools.build_catalog import build, load_catalogue, validate
from tools.review_feedback import FeedbackStore, ReviewFeedbackMixin
import json

ROOT = Path(__file__).resolve().parent
for extension, media_type in [('.mjs', 'text/javascript'), ('.wasm', 'application/wasm'), ('.pdf', 'application/pdf')]:
    mimetypes.add_type(media_type, extension)


class Handler(ReviewFeedbackMixin, http.server.SimpleHTTPRequestHandler):
    def guess_type(self, path):
        content_type = super().guess_type(path)
        if content_type.startswith('text/') or content_type in ['application/json', 'application/javascript', 'application/manifest+json', 'image/svg+xml']:
            return content_type + '; charset=utf-8'
        return content_type

    def send_head(self):
        # The published web root is the only accessible tree. Do not expose keys,
        # hidden files, directory listings, or symlinks pointing outside that tree.
        root = Path(self.directory).resolve()
        target = Path(self.translate_path(self.path)).resolve()
        if target.is_dir():
            for name in ('index.html', 'index.htm'):
                index = target / name
                if index.is_file():
                    target = index.resolve()
                    break
        try:
            relative = target.relative_to(root)
        except ValueError:
            self.send_error(403, 'Outside the published web root')
            return None
        if any(part.startswith('.') for part in relative.parts) or target.suffix.lower() in {'.key', '.pem', '.p12', '.pfx'}:
            self.send_error(403, 'File is not public')
            return None
        if target.is_dir() and not any((target / name).is_file() for name in ('index.html', 'index.htm')):
            self.send_error(404, 'Directory listings are disabled')
            return None
        return super().send_head()

    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        super().end_headers()

    def log_message(self, format, *args):
        if getattr(self.server, 'verbose', False):
            super().log_message(format, *args)


class AtlasHTTPServer(http.server.ThreadingHTTPServer):
    """TLS handshakes run in request threads, not in the accept loop."""
    daemon_threads = True

    def __init__(self, address, handler, tls_context=None):
        self.tls_context = tls_context
        self.verbose = False
        super().__init__(address, handler)

    def process_request_thread(self, request, client_address):
        connection = request
        try:
            request.settimeout(15)
            if self.tls_context is not None:
                connection = self.tls_context.wrap_socket(request, server_side=True, do_handshake_on_connect=False)
                connection.do_handshake()
            connection.settimeout(30)
            self.finish_request(connection, client_address)
        except (ssl.SSLError, TimeoutError, ConnectionError, OSError):
            if self.verbose:
                print('Verbindung abgebrochen:', client_address, file=sys.stderr)
        except Exception:
            self.handle_error(connection, client_address)
        finally:
            self.shutdown_request(connection)


class AtlasHTTPServerV6(AtlasHTTPServer):
    address_family = socket.AF_INET6


def create_tls_context(cert, key, web_root):
    """Fail closed: an incomplete/invalid TLS configuration never becomes HTTP."""
    if not cert and not key:
        return None
    if not cert or not key:
        raise ValueError('HTTPS benötigt beide Parameter: --tls-cert und --tls-key.')
    root = Path(web_root).resolve()
    paths = []
    for value, label in [(cert, 'Zertifikat'), (key, 'Privater Schlüssel')]:
        path = Path(value).expanduser().resolve()
        try:
            path.relative_to(root)
        except ValueError:
            pass
        else:
            raise ValueError(label + ' muss außerhalb des öffentlich ausgelieferten web-Ordners liegen.')
        if not path.is_file():
            raise ValueError(label + ' nicht gefunden: ' + str(path))
        paths.append(path)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.set_alpn_protocols(['http/1.1'])
    # Never prompt for passwords in a background service. Supply a readable,
    # unencrypted service key protected by filesystem permissions.
    context.load_cert_chain(str(paths[0]), str(paths[1]), password=lambda: '')
    return context


def bind_server(host, port, handler, tls_context=None, strict_port=False):
    server_class = AtlasHTTPServerV6 if ':' in host else AtlasHTTPServer
    candidates = [port] if strict_port or port == 0 else range(port, min(port + 30, 65536))
    last_error = None
    for candidate in candidates:
        try:
            return server_class((host, candidate), handler, tls_context=tls_context)
        except OSError as error:
            last_error = error
            if error.errno != errno.EADDRINUSE:
                raise
    raise OSError(errno.EADDRINUSE, 'Port belegt; bitte einen freien Port wählen.') from last_error


def normalize_public_url(value):
    """An explicitly configured origin plus optional existing reverse-proxy prefix.

    Forwarded headers are deliberately NOT trusted for write authorization.
    Supports Python 3.8 and does not change Apache or the listening address.
    """
    if not value:
        return ''
    public = urlsplit(value)
    try:
        public.port
    except ValueError as exc:
        raise ValueError('Ungültiger Port in --public-url.') from exc
    if (public.scheme not in ('http', 'https') or not public.hostname or
            public.username or public.password or public.query or public.fragment or
            any(ord(c) < 33 for c in value) or '\\' in value):
        raise ValueError('--public-url benötigt eine HTTP(S)-Adresse ohne Zugangsdaten, Query oder Fragment.')
    decoded = unquote(public.path)
    if any(part in ('.', '..') for part in decoded.split('/')) or decoded.startswith('//'):
        raise ValueError('Ungültiger Unterpfad in --public-url.')
    path = public.path.rstrip('/') + '/'
    return urlunsplit((public.scheme, public.netloc, path, '', ''))


def resolved_within(path, parent):
    """Equivalent containment guard for Python >= 3.8, including symlinks."""
    try:
        Path(path).resolve().relative_to(Path(parent).resolve())
        return True
    except ValueError:
        return False


def feedback_cluster_registry(review):
    # Flat groups remain as a stable import contract. Display groups may split a
    # former cluster by preference. Carry its prior feedback into both subsets.
    if review.get('preference_groups'):
        clusters = [c for p in review['preference_groups'] for g in p['groups']
                    for code in g['codes'] for c in code['clusters']]
    else:
        clusters = [c for g in review['groups'] for code in g['codes'] for c in code['clusters']]
    aliases = {c['id']: c['legacy_id'] for c in clusters if c.get('legacy_id')}
    return [c['id'] for c in clusters], aliases


def main(argv=None):
    parser = argparse.ArgumentParser(description='Deja METT über HTTP oder HTTPS starten')
    parser.add_argument('--port', type=int, default=os.environ.get('DEJA_METT_PORT') or 8765, help='Port (Standard: DEJA_METT_PORT oder 8765; 0 = automatisch)')
    parser.add_argument('--host', default='127.0.0.1', help='Bind-Adresse (Standard: nur lokaler Rechner)')
    parser.add_argument('--no-browser', action='store_true', help='Browser nicht automatisch öffnen (SSH/Server)')
    parser.add_argument('--check', action='store_true', help='Katalog und PDF-Prüfsummen prüfen und beenden')
    parser.add_argument('--verbose', action='store_true', help='HTTP-Anfragen protokollieren')
    parser.add_argument('--strict-port', action='store_true', help='Bei belegtem Port abbrechen; wichtig für Reverse-Proxy/systemd')
    parser.add_argument('--tls-cert', default=os.environ.get('DEJA_METT_TLS_CERT'), help='PEM-Zertifikat samt Zwischenzertifikaten (HTTPS)')
    parser.add_argument('--tls-key', default=os.environ.get('DEJA_METT_TLS_KEY'), help='Passender privater PEM-Schlüssel, außerhalb von web/')
    parser.add_argument('--public-url', default=os.environ.get('DEJA_METT_PUBLIC_URL'), help='Optionale Browseradresse mit dem Zertifikats-Hostnamen; ändert nicht die Bind-Adresse')
    parser.add_argument('--feedback-file', default=os.environ.get('DEJA_METT_FEEDBACK_FILE'), help='Separate private JSON-Datei für Kommentare (Standard: var/review-comments.json)')
    args = parser.parse_args(argv)
    if not 0 <= args.port <= 65535:
        parser.error('--port muss zwischen 0 und 65535 liegen')
    try:
        args.public_url = normalize_public_url(args.public_url)
    except ValueError as error:
        parser.error(str(error))
    if args.check:
        errors = validate(load_catalogue(ROOT), ROOT, verify_pdf=True)
        if errors:
            for error in errors:
                print(error)
            return 1
        print('Daten und Original-PDFs erfolgreich geprüft.')
        return 0
    try:
        context = create_tls_context(args.tls_cert, args.tls_key, ROOT / 'web')
        if context and args.public_url and urlsplit(args.public_url).scheme != 'https':
            raise ValueError('--public-url muss bei direktem TLS mit https:// beginnen.')
    except (ValueError, OSError, ssl.SSLError) as error:
        print('HTTPS-Konfiguration ungültig: ' + str(error), file=sys.stderr)
        return 1
    print('Deja METT: Katalog wird aus den Einzeldateien aufgebaut …', flush=True)
    try:
        data, _ = build(ROOT, verify_pdf=True)
        handler = functools.partial(Handler, directory=str(ROOT / 'web'))
        server = bind_server(args.host, args.port, handler, tls_context=context, strict_port=args.strict_port)
    except (ValueError, OSError) as error:
        print('Start fehlgeschlagen: ' + str(error), file=sys.stderr)
        return 1
    feedback_path = Path(args.feedback_file).expanduser().resolve() if args.feedback_file else ROOT / 'var' / 'review-comments.json'
    for forbidden in (ROOT / 'web', ROOT / 'data'):
        if resolved_within(feedback_path, forbidden):
            server.server_close()
            print('Kommentardatei muss außerhalb von web/ und data/ liegen.', file=sys.stderr)
            return 1
    review_path = ROOT / 'web/data/canonical/review/assignment-review.json'
    if review_path.exists():
        review = json.loads(review_path.read_text(encoding='utf-8'))
        ids, aliases = feedback_cluster_registry(review)
        server.feedback_store = FeedbackStore(feedback_path, ids, cluster_aliases=aliases)
    public = urlsplit(args.public_url or '')
    server.feedback_public_origin = urlunsplit((public.scheme, public.netloc, '', '', '')) if public.netloc else ''
    server.verbose = args.verbose
    port = server.server_address[1]
    browse_host = '127.0.0.1' if args.host in ('0.0.0.0', '::') else args.host
    if ':' in browse_host:
        browse_host = '[' + browse_host + ']'
    local_url = '{}://{}:{}/'.format('https' if context else 'http', browse_host, port)
    url = args.public_url or local_url
    print('{} Maßnahmenfassungen geladen.'.format(len(data['measures'])))
    print('Dashboard:', url, flush=True)
    print('Listener: {}:{} ({})'.format(args.host, port, 'HTTPS / TLS ≥ 1.2' if context else 'HTTP'), flush=True)
    if args.public_url and args.port != 0 and port != args.port:
        print('Achtung: Folgeport gewählt. --public-url bzw. Proxy-Ziel prüfen; für festen Serverport --strict-port verwenden.')
    if context:
        print('HTTPS-Aufruf muss zum Hostnamen des Zertifikats passen. Zertifikatsvertrauen im Browser ist separat erforderlich.')
    if args.host not in ('127.0.0.1', '::1', 'localhost'):
        print('Hinweis: Der Katalog besitzt keine Anmeldung. Zugriff auf das vorgesehene Netz beschränken.')
    print('Dieses Fenster geöffnet lassen. Mit Strg+C beenden.', flush=True)
    if not args.no_browser:
        timer = threading.Timer(.5, lambda: webbrowser.open(url))
        timer.daemon = True
        timer.start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nDeja METT beendet.')
    finally:
        server.server_close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
