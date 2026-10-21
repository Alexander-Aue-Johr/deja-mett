"""Source-specific semantic regressions for Saarland EBDG/StOb 2026.

Usable both beside the authoring fragment and after copying into project/tests.
Expected outcomes come from the cited source clauses and their important exclusions.
This is not an executable grant-eligibility or sanction calculator.
"""
from pathlib import Path
import json
import sys
import unittest

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
EB = 'sl-2023-ebdg-2026'
ST = 'sl-2023-stob-2026'
OE = 'sl-2023-oeko-2026'


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


if (PROJECT/'data/requirements.json').exists():
    rows = {
        'measures': [read(PROJECT/'data/measures'/f'{mid}.json') for mid in [EB, ST]],
        'requirements': read(PROJECT/'data/requirements.json'),
        'annotations': read(PROJECT/'data/annotations.json'),
        'assertions': read(PROJECT/'data/classification_assertions.json')['assertions'],
        'assignments': read(PROJECT/'data/requirement_applicability.json')['assignments'],
        'relations': read(PROJECT/'data/relations.json'),
        'open_contexts': read(PROJECT/'data/classification_review.json')['open_contexts'],
    }
else:
    rows = read(HERE/'fragment.json')

MEASURES = {m['id']:m for m in rows['measures']}
REQS = {r['id']:r for r in rows['requirements']}
ANNS = {a['id']:a for a in rows['annotations']}
FACTS = {f['id']:(r,f) for r in rows['requirements'] for f in r.get('structured',{}).get('facts',[])}
ASSERTIONS = [a for a in rows['assertions'] if a['id'].startswith('cla-sl-') and set(a['measure_ids']).intersection({EB,ST})]
RELATION_IDS = {'rel-sl-ebdg-stob','rel-sl-ebdg-oeko','rel-sl-stob-oeko','rel-sl-ebdg-natura-ausschluss'} | {f'rel-sl-{name}-oer{num}' for name in ['ebdg','stob','oeko'] for num in [4,5,7]}
RELATIONS = [r for r in rows['relations'] if r['id'] in RELATION_IDS]
ISSUES = {x['id']:x for x in rows['open_contexts']}


def fact(slug):
    return FACTS['fact-sl-'+slug+'-2026'][1]


def req(slug):
    return REQS['req-sl-'+slug+'-2026']


def rule(slug, rid):
    return next(x for x in req(slug)['structured']['rules'] if x['id']=='rule-sl-'+rid+'-2026')


def factids(ast):
    if ast.get('op')=='fact':
        return {ast['fact_id']}
    if ast.get('op')=='not':
        return factids(ast['arg'])
    return set().union(*(factids(x) for x in ast.get('args',[])))


