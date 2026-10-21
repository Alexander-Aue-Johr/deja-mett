"""Source-specific regressions for Sachsen FRL AUK/2023, retrieved 2026-10-21.

Printed values, program scope, real alternatives and source conflicts are the
expectations. Passing these tests is not a human or legal approval.
"""
from pathlib import Path
import hashlib
import os
import unittest

from tools.build_catalog import load_catalogue


ROOT = Path(os.environ.get('DEJAMETT_TEST_ROOT', Path(__file__).resolve().parents[1]))
EXPECTED_CODES = {
    'AL 1','AL 2','AL 3','AL 4','AL 5a','AL 5b','AL 5c','AL 6a','AL 6b',
    'AL 7','AL 8','AL 9','AL 10','AL 11','AL 12','AL 13','AL 14','AL 15',
    'GL 1a','GL 1b','GL 2a','GL 2b','GL 3a','GL 3b','GL 4a','GL 4b',
    'GL 5a','GL 5b','GL 5c','GL 5d','GL 5e','GL 6','GL 7','GL 8','GL 9','GL 10',
    'GLB 1a','GLB 1b','GLB 1c','GLB 1d','GLB 2a','GLB 2b','GLB 2c','EA_PSM',
}


def ids(node):
    if not isinstance(node,dict):return set()
    if node.get('op')=='fact':return {node['fact_id']}
    return set().union(*(ids(v) for value in node.values()
                         for v in (value if isinstance(value,list) else [value])
                         if isinstance(v,dict)))


