"""Source-semantic regressions for Saarland Öko, SEPL 4.0 / application year 2026.

Run from tests/ in a complete project checkout, or set DEJAMETT_TEST_ROOT.
These checks cover fragile eligibility, payment and alternative semantics.
They do not calculate a grant entitlement or claim human source approval.
"""
from pathlib import Path
import json
import os
import unittest

ROOT = Path(os.environ.get('DEJAMETT_TEST_ROOT', Path(__file__).resolve().parents[1]))
MID = 'sl-2023-oeko-2026'


def read(path):
    return json.loads((ROOT/'data'/path).read_text(encoding='utf-8'))


def evaluate(node, true_facts):
    if node['op'] == 'fact':
        return node['fact_id'] in true_facts
    if node['op'] == 'all':
        return all(evaluate(x, true_facts) for x in node['args'])
    if node['op'] == 'any':
        return any(evaluate(x, true_facts) for x in node['args'])
    if node['op'] == 'not':
        return not evaluate(node['arg'], true_facts)
    raise AssertionError(node)


class SaarlandOeko2026Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.measure = read('measures/'+MID+'.json')
        cls.requirements = {r['id']:r for r in read('requirements.json')}
        cls.own = [r for r in cls.requirements.values() if r['id'].startswith('req-sl-oeko-')]
        cls.facts = {f['id']:f for r in cls.own for f in r['structured']['facts']}
        cls.annotations = {a['id']:a for a in read('annotations.json')}
        cls.payments = {p['id']:p for p in cls.measure['payments']}
        cls.assertions = [a for a in read('classification_assertions.json')['assertions']
                          if a['id'].startswith('cla-sl-oeko-')]
        cls.issues = [x for x in read('classification_review.json')['open_contexts']
                     if x['id'].startswith('open-sl-oeko-')]

    def req(self, slug):
        return self.requirements['req-sl-oeko-'+slug+'-2026']

    def fact(self, slug):
        return self.facts['fact-sl-oeko-'+slug+'-2026']

    def payment(self, slug):
        return self.payments['pay-sl-oeko-'+slug]

    def rule(self, req, slug):
        return next(x for x in self.req(req)['structured']['rules']
                    if x['id']=='rule-sl-oeko-'+slug+'-2026')

    def test_one_real_programme_and_original_sepl_code(self):
        same = [read('measures/'+p.name) for p in (ROOT/'data/measures').glob('sl-2023-oeko-*.json')]
        self.assertEqual([x['id'] for x in same], [MID])
        self.assertEqual(self.measure['code'], '426')
        self.assertEqual(self.measure['program'], 'SEPL Saarland 2023–2027')
        refs = self.measure['code_source_refs']
        self.assertTrue(any('426' in self.annotations[x]['quote'] and self.annotations[x]['page']==140
                            for x in refs))
        self.assertEqual(self.measure['extraction_status'], 'partial')

    def test_intro_rates_stop_after_two_years_and_follow_maintenance_in_years_three_to_five(self):
        pairs = {'arable':(400,240), 'grass':(400,190), 'horticulture':(485,485), 'permanent':(1500,987)}
        for crop,(intro,keep) in pairs.items():
            p1,p2 = self.payment('intro-'+crop),self.payment('keep-'+crop)
            self.assertEqual((p1['amount'],p2['amount']), (intro,keep))
            self.assertIn('1–2',p1['label'])
            self.assertIn('ab Jahr 3',p2['label'])
            self.assertEqual((p1['unit'],p1['period']), ('ha','year'))
        stage = self.fact('einfuehrung-ab-jahr3')
        self.assertEqual(stage['modality'],'consequence')
        self.assertIn('3 – 5',stage['evidence']['quote'])
        self.assertIn('4.2.6.5.2.2',stage['value'])

    def test_transaction_cost_cap_is_not_an_additional_flat_grant(self):
        rate,cap = self.payment('transaction'),self.payment('transaction-cap')
        self.assertEqual((rate['amount'],rate['unit'],rate['kind']), (40,'ha','addon'))
        self.assertEqual((cap['amount'],cap['unit'],cap['kind']), (600,'operation','cap'))
        self.assertIn('kein zusätzlicher',cap['conditions'])
        self.assertEqual(self.fact('transaktion-hoechstbetrag')['unit'],'EUR/year')

    def test_application_cohorts_and_training_windows_remain_distinct(self):
        self.assertEqual(self.fact('neueinstieg-antrag2026')['value'],'2026-05-15')
        self.assertIn('2027–31.12.2031',self.fact('neueinstieg-dauer')['scope']['timing'])
        self.assertEqual(self.fact('auszahlung2026-frist')['value'],'2026-05-15')
        self.assertIn('Bestehende',self.fact('auszahlung2026-frist')['scope']['applies_when'])
        intro,keep = self.fact('weiterbildung-neueinsteiger'),self.fact('weiterbildung-beibehalter')
        self.assertEqual((intro['value'],intro['temporal']['within']['value']), (3,3))
        self.assertEqual((keep['value'],keep['temporal']['within']['value']), (4,5))
        self.assertTrue(intro['conditional'] and keep['conditional'])
        self.assertIn('verstrichen',' '.join(self.measure['quality_notes']))

    def test_dgl_stocking_is_conditional_and_uses_dgl_not_total_farm_area(self):
        share,stock = self.fact('gruenlandanteil-schwelle'),self.fact('mindestbesatz-dgl')
        self.assertEqual((share['operator'],share['value']), ('gt',50))
        self.assertEqual((stock['operator'],stock['value'],stock['unit']), ('gte',.3,'rgv/ha'))
        self.assertEqual(stock['scope']['denominator'],'Dauergrünlandfläche')
        self.assertEqual(stock['subject']['normalized']['aggregation'],'mean')
        rule = self.rule('gruenland-viehbesatz','gruenlandbedingter-besatz')
        self.assertFalse(evaluate(rule['condition'],set()))
        self.assertTrue(evaluate(rule['condition'],{share['id']}))
        self.assertEqual(rule['then']['fact_id'],stock['id'])

    def test_selection_animal_alternatives_are_not_universal_holding_obligations(self):
        rule = self.rule('auswahl-tierisch','auswahl-tierisch-alternative')
        av10,av5 = self.fact('auswahl-tiere10'),self.fact('auswahl-tiere5')
        self.assertTrue(evaluate(rule['condition'],{av10['id']}))
        self.assertTrue(evaluate(rule['condition'],{av5['id']}))
        self.assertFalse(evaluate(rule['condition'],set()))
        for fact in [av10,av5,self.fact('auswahl-milch10'),self.fact('auswahl-gefluegel1'),self.fact('auswahl-schweine10')]:
            self.assertEqual(fact['modality'],'condition')
            self.assertTrue(fact['conditional'])
        extra = self.rule('auswahl-gefluegel-schweine','auswahl-gefluegel-oder-schwein')
        self.assertTrue(evaluate(extra['condition'],{self.fact('auswahl-gefluegel1')['id']}))
        self.assertTrue(evaluate(extra['condition'],{self.fact('auswahl-schweine10')['id']}))
        self.assertEqual(self.fact('auswahl-gefluegel-schwein-punkt')['value'],1)
        self.assertEqual(self.fact('auswahl-mindestpunkte')['value'],5)
        self.assertIn('keine Förderzusage',self.fact('auswahl-rangfolge-budget')['scope']['interpretation'])
        for assertion in self.assertions:
            if assertion['scheme']=='eurostat_animals':
                self.assertEqual(assertion['context']['role'],'calculation')
                self.assertEqual(assertion['context']['position'],'condition')
                self.assertEqual(assertion['context']['applicability'],'conditional')

    def test_plant_selection_uses_nested_shares_and_two_required_conditions(self):
        rule = self.rule('auswahl-pflanzlich','auswahl-pflanzlich-kumulativ')
        p1,p2 = self.fact('auswahl-acker-sonderkulturanteil'),self.fact('auswahl-marktfruchtanteil')
        self.assertFalse(evaluate(rule['condition'],{p1['id']}))
        self.assertFalse(evaluate(rule['condition'],{p2['id']}))
        self.assertTrue(evaluate(rule['condition'],{p1['id'],p2['id']}))
        self.assertIn('nicht nochmals gesamte LF',p2['scope']['denominator'])
        self.assertEqual(self.fact('auswahl-obstkultur-dichte')['operator'],'gt')
        self.assertIn('keine StOb',self.fact('auswahl-obstkultur-dichte')['scope']['rule_scope'])

    def test_area_movement_keeps_minimum_durations_and_exact_ten_percent_ambiguity(self):
        self.assertEqual(self.fact('zugang-mindestumstellung-acker-dgl')['value'],2)
        self.assertEqual(self.fact('zugang-mindestumstellung-dauerkultur')['value'],3)
        old,new = self.fact('zugang-bis10'),self.fact('zugang-ab10-neuantrag')
        self.assertEqual((old['operator'],new['operator'],old['value'],new['value']), ('lte','gte',10,10))
        self.assertTrue(old['scope']['unresolved'] and new['scope']['unresolved'])
        self.assertTrue(any(x['id']=='open-sl-oeko-zehnprozentgrenze' for x in self.issues))
        for years,amount in [(1,75),(2,50),(3,25),(4,0)]:
            fact = self.fact('rueckforderung-'+str(years))
            self.assertEqual(fact['value'],amount)
            self.assertTrue(fact['conditional'])
            self.assertIn('nicht vorhersehbare',fact['scope']['applies_when'].lower())

    def test_or1_has_zero_payment_but_organic_obligation_survives(self):
        self.assertEqual(self.payment('or1-zero')['amount'],0)
        self.assertEqual(self.payment('or1-zero')['kind'],'variant')
        fact = self.fact('oer1-weiter-oekopflichten')
        self.assertEqual((fact['operator'],fact['modality']), ('required','obligation'))
        self.assertTrue(fact['conditional'])
        self.assertEqual(self.payment('intro-grass-or4')['amount'],350)
        self.assertEqual(self.payment('intro-grass-or4-n2k')['amount'],368.75)
        self.assertEqual(self.payment('keep-grass-or4-n2k')['amount'],165.54)
        self.assertIn('nicht aus Einzelabzügen',self.payment('keep-grass-or4-n2k')['conditions'])

    def test_nonorganic_seed_requires_both_unavailability_and_ministry_approval(self):
        rule = self.rule('saatgut-ausnahme','saatgut-genehmigungsfall')
        missing,approval = self.fact('saatgut-nicht-verfuegbar'),self.fact('saatgut-zustimmung')
        self.assertFalse(evaluate(rule['condition'],{missing['id']}))
        self.assertFalse(evaluate(rule['condition'],{approval['id']}))
        self.assertTrue(evaluate(rule['condition'],{missing['id'],approval['id']}))
        self.assertEqual(self.fact('akul-mblueh-ohne-oekosaat-null')['value'],0)
        self.assertEqual(self.fact('saatgut-ausnahme-erlaubnis')['operator'],'permitted')

    def test_source_conflict_and_human_review_limits_remain_visible(self):
        issue = next(x for x in self.issues if x['id']=='open-sl-oeko-auswahl-wildtierarten')
        self.assertEqual(issue['status'],'edition_scope_open')
        self.assertIn('Dam-',issue['secured'])
        self.assertIn('Merkblatt 2026',issue['secured'])
        animal_ids = {a['class_id'] for a in self.assertions if a['scheme']=='eurostat_animals'}
        self.assertEqual(animal_ids,{'eurostat:animals:A2300F','eurostat:animals:A5000','eurostat:animals:A3000'})
        for assertion in self.assertions:
            self.assertEqual(assertion['status'],'proposed')
            self.assertEqual(assertion['context']['review']['human'],'not_reviewed')
        for ann in self.annotations.values():
            if ann['id'].startswith('a-sl-oeko-visual-'):
                self.assertEqual(ann['locator_status'],'visual_transcription')
                self.assertNotIn('text_runs',ann)


if __name__ == '__main__':
    unittest.main()
