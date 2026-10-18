import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import threading
import unittest
import urllib.request
import urllib.error
import functools
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.review_feedback import FeedbackStore, FeedbackError
from start import Handler, bind_server

class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/'private'/'comments.json'
        self.store=FeedbackStore(self.path,['missing_deja--gras--haymilk'])
        self.base=dict(cluster_id='missing_deja--gras--haymilk',author='Alex',comment='Prüfen',writer_key='a'*64,revision=0)
    def tearDown(self):self.tmp.cleanup()
    def test_previous_version_kept_privately_and_current_only_public(self):
        a=self.store.save(self.base);b=self.store.save({**self.base,'revision':1,'author':'Alex A.','comment':'Präzisiert'})
        self.assertEqual((a['revision'],b['revision']),(1,2))
        raw=json.loads(self.path.read_text(encoding='utf-8'));rec=next(iter(raw['clusters'][self.base['cluster_id']].values()))
        self.assertEqual(rec['history'][0]['author'],'Alex');self.assertEqual(rec['history'][0]['comment'],'Prüfen');self.assertIn('updated_at',rec['history'][0])
        public=self.store.current('a'*64);self.assertNotIn('history',json.dumps(public));self.assertNotIn('a'*64,json.dumps(raw));self.assertTrue(next(iter(public['clusters'].values()))[0]['mine'])
    def test_exact_retry_is_idempotent(self):
        a=self.store.save(self.base);b=self.store.save(self.base)
        self.assertEqual(a['revision'],b['revision']);self.assertFalse(b['changed'])
    def test_authors_are_isolated(self):
        self.store.save(self.base);self.store.save({**self.base,'author':'Kollegin','writer_key':'b'*64,'comment':'Andere Sicht'})
        public=self.store.current('a'*64)['clusters'][self.base['cluster_id']]
        self.assertEqual(len(public),2);self.assertEqual(sum(x['mine'] for x in public),1)
    def test_stale_write_does_not_replace(self):
        self.store.save(self.base)
        with self.assertRaises(FeedbackError) as c:self.store.save({**self.base,'comment':'Alter Tab'})
        self.assertEqual(c.exception.status,409)
    def test_unknown_cluster_and_bad_token_rejected(self):
        for change in ({'cluster_id':'../../data/measures'},{'writer_key':'a'},{'cluster_id':'another'}):
            with self.assertRaises(FeedbackError):self.store.save({**self.base,**change})
        self.assertFalse(self.path.exists())
    def test_author_required_and_limits(self):
        for ch in ({'author':''},{'author':'a'*101},{'comment':'a'*10001},{'revision':True},{'comment':None}):
            with self.assertRaises(FeedbackError):self.store.save({**self.base,**ch})
    def test_corrupt_store_never_replaced(self):
        self.path.parent.mkdir();self.path.write_text('broken')
        with self.assertRaises(FeedbackError):self.store.save(self.base)
        self.assertEqual(self.path.read_text(encoding='utf-8'),'broken')
    def test_process_style_independent_stores_serialize(self):
        def save(i):
            store=FeedbackStore(self.path,self.store.allowed_clusters)
            return store.save({**self.base,'writer_key':format(i+1,'064x'),'author':'Person '+str(i)})
        with ThreadPoolExecutor(max_workers=8) as pool:result=list(pool.map(save,range(20)))
        self.assertEqual(len(self.store.current()['clusters'][self.base['cluster_id']]),20)
    def test_blank_comment_is_explicit_save_not_deletion(self):
        self.store.save(self.base);self.store.save({**self.base,'revision':1,'comment':''})
        self.assertEqual(self.store.current()['clusters'][self.base['cluster_id']][0]['comment'],'')

class HttpTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();root=Path(self.tmp.name);(root/'web').mkdir();(root/'web/index.html').write_text('dashboard')
        self.server=bind_server('127.0.0.1',0,functools.partial(Handler,directory=str(root/'web')))
        self.server.feedback_store=FeedbackStore(root/'private/comments.json',['test-cluster']);self.server.feedback_public_origin='https://mett.example.org'
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start();self.url=f'http://127.0.0.1:{self.server.server_address[1]}'
        self.payload=dict(cluster_id='test-cluster',author='Test',comment='<script>alert(1)</script>',writer_key='a'*64,revision=0)
    def tearDown(self):self.server.shutdown();self.server.server_close();self.tmp.cleanup()
    def request(self,method='GET',headers=None,body=None,path='/api/review/comments'):
        req=urllib.request.Request(self.url+path,data=json.dumps(body).encode() if body is not None else None,headers=headers or {},method=method)
        try:
            with urllib.request.urlopen(req) as response:return response.status,response.read(),response.headers
        except urllib.error.HTTPError as err:return err.code,err.read(),err.headers
    def test_real_http_current_and_save(self):
        st,raw,headers=self.request('POST',{'Content-Type':'application/json','X-Deja-Mett-Write':'1','Origin':self.url},self.payload)
        self.assertEqual(st,200);self.assertIn('no-store',headers.get_all('Cache-Control')[0])
        st,raw,_=self.request(headers={'X-Review-Writer':'a'*64});self.assertEqual(st,200);self.assertNotIn('history',raw.decode());self.assertIn('mine',raw.decode())
        st,_,_=self.request(path='/private/comments.json');self.assertEqual(st,404)
    def test_cross_origin_and_missing_write_header(self):
        self.assertEqual(self.request('POST',{'Content-Type':'application/json'},self.payload)[0],403)
        self.assertEqual(self.request('POST',{'Content-Type':'application/json','X-Deja-Mett-Write':'1','Origin':'https://evil.example'},self.payload)[0],403)
        self.assertEqual(self.request('POST',{'Content-Type':'application/json','X-Deja-Mett-Write':'1','Sec-Fetch-Site':'cross-site'},self.payload)[0],403)
    def test_proxy_public_origin_supported(self):
        self.assertEqual(self.request('POST',{'Content-Type':'application/json','X-Deja-Mett-Write':'1','Origin':'https://mett.example.org'},self.payload)[0],200)
    def test_no_history_api(self):
        self.assertEqual(self.request(path='/api/review/history')[0],404)
    def test_static_content_unchanged(self):
        st,raw,_=self.request(path='/');self.assertEqual(st,200);self.assertEqual(raw,b'dashboard')

if __name__=='__main__':unittest.main()
