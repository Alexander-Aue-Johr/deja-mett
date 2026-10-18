"""Offline registry source preservation, validation and historical replay."""
from pathlib import Path
import copy,hashlib,json,unittest,tempfile,shutil
from tools.build_taxonomies import validate_taxonomies,build
from tools.build_catalog import load_catalogue,validate
from tools.review_ledger_v10_4 import validate_ledger,baseline_files
ROOT=Path(__file__).resolve().parents[2]
class TaxonomyReleaseTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.data=load_catalogue(ROOT)
 def test_registry_and_all_other_data_validate(self):self.assertEqual(validate(self.data,ROOT,verify_pdf=True),[])
 def test_tampered_parent_duplicate_and_cycle_are_rejected(self):
  for mutation in ['parent','duplicate','cycle']:
   d={'taxonomies':copy.deepcopy(self.data['taxonomies']),'vocabularies':self.data['vocabularies']};tree=d['taxonomies']['schemes']['jrc'];n=tree['nodes'][2]
   if mutation=='parent':n['parent_id']='missing'
   elif mutation=='duplicate':tree['nodes'].append(copy.deepcopy(n))
   else:n['parent_id']=n['id']
   self.assertTrue(validate_taxonomies(d),mutation)
 def test_actual_previous_data_are_recovered_without_touching_measure_files(self):
  result=validate_ledger(ROOT);self.assertTrue(result['valid']);self.assertEqual(result['changed_files'],4)
  receipt=json.loads((ROOT/'docs/audit_v10_4/corrections.json').read_text(encoding='utf-8'))
  self.assertEqual(set(receipt['files']),{'data/vocabularies.json','data/classification_filter_policy.json','data/metadata.json','data/changelog.json'})
  ms={n for n in receipt['unchanged_files'] if n.startswith('data/measures/')};self.assertEqual(len(ms),458)
  for name in ['requirements','annotations','classification_assertions','relations','requirement_applicability']:
   self.assertIn('data/'+name+'.json',receipt['unchanged_files'])
 def test_original_definition_metadata_and_relevance_policies_are_preserved(self):
  original=baseline_files(ROOT,['data/vocabularies.json','data/classification_filter_policy.json'])
  old=json.loads(original['data/vocabularies.json'])
  for scheme in ['jrc','capri','jrc_csp']:
   new={d['id']:d for d in self.data['vocabularies'][scheme]}
   for d in old[scheme]:self.assertEqual(new[d['id']],d)
  policy=json.loads(original['data/classification_filter_policy.json']);new={(d['scheme'],d['class_id']):d for d in self.data['classification_filter_policy']['categories']}
  for d in policy['categories']:self.assertEqual(new[d['scheme'],d['class_id']],d)
 def test_taxonomy_build_is_offline_and_idempotent(self):
  with tempfile.TemporaryDirectory() as temp:
   root=Path(temp)
   for name in ['data/vocabularies.json','data/classification_filter_policy.json','docs/sources/jrc_csp_institut_v10_4.json','tools/taxonomy_sources/jrc_2024.tsv']:
    target=root/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,target)
   build(root);first={n:(root/'data'/n).read_bytes() for n in ['vocabularies.json','classification_filter_policy.json','taxonomies.json']}
   build(root)
   for name,content in first.items():self.assertEqual(content,(root/'data'/name).read_bytes())
 def test_nginx_examples_preserve_paths_with_spaces(self):
  # Paths must remain one nginx argument after deployment-template substitution.
  for name in ['nginx-static.conf.example','nginx-proxy.conf.example']:
   text=(ROOT/'deploy'/name).read_text(encoding='utf-8')
   self.assertIn('"/etc/deja-mett/tls/fullchain.pem";',text)
   self.assertIn('"/etc/deja-mett/tls/privkey.pem";',text)
  text=(ROOT/'deploy/nginx-static.conf.example').read_text(encoding='utf-8').replace('/opt/deja-mett/web','/opt/Projekt mit Leerzeichen/web')
  self.assertIn('root "/opt/Projekt mit Leerzeichen/web";',text)
 def test_unverified_group_is_not_selectable(self):
  n=next(n for n in self.data['taxonomies']['schemes']['jrc']['nodes'] if n['id']=='jrc:W14X')
  self.assertEqual(n['kind'],'unverified_group');self.assertIsNone(n['description']);self.assertNotIn(n['id'],{d['id'] for d in self.data['vocabularies']['jrc']})
 def test_csp_is_exact_institutional_alias_data_not_machine_assignment(self):
  src=ROOT/'docs/sources/jrc_csp_institut_v10_4.json';original=json.loads(src.read_text(encoding='utf-8'));registry=self.data['taxonomies'];nodes={n['code']:n for n in registry['schemes']['jrc_csp']['nodes'] if n['kind']=='class'}
  self.assertEqual(hashlib.sha256(src.read_bytes()).hexdigest(),registry['sources']['csp_institute']['sha256'])
  for group in original['capri_codes'].values():
   for code,item in group.items():self.assertEqual(nodes[code]['aliases'],item.get('dt_alias',[]));self.assertIsNone(nodes[code]['description'])
if __name__=='__main__':unittest.main()
