"""Regression gates for MV DGL source semantics, not an eligibility calculator.

Works in the delivered project's tests directory, or beside a scratch bundle.
DEJAMETT_TEST_ROOT may point at a staged project for integration checks.
"""
from pathlib import Path
import hashlib
import json
import os
import unittest

HERE=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('DEJAMETT_TEST_ROOT',str(HERE.parent)))
def read(p):return json.loads(p.read_text(encoding='utf-8'))
if (ROOT/'data/requirements.json').exists():
    M=[read(p) for p in (ROOT/'data/measures').glob('mv-2023-dgl-*-2026.json')]
    R=[r for r in read(ROOT/'data/requirements.json') if r['id'].startswith('req-mv-dgl-')]
    AN=[a for a in read(ROOT/'data/annotations.json') if a['id'].startswith('a-mv-')]
    CL=[a for a in read(ROOT/'data/classification_assertions.json')['assertions'] if a['id'].startswith('cla-mv-')]
    OC=[a for a in read(ROOT/'data/classification_review.json')['open_contexts'] if a['id'].startswith('open-mv-dgl-')]
    AP=[a for a in read(ROOT/'data/requirement_applicability.json')['assignments'] if a['requirement_id'].startswith('req-mv-dgl-')]
else:
    B=read(HERE/'bundle.json');M=B['measures'];R=B['requirements'];AN=B['annotations'];CL=B['assertions'];OC=B['open_contexts'];AP=B['applicability_assignments']
REQ={r['id']:r for r in R};ANCH={a['id']:a for a in AN}
def req(tag):return REQ['req-mv-dgl-'+tag+'-2026']
def fact(tag,suffix):return next(f for f in req(tag)['structured']['facts'] if f['subject']['id']==suffix)
def facts(tag):return req(tag)['structured']['facts']
def rules(tag):return req(tag)['structured']['rules']
def classes(tag,suffix):
    fid=fact(tag,suffix)['id']
    return {a['class_id'] for a in CL if a.get('fact_id')==fid}
def evaluate(ast,values):
    if ast['op']=='fact':return values.get(ast['fact_id'],False)
    if ast['op']=='all':return all(evaluate(a,values) for a in ast['args'])
    if ast['op']=='any':return any(evaluate(a,values) for a in ast['args'])
    if ast['op']=='not':return not evaluate(ast['arg'],values)
    raise AssertionError(ast)

