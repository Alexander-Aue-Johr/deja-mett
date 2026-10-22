"""Historical AGZ source regressions, guideline22.12.2007, physical pp.24–25/43–51.

Protects fiscal-culture scope, conditional rates, local exemptions and the
geographical table's column/page continuations. No individual funding decision.
"""
import hashlib
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
DOC = 'doc-he-hiap-agz-2007-fassung-2007'
MID = 'he-2007-agz-2007'
PREFIX = 'req-he-agz07-'


def load(name):
    return json.loads((ROOT/'data'/name).read_text(encoding='utf-8'))


def evaluate(node, truth):
    if node['op'] == 'fact':
        return truth.get(node['fact_id'],False)
    if node['op'] == 'not':
        return not evaluate(node['arg'],truth)
    return (all if node['op'] == 'all' else any)(evaluate(a,truth) for a in node['args'])


class HessenAGZ2007(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.measure=load(f'measures/{MID}.json')
        cls.requirements={r['id']:r for r in load('requirements.json')}
        cls.annotations={a['id']:a for a in load('annotations.json')}
        cls.assignments={a['requirement_id']:a for a in load('requirement_applicability.json')['assignments']}
        cls.assertions=load('classification_assertions.json')['assertions']

    def req(self,suffix):
        return self.requirements[PREFIX+suffix]

    def fact(self,req,slug):
        return next(f for f in self.req(req)['structured']['facts'] if f['id'].endswith('-'+slug))

    def test_original_historical_source_and_identity(self):
        doc=next(d for d in load('documents.json') if d['id']==DOC)
        self.assertEqual(doc['page_count'],59)
        self.assertEqual(hashlib.sha256((ROOT/'web'/doc['url']).read_bytes()).hexdigest(),
            'a14e6e5886adb6c4d05b541097728d35fac3412caeff26caafeac7bec02cb000')
        self.assertEqual((self.measure['code'],self.measure['program'],self.measure['region'],self.measure['period_id']),
            ('AGZ','AGZ','HE','p2007'))
        self.assertIn('22.12.2007',self.measure['edition'])
        self.assertIn('2008',self.measure['edition'])
        self.assertNotIn('2026',self.measure['edition'])
        matches=[p for p in (ROOT/'data/measures').glob('he-2007-agz-*.json')]
        self.assertEqual(len(matches),1)

    def test_annual_commitment_is_not_five_year_activity_or_hiaps_calendar_year(self):
        annual=next(f for f in self.requirements['req-he-hiap-2007-common-definition-commitment']['structured']['facts'] if f['id'].endswith('-agz-annual'))
        continued=self.fact('commitments-and-exemptions','five-year-economic-activity')
        year=self.fact('funding-year','funding-economic-year')
        self.assertEqual((annual['value'],annual['unit']), (1,'year'))
        self.assertEqual((continued['operator'],continued['value'],continued['unit']),('gte',5,'year'))
        self.assertIn('erstmalige Zahlung',continued['temporal']['relative_to'])
        self.assertEqual((year['value'],year['max_value']),('07-01','06-30'))
        self.assertTrue(year['temporal']['wraps_year'])

    def test_minimum_used_area_and_mulching_have_different_meanings(self):
        area=self.fact('commitments-and-exemptions','minimum-used-area')
        mulch=self.fact('commitments-and-exemptions','mulching-not-use')
        self.assertEqual((area['operator'],area['value'],area['unit']),('gte',3,'ha'))
        self.assertEqual(mulch['modality'],'definition')
        self.assertFalse(mulch['value'])
        self.assertIn('kein generelles Mulchverbot',mulch['scope']['interpretation'])

    def test_public_share_exception_is_local(self):
        share=self.fact('applicants-public-share','public-capital-share')
        self.assertEqual((share['operator'],share['value'],share['unit']),('lt',25,'percent'))
        rule=self.req('applicants-public-share')['structured']['rules'][0]
        community=self.fact('applicants-public-share','grazing-community')
        self.assertEqual((rule['kind'],rule['body']['fact_id']),('unless',share['id']))
        self.assertEqual(rule['exception']['fact_id'],community['id'])
        self.assertIn('Weidegemeinschaften',community['evidence']['quote'])
        self.assertNotIn('animal_types',community)
        minimum=self.fact('commitments-and-exemptions','minimum-used-area')
        self.assertNotIn(minimum['id'],json.dumps(rule))

    def test_cessation_requires_three_years_and_final_exit_and_no_successor(self):
        req=self.req('commitments-and-exemptions')
        rule=next(r for r in req['structured']['rules'] if r['kind']=='unless')
        ids=[self.fact('commitments-and-exemptions',slug)['id'] for slug in
             ['cessation-after-three-years','final-exit','no-successor']]
        for missing in ids:
            self.assertFalse(evaluate(rule['exception'],{fid:fid!=missing for fid in ids}))
        self.assertTrue(evaluate(rule['exception'],dict.fromkeys(ids,True)))
        self.assertEqual(len(rule['body']['args']),3)
        for key in ['whole-holding-cross-compliance','minimum-used-area','five-year-economic-activity']:
            f=self.fact('commitments-and-exemptions',key)
            self.assertIn({'op':'fact','fact_id':f['id']},rule['body']['args'])
            self.assertTrue(f['conditional'])

    def test_partial_recovery_waiver_is_discretionary_and_never_a_blanket_exemption(self):
        repay=self.fact('transfers-and-repayment','repayment-obligation')
        ex=repay['exceptions'][0]
        self.assertEqual(ex['concept'],{'role':'action','id':'waive_recovery'})
        self.assertEqual(ex['applies_to'],[repay['subject']['id']])
        self.assertIn('übrige Rückerstattung bleibt',ex['qualifier'])
        allowed=self.fact('transfers-and-repayment','partial-waiver')
        self.assertEqual((allowed['modality'],allowed['operator']),('permission','permitted'))
        rule=next(r for r in self.req('transfers-and-repayment')['structured']['rules'] if r['id'].endswith('-discretionary-partial-waiver'))
        self.assertEqual(rule['condition']['op'],'all')
        self.assertEqual(rule['then']['fact_id'],allowed['id'])

    def test_force_majeure_deadline_starts_at_capacity_and_uses_workdays(self):
        f=self.fact('commitments-and-exemptions','force-majeure-report')
        self.assertEqual((f['operator'],f['value'],f['unit']),('lte',10,'workday'))
        self.assertIn('Handlungsfähigkeit',f['temporal']['relative_to'])
        self.assertEqual(f['temporal']['direction'],'after')
        self.assertIn('schriftlich',f['scope']['form'])

    def test_rates_are_conditional_ranges_and_caps_not_fixed_annual_lvz_rates(self):
        p={p['id'].removeprefix('pay-he-agz07-'):p for p in self.measure['payments']}
        self.assertEqual((p['grassland']['amount'],p['grassland']['amount_max']), (25,146))
        self.assertEqual((p['arable']['amount'],p['arable']['amount_max']), (25,73))
        self.assertIn('146/2',p['arable']['conditions'])
        self.assertIn('kein gedruckter',p['arable']['conditions'])
        self.assertIsNone(p['grassland-lvz-ge25-cap']['amount'])
        self.assertEqual(p['grassland-lvz-ge25-cap']['amount_max'],50)
        low=self.fact('grassland-payment','lvz-highest-rate-only-below')
        high=self.fact('grassland-payment','lvz-lower-ceiling-from')
        self.assertEqual((low['operator'],low['value'],low['unit']),('lt',16,'lvz'))
        self.assertEqual((high['operator'],high['value'],high['unit']),('gte',25,'lvz'))
        self.assertIn('jährlich',self.req('lvz-assessment-and-annual-rate')['text'])
        self.assertIn('Haushaltsmittel',self.req('lvz-assessment-and-annual-rate')['text'])
        self.assertEqual([p[k]['amount_max'] for k in ['entrepreneur-cap','cooperation-cap','cooperation-all-members-cap']],
            [9000,16000,36000])
        self.assertTrue(all(p[k]['kind']=='cap' for k in ['entrepreneur-cap','cooperation-cap','cooperation-all-members-cap']))

    def test_culture_code_conflict_is_preserved_and_group_is_not_blanket_grassland(self):
        arable=self.fact('culture-groups','arable-codes')
        grass=self.fact('culture-groups','grassland-codes')
        self.assertIn('770',arable['value'])
        self.assertIn('812',grass['value'])
        self.assertIn('kein X',arable['scope']['interpretation'])
        self.assertIn('nicht ausschließlich Dauergrünland',grass['scope']['interpretation'])
        own=[a for a in self.assertions if a['id'].startswith('cla-he-agz07-')]
        self.assertEqual({a['scheme'] for a in own},{'capri','jrc_csp'})
        self.assertTrue(all(a['context']['mapping_status']=='qualified' for a in own))
        self.assertTrue(all(a['context']['review']['human']=='not_reviewed' for a in own))

    def test_complete_lvg_table_is_definitional_and_only_linked_to_agz(self):
        expected={43:172,44:181,45:169,46:186,47:201,48:201,49:190,50:185,51:188}
        total=0
        for page,count in expected.items():
            r=self.req(f'lvz-page-{page}')
            fs=r['structured']['facts'];total+=len(fs)
            self.assertEqual(len(fs),count)
            self.assertEqual(r['structured']['rules'],[])
            self.assertEqual(self.assignments[r['id']]['measure_ids'],[MID])
            self.assertEqual(self.assignments[r['id']]['scope'],'common')
            for f in fs:
                self.assertEqual((f['modality'],f['unit'],f['dimension']),
                    ('definition','lvz','agricultural_comparative_value'))
                self.assertTrue(f['scope']['municipality'])
                self.assertTrue(f['scope']['locality'])
                self.assertEqual({self.annotations[a]['page'] for a in f['evidence']['source_refs']},{page})
                e=f['evidence'];span=e['source_span']
                self.assertEqual(r['text'][span['start']:span['end']],e['quote'])
        self.assertEqual(total,1673)

    def test_column_and_page_continuations_do_not_change_municipality(self):
        for page,name,municipality,value in [
            (44,'Völzberg','Birstein',22.8),
            (48,'Löschenrod','Eichenzell',28.1),
            (51,'Rengershausen','Frankenberg (Eder), St.',12.1),
            (51,'Sachsenhausen','Waldeck, St.',28.1),
            (47,'Bernshausen','Schlitz, St.',25.8),
            (46,'Elbgrund (Mühlbach) (Waldmannshausen)','Elbtal',24.9),
        ]:
            f=next(f for f in self.req(f'lvz-page-{page}')['structured']['facts'] if f['scope']['locality']==name)
            self.assertEqual(f['scope']['municipality'],municipality)
            self.assertEqual(f['value'],value)

    def test_table_and_payment_sources_open_actual_physical_pages(self):
        p=next(p for p in self.measure['payments'] if p['id']=='pay-he-agz07-grassland')
        self.assertEqual({self.annotations[a]['page'] for a in p['source_refs']},{25})
        table=self.req('lvz-page-43')['structured']['facts'][0]
        a=self.annotations[table['evidence']['source_refs'][0]]
        self.assertEqual((a['doc'],a['page'],a['quote']),(DOC,43,'Frauenstein 31,6'))
        self.assertEqual(len(a['boxes']),2)
        self.assertTrue(120<a['boxes'][0][0]<130)
        self.assertTrue(120<a['boxes'][0][1]<135)
        self.assertTrue(205<a['boxes'][1][0]<215)
        self.assertIn('Anlage 9',' '.join(self.measure['quality_notes']))


if __name__=='__main__':
    unittest.main()
