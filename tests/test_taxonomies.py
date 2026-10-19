"""Offline registry source preservation, validation and historical replay."""
from pathlib import Path
import copy,hashlib,json,unittest,tempfile,shutil
from tools.build_taxonomies import validate_taxonomies,build,LABEL_CATALOG
from tools.taxonomy_sources.capri_annex_data import get_tables
from tools.build_catalog import load_catalogue,validate
ROOT=Path(__file__).resolve().parents[1]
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
 def test_taxonomy_build_is_offline_and_idempotent(self):
  with tempfile.TemporaryDirectory() as temp:
   root=Path(temp)
   for name in ['data/vocabularies.json','data/classification_filter_policy.json','docs/sources/jrc_csp_institut_v10_4.json','tools/taxonomy_sources/jrc_2024.tsv',LABEL_CATALOG]:
    target=root/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,target)
   build(root);first={n:(root/'data'/n).read_bytes() for n in ['vocabularies.json','classification_filter_policy.json','taxonomies.json']}
   build(root)
   for name,content in first.items():self.assertEqual(content,(root/'data'/name).read_bytes())
 def test_bilingual_labels_cover_every_node_scheme_and_vocabulary_entry(self):
  registry=self.data['taxonomies'];catalog=json.loads((ROOT/LABEL_CATALOG).read_text(encoding='utf-8'))
  ids=set()
  self.assertFalse(registry['label_catalog']['official_translation'])
  self.assertEqual(registry['label_catalog']['sha256'],hashlib.sha256((ROOT/LABEL_CATALOG).read_bytes()).hexdigest())
  for scheme,expected in [('jrc',385),('capri',472),('jrc_csp',17)]:
   tree=registry['schemes'][scheme];self.assertEqual(len(tree['nodes']),expected)
   self.assertEqual(tree['labels'],catalog['schemes'][scheme])
   byid={node['id']:node for node in tree['nodes']}
   for node in tree['nodes']:
    ids.add(node['id']);self.assertEqual(node['labels'],catalog['entries'][node['id']])
    self.assertEqual(node['label'],node['labels']['de'])
    for language in ('de','en'):self.assertTrue(node['labels'][language].strip(),(node['id'],language))
   for item in self.data['vocabularies'][scheme]:
    self.assertEqual(item['labels'],byid[item['id']]['labels'])
    self.assertEqual(item['label'],item['labels']['de'])
  self.assertEqual(ids,set(catalog['entries']))
 def test_missing_empty_or_inconsistent_labels_are_rejected(self):
  for target in ('scheme','node','vocabulary'):
   for language,value in [('de',None),('en',''),('de','   ')]:
    d={'taxonomies':copy.deepcopy(self.data['taxonomies']),'vocabularies':copy.deepcopy(self.data['vocabularies'])}
    item=d['taxonomies']['schemes']['jrc'] if target=='scheme' else (d['taxonomies']['schemes']['jrc']['nodes'][2] if target=='node' else d['vocabularies']['jrc'][0])
    item['labels'][language]=value
    self.assertTrue(validate_taxonomies(d),(target,language,value))
  d={'taxonomies':copy.deepcopy(self.data['taxonomies']),'vocabularies':copy.deepcopy(self.data['vocabularies'])}
  d['vocabularies']['capri'][0]['labels']['en']='Mismatched display label'
  self.assertTrue(validate_taxonomies(d))
 def test_missing_catalog_entry_fails_before_generated_files_are_written(self):
  with tempfile.TemporaryDirectory() as temp:
   root=Path(temp)
   for name in ['data/vocabularies.json','data/classification_filter_policy.json','docs/sources/jrc_csp_institut_v10_4.json','tools/taxonomy_sources/jrc_2024.tsv',LABEL_CATALOG]:
    target=root/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,target)
   before={name:(root/'data'/name).read_bytes() for name in ['vocabularies.json','classification_filter_policy.json']}
   catalog=json.loads((root/LABEL_CATALOG).read_text(encoding='utf-8'));del catalog['entries']['jrc:P11']
   (root/LABEL_CATALOG).write_text(json.dumps(catalog,ensure_ascii=False),encoding='utf-8')
   with self.assertRaisesRegex(ValueError,'Missing translation entries: jrc:P11'):build(root)
   for name,content in before.items():self.assertEqual(content,(root/'data'/name).read_bytes())
   self.assertFalse((root/'data/taxonomies.json').exists())
 def test_labels_preserve_official_source_texts_and_namespace_meanings(self):
  registry=self.data['taxonomies'];jrc={n['id']:n for n in registry['schemes']['jrc']['nodes']};capri={n['id']:n for n in registry['schemes']['capri']['nodes']}
  for line in (ROOT/'tools/taxonomy_sources/jrc_2024.tsv').read_text(encoding='utf-8').splitlines():
   if not line or line.startswith('#'):continue
   code,parent,pages,label,description=line.split('|',4);node=jrc['jrc:'+code]
   if code=='W14X':self.assertIsNone(node['original_label']);continue
   self.assertEqual(node['original_label'],label);self.assertEqual(node['labels']['en'],label)
   self.assertEqual(node['description'],description or None)
  catalog=json.loads((ROOT/LABEL_CATALOG).read_text(encoding='utf-8'));tables,_=get_tables()
  for table in tables:
   for code,label in table['entries']:
    node=capri['capri:'+table['namespace']+':'+code];self.assertEqual(node['original_label'],label)
    if node['labels']['en']!=label:self.assertIn(node['id'],catalog['notes'])
  meanings={n['namespace']:n['labels']['de'] for n in capri.values() if n.get('code')=='GRAS'}
  self.assertEqual(len(set(meanings.values())),5)
  self.assertEqual(meanings['regio_row'],'Dauergrünland');self.assertEqual(meanings['spel_activity'],'Grünfutter')
  self.assertEqual(meanings['supply_activity'],'Gras und Beweidung');self.assertEqual(meanings['database_item'],'Gras')
  for ident in ['capri:regio_row:DCOW','capri:supply_activity:DCOW']:
   self.assertEqual(capri[ident]['labels'],{'de':'Milchkühe','en':'Dairy cows'})
  self.assertIn('Aussaatstärke',jrc['jrc:Z15']['labels']['de'])
  self.assertNotEqual(jrc['jrc:G24']['labels']['de'],jrc['jrc:Z15']['labels']['de'])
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
