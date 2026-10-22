"""BV source regressions: historic edition, payment bases, logic and table context.

Normally reads canonical project files. DEJA_METT_BV_FRAGMENT permits the same
tests against the private staging fragment before the root integration.
"""
import copy
import json
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(os.environ.get('DEJA_METT_PROJECT_ROOT', Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(ROOT))
from tools.classification_context import project_classification_context
from tools.classification_rules import rule_context

PREFIX='req-ni-nib-2021-'
def mid(code): return 'ni-2014-nib-aum-'+code.lower()+'-2021'
def leaves(node):
    if not isinstance(node,dict): return set()
    if node.get('op')=='fact': return {node['fact_id']}
    return set().union(*(leaves(c) for c in node.get('args',[])),leaves(node.get('arg')))

class NibAum2021BetrieblicheVerpflichtungen(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if os.environ.get('DEJA_METT_BV_FRAGMENT'):
            f=json.loads(Path(os.environ['DEJA_METT_BV_FRAGMENT']).read_text())
            cls.measures={x['code']:x for x in f['measures']}
            cls.requirements={x['id']:x for x in f['requirements']}
            cls.annotations={x['id']:x for x in f['annotations']}
            cls.assertions=f['assertions'];cls.assignments=f['assignments'];cls.groups=f['groups']
        else:
            read=lambda name:json.loads((ROOT/'data'/name).read_text())
            cls.measures={c:read('measures/'+mid(c)+'.json') for c in ['BV1','BV2','BV3']}
            cls.requirements={x['id']:x for x in read('requirements.json')}
            cls.annotations={x['id']:x for x in read('annotations.json')}
            cls.assertions=read('classification_assertions.json')['assertions']
            app=read('requirement_applicability.json');cls.assignments=app['assignments'];cls.groups=app['groups']

    def req(self,slug): return self.requirements[PREFIX+slug]
    def fact(self,slug,key):
        return next(x for x in self.req(slug)['structured']['facts'] if x['id']=='fact-ni-nib-2021-'+slug+'-'+key)
    def rule(self,slug,key):
        return next(x for x in self.req(slug)['structured']['rules'] if x['id']=='rule-ni-nib-2021-'+slug+'-'+key)

    def test_one_measure_per_code_and_both_source_countries(self):
        for code,m in self.measures.items():
            with self.subTest(code=code):
                self.assertEqual(m['id'],mid(code))
                self.assertEqual(m['region'],'NI')
                self.assertEqual(set(m['region_ids']),{'NI','HB'})
                self.assertEqual(m['period_id'],'p2014')
                self.assertIn('15.07.2015',m['edition'])
                self.assertIn('01.03.2021',m['edition'])
                self.assertNotIn('classifications',m)

    def test_organic_phase_rates_and_control_cost_cap_are_distinct(self):
        payments=self.measures['BV1']['payments']
        self.assertEqual(sorted(p['amount'] for p in payments if '-conversion-' in p['id']),[403,403,900,1275])
        self.assertEqual(sorted(p['amount'] for p in payments if '-maintenance-' in p['id']),[273,273,390,750])
        self.assertTrue(all(p['kind']=='variant' for p in payments if '-conversion-' in p['id'] or '-maintenance-' in p['id']))
        control=next(p for p in payments if p['kind']=='addon')
        cap=next(p for p in payments if p['kind']=='cap')
        self.assertEqual((control['amount'],control['unit'],control['period']),(50,'ha','year'))
        self.assertEqual((cap['amount'],cap['unit'],cap['basis']),(600,'operation','operation'))
        first=self.fact('bv1-conversion-rates','years');later=self.fact('bv1-maintenance-rates','years')
        self.assertEqual((first['value'],first['max_value']),(1,2))
        self.assertEqual((later['value'],later['max_value']),(3,5))
        self.assertEqual(first['dimension'],'commitment_year')
        self.assertEqual(self.rule('bv1-maintenance-rates','rates-conditional')['condition']['op'],'any')

    def test_organic_maintenance_definition_keeps_and_inside_or(self):
        r=self.rule('bv1-maintainer','definition')['condition']
        self.assertEqual(r['op'],'any')
        self.assertEqual(r['args'][0]['op'],'all')
        self.assertEqual(len(r['args'][0]['args']),3)
        self.assertEqual(r['args'][1]['fact_id'],self.fact('bv1-maintainer','previous')['id'])
        self.assertEqual((self.fact('bv1-maintainer','elapsed')['operator'],self.fact('bv1-maintainer','elapsed')['value']),('gt',12))

    def test_bv3_stores_only_supplement_and_reuses_whole_holding_organic_rule(self):
        self.assertEqual([(p['amount'],p['kind']) for p in self.measures['BV3']['payments']],[(115,'addon')])
        shared=PREFIX+'bv1-organic-system'
        self.assertIn(shared,self.measures['BV1']['requirement_ids'])
        self.assertIn(shared,self.measures['BV3']['requirement_ids'])
        self.assertNotIn(PREFIX+'bv3-organic-system',self.measures['BV3']['requirement_ids'])
        pages={self.annotations[a]['page'] for a in self.requirements[shared]['source_refs']}
        self.assertEqual(pages,{23,27})

    def test_bv2_quantity_payment_and_holding_hectare_cap(self):
        payments=self.measures['BV2']['payments']
        base=next(p for p in payments if p['kind']=='base');cap=next(p for p in payments if p['kind']=='cap')
        self.assertEqual((base['amount'],base['unit']),(25,'gv'))
        self.assertEqual((cap['amount'],cap['unit']),(40,'ha'))
        self.assertIn('Standardanfall',base['conditions'])
        rate=self.fact('bv2-payment','rate')
        self.assertEqual(rate['unit'],'EUR/gv/year')
        self.assertIn('Mengenförderung',rate['scope']['role'])
        self.assertEqual(self.fact('bv2-payment','cap')['scope']['holding'],'entire_holding')

    def test_bv2_retains_three_device_alternatives_with_local_pressure_and_date(self):
        body=self.rule('bv2-devices','device-alternatives')['body']
        self.assertEqual(body['op'],'any');self.assertEqual(len(body['args']),3)
        shoe=body['args'][1];self.assertEqual(shoe['op'],'all')
        pressure=self.fact('bv2-devices','pressure');june=self.fact('bv2-devices','june')
        self.assertEqual((pressure['value'],pressure['unit'],pressure['operator']),(5,'kg','gte'))
        self.assertIn(pressure['id'],leaves(shoe))
        self.assertNotIn(pressure['id'],leaves(body['args'][0])|leaves(body['args'][2]))
        variants=shoe['args'][2];self.assertEqual(variants['op'],'any')
        self.assertNotIn(june['id'],leaves(variants['args'][0]))
        self.assertIn(june['id'],leaves(variants['args'][1]))
        self.assertEqual(june['value'],'06-01')
        self.assertEqual(self.fact('bv2-devices','annual')['scope']['excluded_area_type'],'Mais')

    def test_bv2_origin_contractor_and_border_exception_are_separate(self):
        origin=self.rule('bv2-input-origin','eligible-origin')['body']
        self.assertEqual(origin['op'],'all');self.assertEqual(origin['args'][1]['op'],'any')
        self.assertEqual(self.fact('bv2-input-origin','digestate')['value'],'slurry_derived_digestate')
        self.assertEqual(self.rule('bv2-contractor','alternatives')['body']['op'],'any')
        location=self.rule('bv2-devices','location')['body']
        self.assertEqual(location['op'],'any')
        self.assertEqual(self.fact('bv2-devices','adjacent-allowed')['modality'],'exception')
        self.assertIn('eigene Betriebsflächen',self.fact('bv2-devices','adjacent-allowed')['scope']['area'])

    def test_bv2_quantity_decrease_does_not_unconditionally_recover_previous_years(self):
        annual=self.rule('bv2-quantity-decrease','reduce')
        recover=self.rule('bv2-recovery','only-if')
        self.assertEqual(annual['then']['fact_id'],self.fact('bv2-quantity-decrease','reduction')['id'])
        self.assertEqual(recover['implication'],'necessary_condition')
        self.assertEqual(recover['then']['fact_id'],self.fact('bv2-recovery','breach')['id'])

    def test_bv2_and_bv3_distinct_proof_deadlines(self):
        self.assertEqual(self.fact('bv2-proof','deadline')['value'],'11-15')
        self.assertEqual(self.fact('bv3-nitrogen','deadline')['value'],'12-01')
        self.assertEqual(self.fact('bv2-proof','invoice')['operator'],'required')
        self.assertIn('Öko-Kontrollstelle',self.fact('bv3-nitrogen','confirmation')['subject']['label'])

    def test_bv3_nitrogen_is_whole_holding_occurrence_with_trade_adjustment(self):
        f=self.fact('bv3-nitrogen','cap')
        self.assertEqual((f['value'],f['operator'],f['unit']),(80,'lte','kg_N/ha/year'))
        self.assertEqual(f['scope']['holding'],'entire_holding')
        self.assertEqual(f['scope']['area_basis'],'agricultural_area')
        self.assertIn('Importen und Exporten',f['scope']['basis'])
        self.assertIn('pflanzliche/tierische',f['scope']['basis'])
        self.assertNotEqual(f['dimension'],'nutrient_application')
        self.assertFalse(any(a.get('fact_id')==f['id'] and a['class_id'] in ['jrc:F122','jrc:F124'] for a in self.assertions))

    def test_bv3_overwintering_exception_and_four_week_direction(self):
        winter=self.rule('bv3-legume-successor','winter')
        self.assertEqual(winter['condition']['op'],'all')
        negated=winter['condition']['args'][1]
        self.assertEqual(negated['op'],'not')
        self.assertEqual(negated['arg']['fact_id'],self.fact('bv3-legume-successor','retain')['id'])
        self.assertEqual(self.fact('bv3-legume-successor','march')['value'],'03-01')
        weeks=self.fact('bv3-legume-successor','weeks')
        self.assertEqual((weeks['operator'],weeks['value'],weeks['unit']),('lte',4,'week'))
        self.assertEqual(weeks['temporal']['direction'],'before')
        self.assertIn('Aussaat',weeks['temporal']['relative_to'])

    def test_annex1_all_rows_keep_gve_factor_distinct_from_annual_volume(self):
        rows=[r for rid,r in self.requirements.items() if rid.startswith(PREFIX+'bv2-annex1-')]
        self.assertEqual(len(rows),18)
        for r in rows:
            facts=r['structured']['facts'];self.assertEqual(len(facts),2)
            self.assertEqual({f['unit'] for f in facts},{'gv/head','m3/gv/year'})
        for slug,gve,slurry in [('dairy',1,20),('calves',.3,13),('fattening-calves',.4,13),('piglets',.02,18),('breeding-pigs',.3,8),('poultry',.004,0)]:
            with self.subTest(row=slug):
                self.assertEqual(self.fact('bv2-annex1-'+slug,'gv')['value'],gve)
                self.assertEqual(self.fact('bv2-annex1-'+slug,'slurry')['value'],slurry)

    def test_animal_table_classes_never_become_default_livestock_labels(self):
        selected=[a for a in self.assertions if a['id'].startswith('cla-ni-nib-2021-bv')]
        data={'measures':list(self.measures.values()),'requirements':list(self.requirements.values()),
              'annotations':list(self.annotations.values()),'relations':[],
              'classification_assertions':{'assertions':selected,'context_model_version':'1.0.0'},
              'requirement_applicability':{'groups':self.groups,'assignments':self.assignments}}
        data=copy.deepcopy(data)
        project_classification_context(data)
        by_measure=data['classification_context_index']['by_measure']
        for a in selected:
            self.assertEqual(a['context']['review']['human'],'not_reviewed')
            if '-annex1-' in a['id']:
                self.assertEqual(a['context']['role'],'calculation')
                self.assertEqual(a['context']['source_kind'],'linked_source')
                projected=by_measure[mid('BV2')][a['id']]
                self.assertEqual(projected['origin'],'linked_source')
                self.assertFalse(projected['default_visible'])
                self.assertFalse(projected['characterizing'])
            if a.get('fact_id'):
                self.assertEqual(a['rule_context'],rule_context(self.requirements[a['requirement_id']],a['fact_id']))
            if a['scheme']=='eurostat_animals':
                self.assertEqual(a['taxonomy_version'],'ESTAT:ANIMALS(7.0)')

    def test_historical_device_reference_has_five_types_and_actual_page(self):
        r=self.req('bv2-duev-devices')
        self.assertEqual(len(r['structured']['facts']),5)
        pages={(self.annotations[a]['doc'],self.annotations[a]['page']) for a in r['source_refs']}
        self.assertEqual(pages,{('doc-supp-de-duev-neufassung-2007',14)})
        self.assertIn('Anlage 4',r['text'])
        self.assertIn('Güllewagen',r['text'])

if __name__=='__main__': unittest.main()
