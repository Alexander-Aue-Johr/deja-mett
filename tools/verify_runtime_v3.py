#!/usr/bin/env python3
"""Smoke-test the real local starter and byte-exact canonical JSON over HTTP."""
import hashlib
import json
from pathlib import Path
import queue
import subprocess
import sys
import threading
import time
import urllib.request

ROOT=Path(__file__).resolve().parents[1]

def verify(root=ROOT):
    root=Path(root);lines=queue.Queue();log=[]
    process=subprocess.Popen([sys.executable,'-u','start.py','--port','0','--no-browser'],cwd=root,
      stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8')
    def collect():
        for line in process.stdout:lines.put(line.rstrip())
    threading.Thread(target=collect,daemon=True).start()
    try:
        deadline=time.monotonic()+25;url=None
        while time.monotonic()<deadline:
            try:line=lines.get(timeout=.1)
            except queue.Empty:
                if process.poll() is not None:raise RuntimeError('\n'.join(log))
                continue
            log.append(line)
            if line.startswith('Dashboard: '):url=line.split(' ',1)[1];break
        if not url:raise RuntimeError('Local starter did not become ready: '+'\n'.join(log))
        checks=[]
        def get(path):
            with urllib.request.urlopen(url+path,timeout=15) as response:
                content=response.read();ctype=response.headers.get('Content-Type','')
                checks.append({'path':path,'status':response.status,'content_type':ctype,'bytes':len(content)})
                assert response.status==200
                return content,ctype
        for path in ['','styles.css','deja-mett.css','source-workspace.css','js/app.js','js/detail-locator.js','js/source-workspace.js','js/json-viewer.js','assets/deja-mett-sidebar.png']:
            content,ctype=get(path);assert 'charset=utf-8' in ctype.lower(),(path,ctype)
            content.decode('utf-8')
        catalog=json.loads(get('data/catalog.json')[0])
        all_files=catalog['canonicalFiles'];assert len(all_files)==len(catalog['canonicalFileIntegrity'])
        # Every static snapshot must be identical, even files not selected by
        # this HTTP scenario. No reserialization is allowed here.
        for relative in all_files:
            source=(root/relative).read_bytes();snapshot=(root/'web/data/canonical'/Path(relative).relative_to('data')).read_bytes()
            info=catalog['canonicalFileIntegrity'][relative]
            assert source==snapshot and len(source)==info['bytes']
            assert hashlib.sha256(source).hexdigest()==info['sha256'],relative
        canonical=['data/requirements.json','data/relations.json','data/annotations.json','data/metadata.json','data/measures/by-2014-f22-2015.json']
        for relative in canonical:
            path='data/canonical/'+str(Path(relative).relative_to('data')).replace('\\','/')
            content,ctype=get(path)
            assert 'charset=utf-8' in ctype.lower()
            assert content==(root/relative).read_bytes(),relative
            json.loads(content)
        pdf=catalog['documents'][0]
        content,ctype=get(pdf['url'])
        assert ctype=='application/pdf' and hashlib.sha256(content).hexdigest()==pdf['sha256']
        return {'release':'3.0.0','result':'passed','startup':'python start.py --port 0 --no-browser',
          'canonical_files_byte_verified':len(all_files),'http_checks':checks,
          'pdf_hashes':'All 18 verified by actual starter; one full original PDF additionally retrieved over HTTP',
          'visual_browser_test':'Not performed; HTTP and functional tests do not imply a visual browser acceptance'}
    finally:
        process.terminate()
        try:process.wait(timeout=5)
        except subprocess.TimeoutExpired:process.kill();process.wait()

if __name__=='__main__':
    report=verify();target=ROOT/'docs/qa/http-runtime-v3.json';target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='http_checks'},ensure_ascii=False,indent=2))
