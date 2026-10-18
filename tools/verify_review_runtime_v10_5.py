"""Actual HTTP/TLS and nginx feedback proxy tests, separate from UI fixture."""
from pathlib import Path
import argparse,functools,json,os,socket,ssl,subprocess,tempfile,threading,time,urllib.request,urllib.error,sys,shutil
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from start import Handler,bind_server,create_tls_context
from tools.review_feedback import FeedbackStore

def port():
 s=socket.socket();s.bind(('127.0.0.1',0));p=s.getsockname()[1];s.close();return p

def check_runtime(root):
 report={'http':{},'https':{},'nginx':{},'errors':[]}
 review=json.loads((root/'web/data/canonical/review/assignment-review.json').read_text(encoding='utf-8'));cid=review['groups'][0]['codes'][0]['clusters'][0]['id']
 with tempfile.TemporaryDirectory(prefix='deja review runtime ') as td:
  tmp=Path(td);log=tmp/'server.log';feedback=tmp/'comments.json';p=port()
  env=os.environ.copy();env['PYTHONUNBUFFERED']='1'
  with log.open('w') as f:proc=subprocess.Popen([sys.executable,str(root/'start.py'),'--port',str(p),'--host','127.0.0.1','--strict-port','--no-browser','--feedback-file',str(feedback),'--public-url','https://mett.example.org/'],cwd=root,stdout=f,stderr=subprocess.STDOUT,env=env)
  def request(url,method='GET',body=None,headers=None,context=None):
   req=urllib.request.Request(url,data=json.dumps(body).encode() if body is not None else None,headers=headers or {},method=method)
   try:
    with urllib.request.urlopen(req,timeout=10,context=context) as res:return res.status,res.read(),dict(res.headers)
   except urllib.error.HTTPError as e:return e.code,e.read(),dict(e.headers)
  try:
   url=f'http://127.0.0.1:{p}'
   for _ in range(180):
    if proc.poll() is not None:raise RuntimeError(log.read_text(encoding='utf-8'))
    try:
     if request(url+'/')[0]==200:break
    except OSError:time.sleep(.25)
   else:raise RuntimeError('Server start timeout')
   for item in ['index.html','review.css','js/review-page.js','js/review-feedback.js','data/canonical/review/assignment-review.json','review/BY_NW_JRC_CSP_PDF_Bewertung.xlsx','pdf/doc-04.pdf']:
    st,body,hd=request(url+'/'+item);assert st==200,item
    assert body==(root/'web'/item).read_bytes(),item
   st,body,_=request(url+'/api/review/comments');assert st==200 and json.loads(body)=={'clusters':{}}
   payload=dict(cluster_id=cid,writer_key='c'*64,author='Laufzeittest',comment='Erste Ansicht',revision=0)
   headers={'Content-Type':'application/json','X-Deja-Mett-Write':'1','Origin':url}
   st,body,_=request(url+'/api/review/comments','POST',payload,headers);assert st==200
   payload.update(comment='Präzisierung',revision=1)
   assert request(url+'/api/review/comments','POST',payload,headers)[0]==200
   assert feedback.exists()
   private=json.loads(feedback.read_text(encoding='utf-8'));record=next(iter(private['clusters'][cid].values()));assert len(record['history'])==1
   public=json.loads(request(url+'/api/review/comments')[1]);assert 'history' not in json.dumps(public)
   assert request(url+'/api/review/comments','POST',payload,{**headers,'Origin':'https://evil.example'})[0]==403
   assert request(url+'/data/requirements.json')[0]==404
   report['http']={'passed':True,'real_start':True,'port':p,'assets_byte_verified':7,'save_and_read':True,'private_previous_revision':True,'cross_origin_rejected':True}
   # Restart the real process against exactly the same separate state.
   proc.terminate();proc.wait(timeout=20)
   with log.open('a') as f:proc=subprocess.Popen([sys.executable,str(root/'start.py'),'--port',str(p),'--host','127.0.0.1','--strict-port','--no-browser','--feedback-file',str(feedback),'--public-url','https://mett.example.org/'],cwd=root,stdout=f,stderr=subprocess.STDOUT,env=env)
   for _ in range(180):
    try:
     st,body,_=request(url+'/api/review/comments')
     if st==200:break
    except OSError:time.sleep(.25)
   assert 'Präzisierung' in body.decode();report['http']['survives_restart']=True
   # A real local TLS server with certificate validation enabled.
   cert=tmp/'server.crt';key=tmp/'server.key'
   subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-keyout',str(key),'-out',str(cert),'-days','2','-subj','/CN=localhost','-addext','subjectAltName=DNS:localhost,IP:127.0.0.1'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
   ctx=create_tls_context(cert,key,root/'web');serv=bind_server('127.0.0.1',0,functools.partial(Handler,directory=str(root/'web')),ctx)
   serv.feedback_store=FeedbackStore(tmp/'tls-feedback.json',[cid]);serv.feedback_public_origin=''
   t=threading.Thread(target=serv.serve_forever,daemon=True);t.start()
   https=f'https://localhost:{serv.server_address[1]}';trusted=ssl.create_default_context(cafile=str(cert))
   try:
    h={'Content-Type':'application/json','X-Deja-Mett-Write':'1','Origin':https}
    st,body,_=request(https+'/api/review/comments','POST',{**payload,'revision':0},h,context=trusted);assert st==200
    assert request(https+'/api/review/comments',context=trusted)[0]==200
    report['https']={'passed':True,'certificate_and_hostname_verified':True,'save_and_read':True}
   finally:serv.shutdown();serv.server_close()
   if shutil.which('nginx'):
    np=port();config=tmp/'nginx.conf'
    config.write_text(f'''pid "{tmp/'nginx.pid'}";
error_log "{tmp/'nginx-error.log'}";
events {{ worker_connections 64; }}
http {{ access_log off; server {{ listen 127.0.0.1:{np};
location /api/review/ {{ proxy_pass http://127.0.0.1:{p}; proxy_set_header Host $http_host; proxy_set_header X-Forwarded-Proto $scheme; client_max_body_size 64k; }}
}} }}''')
    nginx=subprocess.Popen(['nginx','-p',str(tmp),' -c'.strip(),str(config),'-g','daemon off;'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
     for _ in range(30):
      try:
       if request(f'http://127.0.0.1:{np}/api/review/comments')[0]==200:break
      except OSError:time.sleep(.1)
     proxyurl=f'http://127.0.0.1:{np}'
     st,body,_=request(proxyurl+'/api/review/comments','POST',{**payload,'comment':'Über Proxy','revision':2},{**headers,'Origin':proxyurl});assert st==200,(st,body)
     report['nginx']={'passed':True,'actual_reverse_proxy_save':True,'path_preserved':True}
    finally:nginx.terminate();nginx.wait(timeout=10)
   else:report['nginx']={'passed':None,'reason':'nginx not installed; configuration not executed'}
  finally:
   if proc.poll() is None:proc.terminate();proc.wait(timeout=20)
 report['passed']=bool(report['http'].get('passed') and report['https'].get('passed') and report['nginx'].get('passed') is not False)
 return report

if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--root',type=Path,default=ROOT);a.add_argument('--output',type=Path);args=a.parse_args();result=check_runtime(args.root.resolve());text=json.dumps(result,ensure_ascii=False,indent=2);print(text)
 if args.output:args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(text+'\n')