class MVDGL2026(unittest.TestCase):
    def test_seven_variants_and_conditional_addons(self):
        expected={'6.2':220,'6.3':360,'6.4':470,'6.5':360,'6.6':360,'6.7':360,'6.8':430}
        self.assertEqual({m['code'] for m in M},set(expected))
        self.assertEqual(len(M),7)
        for m in M:
            self.assertEqual(m['id'],'mv-2023-dgl-'+m['code'].replace('.','-')+'-2026')
            self.assertEqual(m['extraction_status'],'partial')
            self.assertEqual([p['amount'] for p in m['payments'] if p['kind']=='base'],[expected[m['code']]])
            self.assertEqual({p['amount'] for p in m['payments'] if p['kind']=='addon'},{50,80})
            for p in m['payments']:
                self.assertEqual((p['currency'],p['unit'],p['period']),('EUR','ha','year'))
                self.assertTrue(p['conditions']);self.assertTrue(p['source_refs'])
                if p['kind']=='addon':self.assertIn('Nur',p['conditions'])
        pred=next(rr for rr in rules('praedatorenzuschlag') if 'predator-actions' in rr['id'])
        self.assertEqual(pred['kind'],'if');self.assertEqual(pred['then']['op'],'any')
        self.assertFalse(evaluate(pred['condition'],{}))
    def test_deductions_have_natura_and_no_double_guards(self):
        o=fact('abzuege','organic-deduction');p=fact('abzuege','protected-deduction')
        self.assertEqual(o['value'],30);self.assertEqual(p['value'],30)
        self.assertEqual(o['exception_status'],'documented');self.assertEqual(p['exception_status'],'documented')
        self.assertIn('tatsächlicher Schutzgebietskürzung',o['exceptions'][0]['label'])
        self.assertIn('Natura 2000',p['exceptions'][0]['label'])
        for f in [o,p]:
            rr=next(r for r in rules('abzuege') if r['id'] in f['exceptions'][0]['rule_ids'])
            self.assertEqual(rr['kind'],'unless');self.assertEqual(rr['body']['fact_id'],f['id'])
    def test_outside_area_is_not_lost(self):
        f=fact('flaechenvoraussetzungen','kulisse')
        self.assertNotIn('mv-2023-dgl-6-2-2026',f['applies_to']['measure_ids'])
        self.assertIn('außerhalb',fact('6-2-1','outside')['value'])
        self.assertEqual(fact('flaechenvoraussetzungen','parcel')['value'],.1)
        rejection=fact('bagatelle','reject')
        self.assertEqual((rejection['kind'],rejection['operator'],rejection['modality']),('category','eq','consequence'))
        self.assertNotIn('action',rejection['subject']['normalized'])
    def test_nitrogen_exception_does_not_turn_into_blanket_fertiliser_ban(self):
        n=fact('6-2-4-2','nitrogen');p=fact('6-2-4-2','pesticides')
        self.assertEqual(n['subject']['normalized']['material'],'nitrogen_fertiliser')
        self.assertEqual(p['operator'],'prohibited')
        self.assertIn('Festmist',n['exceptions'][0]['label'])
        nclasses={c['class_id'] for c in CL if c.get('fact_id')==n['id']}
        self.assertNotIn('jrc:F11X',nclasses)
        self.assertEqual(fact('6-2-4-3','soil-test-age')['value'],2)
        rr=next(r for r in rules('6-2-4-3') if r['kind']=='if')
        required=[x['fact_id'] for x in rr['condition']['args']]
        self.assertEqual(len(required),4)
        all_present={x:True for x in required}
        self.assertTrue(evaluate(rr['condition'],all_present))
        approval=fact('6-2-4-3','approval-present')['id']
        all_present[approval]=False
        self.assertFalse(evaluate(rr['condition'],all_present))
        all_present[approval]=True
        all_present[fact('6-2-4-3','soil-test-proof')['id']]=False
        self.assertFalse(evaluate(rr['condition'],all_present))
    def test_extensive_mow_weide_and_restricted_density_period(self):
        choice=next(r for r in rules('6-2-2') if r['kind']=='any')
        self.assertEqual(len(choice['args']),3)
        self.assertEqual(fact('6-2-5','rest-duration')['value'],2)
        self.assertEqual(fact('6-2-5','rest-density')['unit'],'GVE/ha')
        self.assertIn('Nach erster Mahd',fact('6-2-5','aftermath-graze')['scope']['applies_when'])
        self.assertEqual(fact('6-2-5','refuge')['value'],20)
        self.assertIn('letzten Schnitt',fact('6-2-5','refuge')['exceptions'][0]['label'])
        self.assertEqual(fact('6-2-5','single-cut-date')['value'],'07-01')
        self.assertEqual(fact('6-2-6','density-duration')['value'],2)
        self.assertIn('nicht als ganzer Zeitraum',fact('6-2-6','density')['scope']['time_basis'])
    def test_salt_stocking_is_selected_alternative_not_conjunction(self):
        choice=next(r for r in rules('salz-variante-antrag') if r['kind']=='any')
        a,b=[x['fact_id'] for x in choice['args']]
        expr={'op':'any','args':choice['args']}
        self.assertTrue(evaluate(expr,{a:True,b:False}));self.assertTrue(evaluate(expr,{a:False,b:True}));self.assertFalse(evaluate(expr,{}))
        self.assertEqual((fact('6-3-12','minimum')['value'],fact('6-3-12','minimum')['unit']),(1.3,'RGV/ha'))
        self.assertEqual(fact('6-3-12','approved-floor')['value'],.8)
        self.assertEqual((fact('6-3-14','range')['value'],fact('6-3-14','range')['max_value']),(1.0,1.3))
        self.assertIn('gewählt',fact('6-3-14','range')['scope']['applies_when'])
        self.assertEqual(fact('6-3-14','mow-date')['value'],'09-01')
        self.assertEqual(fact('6-3-14','remove-days')['value'],21)
    def test_sheep_and_animal_age_scope(self):
        s=fact('6-3-11','sheep-mixed')
        self.assertIn('UND',s['scope']['applies_when']);self.assertEqual(s['animal_types'],['sheep'])
        self.assertEqual(fact('6-3-11','sheep-alone')['operator'],'prohibited')
        self.assertEqual((fact('6-3-13','age')['operator'],fact('6-3-13','age')['value']),('gt',6))
        for c in CL:
            self.assertNotIn(c['class_id'],{'jrc-csp:DCOW','jrc-csp:OCAT','jrc-csp:HENS','jrc-csp:OPOU'})
    def test_wet_meadow_frequency_and_strict_aftermow_date(self):
        self.assertEqual(fact('6-4-1','biennial')['scope']['time_basis'],'two_years')
        self.assertEqual(fact('6-4-1','biennial')['value'],1)
        self.assertEqual((fact('6-5-4','strict-start')['operator'],fact('6-5-4','strict-start')['value']),('gt','07-15'))
        self.assertEqual(fact('6-5-7','maximum')['unit'],'RGV/ha')
        self.assertTrue(fact('6-5-7','maximum')['conditional'])
    def test_wiesenbrueter_inheritance_is_conditional(self):
        roots=rules('6-6-1');self.assertEqual(roots[0]['kind'],'any')
        inherited=[r for r in R if r['id'].startswith('req-mv-dgl-6-6-inherits-')]
        self.assertGreater(len(inherited),20)
        for r in inherited:
            self.assertIn('6.6.1',r['text']);self.assertIn('6.6.2',r['text'])
            self.assertFalse(any('inherited-applicability' in rr['id'] for rr in r['structured']['rules']))
            self.assertFalse(any(rr['kind']=='any' for rr in r['structured']['rules']))
            for f in r['structured']['facts']:
                if f['subject']['id']=='inherited-branch':continue
                self.assertTrue(f.get('conditional'));self.assertIn('gewählter Grundlage',f['scope']['applies_when'])
        for c in CL:
            if c.get('requirement_id','').startswith('req-mv-dgl-6-6-inherits-'):
                self.assertEqual(c['context']['applicability'],'conditional')
        choice=next(rr for rr in rules('6-6-inherits-6-5-1') if rr['kind']=='if')
        self.assertEqual(choice['then']['op'],'any')
        guard=choice['condition']['fact_id']
        self.assertFalse(evaluate(choice['condition'],{}))
        self.assertTrue(evaluate(choice['condition'],{guard:True}))
    def test_heath_gap_exception_and_duty_to_tolerate(self):
        self.assertEqual(fact('6-7-5','grazing-events')['value'],2)
        self.assertEqual(fact('6-7-5','gap')['value'],60)
        self.assertEqual(fact('6-7-5','gap')['exception_status'],'documented')
        for name in ['tolerate-disturbance','tolerate-fire']:
            f=fact('6-7-9',name);self.assertIn('dulden',f['subject']['label'])
            self.assertEqual(f['subject']['normalized']['action'],'maintain')
        self.assertEqual(fact('6-7-9','area-cap')['value'],20)
        self.assertEqual(fact('6-7-9','period-end')['value'],'02-28')
        self.assertEqual(fact('6-7-9','prior-notice')['value'],1)
    def test_current_guidance_is_bounded(self):
        ap=next(a for a in AP if a['requirement_id']==req('2026-fp525-oer1d')['id'])
        self.assertEqual(ap['measure_ids'],['mv-2023-dgl-6-2-2026'])
        self.assertIn('Empfehlung',fact('2026-ausnahmeantrag','recommended-timing')['value'])
        self.assertFalse(any(f['kind']=='date' for f in facts('2026-ausnahmeantrag')))
        self.assertEqual(fact('zahlungsnachweise','deadline')['value'],'01-31')
        self.assertIn('Vor-Ort-Kontrolle',fact('2026-tagebuecher','request-only')['scope']['unresolved'])
    def test_source_coverage_and_review_are_honest(self):
        for tag in ['anlagen','merkblatt','sanktionserlass']:
            row=next(x for x in OC if x['id']=='open-mv-dgl-'+tag+'-2026')
            self.assertEqual(row['status'],'source_missing')
        for c in CL:
            self.assertEqual(c['status'],'proposed');self.assertEqual(c['context']['review']['human'],'not_reviewed')
        self.assertEqual(len({a['requirement_id'] for a in AP}),len(R))
        for r in R:
            self.assertEqual(r['structured']['status'],'partial')
            self.assertEqual(len({f['id'] for f in r['structured']['facts']}),len(r['structured']['facts']))
            for f in r['structured']['facts']:
                e=f['evidence'];span=e['source_span']
                self.assertEqual(r['text'][span['start']:span['end']],e['quote'])
                self.assertTrue(set(e['source_refs'])<=set(r['source_refs']))
            for a in r['source_refs']:
                self.assertTrue(ANCH[a]['text_runs']);self.assertEqual(len(ANCH[a]['boxes']),len(ANCH[a]['text_runs']))
    def test_exception_application_alone_is_not_approval(self):
        self.assertIn('tatsächlich zugelassene',fact('6-2-4-6','care')['exceptions'][0]['label'])
        for tag in ['6-2-5','6-4-5','6-5-3','6-8-4','6-6-inherits-6-5-3']:
            f=fact(tag,'remove-deadline')
            self.assertIn('tatsächlich als Einzelfallausnahme zugelassen',f['exceptions'][0]['label'])
            self.assertIn('Antrag allein bewirkt keine Befreiung',f['exceptions'][0]['label'])
    def test_sanction_triggers_respect_force_majeure(self):
        force=fact('sanktionen','force-majeure-recognized')['id']
        alltrue={f['id']:True for f in facts('sanktionen')}
        for rr in rules('sanktionen'):
            if rr['kind']!='if':continue
            self.assertFalse(evaluate(rr['condition'],alltrue))
            normal={**alltrue,force:False}
            self.assertTrue(evaluate(rr['condition'],normal))
    def test_jrc_fertiliser_class_respects_permitted_grazing(self):
        for tag in ['6-3-3','6-5-8','6-7-8','6-8-6','6-6-inherits-6-3-3','6-6-inherits-6-5-8']:
            mapped=classes(tag,'fertiliser')
            self.assertIn('jrc:F1X',mapped)
            self.assertNotIn('jrc:F11X',mapped)
            self.assertEqual(fact(tag,'fertiliser')['operator'],'prohibited')
        self.assertIn('jrc:F11X',classes('6-4-3','fertiliser'))
    def test_jrc_rest_and_tillage_do_not_overstate_grassland_rules(self):
        self.assertNotIn('jrc:G23',classes('6-2-5','rest'))
        self.assertEqual(fact('6-2-5','aftermath-graze')['modality'],'permission')
        self.assertIn('jrc:G221',classes('6-2-5','rest-mow'))
        for tag,suffix in [('6-2-4-1','loosening'),('6-3-5','tillage'),('6-4-3','tillage'),('6-6-inherits-6-3-5','tillage')]:
            self.assertNotIn('jrc:S12',classes(tag,suffix))
            self.assertEqual(fact(tag,suffix)['operator'],'prohibited')
        self.assertIn('jrc:G25',classes('6-3-5','tillage'))
        self.assertIn('jrc:G25',classes('6-6-inherits-6-3-5','tillage'))
    def test_jrc_mowing_obligation_dates_are_distinct_from_permission_windows(self):
        obligations=[('6-3-14','mow-date'),('6-5-2','first-mow-end'),('6-4-4','mow-window'),('6-6-inherits-6-3-14','mow-date'),('6-6-inherits-6-5-2','first-mow-end')]
        for tag,suffix in obligations:
            self.assertIn('jrc:G21',classes(tag,suffix))
            self.assertNotIn('jrc:G221',classes(tag,suffix))
        for tag,suffix in [('6-3-1','aftermow'),('6-5-4','aftermow'),('6-5-2','mow-start'),('6-2-5','rest-mow')]:
            self.assertIn('jrc:G221',classes(tag,suffix))
            self.assertNotIn('jrc:G21',classes(tag,suffix))

if __name__=='__main__':unittest.main()
