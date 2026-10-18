#!/usr/bin/env python3
"""Run the real Linux starter over HTTP/HTTPS and check nginx examples locally.

All keys are temporary, local-only test credentials outside the project. The
client verifies the certificate AND hostname. No system service is installed.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.verify_runtime_v10 import running_application,verify
from tools.verify_runtime_v10_1 import verify_catalogue_version


def port():
    with socket.socket() as s:
        s.bind(('127.0.0.1',0)); return s.getsockname()[1]


def secure_get(base,path,trust,expected=None,headers=None):
    req=urllib.request.Request(base+path,headers=headers or {})
    with urllib.request.urlopen(req,context=trust,timeout=30) as response:
        negotiated_tls=response.fp.raw._sock.version()
        data=response.read()
        if expected is not None: assert data==expected,path
        return {'path':path,'status':response.status,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),
                'content_type':response.headers.get('Content-Type'),'tls_version':negotiated_tls}


def stop(process):
    process.terminate()
    try:process.wait(timeout=5)
    except subprocess.TimeoutExpired:process.kill();process.wait()


def verify_secure(root):
    executable=shutil.which('openssl')
    if not executable:raise RuntimeError('openssl is required for this optional release test, not for normal startup')
    report={'hostname_and_certificate_verified':True,'certificate_verification_bypassed':False,'tests':[]}
    with tempfile.TemporaryDirectory(prefix='deja-mett-https-') as temp:
        tmp=Path(temp);tmp.chmod(0o755);cert=tmp/'localhost.crt';key=tmp/'localhost.key'
        subprocess.run([executable,'req','-x509','-newkey','rsa:2048','-nodes','-keyout',str(key),'-out',str(cert),'-days','1',
                       '-subj','/CN=localhost','-addext','subjectAltName=DNS:localhost,IP:127.0.0.1'],
                       check=True,capture_output=True)
        key.chmod(0o600)
        trust=ssl.create_default_context(cafile=str(cert))
        https_port=port();base=f'https://localhost:{https_port}/'
        command=[sys.executable,'-u',str(root/'start.py'),'--host','127.0.0.1','--port',str(https_port),
                 '--strict-port','--no-browser','--tls-cert',str(cert),'--tls-key',str(key),'--public-url',base]
        with running_application(root,command=command) as (url,log):
            assert url==base
            checks=[]
            for relative in ('index.html','js/app.js','vendor/pdfjs/pdf.min.mjs','data/catalog.json','data/canonical/measures/by-2023-k12.json','pdf/doc-02.pdf'):
                checks.append(secure_get(base,relative,trust,(root/'web'/relative).read_bytes()))
            try:urllib.request.urlopen(base,timeout=10)
            except urllib.error.URLError as error:
                assert isinstance(error.reason,ssl.SSLCertVerificationError)
            else:raise AssertionError('Untrusted test certificate was unexpectedly accepted')
            report['tests'].append({'mode':'python_direct_tls','result':'passed','checks':checks,'untrusted_certificate_rejected':True})
        # Real nginx syntax and request checks. Skip visibly when nginx is absent.
        nginx=shutil.which('nginx') or ('/usr/sbin/nginx' if Path('/usr/sbin/nginx').exists() else None)
        if not nginx:
            report['nginx']={'result':'not_run','reason':'nginx is not installed'}
        else:
            for mode in ('static','proxy'):
                prefix=tmp/mode;prefix.mkdir();prefix.chmod(0o755)
                secure_port=port();plain_port=port();base=f'https://localhost:{secure_port}/'
                content=(root/f'deploy/nginx-{mode}.conf.example').read_text(encoding='utf-8')
                content=content.replace('listen 443 ssl;',f'listen 127.0.0.1:{secure_port} ssl;').replace('listen 80;',f'listen 127.0.0.1:{plain_port};')
                content=content.replace('mett.example.org','localhost').replace('/opt/deja-mett/web',str(root/'web'))
                content=content.replace('/etc/deja-mett/tls/fullchain.pem',str(cert)).replace('/etc/deja-mett/tls/privkey.pem',str(key))
                content=content.replace('https://localhost$request_uri',f'https://localhost:{secure_port}$request_uri')
                config='pid '+str(prefix/'nginx.pid')+';\nerror_log '+str(prefix/'error.log')+';\nevents {}\nhttp {\n'
                config+='include /etc/nginx/mime.types;\ndefault_type application/octet-stream;\naccess_log off;\n'+content+'\n}\n'
                conf=prefix/'nginx.conf'
                def run_nginx(config_text):
                    conf.write_text(config_text)
                    syntax=subprocess.run([nginx,'-t','-p',str(prefix)+'/', '-c',str(conf)],capture_output=True,text=True)
                    assert syntax.returncode==0,syntax.stderr
                    process=subprocess.Popen([nginx,'-p',str(prefix)+'/', '-c',str(conf),'-g','daemon off;'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
                    try:
                        deadline=time.monotonic()+10
                        while True:
                            try:
                                with socket.create_connection(('127.0.0.1',secure_port),timeout=.2):break
                            except OSError:
                                if time.monotonic()>deadline or process.poll() is not None:raise RuntimeError('nginx did not start: '+process.stderr.read().decode())
                                time.sleep(.1)
                        checks=[]
                        for relative in ('index.html','data/catalog.json','pdf/doc-02.pdf','vendor/pdfjs/pdf.min.mjs','vendor/pdfjs/pdf.worker.min.mjs'):
                            checks.append(secure_get(base,relative,trust,(root/'web'/relative).read_bytes()))
                        assert all('javascript' in x['content_type'] for x in checks if x['path'].endswith('.mjs')), 'nginx must serve PDF.js ES modules as JavaScript'
                        if mode=='static':
                            check=secure_get(base,'pdf/doc-02.pdf',trust,(root/'web/pdf/doc-02.pdf').read_bytes()[:101],{'Range':'bytes=0-100'})
                            assert check['status']==206;checks.append(check)
                        with urllib.request.urlopen(f'http://127.0.0.1:{plain_port}/',context=trust,timeout=10) as res:
                            assert res.geturl()==base and res.status==200
                        return {'mode':'nginx_'+mode,'result':'passed','syntax_test':'passed','checks':checks,'http_to_https_redirect':True}
                    finally:stop(process)
                if mode=='proxy':
                    backend_port=port()
                    with running_application(root,command=[sys.executable,'-u',str(root/'start.py'),'--host','127.0.0.1','--port',str(backend_port),'--strict-port','--no-browser']):
                        report['tests'].append(run_nginx(config.replace('127.0.0.1:8765',f'127.0.0.1:{backend_port}')))
                else:report['tests'].append(run_nginx(config))
            report['nginx']={'result':'passed','version':subprocess.run([nginx,'-v'],capture_output=True,text=True).stderr.strip()}
    report['test_private_keys_deleted']=True
    report['external_server_modified']=False
    return report


def run(root):
    report=verify(root,expected_release='10.3.0',extra_static=('developer-controls.css','js/developer-filters.js','data/canonical/changelog.json'),
                  extra_stylesheets=('developer-controls.css',),validate_catalogue=verify_catalogue_version)
    report['secure_deployment_checks']=verify_secure(root)
    report['limitations'].append('Native Chromium navigation to the local application was blocked by ERR_BLOCKED_BY_ADMINISTRATOR in this environment.')
    return report


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,default=ROOT);ap.add_argument('--report',type=Path)
    args=ap.parse_args();result=run(args.root.resolve());target=args.report or args.root/'docs/qa/http-https-runtime-v10-3.json'
    target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'result':result['result'],'http_requests':len(result['http_checks']),'canonical_files':result['canonical_files_byte_verified'],
                      'secure_modes':[x['mode'] for x in result['secure_deployment_checks']['tests']]},indent=2))
if __name__=='__main__':main()