class SachsenAuk2026Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=load_catalogue(ROOT)
        cls.measures={m['code']:m for m in cls.data['measures']
                      if m['region']=='SN' and m['program']=='FRL AUK/2023'
                      and m['id'].endswith('-2026')}
        cls.requirements={r['id']:r for r in cls.data['requirements']}
        cls.annotations={a['id']:a for a in cls.data['annotations']}
        cls.documents={d['id']:d for d in cls.data['documents']}
        cls.assertions=cls.data['classification_assertions']['assertions']

    def req(self,key):return self.requirements['req-sn-'+key+'-2026']
    def fact(self,r,name):return next(f for f in r['structured']['facts'] if f['subject']['id']==name.replace('-','_'))
    def main(self,code):return self.req(code.lower().replace(' ','-')+'-2026-management')
    def rates(self,code):return [p for p in self.measures[code]['payments'] if p['kind'] in ['base','variant']]

    def test_exact_printed_codes_without_artificial_variant_records(self):
        self.assertEqual(set(self.measures),EXPECTED_CODES)
        self.assertEqual(len(self.measures),44)
        for m in self.measures.values():
            self.assertEqual(m['period_id'],'p2023')
            self.assertEqual(m['version'],'0.10')
            self.assertEqual(m['record_scope'],'measure')
            self.assertEqual(m['extraction_status'],'partial')
            self.assertIn('15.12.2025',m['edition'])
            self.assertTrue(m['requirement_ids'])
        self.assertNotIn('GL 1',self.measures)
        self.assertNotIn('GLB 1',self.measures)

    def test_payment_amounts_and_timeline_bases(self):
        expected={'AL 7':[686,304],'AL 6a':[631,249],'AL 6b':[661,279],
                  'AL 13':[3336,4535,6301],'AL 14':[2635,3659],
                  'GL 1a':[94,109,124],'GL 1b':[123,138,153],
                  'GL 2b':[4110,5995],'GL 9':[1145,1699,2455],
                  'GL 10':[958,1395],'EA_PSM':[382,1527]}
        for code,values in expected.items():self.assertEqual([p['amount'] for p in self.rates(code)],values,code)
        for code in ['GL 1a','GL 1b']:
            self.assertTrue(all('Auszahlungsjahr' in p['conditions'] for p in self.rates(code)))
        for code in ['AL 13','AL 14','GL 2b','GL 9','GL 10']:
            self.assertTrue(all('Beginn des Verpflichtungszeitraums' in p['conditions'] for p in self.rates(code)))
        for code,amount in {'GLB 1a':708,'GLB 1b':1640,'GLB 1c':3579,'GLB 1d':6093,'GLB 2a':862,'GLB 2b':2334,'GLB 2c':5399}.items():
            self.assertEqual(self.rates(code)[0]['amount'],amount)

    def test_part_b_is_closed_for_new_2026_commitments(self):
        r=self.req('legal-commitment-b')
        f=self.fact(r,'no-new-entry-from-2026')
        self.assertEqual(f['modality'],'prohibition')
        self.assertEqual(f['temporal']['start_event'],'2026-01-01')
        self.assertEqual({f['value'] for f in r['structured']['facts'] if f['kind']=='duration'},{4,5})
        for code in [c for c in self.measures if c.startswith('GLB ')]:
            self.assertIn(r['id'],self.measures[code]['requirement_ids'])
            self.assertIn('Bestandsverpflichtungen',self.measures[code]['edition'])
        c=self.req('legal-commitment-c')
        self.assertEqual(self.fact(c,'one-year')['value'],1)
        self.assertIn(c['id'],self.measures['EA_PSM']['requirement_ids'])

    def test_gl1_result_counts_stay_bound_to_the_correct_variant(self):
        r=self.main('GL 1')
        for code,value in [('GL 1a',6),('GL 1b',8)]:
            f=self.fact(r,code.lower().replace(' ','-')+'-indicator-species')
            self.assertEqual(f['value'],value)
            self.assertEqual(f['operator'],'gte')
            self.assertEqual(f['applies_to']['measure_ids'],[self.measures[code]['id']])
        rules=r['structured']['rules']
        use=next(x for x in rules if x['id'].endswith('annual-use-alternatives'))
        self.assertEqual(use['body']['op'],'any')
        self.assertEqual([x['op'] for x in use['body']['args']],['all','fact'])

    def test_unused_mowing_or_eco1d_and_optional_grazing_are_separate(self):
        for code in ['GL 1','GL 2a','GL 4b','GL 5d','GL 6']:
            r=self.main(code);f=self.fact(r,'unused-mowing-share')
            self.assertEqual((f['operator'],f['value'],f['max_value']),('between',10,20))
            rule=next(x for x in r['structured']['rules'] if x['id'].endswith('unused-or-eco1d'))
            self.assertEqual(rule['kind'],'if');self.assertEqual(rule['then']['op'],'any')
            self.assertEqual(ids(rule['then']),{f['id'],self.fact(r,'eco-1d-alternative')['id']})
            optional=self.fact(r,'unused-grazing-share')
            self.assertEqual((optional['operator'],optional['value'],optional['modality']),('lte',20,'permission'))
        for group in ['GLB 1','GLB 2']:
            f=self.fact(self.main(group),'optional-unused')
            self.assertEqual((f['operator'],f['value'],f['modality']),('lt',10,'permission'))

    def test_gl4_second_use_does_not_leak_into_variant3(self):
        for code in ['GL 4a','GL 4b']:
            r=self.main(code)
            rule=next(x for x in r['structured']['rules'] if x['id'].endswith('second-mow-or-graze'))
            self.assertEqual(rule['kind'],'if')
            self.assertEqual(ids(rule['condition']),{self.fact(r,'kulisse-variant-1')['id'],self.fact(r,'kulisse-variant-2')['id']})
            self.assertNotIn(self.fact(r,'kulisse-variant-3')['id'],ids(rule['condition']))
        r=self.main('GL 4b')
        cattle=self.fact(r,'cattle-graze');equids=self.fact(r,'equids-graze')
        rule=next(x for x in r['structured']['rules'] if x['id'].endswith('cattle-or-equids'))
        self.assertEqual(ids(rule['body']),{cattle['id'],equids['id']})
        self.assertEqual(rule['body']['op'],'any')
        classes={a['class_id'] for a in self.assertions if a.get('fact_id')==cattle['id']}
        self.assertEqual(classes,{'capri:regio_row:CATT','eurostat:animals:A2000'})
        self.assertFalse(self.fact(r,'additional-sheep')['modality']=='obligation')

    def test_gl5d_pairs_each_first_date_pause_and_second_window(self):
        r=self.main('GL 5d')
        for v,first,pause_start,pause_end,second in [(1,'05-15','05-16','08-31','09-01'),(2,'05-31','06-01','09-14','09-15')]:
            a=self.fact(r,f'v{v}-first-end');b=self.fact(r,f'v{v}-pause');c=self.fact(r,f'v{v}-second')
            self.assertEqual(a['value'],first)
            self.assertEqual((b['value'],b['max_value']),(pause_start,pause_end))
            self.assertEqual((c['value'],c['max_value']),(second,'11-15'))
            rule=next(x for x in r['structured']['rules'] if x['id'].endswith('paired-variant-'+str(v)))
            self.assertEqual(ids(rule['then']),{a['id'],b['id'],c['id']})
            self.assertEqual(ids(rule['condition']),{self.fact(r,'v'+str(v))['id']})

    def test_gl4_mineral_feed_exception_is_narrow_and_needs_no_approval(self):
        for code in ['GL 4a','GL 4b']:
            r=self.main(code);ban=self.fact(r,'no-supplementary-feed')
            self.assertEqual(ban['modality'],'prohibition')
            mineral,approved=ban['exceptions']
            self.assertEqual(mineral['concept'],{'role':'action','id':'feed_animals'})
            self.assertEqual(mineral['label'],'Zufütterung von Mineralstoffen')
            self.assertIn('Ausschließlich Zufütterung von Mineralstoffen',mineral['qualifier'])
            self.assertIn('keine allgemeine Ausnahme für sonstiges Futter',mineral['qualifier'])
            self.assertIn('ausgenommen Mineralstoffe',mineral['evidence']['quote'])
            condition=self.fact(r,'no-supplementary-feed-exception-condition-1')
            self.assertEqual(condition['subject']['normalized']['topic'],'grazing')
            self.assertEqual(condition['modality'],'condition')
            self.assertEqual(condition['value'],'Zufütterung von Mineralstoffen')
            self.assertNotIn('Genehmigung',condition['evidence']['quote'])
            self.assertEqual(mineral['condition_fact_ids'],[condition['id']])
            rule=next(x for x in r['structured']['rules'] if x['id'] in mineral['rule_ids'])
            self.assertEqual(rule['kind'],'unless')
            self.assertEqual(ids(rule['body']),{ban['id']})
            self.assertEqual(ids(rule['exception']),{condition['id']})
            approval=self.fact(r,'no-supplementary-feed-exception-condition-2')
            self.assertEqual(approval['subject']['normalized']['topic'],'approvals')
            self.assertIn('Genehmigung',approval['evidence']['quote'])
            self.assertEqual(approved['condition_fact_ids'],[approval['id']])
            self.assertNotIn(approval['id'],mineral['condition_fact_ids'])

    def test_al6_stubble_grazing_species_apply_only_if_optional_grazing_occurs(self):
        for code in ['AL 6a','AL 6b']:
            r=self.main(code)
            condition=self.fact(r,'stubble-grazing-occurs')
            self.assertEqual(condition['modality'],'condition')
            self.assertEqual(condition['value'],'Stoppelbeweidung wird durchgeführt')
            self.assertIn('mögliche Stoppelbearbeitung',condition['evidence']['quote'])
            rule=next(x for x in r['structured']['rules'] if x['id'].endswith('grazing-animal-alternatives'))
            animals=[self.fact(r,'stubble-sheep'),self.fact(r,'stubble-goat')]
            animal_ids={f['id'] for f in animals}
            self.assertEqual(rule['kind'],'if')
            self.assertNotIn('body',rule)
            self.assertEqual(ids(rule['condition']),{condition['id']})
            self.assertEqual(rule['then']['op'],'any')
            self.assertEqual(ids(rule['then']),animal_ids)
            for f in animals:
                self.assertEqual(f['modality'],'permission')
                self.assertEqual(f['operator'],'permitted')
                self.assertEqual(f['temporal']['start_event'],'16. September')
                linked=[a for a in self.assertions if a.get('fact_id')==f['id']]
                self.assertTrue(linked)
                for assertion in linked:
                    self.assertTrue(all(c['branch']=='then' for c in assertion['rule_context']))
                    self.assertTrue(all(c['alternative'] for c in assertion['rule_context']))
            for other in r['structured']['rules']:
                if other['kind']=='require':
                    self.assertFalse(ids(other['body']) & animal_ids,'Optional grazing must not become an unconditional use obligation')

    def test_gl6_third_approved_grazing_has_care_and_no_cutting_removal(self):
        r=self.main('GL 6')
        self.assertEqual(self.fact(r,'annual-use-frequency')['value'],3)
        for name in ['annual-use-mow','annual-use-remove']:
            f=self.fact(r,name)
            self.assertIn('Mahd',f['scope']['basis'])
            self.assertIn('Beweidung',f['scope']['basis'])
            self.assertEqual(f['exception_status'],'documented')
        rule=next(x for x in r['structured']['rules'] if x['id'].endswith('third-grazing-with-care'))
        self.assertEqual(ids(rule['then']),{self.fact(r,'third-grazing')['id'],self.fact(r,'third-pasture-care')['id']})
        self.assertNotIn(self.fact(r,'annual-use-remove')['id'],ids(rule['then']))

    def test_al7_strip_limits_and_timing_have_correct_reference(self):
        r=self.main('AL 7')
        self.assertEqual(self.fact(r,'strip-width')['value'],6)
        self.assertEqual((self.fact(r,'strip-area-share')['operator'],self.fact(r,'strip-area-share')['value']),('lt',50))
        h=self.req('al-7-2026-eligibility-payment')
        self.assertEqual(self.fact(h,'min-plot')['value'],0.1)
        self.assertIn('Bruttoschlag',self.fact(h,'min-plot')['scope']['basis'])
        self.assertIn('keine Mindestgröße des Streifens',self.fact(h,'min-plot')['scope']['basis'])
        self.assertEqual(self.fact(r,'pesticide-ban')['temporal']['end_month_day'],'09-15')

    def test_al8_uses_and_plot_boundaries_are_not_holding_wide_caps(self):
        r=self.main('AL 8')
        self.assertEqual(self.fact(r,'min-plots')['value'],3)
        self.assertEqual(self.fact(r,'plot-max-area')['value'],4)
        self.assertEqual(self.fact(r,'min-crops')['value'],3)
        self.assertIn('je Bruttoschlag',self.fact(r,'plot-max-area')['scope']['basis'])
        rule=next(x for x in r['structured']['rules'] if x['id'].endswith('diversity-conjunction'))
        self.assertEqual(len(ids(rule['body'])),4)

    def test_al10_requires_5b_or_5c_not_both(self):
        r=self.main('AL 10');rule=next(x for x in r['structured']['rules'] if x['id'].endswith('required-partner-choice'))
        self.assertEqual(rule['body']['op'],'any')
        self.assertEqual(ids(rule['body']),{self.fact(r,'pair-5b')['id'],self.fact(r,'pair-5c')['id']})

    def test_forest_cases_are_not_current_arable_or_grass_categories(self):
        for code in ['AL 14','GL 10']:
            measure=self.measures[code]
            self.assertTrue(measure['title'].endswith('nach Erstaufforstung'))
            title_anchor=self.annotations[measure['title_source_refs'][0]]
            self.assertEqual(len(title_anchor['text_runs']),2)
            self.assertIn('nach Erstaufforstung',title_anchor['quote'])
            doc=self.documents[title_anchor['doc']]
            self.assertTrue(doc['title'].endswith('nach Erstaufforstung'))
            self.assertTrue(doc['provenance']['original_title'].endswith('nach Erstaufforstung'))
            classes={a['class_id'] for a in self.assertions if measure['id'] in a.get('measure_ids',[])}
            self.assertIn('capri:regio_row:FORE',classes)
            self.assertFalse({'capri:regio_row:ARAB','capri:regio_row:GRAS','jrc-csp:ARAB','jrc-csp:GRAS'} & classes)
        self.assertIn(self.req('gl10-legal-location')['id'],self.measures['GL 10']['requirement_ids'])

    def test_organic_deductions_and_ea_reduced_rates_do_not_double_count(self):
        for code,amount in {'GL 3a':230,'GL 4b':230,'GL 5a':162,'GL 5b':158,'GL 5c':98,'GL 5d':93,'GL 5e':230,'GL 6':204}.items():
            deductions=[p for p in self.measures[code]['payments'] if p['kind']=='deduction']
            self.assertEqual([p['amount'] for p in deductions],[amount])
        for code in ['GLB 1a','GLB 2c']:
            self.assertTrue(any(p['kind']=='deduction' and p['amount'] is None and 'B 2GL' in p['conditions'] for p in self.measures[code]['payments']))
        for code in ['AL 6a','AL 6b','AL 7']:
            self.assertFalse(any(p['kind']=='deduction' and p['amount']==382 for p in self.measures[code]['payments']))
        ea=self.req('ea-psm-management')
        self.assertEqual(self.fact(ea,'statutory-psm-compliance')['exception_status'],'reviewed_none')

    def test_true_source_conflicts_remain_open(self):
        contexts=self.data['classification_review']['open_contexts']
        for key in ['al4-last-versus-fifth','al6a-crop-frequency','al6b-psm-area']:
            x=next(x for x in contexts if x['id']=='open-sn-'+key+'-2026')
            self.assertEqual(x['status'],'edition_scope_open')
            self.assertTrue(x['source_refs'])
        self.assertFalse(any(x['id'].startswith('open-sn-glb') and 'drei Jahre' in x['reason'] for x in contexts))

    def test_pdf_bytes_anchors_and_reviews_are_real_and_bounded(self):
        docs=[d for d in self.documents.values() if d['id'].startswith('doc-supp-sn-auk-')]
        self.assertEqual(len(docs),43)
        self.assertEqual(sum(d['page_count'] for d in docs),84)
        for d in docs:
            self.assertEqual(hashlib.sha256((ROOT/'web'/d['url']).read_bytes()).hexdigest(),d['sha256'])
            self.assertEqual(d['provenance']['retrieved_at'],'2026-10-21')
        for a in self.annotations.values():
            if not a['doc'].startswith('doc-supp-sn-auk-'):continue
            self.assertTrue(a['text_runs'])
            self.assertEqual(a['locator_status'],'source_lines')
            self.assertTrue(all(len(run['box'])==4 and run['text'] for run in a['text_runs']))
        for a in self.assertions:
            if a['id'].startswith('cla-sn-'):self.assertEqual(a['context']['review']['human'],'not_reviewed')

    def test_exception_condition_and_rule_ids_are_unique(self):
        for r in self.requirements.values():
            if not r['id'].startswith('req-sn-'):continue
            for group in ['facts','rules']:
                rows=r['structured'][group];self.assertEqual(len(rows),len({x['id'] for x in rows}),r['id'])
            for f in r['structured']['facts']:
                ex=f.get('exceptions',[]);self.assertEqual(len(ex),len({x['id'] for x in ex}),f['id'])
                for e in ex:
                    self.assertTrue(e['condition_fact_ids']);self.assertTrue(e['rule_ids'])


if __name__=='__main__':unittest.main()
