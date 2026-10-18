#!/usr/bin/env python3
"""Start the local Deja METT. No third-party Python dependencies required."""
import argparse
import functools
import http.server
import mimetypes
import os
import socket
import sys
import threading
import webbrowser
from pathlib import Path
from tools.build_catalog import build, load_catalogue, validate

ROOT=Path(__file__).resolve().parent
mimetypes.add_type('text/javascript','.mjs')
mimetypes.add_type('application/wasm','.wasm')
mimetypes.add_type('application/pdf','.pdf')

class Handler(http.server.SimpleHTTPRequestHandler):
    def guess_type(self,path):
        content_type=super().guess_type(path)
        if content_type.startswith('text/') or content_type in ['application/json','application/javascript','application/manifest+json','image/svg+xml']:
            return content_type+'; charset=utf-8'
        return content_type
    def end_headers(self):
        self.send_header('Cache-Control','no-cache')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        super().end_headers()
    def log_message(self,format,*args):
        if self.server.verbose:super().log_message(format,*args)

def main():
    parser=argparse.ArgumentParser(description='Deja METT lokal starten')
    parser.add_argument('--port',type=int,default=os.environ.get('DEJA_METT_PORT') or 8765,help='Preferred port (default: DEJA_METT_PORT or 8765); the next available port is selected if busy')
    parser.add_argument('--host',default='127.0.0.1',help='Bind address (default: local computer only)')
    parser.add_argument('--no-browser',action='store_true',help='Do not open the web browser automatically')
    parser.add_argument('--check',action='store_true',help='Validate catalogue and PDF checksums, then exit')
    parser.add_argument('--verbose',action='store_true',help='Print HTTP request logs')
    parser.add_argument('--strict-port',action='store_true',help='Fail if the requested port is already in use')
    args=parser.parse_args()
    if not 0<=args.port<=65535:parser.error('--port must be between 0 and 65535')
    if args.check:
        data=load_catalogue(ROOT);errors=validate(data,ROOT,verify_pdf=True)
        if errors:
            for e in errors:print(e)
            return 1
        print('Daten und Original-PDFs erfolgreich geprüft.');return 0
    print('Deja METT: Katalog wird aus den Einzeldateien aufgebaut …')
    try:data,_=build(ROOT,verify_pdf=True)
    except (ValueError,OSError) as error:
        print(str(error),file=sys.stderr);return 1
    handler=functools.partial(Handler,directory=str(ROOT/'web'))
    server=None
    for port in ([0] if args.port == 0 else range(args.port,min(args.port+(1 if args.strict_port else 30),65536))):
        try:
            server=http.server.ThreadingHTTPServer((args.host,port),handler);break
        except OSError:continue
    if server is None:
        print('Kein freier Port gefunden. Bitte --port mit einer anderen Nummer angeben.',file=sys.stderr);return 1
    server.verbose=args.verbose
    port=server.server_address[1];browse_host='127.0.0.1' if args.host in ['0.0.0.0','::'] else args.host
    url=f'http://{browse_host}:{port}/'
    print(f"{len(data['measures'])} Maßnahmenfassungen geladen.")
    print('Dashboard:',url)
    print('Dieses Fenster geöffnet lassen. Mit Strg+C beenden.')
    if not args.no_browser:
        timer=threading.Timer(.5,lambda:webbrowser.open(url));timer.daemon=True;timer.start()
    try:server.serve_forever()
    except KeyboardInterrupt:print('\nDeja METT beendet.')
    finally:server.server_close()
    return 0
if __name__=='__main__':sys.exit(main())
