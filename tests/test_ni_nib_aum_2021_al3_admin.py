"""Historical AL3 record requirements: the old N-target form ends in 2018."""
import json,os,unittest
from pathlib import Path
ROOT=Path(os.environ.get('DEJA_TEST_PROJECT',Path(__file__).resolve().parents[1]))
PREFIX='req-ni-nib-2021-al3-merkblatt-'
MID='ni-2014-nib-aum-al3-2021'
DOC='doc-supp-ni-al3-merkblatt-2019'

class AL3AdministrativeEdition(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  path=os.environ.get('DEJA_AL3_ADMIN_FRAGMENT')
  if path:d=json.loads(Path(path).read_text());cls.assignments=d['assignments']
  else:
   d={k:json.loads((ROOT/'data'/f'{k}.json').read_text()) for k in ['requirements','annotations']}
   cls.assignments=json.loads((ROOT/'data/requirement_applicability.json').read_text())['assignments']
  cls.req={r['id']:r for r in d['requirements']};cls.annotations={a['id']:a for a in d['annotations']}

 def test_proof_requires_all_four_actual_application_fields(self):
  r=self.req[PREFIX+'application-proof-fields'];facts=r['structured']['facts']
  self.assertEqual({f['subject']['id'] for f in facts},{'injected-quantity','fertiliser-type','area-details','application-date'})
  rule=r['structured']['rules'][0]
  self.assertEqual((rule['kind'],rule['body']['op']),('require','all'))
  self.assertEqual({f['id'] for f in facts},{item['fact_id'] for item in rule['body']['args']})

 def test_2019_switch_is_conditional_and_keeps_demand_records_on_holding(self):
  r=self.req[PREFIX+'nitrogen-demand-from-2019'];f={x['subject']['id']:x for x in r['structured']['facts']}
  self.assertEqual((f['from-year']['value'],f['from-year']['operator']),('2019','gte'))
  rule=r['structured']['rules'][0]
  self.assertEqual(rule['condition']['fact_id'],f['from-year']['id'])
  self.assertEqual(rule['then']['op'],'all')
  self.assertEqual({v['fact_id'] for v in rule['then']['args']},{f[k]['id'] for k in ['fertiliser-ordinance-record','keep-on-holding','replace-old-form']})
  self.assertEqual(f['keep-on-holding']['subject']['normalized']['action'],'retain_documents')
  self.assertIn('keine Aufhebung der Ausbringungsbelege',f['replace-old-form']['scope']['replacement_only'])

 def test_additional_context_is_al3_only_and_not_a_source_of_crop_classes(self):
  relevant=[a for a in self.assignments if a['requirement_id'].startswith(PREFIX)]
  self.assertEqual(len(relevant),2)
  self.assertTrue(all(a['measure_ids']==[MID] for a in relevant))
  for rid,r in self.req.items():
   if not rid.startswith(PREFIX):continue
   for f in r['structured']['facts']:
    self.assertEqual(f['subject']['normalized']['object'],'administrative_record')
    e=f['evidence'];s=e['source_span']
    self.assertEqual(e['quote'],r['text'][s['start']:s['end']])
    self.assertTrue(all(self.annotations[a]['doc']==DOC for a in e['source_refs']))

if __name__=='__main__':unittest.main()
