"""2021 source-matrix regressions: geometry, merged cells and qualifications."""
import json,os,unittest
from pathlib import Path

ROOT=Path(os.environ.get('DEJA_TEST_PROJECT',Path(__file__).resolve().parents[1]))
MID=lambda code:'ni-2014-nib-aum-'+code.lower().replace('.','-')+'-2021'
PREFIX='req-ni-nib-2021-matrix-'
MAIN='doc-supp-ni-nib-aum-kombinationen-2021'
WATER='doc-supp-ni-nib-aum-wasserschutz-kombinationen-2021'

class NibAum2021Matrices(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  fragment=os.environ.get('DEJA_MATRIX_FRAGMENT')
  if fragment:
   d=json.loads(Path(fragment).read_text());cls.documents=d['documents']
  else:
   d={k:json.loads((ROOT/'data'/f'{k}.json').read_text()) for k in ['requirements','relations','annotations','documents']};cls.documents=d['documents']
  cls.req={r['id']:r for r in d['requirements']};cls.annotations={a['id']:a for a in d['annotations']}
  cls.relations=[r for r in d['relations'] if r['id'].startswith('rel-ni-nib-2021-matrix-')]
  cls.other=[r for r in d['relations'] if r['id'] in ['rel-ni-nib-2021-al1-organic-bv1','rel-ni-nib-2021-al2-1-organic-bv1']]
 def pair(self,a,b):return next(r for r in self.relations if r['from']==MID(a) and r.get('to')==MID(b))
 def external(self,a,code):return next(r for r in self.relations if r['from']==MID(a) and r.get('target_external',{}).get('code')==code)

 def test_merged_bv1_bv3_cell_is_not_shifted_into_al22_column(self):
  for bs in ['BS3','BS5']:
   self.assertEqual(self.pair(bs,'BV1')['matrix_symbol'],'D*')
   self.assertEqual(self.pair(bs,'BV3')['matrix_symbol'],'D*')
   self.assertEqual(self.pair(bs,'AL2.2')['matrix_symbol'],'+')
  self.assertEqual(self.pair('BS6','BV3')['matrix_symbol'],'+')
  self.assertEqual(self.pair('BS6','AL2.2')['matrix_symbol'],'-')

 def test_dstar_is_group_maximum_not_automatic_two_measure_maximum(self):
  records=[r for r in self.relations if r.get('matrix_symbol')=='D*']
  self.assertTrue(records)
  self.assertTrue(all(r.get('group_rule') is True and r['combination']['mode']=='not_determined' for r in records))
  self.assertTrue(all('BV1-Prämie +' in r['combination']['note'] for r in records))
  pooled=self.req[PREFIX+'eler-legend-pooled-higher']
  self.assertEqual(len(pooled['structured']['facts']),1)
  self.assertIn('max(',pooled['structured']['facts'][0]['value'])

 def test_cultan_and_organic_on_same_area_are_explicitly_excluded(self):
  for organic in ['BV1','BV3']:
   r=self.pair('AL3',organic)
   self.assertEqual((r['type'],r['matrix_symbol']),('incompatible','-'))
  self.assertEqual(self.pair('AL3','AL2.2')['type'],'combinable')

 def test_true_bs_submeasures_receive_same_source_group_rule(self):
  for code in ['BS1','BS1.1','BS1.2','BS7','BS7.1','BS7.2']:
   self.assertEqual(self.pair(code,'BV1')['matrix_symbol'],'D*')
   self.assertEqual(self.pair(code,'AL2.2')['matrix_symbol'],'-')

 def test_ng1_reduced_rate_is_bound_to_the_exception_year(self):
  r=self.pair('AL2.2','NG1')
  self.assertEqual(r['matrix_symbol'],'+4')
  self.assertTrue(r['conditional'])
  self.assertIn('Ausnahmejahr',r['description'])
  self.assertEqual(r['combination']['mode'],'not_determined')
  self.assertTrue(any(self.annotations[a]['doc']==MAIN and self.annotations[a]['page']==2 for a in r['source_refs']))

 def test_water_organic_twenty_euro_deduction_is_from_fv(self):
  for code in ['FV-I.E','FV-I.F1','FV-I.G','FV-II','FV-III']:
   r=self.external('BV1',code)
   self.assertEqual((r['matrix_symbol'],r['combination']['mode'],r['combination']['adjustment']),('+*','deduction',20))
   self.assertIn('BV1-Prämie wird nicht',r['combination']['note'])
  f=self.req[PREFIX+'water-legend-organic-deduction']['structured']['facts'][0]
  self.assertEqual(f['scope']['deduct_from'],'Freiwillige Vereinbarung')

 def test_water_autumn_exclusions_remain_conditional(self):
  for code,symbol in [('AL2','-*'),('AL2.1','-*'),('AL2.2','-*'),('AL5','DF*')]:
   r=self.external(code,'FV-I.J')
   self.assertEqual((r['matrix_symbol'],r['type'],r['conditional']),(symbol,'incompatible',True))
   self.assertIn('wenn',r['description'])
   self.assertIn('Herbst',r['description'])

 def test_completed_gl_bb_ng_use_local_ids_and_absent_codes_are_not_invented(self):
  outside=[r for r in self.relations if r.get('target_external',{}).get('code','').startswith(('GL','BB','NG'))]
  self.assertFalse(outside)
  self.assertTrue(any(r.get('to') and '-nib-aum-gl' in r['to'] for r in self.relations))
  self.assertTrue(any(r.get('to') and '-nib-aum-bb' in r['to'] for r in self.relations))
  self.assertTrue(any(r.get('to') and '-nib-aum-ng' in r['to'] for r in self.relations))
  self.assertFalse(any('-bv2-' in r['from'] or '-al4-' in r['from'] for r in self.relations))

 def test_own_organic_al_relations_accept_only_the_reduced_al_variants(self):
  self.assertEqual(len(self.other),2)
  for r in self.other:
   self.assertEqual(r['combination']['mode'],'sum')
   whitelist=r['combination']['payment_ids']
   alp=[p for p in whitelist if '-al' in p]
   self.assertTrue(alp)
   self.assertTrue(all(p.endswith('-organic') for p in alp))
   self.assertFalse(any('-grassland' in p or '-permanent' in p for p in whitelist))

 def test_all_cells_keep_exact_spans_and_all_annotations_fit_rotated_pages(self):
  docs={d['id']:d for d in self.documents}
  self.assertEqual(docs[MAIN]['page_count'],2);self.assertEqual(docs[WATER]['page_count'],1)
  for rid,r in self.req.items():
   if not rid.startswith(PREFIX):continue
   for f in r['structured']['facts']:
    sp=f['evidence']['source_span']
    self.assertEqual(f['evidence']['quote'],r['text'][sp['start']:sp['end']])
    self.assertTrue(f['evidence']['source_refs'])
  for a in self.annotations.values():
   if a['doc'] not in [MAIN,WATER]:continue
   page=docs[a['doc']]['pages'][a['page']-1]
   for b in a['boxes']:
    self.assertTrue(0<=b[0]<b[2]<=page['width']+.01)
    self.assertTrue(0<=b[1]<b[3]<=page['height']+.01)

if __name__=='__main__':unittest.main()