class SaarlandEbdgStob2026(unittest.TestCase):
    def test_two_programmes_with_official_codes_not_six_module_measures(self):
        self.assertEqual(MEASURES[EB]['code'],'425')
        self.assertEqual(MEASURES[ST]['code'],'424')
        for mid, code in [(EB,'425'),(ST,'424')]:
            measure=MEASURES[mid]
            self.assertEqual(measure['program'],'SEPL Saarland 2023–2027')
            self.assertEqual(measure['extraction_status'],'partial')
            self.assertTrue(any(code in ANNS[x]['quote'] and 'SEPL-Code' in ANNS[x]['quote'] for x in measure['code_source_refs']))
        if HERE.name!='tests':
            self.assertEqual(set(MEASURES),{EB,ST})

    def test_2026_cohort_is_three_years_not_inherited_five(self):
        for prefix in ['ebdg','stob']:
            self.assertEqual(fact(prefix+'-kohorte-dauer')['value'],3)
            self.assertEqual(fact(prefix+'-kohorte-beginn')['value'],'2026-01-01')
            self.assertEqual(fact(prefix+'-kohorte-ende')['value'],'2028-12-31')
        self.assertIn('mindestens drei Jahre',req('stob-kohorte-2026')['text'])
        self.assertIn('mindestens drei Jahre',req('ebdg-kohorte-2026')['text'])

    def test_ground_variant_two_uses_july_not_june(self):
        first=fact('ebdg-basis-1-ruhefenster'); second=fact('ebdg-basis-2-ruhefenster')
        self.assertEqual((first['value'],first['max_value']),('04-01','06-14'))
        self.assertEqual((second['value'],second['max_value']),('04-01','07-14'))
        self.assertEqual(fact('ebdg-basis-1-mahdstart')['value'],'06-15')
        self.assertEqual(fact('ebdg-basis-2-mahdstart')['value'],'07-15')
        self.assertEqual(fact('ebdg-basis-2-mahdstart')['modality'],'permission')
        issue=ISSUES['open-sl-ebdg-basis-ii-juni-juli']
        self.assertTrue(any(ANNS[x]['doc']=='doc-sl-ebdg-2026' for x in issue['source_refs']))
        self.assertTrue(any(ANNS[x]['doc']=='doc-sl-sepl-2023-2027-v4' for x in issue['source_refs']))

    def test_damage_repair_is_authorised_exception_until_april_thirteen(self):
        for ix in [1,2]:
            self.assertEqual(fact(f'ebdg-basis-{ix}-schadensfrist')['value'],'04-13')
            ex=fact(f'ebdg-basis-{ix}-pflegeverzicht')['exceptions']
            self.assertEqual(len(ex),1)
            self.assertIn(fact(f'ebdg-basis-{ix}-schadenserlaubnis')['id'],ex[0]['condition_fact_ids'])
            rr=rule(f'ebdg-grundfoerderung-{ix}',f'ebdg-basis-{ix}-schadensausnahme')
            self.assertEqual(rr['implication'],'necessary_condition')
            self.assertIn(fact(f'ebdg-basis-{ix}-schadenstatbestand')['id'],factids(rr['then']))
            self.assertIn(fact(f'ebdg-basis-{ix}-schadensfrist')['id'],factids(rr['then']))
            linked=rule(f'ebdg-grundfoerderung-{ix}',f'ebdg-basis-{ix}-pflegeausnahme')
            self.assertEqual(ex[0]['rule_ids'],[linked['id']])
            self.assertEqual(linked['kind'],'unless')
            self.assertEqual(factids(linked['body']),{fact(f'ebdg-basis-{ix}-pflegeverzicht')['id']})
            self.assertEqual(linked['exception']['op'],'all')
            self.assertEqual(factids(linked['exception']),{
                fact(f'ebdg-basis-{ix}-schadenstatbestand')['id'],
                fact(f'ebdg-basis-{ix}-schadenserlaubnis')['id'],
                fact(f'ebdg-basis-{ix}-schadensfrist')['id']})
            self.assertEqual(set(ex[0]['condition_fact_ids']),factids(linked['exception']))
            self.assertIn('konkret erlaubte punktuelle',ex[0]['label'])
            self.assertFalse(fact(f'ebdg-basis-{ix}-stickstoffverzicht').get('exceptions'))
            self.assertFalse(fact(f'ebdg-basis-{ix}-besatz').get('exceptions'))
        self.assertFalse(fact('ebdg-pflanzenschutzverzicht').get('exceptions'))
        self.assertIn('14.04.',req('ebdg-frl-schadensfrist')['text'])
        self.assertIn('13.04.',req('ebdg-frl-schadensfrist')['text'])

    def test_25_percent_is_agricultural_area_with_takeover_exception(self):
        cap=fact('ebdg-flaechenanteil-max')
        self.assertEqual(cap['value'],25)
        self.assertIn('Gesamte landwirtschaftliche Fläche',cap['scope']['denominator'])
        self.assertEqual(cap['exception_status'],'documented')
        self.assertIn('anderen Betriebs',cap['exceptions'][0]['label'])
        self.assertIn(fact('ebdg-uebernahme-fremder-verpflichtungen')['id'],cap['exceptions'][0]['condition_fact_ids'])
        self.assertEqual(fact('ebdg-mindestflaeche')['value'],.1)
        self.assertEqual(fact('ebdg-mindestflaeche')['unit'],'ha')

    def test_past_grassland_history_does_not_create_future_plough_class(self):
        history=fact('ebdg-fuenfjahresvorgeschichte')
        self.assertEqual(history['modality'],'condition')
        self.assertEqual(history['value'],5)
        self.assertIn('Rückblickende',history['scope']['timing'])
        self.assertFalse(any(a['class_id'] in ['jrc:G25','jrc:G26'] for a in ASSERTIONS if EB in a['measure_ids']))

    def test_stocking_denominator_is_actual_pasture_not_holding_average(self):
        for ix in [1,2]:
            stock=fact(f'ebdg-basis-{ix}-besatz')
            self.assertEqual((stock['operator'],stock['value'],stock['unit']),('lte',1.4,'rgv/ha'))
            self.assertIn('Tatsächliche',stock['scope']['denominator'])
            self.assertIn('nicht geförderter',stock['scope']['denominator'])
            self.assertNotEqual(stock['subject']['normalized'].get('aggregation'),'mean')
        self.assertIn('täglicher',fact('ebdg-weidetagebuch')['subject']['label'])
        self.assertFalse(any(a['scheme']=='eurostat_animals' for a in ASSERTIONS))

    def test_annual_use_is_mowing_or_grazing_not_both(self):
        rr=rule('ebdg-jaehrliche-nutzungsalternativen','ebdg-mahd-oder-beweidung')
        self.assertEqual(rr['kind'],'any')
        self.assertEqual({x['fact_id'] for x in rr['args']},{fact('ebdg-nutzung-mahd')['id'],fact('ebdg-nutzung-beweidung')['id']})
        self.assertEqual(fact('ebdg-jaehrliche-nutzung')['value'],1)
        for cid in ['jrc:G21','jrc:G11']:
            a=next(a for a in ASSERTIONS if a['class_id']==cid and EB in a['measure_ids'])
            self.assertEqual(a['context']['position'],'alternative')
            self.assertTrue(any(x['alternative'] for x in a['rule_context']))
        self.assertTrue(fact('ebdg-modul-ii-schnittgut')['conditional'])
        self.assertIn('Zusatzmodul II',fact('ebdg-modul-ii-schnittgut')['scope']['applies_when'])

    def test_modules_are_exclusive_and_no_blanket_organic_fertiliser_ban(self):
        rr=rule('ebdg-zusatzmodule','ebdg-module-nicht-kumulieren')
        self.assertEqual(rr['body']['op'],'not')
        self.assertEqual(rr['body']['arg']['op'],'all')
        self.assertIn('flüssiger',fact('ebdg-modul-i-fluessigduenger')['subject']['label'])
        self.assertIn('Beweidung',fact('ebdg-modul-ii-duengung')['scope']['interpretation'])
        forbidden={'jrc:F11X','jrc:F113'}
        self.assertFalse(any(a['class_id'] in forbidden for a in ASSERTIONS if EB in a['measure_ids']))

    def test_exact_payment_variants_and_preserved_conflict(self):
        pay={p['id']:p for p in MEASURES[EB]['payments']}
        self.assertEqual(len(pay),22)
        expected={'pay-sl-ebdg-standard-base-i':200,'pay-sl-ebdg-standard-base-ii':291,
                  'pay-sl-ebdg-standard-mod-i':49,'pay-sl-ebdg-standard-mod-ii':91,
                  'pay-sl-ebdg-or4-mod-i-base-i':22.63,'pay-sl-ebdg-or4-mod-i-base-ii':16.57,
                  'pay-sl-ebdg-or4-mod-ii-base-i':35.96,'pay-sl-ebdg-or4-mod-ii-base-ii':27.39,
                  'pay-sl-ebdg-or4-oeko-intro-mod-ii':33.04}
        for key,value in expected.items():self.assertEqual(pay[key]['amount'],value)
        self.assertFalse(any(p['amount']==32.35 for p in pay.values()))
        self.assertIn('32,35',req('ebdg-merkblatt-dreifachpraemie')['text'])
        self.assertIn('33,04',req('ebdg-merkblatt-dreifachpraemie')['text'])
        self.assertTrue(all('Keine Addition' in p['conditions'] for p in pay.values()))

    def test_tree_payment_is_not_hectares_or_replanting_subsidy(self):
        pay=MEASURES[ST]['payments']
        self.assertEqual(len(pay),1)
        self.assertEqual((pay[0]['amount'],pay[0]['unit'],pay[0]['period']),(6.5,'tree','year'))
        self.assertEqual(fact('stob-mindestzuwendung')['value'],160)
        self.assertEqual(fact('stob-gruppengroesse')['value'],4)
        self.assertEqual(fact('stob-nachbarabstand')['value'],30)
        self.assertEqual(fact('stob-bestandsdichte')['value'],100)

    def test_existing_and_replacement_trunk_heights_are_distinct(self):
        old=fact('stob-bestand-stammhoehe');new=fact('stob-ersatz-stammhoehe')
        self.assertEqual((old['value'],new['value']),(1.4,1.8))
        self.assertFalse(old.get('conditional',False))
        self.assertTrue(new['conditional'])
        self.assertIn('Ersatzpflanzung',new['scope']['applies_when'])
        self.assertIn('Bestehende',old['scope']['applies_to'])

    def test_ten_metre_distance_is_soft_not_hard_eligibility(self):
        x=fact('stob-ersatz-abstand-orientierung')
        self.assertEqual((x['value'],x['unit']),(10,'m'))
        self.assertEqual(x['modality'],'definition')
        self.assertNotEqual(x['operator'],'gte')
        self.assertIn('möglichst',x['evidence']['quote'])
        self.assertIn('kein',x['scope']['interpretation'].lower())

    def test_dead_rooted_trees_may_remain_but_unstable_dead_trees_must_be_replaced(self):
        dead=fact('stob-tot-weiterfoerderung')
        self.assertEqual(dead['modality'],'permission')
        self.assertIn('im Verpflichtungszeitraum abgestorben',dead['scope']['applies_when'])
        self.assertIn('ausreichend verwurzelt',dead['scope']['applies_when'])
        self.assertIn('Bis zum Ende',dead['scope']['timing'])
        replacement=fact('stob-instabil-ersatzpflicht')
        self.assertEqual(replacement['modality'],'obligation')
        self.assertIn('nicht mehr standsicher',replacement['scope']['applies_when'])
        rr=rule('stob-erhalt-und-abgestorbene-baeume','stob-instabil-ersatz')
        self.assertEqual(rr['condition']['fact_id'],fact('stob-tot-nicht-standsicher')['id'])
        self.assertEqual(rr['then']['fact_id'],replacement['id'])
        self.assertNotIn(dead['id'],factids(rr['condition']))
        ex=fact('stob-entfernungsverbot')['exceptions'][0]
        linked=rule('stob-erhalt-und-abgestorbene-baeume','stob-entfernung-bei-instabilem-ersatz')
        self.assertEqual(ex['rule_ids'],[linked['id']])
        self.assertEqual(linked['kind'],'unless')
        self.assertEqual(factids(linked['body']),{fact('stob-entfernungsverbot')['id']})
        self.assertEqual(factids(linked['exception']),{fact('stob-tot-nicht-standsicher')['id']})
        self.assertEqual(set(ex['condition_fact_ids']),factids(linked['exception']))
        self.assertNotIn(fact('stob-tot-ausreichend-verwurzelt')['id'],factids(linked['exception']))
        self.assertFalse(fact('stob-ersatz-stammhoehe').get('exceptions'))

    def test_source_bound_exception_model_passes_unchanged_product_validator(self):
        product=PROJECT if (PROJECT/'tools/validate_compact_facts.py').exists() else HERE.parents[2]/'project'
        sys.path.insert(0,str(product))
        from tools.validate_compact_facts import validate_compact_facts
        selected=[req('ebdg-grundfoerderung-1'),req('ebdg-grundfoerderung-2'),req('stob-erhalt-und-abgestorbene-baeume')]
        self.assertEqual(validate_compact_facts({'requirements':selected,'annotations':list(ANNS.values())}),[])

    def test_pruning_is_once_in_commitment_with_qualified_person(self):
        x=fact('stob-schnitt-mindestzahl')
        self.assertEqual((x['operator'],x['value'],x['unit']),('gte',1,'cut'))
        self.assertIn('Gesamter Verpflichtungszeitraum',x['temporal']['within'])
        self.assertIn('Qualifikation',fact('stob-schnittqualifikation')['subject']['label'])

    def test_stob_product_bans_are_tree_scoped_not_all_area_total_bans(self):
        p=fact('stob-pflanzenschutz-baeume');n=fact('stob-stickstoff-baeume')
        self.assertEqual(p['subject']['normalized']['object'],'orchard_tree')
        self.assertEqual(p['subject']['normalized']['material'],'chemical_pesticide')
        self.assertEqual(n['subject']['normalized']['object'],'orchard_tree')
        self.assertEqual(n['subject']['normalized']['material'],'mineral_nitrogen_fertiliser')
        stcla=[a for a in ASSERTIONS if ST in a['measure_ids']]
        self.assertFalse(any(a['class_id'] in ['jrc:P21X','jrc:P23','jrc:F11X','jrc:F112'] for a in stcla))
        self.assertTrue(any(a['class_id']=='jrc:P2X' and a['context']['mapping_status']=='qualified' for a in stcla))
        self.assertTrue(any(a['class_id']=='jrc:P21X' for a in ASSERTIONS if EB in a['measure_ids']))

    def test_stob_codes_and_checkbox_states_do_not_conflate_typo_or_no_information(self):
        self.assertIn('452',fact('stob-land-use-code')['value'])
        self.assertNotIn('542',fact('stob-land-use-code')['value'])
        self.assertIn('542',req('stob-fnn-codeabweichung')['text'])
        self.assertIn('niemals bearbeiteten',fact('stob-fnn-ruecknahme-aktiv')['scope']['interpretation'])
        self.assertIn('Keine Information',fact('stob-fnn-unbearbeitet-keine-information')['value'])
        self.assertIn('nicht sendbar',fact('stob-fnn-unbearbeitet-keine-information')['value'])

    def test_grassland_code_values_remain_complete_with_visible_nc_parser_boundary(self):
        product=PROJECT if (PROJECT/'tools/land_use_codes.py').exists() else HERE.parents[2]/'project'
        sys.path.insert(0,str(product))
        from tools.land_use_codes import structured_land_use_codes
        cases=[
            (EB,'ebdg-land-use-code','ebdg-fnn-und-schlagbestand',['451','452','453','454','480']),
            (ST,'stob-land-use-code','stob-unterliegende-flaeche-und-digitalisierung',['451','452','453','454','480','592']),
        ]
        for mid,slug,reqslug,expected in cases:
            codes=fact(slug); requirement=req(reqslug)
            self.assertEqual(codes['value'],expected)
            self.assertEqual((codes['kind'],codes['operator'],codes['modality']),('category','in','condition'))
            self.assertEqual(codes['subject']['normalized']['topic'],'land_use')
            self.assertEqual(codes['subject']['id'],slug)
            self.assertNotEqual(codes['subject']['id'],'land_use_code')
            self.assertEqual(structured_land_use_codes(codes,requirement),([],[]))
            for value in expected:self.assertIn(value,codes['evidence']['quote'])
            span=codes['evidence']['source_span']
            self.assertEqual(codes['evidence']['quote'],requirement['text'][span['start']:span['end']])
            for text in [codes['scope']['interpretation'],requirement['structured']['coverage_note'],
                         requirement['review']['reason'],' '.join(MEASURES[mid]['quality_notes'])]:
                self.assertIn('keine zusätzliche kanonische NC-Normalisierung',text)
                self.assertIn('NC-Filter',text)

    def test_common_context_has_no_transplanted_one_hectare_or_late_penalty_formula(self):
        common=[r for r in REQS.values() if r['id'].startswith('req-sl-common-')]
        self.assertFalse(any(f.get('unit')=='ha' and f.get('value')==1 for r in common for f in r['structured']['facts']))
        self.assertEqual(req('common-direktzahlungsgrenze-abgrenzen')['structured']['facts'],[])
        self.assertEqual(req('common-ga-fristversaeumnis')['structured']['facts'],[])
        self.assertIn('Kalendertag',req('common-ga-fristversaeumnis')['text'])
        self.assertIn('Arbeitstag',req('common-ga-fristversaeumnis')['text'])
        self.assertEqual(fact('common-hoehere-gewalt-anzeige')['unit'],'working_day')
        self.assertEqual(fact('common-hoehere-gewalt-anzeige')['value'],15)

    def test_record_retention_has_distinct_origins(self):
        frl=fact('common-frl-aufbewahrung');ga=fact('common-ga-aufbewahrung')
        self.assertEqual(frl['value'],5);self.assertEqual(ga['value'],6)
        self.assertIn('Nach Ende',frl['scope']['timing'])
        self.assertEqual(ga['scope']['timing'],'Ab Antragstellung')
        self.assertTrue(ga['conditional'])

    def test_matrix_scope_and_special_rates_are_not_blind_sums(self):
        self.assertTrue(RELATIONS)
        self.assertTrue(all(r['scope']=='same_area' for r in RELATIONS))
        self.assertTrue(all(r['combination']['mode']=='not_determined' for r in RELATIONS))
        self.assertTrue(all('total' not in r['combination'] for r in RELATIONS))
        exclusions=[r for r in RELATIONS if r['type']=='incompatible']
        self.assertEqual([r['target_external']['code'] for r in exclusions],['EL-0301'])
        self.assertEqual(fact('common-dreifach-abzuege')['exception_status'],'documented')
        self.assertIn('besonder',fact('common-dreifach-abzuege')['exceptions'][0]['label'].lower())

    def test_organic_programme_receives_only_relevant_shared_assignments(self):
        assignment={a['requirement_id']:a for a in rows['assignments'] if a['requirement_id'].startswith('req-sl-common-')}
        self.assertIn(OE,assignment[req('common-baselines')['id']]['measure_ids'])
        self.assertNotIn(OE,assignment[req('common-frl-alte-laufzeit-und-flaechenerganzung')['id']]['measure_ids'])
        self.assertEqual(assignment[req('common-flaechen-andere-laender')['id']]['measure_ids'],[OE])
        self.assertFalse(any(ANNS[a]['doc']=='doc-sl-sepl-2023-2027-v4' and 84<=ANNS[a]['page']<=104 for r in REQS.values() if r['id'].startswith('req-sl-common-') for a in r['source_refs']))

    def test_new_assertions_remain_proposals_and_evidence_is_exact(self):
        for a in ASSERTIONS:
            self.assertEqual(a['status'],'proposed')
            self.assertEqual(a['context']['review']['human'],'not_reviewed')
            self.assertTrue(a['source_refs'])
        for r in REQS.values():
            if not r['id'].startswith('req-sl-') or r['id'].startswith('req-sl-oeko-'):
                continue
            for f in r['structured']['facts']:
                ev=f['evidence'];sp=ev['source_span']
                self.assertEqual(r['text'][sp['start']:sp['end']],ev['quote'])
                self.assertTrue(all(x in ANNS for x in ev['source_refs']))

    def test_visual_transcriptions_do_not_fabricate_pdf_text_runs(self):
        visual=[a for a in ANNS.values() if a['id'].startswith('a-sl-visual-')]
        self.assertGreaterEqual(len(visual),14)
        for a in visual:
            self.assertEqual(a['locator_status'],'visual_transcription')
            self.assertNotIn('text_runs',a)
            self.assertTrue(a['audit']['image_numbers'])
            self.assertTrue(a['boxes'])
        visualids={x['id'] for x in visual}
        for r in REQS.values():
            if visualids.intersection(r['source_refs']):
                self.assertIn('visuell',r['source_fidelity']['reason'])
                self.assertNotEqual(r['source_fidelity']['reason'],'Unveränderte PDF-Textspannen, nur Leerzeichen und Zeilenumbrüche normalisiert.')


if __name__=='__main__':
    unittest.main()
