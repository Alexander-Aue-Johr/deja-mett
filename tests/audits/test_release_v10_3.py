"""Regression tests for the user's approved CSP review and HTTPS/Linux changes."""
import copy
import functools
import hashlib
import http.client
import json
import shutil
import socket
import ssl
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path

from tools.review_ledger_v10_3 import baseline_files, baseline_bytes, validate_ledger
from tools.apply_review_v10_3 import run as apply_review, FACT_REQS
from tools.build_catalog import load_catalogue, validate
import start
ROOT=Path(__file__).resolve().parents[2]

def read(relative):return json.loads((ROOT/relative).read_text(encoding='utf-8'))

class ApprovedReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=load_catalogue(ROOT);cls.plan=read('docs/audit_v10_3/approved_csp_decisions.json')
        cls.measures={m['id']:m for m in cls.data['measures']}
        paths=['data/measures/'+m['id']+'.json' for m in cls.data['measures']]+['data/requirements.json','data/annotations.json']
        cls.before=baseline_files(ROOT,paths)

    def test_only_approved_measures_change_and_other_schemes_stay_exact(self):
        approved={d['measure_id']:d for d in self.plan['decisions']};changed=[]
        for mid,m in self.measures.items():
            old=json.loads(self.before['data/measures/'+mid+'.json'])
            self.assertEqual(m['version'],'0.10')
            if mid not in approved:self.assertEqual(old,m);continue
            d=approved[mid];changed.append(mid)
            c=next(x for x in m['classifications'] if x['scheme']=='jrc_csp')
            self.assertEqual(set(c['class_ids']),{'jrc-csp:'+v for v in d['recommended_codes']})
            self.assertTrue(c['approval']['approved_by_user'])
            self.assertEqual(c['rationale'],d['rationale'])
            old['classifications']=[x for x in old['classifications'] if x['scheme']!='jrc_csp']
            rest=copy.deepcopy(m);rest['classifications']=[x for x in rest['classifications'] if x['scheme']!='jrc_csp']
            self.assertEqual(old,rest)
        self.assertEqual(len(changed),46);self.assertEqual(self.plan['row_count'],61)

    def test_both_to_correct_uses_recommendation_not_manual_codes(self):
        for mid,expected in [('by-2023-k12',{'ARAB','GRAS'}),('by-2014-w07-2015',{'ARAB','ORCH'}),('by-2007-z45-2012',{'OANI'}),('by-2014-b60-2022',{'GRAS','DCOW','OCAT'})]:
            c=next(x for x in self.measures[mid]['classifications'] if x['scheme']=='jrc_csp')
            self.assertEqual({x.split(':')[-1] for x in c['class_ids']},expected)
            self.assertEqual(c['approval']['decision'],'Beide zu korrigieren')

    def test_conditional_grassland_and_placeholder_status_are_preserved(self):
        for mid in ['by-2014-b25-2015','by-2014-b26-2015']:
            c=next(x for x in self.measures[mid]['classifications'] if x['scheme']=='jrc_csp')
            evidence=next(e for e in c['evidence_by_class'] if e['class_id']=='jrc-csp:GRAS')
            self.assertTrue(evidence['conditional']);self.assertIn('geeigneter',evidence['condition_note'])
        m=self.measures['by-2023-m12'];old=json.loads(self.before['data/measures/'+m['id']+'.json'])
        self.assertEqual(m['status'],old['status'])
        self.assertEqual(m.get('payment_ids'),old.get('payment_ids'))

    def test_exactly_five_fact_paragraphs_and_no_original_text_or_ids_changed(self):
        originals=json.loads(self.before['data/requirements.json']);changed=[]
        for a,b in zip(originals,self.data['requirements']):
            if a!=b:changed.append(a['id'])
            self.assertEqual(a['id'],b['id']);self.assertEqual(a['text'],b['text'])
            self.assertEqual(a['source_refs'],b['source_refs'])
            self.assertEqual([f['id'] for f in a.get('structured',{}).get('facts',[])],[f['id'] for f in b.get('structured',{}).get('facts',[])])
        self.assertEqual(set(changed),set(FACT_REQS))

    def test_annotations_keep_geometry_and_source_quotes(self):
        a=json.loads(self.before['data/annotations.json']);b=self.data['annotations']
        self.assertEqual(len(a),len(b))
        for old,new in zip(a,b):
            self.assertEqual({k:v for k,v in old.items() if k!='owners'},{k:v for k,v in new.items() if k!='owners'})

    def test_new_fish_category_preserves_prohibition(self):
        assertions=self.data['classification_assertions']['assertions']
        reqs={r['id']:r for r in self.data['requirements']}
        for mid in ['by-2014-h45-2015','by-2023-r05','by-2007-g44-2012','by-2023-g45']:
            c=next(x for x in self.measures[mid]['classifications'] if x['scheme']=='jrc_csp')
            self.assertIn('jrc-csp:OANI',c['class_ids'])
            entries=[x for x in assertions if x['id'].startswith('cla-v10-3-') and mid in x['measure_ids'] and x.get('fact_id')]
            self.assertTrue(entries,mid)
            f=next(f for f in reqs[entries[0]['requirement_id']]['structured']['facts'] if f['id']==entries[0]['fact_id'])
            self.assertEqual(f['modality'],'prohibition',mid)

    def test_ledger_and_normal_validation(self):
        self.assertTrue(validate_ledger(ROOT)['valid'])
        self.assertEqual(validate(self.data,ROOT,verify_pdf=True),[])

    def test_linux_task_prompts_port_and_uses_process_arguments(self):
        config=read('.vscode/tasks.json')
        self.assertEqual(len(config['tasks']),7)
        prompt=next(x for x in config['inputs'] if x['id']=='dejaMettPort')
        self.assertEqual((prompt['type'],prompt['default']),('promptString','8766'))
        task=next(x for x in config['tasks'] if x['label']=='Deja METT: Linux lokal starten (Port wählen)')
        self.assertEqual((task['type'],task['command']),('process','python3'))
        self.assertEqual(task['args'],['-u','${workspaceFolder}/start.py','--host','127.0.0.1','--port','${input:dejaMettPort}','--no-browser','--strict-port'])
        self.assertTrue(task['runOptions']['reevaluateOnRerun'])
        windows=next(x for x in config['tasks'] if x['label']=='Deja METT: Windows lokal starten (Port wählen)')
        self.assertEqual(windows['options']['env']['DEJA_METT_PORT'],'${input:dejaMettPort}')
        commands={x.get('command') for x in config['tasks']}
        for command in ['systemctl --user start deja-mett','systemctl --user stop deja-mett','systemctl --user restart deja-mett','systemctl --user status deja-mett --no-pager','journalctl --user -u deja-mett -n 50 --no-pager']:
            self.assertIn(command,commands)
        restart=next(x for x in config['tasks'] if x.get('command')=='systemctl --user restart deja-mett')
        self.assertEqual(restart['group'],{'kind':'build','isDefault':True})

class TLSServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('openssl'):raise unittest.SkipTest('openssl unavailable for a temporary test certificate')
        cls.temp=tempfile.TemporaryDirectory(prefix='deja-mett tls test ');cls.root=Path(cls.temp.name)
        cls.web=cls.root/'web';cls.web.mkdir();(cls.web/'index.html').write_text('<h1>Deja METT TLS</h1>')
        (cls.web/'data.json').write_text('{"test":"Hüteschafhaltung"}')
        (cls.web/'script.mjs').write_text('export default 1;')
        cls.cert=cls.root/'test.crt';cls.key=cls.root/'test.key'
        subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-keyout',str(cls.key),'-out',str(cls.cert),'-days','1',
                        '-subj','/CN=localhost','-addext','subjectAltName=DNS:localhost,IP:127.0.0.1'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        cls.context=start.create_tls_context(cls.cert,cls.key,cls.web)
        cls.trust=ssl.create_default_context(cafile=str(cls.cert))

    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()

    def serve(self,tls=True):
        server=start.bind_server('127.0.0.1',0,functools.partial(start.Handler,directory=str(self.web)),self.context if tls else None)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        self.addCleanup(lambda:(server.shutdown(),server.server_close(),thread.join(timeout=3)))
        return server

    def get(self,server,path='/',https=True,context=None):
        if https:conn=http.client.HTTPSConnection('127.0.0.1',server.server_address[1],context=context or self.trust,timeout=5)
        else:conn=http.client.HTTPConnection('127.0.0.1',server.server_address[1],timeout=5)
        try:
            conn.request('GET',path);r=conn.getresponse();return r.status,dict(r.getheaders()),r.read()
        finally:conn.close()

    def test_tls_hostname_and_ca_verified(self):
        server=self.serve();status,headers,body=self.get(server)
        self.assertEqual(status,200);self.assertIn(b'Deja METT TLS',body)
        self.assertIn('charset=utf-8',headers['Content-type'])
        self.assertEqual(self.context.minimum_version,ssl.TLSVersion.TLSv1_2)

    def test_plain_http_remains_available_without_tls_parameters(self):
        self.assertIsNone(start.create_tls_context(None,None,self.web))
        server=self.serve(False);self.assertEqual(self.get(server,https=False)[0],200)

    def test_untrusted_certificate_is_rejected(self):
        with self.assertRaises(ssl.SSLCertVerificationError):self.get(self.serve(),context=ssl.create_default_context())

    def test_partial_tls_configuration_fails_closed(self):
        for cert,key in [(self.cert,None),(None,self.key),(self.root/'absent.crt',self.key)]:
            with self.assertRaises(ValueError):start.create_tls_context(cert,key,self.web)

    def test_key_inside_web_and_external_symlink_are_not_exposed(self):
        (self.web/'hidden.key').write_text('not public')
        with self.assertRaises(ValueError):start.create_tls_context(self.cert,self.web/'hidden.key',self.web)
        server=self.serve();self.assertEqual(self.get(server,'/hidden.key')[0],403)
        (self.root/'private.txt').write_text('secret outside web')
        link=self.web/'outside.txt'
        if not link.exists():link.symlink_to(self.root/'private.txt')
        self.assertEqual(self.get(server,'/outside.txt')[0],403)
        nested=self.web/'dir';nested.mkdir(exist_ok=True)
        target=nested/'index.html'
        if not target.exists():target.symlink_to(self.root/'private.txt')
        self.assertEqual(self.get(server,'/dir/')[0],403)

    def test_directory_listing_disabled(self):
        (self.web/'empty').mkdir(exist_ok=True)
        self.assertEqual(self.get(self.serve(),'/empty/')[0],404)

    def test_idle_tls_socket_does_not_block_another_client(self):
        server=self.serve();sock=socket.create_connection(('127.0.0.1',server.server_address[1]),timeout=3)
        try:self.assertEqual(self.get(server)[0],200)
        finally:sock.close()

    def test_bad_certificate_or_wrong_key_is_rejected(self):
        bad=self.root/'bad.crt';bad.write_text('not a certificate')
        with self.assertRaises(ssl.SSLError):start.create_tls_context(bad,self.key,self.web)
        other=self.root/'other.key'
        subprocess.run(['openssl','genrsa','-out',str(other),'2048'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        with self.assertRaises(ssl.SSLError):start.create_tls_context(self.cert,other,self.web)

    def test_strict_port_does_not_move_to_another_listener(self):
        server=self.serve(False);port=server.server_address[1]
        with self.assertRaises(OSError):start.bind_server('127.0.0.1',port,functools.partial(start.Handler,directory=str(self.web)),strict_port=True)

    def test_javascript_and_json_mime_types(self):
        server=self.serve();status,h,b=self.get(server,'/script.mjs');self.assertEqual(status,200)
        self.assertIn('javascript',h['Content-type']);self.assertEqual(self.get(server,'/data.json')[0],200)

if __name__=='__main__':unittest.main()
