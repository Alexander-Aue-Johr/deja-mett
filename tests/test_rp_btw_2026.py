"""Source-semantic regression gates for RP wine pheromone procedures.

These tests deliberately do not calculate legal eligibility. They guard against
false blanket permissions/bans, lost premises, wrong units and sample values.
Run beside fragment.json or set DEJAMETT_TEST_ROOT to the integrated project.
"""
from pathlib import Path
import hashlib
import json
import os
import unittest

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get('DEJAMETT_TEST_ROOT', str(HERE.parent)))
MID = 'rp-2023-gap-btw-2026'
DOC = 'doc-supp-rp-btw-2025-02'
PAYDOC = 'doc-supp-rp-praemien-2024-09'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


if (ROOT/'data/requirements.json').exists():
    M = [read(ROOT/'data/measures'/f'{MID}.json')]
    R = [r for r in read(ROOT/'data/requirements.json') if r['id'].startswith('req-rp-btw-')]
    AN = [a for a in read(ROOT/'data/annotations.json') if a['id'].startswith('a-rp-btw-')]
    CL = [a for a in read(ROOT/'data/classification_assertions.json')['assertions'] if a['id'].startswith('cla-rp-btw-')]
    OC = [a for a in read(ROOT/'data/classification_review.json')['open_contexts'] if a['id'].startswith('rp-btw-open-')]
    AP = [a for a in read(ROOT/'data/requirement_applicability.json')['assignments'] if a['requirement_id'].startswith('req-rp-btw-')]
    DOCS = [a for a in read(ROOT/'data/documents.json') if a['id']==DOC]
else:
    F = read(HERE/'fragment.json')
    M, R, AN, CL, OC, AP, DOCS = (F[k] for k in ('measures','requirements','annotations','assertions','open_contexts','assignments','documents'))

REQ = {r['id']: r for r in R}
ANCHORS = {a['id']: a for a in AN}


def req(tag):
    return REQ['req-rp-btw-'+tag+'-2026']


def fact(tag, subject):
    return next(f for f in req(tag)['structured']['facts'] if f['subject']['id']==subject)


def rule(tag, key):
    return next(r for r in req(tag)['structured']['rules'] if r['id']=='rp-btw-rule-'+key+'-2026')


def evaluate(ast, values):
    if ast['op']=='fact':
        return values.get(ast['fact_id'], False)
    if ast['op']=='all':
        return all(evaluate(x, values) for x in ast['args'])
    if ast['op']=='any':
        return any(evaluate(x, values) for x in ast['args'])
    if ast['op']=='not':
        return not evaluate(ast['arg'], values)
    raise AssertionError(ast)


