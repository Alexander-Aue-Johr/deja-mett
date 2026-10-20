"""Catalogue source semantics and the existing HTTPS/Linux configuration."""
import functools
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

from tools.build_catalog import load_catalogue
import start
ROOT=Path(__file__).resolve().parents[1]

def read(relative):return json.loads((ROOT/relative).read_text(encoding='utf-8'))

class CatalogueSourceReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=load_catalogue(ROOT)
        cls.measures={m['id']:m for m in cls.data['measures']}

    def test_generic_cattle_source_does_not_expand_to_dairy_and_other_cattle(self):
        assertions = self.data['classification_assertions']['assertions']
        cases = [
            ('by-2014-b60-2022', 'cla-context-96a5e314290760f6',
             'cla-supp-byh-2022-b60-ocat-groups', 'doc-supp-by-b60-2022'),
            ('by-2023-t10', 'cla-context-80963b69efc9fb0d',
             'cla-supp-by-t10-2023-ocat', 'doc-supp-by-t10-2023'),
        ]
        annotations = {a['id']: a for a in self.data['annotations']}
        contexts = self.data['classification_context_index']['by_measure']
        for mid, generic_id, groups_id, document_id in cases:
            with self.subTest(measure=mid):
                summaries = {c['scheme']: c for c in self.measures[mid]['classifications']}
                generic = next(a for a in assertions if a['id'] == generic_id)
                self.assertIsNone(generic['class_id'])
                self.assertEqual('unmapped', generic['context']['mapping_status'])
                self.assertNotIn('jrc-csp:DCOW', summaries['jrc_csp']['class_ids'])
                specialised = [a for a in assertions if mid in a['measure_ids']
                               and a['scheme'] == 'jrc_csp'
                               and a['class_id'] in {'jrc-csp:DCOW', 'jrc-csp:OCAT'}]
                # The newly recovered, matching leaflets separately enumerate
                # female cattle without calving, males and calves (groups B/C/D).
                # This specific evidence must not specialise the generic cow group A.
                self.assertEqual([groups_id], [a['id'] for a in specialised])
                groups = specialised[0]
                self.assertEqual('jrc-csp:OCAT', groups['class_id'])
                self.assertEqual('payment_variant', groups['context']['role'])
                self.assertEqual('qualified', groups['context']['mapping_status'])
                self.assertEqual({(document_id, 1)},
                                 {(annotations[r]['doc'], annotations[r]['page'])
                                  for r in groups['source_refs']})
                projected = contexts[mid][groups_id]
                self.assertEqual('measure', projected['origin'])
                self.assertEqual('alternative', projected['position'])
                self.assertEqual('conditional', projected['applicability'])
                self.assertFalse(projected['default_visible'])
                # The documented broad cattle category remains usable in the
                # systems that actually define it; absence of a dairy exclusion
                # is no evidence for a dairy-cow commitment.
                self.assertIn('capri:regio_row:CATT', summaries['capri']['class_ids'])
                self.assertIn('eurostat:animals:A2000', summaries['eurostat_animals']['class_ids'])
                for scheme in ['capri', 'eurostat_animals']:
                    self.assertNotIn('approval', summaries[scheme])

    def test_open_csp_fish_mapping_keeps_the_bound_prohibition(self):
        assertions = self.data['classification_assertions']['assertions']
        requirements = {r['id']: r for r in self.data['requirements']}
        contexts = self.data['classification_context_index']['by_measure']
        cases = [
            ('by-2014-h45-2015', 'req-f83b951b081c079f', 'fact-40cdb0d3e82625f5'),
            ('by-2023-r05', 'req-6378859adbf4bb80', 'fact-9a7e68d2f6a73df8'),
            ('by-2007-g44-2012', 'req-2fa452060b75d11d', 'fact-3a8d7873932ae814'),
            ('by-2023-g45', 'req-f436b67acbcae43b', 'fact-704b3de8e1022e25'),
        ]
        for mid, rid, fid in cases:
            with self.subTest(measure=mid):
                summary = next(c for c in self.measures[mid]['classifications']
                               if c['scheme'] == 'jrc_csp')
                self.assertNotIn('jrc-csp:OANI', summary['class_ids'])
                entries = [a for a in assertions if mid in a['measure_ids']
                           and a['scheme'] == 'jrc_csp' and a['class_id'] == 'jrc-csp:OANI'
                           and a.get('requirement_id') == rid and a.get('fact_id') == fid]
                self.assertTrue(entries)
                fact = next(f for f in requirements[rid]['structured']['facts'] if f['id'] == fid)
                self.assertEqual('prohibition', fact['modality'])
                for assertion in entries:
                    self.assertEqual('open', assertion['context']['mapping_status'])
                    self.assertEqual('not_reviewed', assertion['context']['review']['human'])
                    self.assertTrue(assertion['source_refs'])
                    projected = contexts[mid][assertion['id']]
                    self.assertEqual('prohibition', projected['meaning'])
                    self.assertEqual('prohibition', projected['marker'])
                    self.assertFalse(projected['default_visible'])


    def test_linux_task_prompts_port_and_uses_process_arguments(self):
        config=read('.vscode/tasks.json')
        self.assertGreaterEqual(len(config['tasks']),7)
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