class RPBtw2026(unittest.TestCase):
    def test_no_program_code_invented_from_pest_abbreviation(self):
        self.assertEqual(len(M), 1)
        self.assertEqual(M[0]['id'], MID)
        self.assertIsNone(M[0]['code'])
        self.assertEqual(M[0]['code_source_refs'], [])
        self.assertIn('BTW = Bekreuzter Traubenwickler', ANCHORS['a-rp-btw-pest-abbreviations']['quote'])

    def test_annual_payment_uses_matching_row_and_heading(self):
        p = M[0]['payments']
        self.assertEqual(len(p), 1)
        self.assertEqual((p[0]['amount'],p[0]['currency'],p[0]['unit'],p[0]['period']), (80,'EUR','ha','year'))
        self.assertTrue(all(ANCHORS[a]['doc']==PAYDOC and ANCHORS[a]['page']==3 for a in p[0]['source_refs']))
        quoted = ' '.join(ANCHORS[a]['quote'] for a in p[0]['source_refs'])
        self.assertIn('jährliche Förderprämie', quoted)
        self.assertIn('Biotechnische Pflanzenschutzverfahren im Weinbau 80 €/ha', quoted)
        self.assertNotIn('Apfelwickler', quoted)
        self.assertEqual(fact('annual-payment','annual-payment-80')['unit'], 'EUR/ha/year')

    def test_two_hectares_need_contiguous_vineyard_not_just_total_area(self):
        r = rule('eligible-vineyard','eligible-vineyard-all')
        expr = {'op':'all','args':r['args']}
        valid = {f['id']:True for f in req('eligible-vineyard')['structured']['facts']}
        self.assertTrue(evaluate(expr,valid))
        valid[fact('eligible-vineyard','contiguous-area')['id']] = False
        self.assertFalse(evaluate(expr,valid))
        f = fact('eligible-vineyard','minimum-area')
        self.assertEqual((f['operator'],f['value'],f['unit']), ('gte',2,'ha'))
        self.assertTrue(f['scope']['not_field_minimum'])
        self.assertIn('Anwendergemeinschaft', f['scope']['entity'])

    def test_regional_exception_requires_each_premise(self):
        gate = rule('procedure-and-exceptions','regional-insecticide-gate')['condition']
        required = {n['fact_id']:True for n in gate['args']}
        self.assertEqual(len(required), 3)
        self.assertTrue(evaluate(gate, required))
        for fid in required:
            missing = dict(required, **{fid:False})
            self.assertFalse(evaluate(gate,missing), fid)
        self.assertFalse(evaluate(gate,{}))
        approval = fact('procedure-and-exceptions','regional-approval')
        self.assertIn('Genehmigung', approval['subject']['label'])
        self.assertIn('ein bloßer Antrag genügt nicht', approval['scope']['interpretation'])
        permission = fact('procedure-and-exceptions','regional-insecticide-exception')
        self.assertEqual((permission['operator'],permission['modality']), ('permitted','permission'))
        self.assertEqual(permission['scope']['area'], 'Befallsfläche')
        regional = fact('procedure-and-exceptions','regional-threshold')
        self.assertNotIn('value', regional)

    def test_previous_year_exception_has_five_independent_gates(self):
        gate = rule('procedure-and-exceptions','previous-insecticide-gate')['condition']
        required = {n['fact_id']:True for n in gate['args']}
        self.assertEqual(len(required), 5)
        self.assertTrue(evaluate(gate,required))
        for fid in required:
            self.assertFalse(evaluate(gate,dict(required,**{fid:False})), fid)
        self.assertEqual(fact('procedure-and-exceptions','previous-first-generation')['value'], '1. Generation')
        self.assertIn('Pheromon-Verwirrungsmethode',fact('procedure-and-exceptions','previous-pheromone-method')['subject']['label'])

    def test_exact_five_percent_is_not_silently_accepted(self):
        f = fact('procedure-and-exceptions','previous-infestation-percent')
        self.assertEqual((f['operator'],f['value'],f['unit']), ('gt',5,'percent'))
        self.assertFalse(5 > f['value'])
        self.assertTrue(5.1 > f['value'])
        self.assertEqual(f['temporal']['year_offset'], -1)
        self.assertIn('zusammen',f['scope']['organism'])
        self.assertIn('über 5 %',f['evidence']['quote'])
        self.assertIn('von 100 Trauben weisen 5',f['evidence']['quote'])
        issue = next(i for i in OC if i['id']=='rp-btw-open-previous-infestation-boundary')
        self.assertIn('Keine automatische Freigabe bei exakt 5 %',issue['resolution'])

    def test_exceptions_bind_restriction_without_blanket_permission(self):
        f = fact('procedure-and-exceptions','listed-pheromone-procedure')
        self.assertEqual(f['exception_status'],'documented')
        self.assertEqual(len(f['exceptions']),2)
        for ex in f['exceptions']:
            self.assertTrue(ex['conditional'])
            self.assertEqual(ex['applies_to'],[f['subject']['id']])
            self.assertEqual(ex['concept'],{'role':'action','id':'apply_pesticides'})
            self.assertTrue(ex['condition_fact_ids'])
            self.assertTrue(ex['rule_ids'])
        rr = rule('procedure-and-exceptions','listed-procedure-exceptions')
        self.assertEqual(rr['kind'],'unless')
        self.assertEqual(rr['body']['fact_id'],f['id'])
        self.assertFalse(evaluate(rr['exception'],{}))

    def test_instructions_are_alternatives_and_products_a_dated_list(self):
        rr = rule('procedure-and-exceptions','instructions-alternative')
        expr = {'op':'any','args':rr['args']}
        a,b = [n['fact_id'] for n in rr['args']]
        self.assertTrue(evaluate(expr,{a:True,b:False}))
        self.assertTrue(evaluate(expr,{a:False,b:True}))
        self.assertFalse(evaluate(expr,{}))
        f = fact('procedure-and-exceptions','pheromone-product-list')
        self.assertEqual(f['operator'],'in')
        self.assertEqual(len(f['value']),5)
        self.assertIn('RAK 1 + 2 M (024170-00)',f['value'])
        self.assertIn('BIOOtwin L+ (00B378-00)',f['value'])
        self.assertEqual(f['temporal']['reference_period'],'Stand Dezember 2024')
        self.assertIn('keine Aussage über heutige Zulassung',f['scope']['interpretation'])

    def test_empty_dispenser_deadline_is_relative_to_next_application(self):
        f = fact('empty-dispensers','empty-dispensers-remove')
        self.assertEqual(f['temporal']['year_offset'],1)
        self.assertEqual(f['temporal']['relation'],'no_later_than')
        self.assertIn('Ausbringung im Folgejahr',f['temporal']['reference_event'])
        self.assertNotIn('value',f)

    def test_monitoring_units_species_and_generation_scope(self):
        f = fact('weekly-moth-monitoring','weekly-monitoring')
        self.assertEqual((f['value'],f['unit']),(1,'count'))
        self.assertEqual(f['temporal']['period'],{'value':1,'unit':'week'})
        self.assertIn('Falterflugbeginn',fact('weekly-moth-monitoring','first-generation-monitoring-start')['temporal']['start_event'])
        self.assertIn('Falterflugbeginn',fact('weekly-moth-monitoring','second-generation-monitoring-start')['temporal']['start_event'])
        station = fact('control-stations','station-per-30ha')
        self.assertEqual((station['value'],station['unit'],station['scope']['denominator']),(1,'count','30 ha'))
        trap = fact('control-stations','trap-per-species')
        self.assertIn('jeweils Bekreuzter und Einbindiger',trap['scope']['organism'])
        infestation = fact('infestation-monitoring','infestation-per-10ha')
        self.assertEqual((infestation['operator'],infestation['value'],infestation['scope']['denominator']),('gte',1,'10 ha'))
        sample = fact('infestation-monitoring','infestation-sample-50')
        self.assertEqual(sample['value'],50)
        self.assertEqual(sample['scope']['basis'],'Gescheine oder Trauben')
        self.assertIn('nicht 100',sample['scope']['interpretation'])

    def test_form_sample_values_not_converted_to_requirements(self):
        for r in R:
            for f in r['structured']['facts']:
                self.assertNotEqual(f.get('value'),65)
                self.assertNotEqual(f.get('value'),'2023-04-23')
                self.assertNotEqual(f.get('value'),'2023-06-25')
                self.assertFalse(f.get('value')==6 and f.get('unit')=='week')
        self.assertFalse(any(a['page']==5 and a['doc']==DOC for a in AN))

    def test_immediate_records_and_optional_tools_not_confused(self):
        self.assertEqual(fact('record-all-measures','record-all-measures')['temporal']['within'],'unverzüglich')
        self.assertEqual(fact('success-monitoring','monitoring-record-immediately')['temporal']['within'],'unverzüglich')
        for tag, subject in [('publicity-voluntary','publicity-voluntary'),('optional-excel','optional-excel')]:
            f = fact(tag,subject)
            self.assertEqual((f['operator'],f['modality']),('permitted','permission'))

    def test_conservative_classes_no_total_ban_or_livestock(self):
        classes = {a['class_id'] for a in CL}
        self.assertEqual(classes, {'capri:regio_row:VINE','jrc-csp:VINE','jrc:P1X','jrc:P23'})
        self.assertTrue(classes.isdisjoint({'jrc:P213','jrc:P21X','jrc:P11','jrc:P31'}))
        for a in CL:
            self.assertEqual(a['status'],'proposed')
            self.assertEqual(a['context']['review']['human'],'not_reviewed')
        for r in R:
            self.assertFalse(r.get('animals'))
            for f in r['structured']['facts']:
                self.assertFalse(f.get('animal_types'))

    def test_evidence_spans_geometry_and_declared_applicability(self):
        for r in R:
            self.assertEqual(hashlib.sha256(r['text'].encode()).hexdigest(),r['review']['input_sha256'])
            self.assertTrue(any(a['requirement_id']==r['id'] and MID in a['measure_ids'] for a in AP))
            for f in r['structured']['facts']:
                for e in [f['evidence']]+[x['evidence'] for x in f.get('exceptions',[])]:
                    span = e['source_span']
                    self.assertEqual(r['text'][span['start']:span['end']], e['quote'])
                    self.assertLessEqual(set(e['source_refs']),set(r['source_refs']))
                    self.assertTrue(e['source_refs'])
        for a in AN:
            self.assertEqual(len(a['text_runs']),len(a['boxes']))
            self.assertEqual(a['boxes'],[x['box'] for x in a['text_runs']])
            self.assertEqual(a['quote'],' '.join(x['text'] for x in a['text_runs']))
            self.assertTrue(all(b[0]<b[2] and b[1]<b[3] for b in a['boxes']))


if __name__=='__main__':
    unittest.main()
