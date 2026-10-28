"""Semantic regressions for the dated TH KULAP first publication of 2023.

Install in project/tests. Reads canonical tables and the retained original PDF;
no scratch fragment, authoring helper, UI, network or optional PDF library is used.
DEJAMETT_TEST_ROOT may point to a different complete project checkout.
"""
from pathlib import Path
import copy
import json
import os
import sys
import unittest

ROOT = Path(os.environ.get('DEJAMETT_TEST_ROOT', Path(__file__).resolve().parents[1]))
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from tools.classification_rules import rule_context, fact_applies
from tools.validate_compact_facts import validate_compact_facts
from tools.validate_classification_assertions import validate_classification_assertions
from tools.relation_contexts import expand_relations

MIDS = {code: 'th-2023-kulap-'+code.lower()+'-2023' for code in ['B','ST','R','U']}
DOC = 'doc-th-kulap-2022-erstfassung-2023'


def read(name):
    return json.loads((ROOT/'data'/name).read_text(encoding='utf-8'))


def facts(data):
    return {f['id']:f for r in data['requirements'] for f in r.get('structured',{}).get('facts',[])}


def evaluate(node, present):
    if node['op']=='fact': return node['fact_id'] in present
    if node['op']=='all': return all(evaluate(n,present) for n in node['args'])
    if node['op']=='any': return any(evaluate(n,present) for n in node['args'])
    if node['op']=='not': return not evaluate(node['arg'],present)
    raise AssertionError('Unknown source-rule expression')


def domain_errors(data):
    """Narrow source-semantic guards, deliberately not a grant eligibility engine."""
    errors=[]
    ff=facts(data)
    rr={r['id']:r for r in data['requirements']}
    mm={m['id']:m for m in data['measures']}
    def f(slug): return ff['fact-th-'+slug+'-2023']
    def r(slug): return rr['req-th-'+slug+'-2023']
    def check(ok,message):
        if not ok: errors.append(message)
    def rule(req,slug): return next(x for x in r(req)['structured']['rules'] if x['id']=='rule-th-'+slug+'-2023')
    for code,mid in MIDS.items():
        m=mm[mid]
        check(m['code']==code and bool(m['code_source_refs']), 'Official catalogue code must be source-bound: '+code)
        check(m['edition'].startswith('Erstveröffentlichung 2023') and '21.12.2022' in m['edition']
              and '14.05.2024 nicht eingearbeitet' in m['edition'], 'Edition must show 2023 and missing 2024 amendment: '+code)
        check(m['extraction_status']=='partial' and 'classifications' not in m, 'Partial status and canonical assertions: '+code)
        check(all(p['period']=='year' and p['unit']=='ha' for p in m['payments']), 'Annual hectare payments: '+code)
        check(len(m['payments'])==(2 if code=='R' else 1), 'No artificial additive or variant payments: '+code)
    check([p['amount'] for p in mm[MIDS['R']]['payments']]==[200,155]
          and mm[MIDS['R']]['payments'][1]['kind']=='alternative', 'R 200/155 are alternatives, not 355 total')
    check({c:mm[mid]['payments'][0]['amount'] for c,mid in MIDS.items()}=={'B':745,'ST':556,'R':200,'U':2297},'First-edition annual rates')
    check(f('verpflichtung-fuenf-jahre')['value']==5 and f('verpflichtung-fuenf-jahre')['unit']=='year','First edition five years, not amended four-year rule')
    for code,minimum in [('b',250),('st',250),('r',250),('u',500)]:
        q=f(code+'-mindestfoerderbetrag')
        check(q['value']==minimum and q['unit']=='EUR' and q['scope']['not_field_minimum'] is True
              and q['scope']['holding']=='Betrieb','Farm aggregate minimum, not parcel area: '+code)
    check((f('foerderobjekt-50m2')['value'],f('foerderobjekt-50m2')['unit'])==(50,'m2'),'Separate 50 m² minimum object size')
    check(f('b-breite')['value']==5 and f('st-breite')['value']==5,'B/ST minimum width is 5 m, not priority width')
    for code in ['b','st']:
        fertilizer=f(code+'-duengeverzicht')['exceptions'][0]
        pesticide=f(code+'-psmverzicht')['exceptions'][0]
        check(not(set(fertilizer['condition_fact_ids'])&set(pesticide['condition_fact_ids']))
              and not(set(fertilizer['rule_ids'])&set(pesticide['rule_ids'])),
              'Approval for one input must not waive both B/ST prohibitions: '+code)
    check((f('st-flaeche-max')['value'],f('st-flaeche-max')['unit'])==(10,'ha'),'ST 10-ha cap')
    check(not any(x.get('unit')=='ha' and x['operator']=='lte' for q in data['requirements'] if q['id'].startswith('req-th-b-')
                  for x in q['structured']['facts']),'No ST/R 10-ha cap copied onto B')
    check(f('b-ansaatfrist')['value']=='04-20' and f('b-ansaatfrist')['temporal']['reference_period']=='erstes Verpflichtungsjahr','B sow by April 20 of first year')
    check(f('b-schroepfschnitt-folgejahre')['modality']=='permission' and f('b-pflegeanteil')['value']==70,'B optional care, maximum 70%, no annual mowing duty')
    check((f('b-pflegefenster')['value'],f('b-pflegefenster')['max_value'])==('07-01','02-28')
          and f('b-pflegefenster')['temporal']['wraps_year'],'B winter-spanning care window')
    check(f('b-rebhuhn-pflegestart')['value']=='08-15' and f('b-rebhuhn-pflegestart').get('conditional'),'B Rebhuhn condition cannot become universal date')
    for req_slug in ['b-pflege-folgejahre','st-pflegeoptionen']:
        scoped=[x for x in r(req_slug)['structured']['rules'] if x['kind']=='unless']
        body_sets=[{n['fact_id'] for n in x['body']['args']} for x in scoped]
        exception_sets=[{n['fact_id'] for n in x['exception']['args']} for x in scoped]
        check(len(scoped)==(3 if req_slug.startswith('b-') else 10) and all(len(x)==1 for x in body_sets)
              and len(set().union(*exception_sets))==len(scoped),
              'Care approval must change only its individually approved requirement: '+req_slug)
    check(f('b-schnitthoehe-min')['value']==20 and f('b-schnitthoehe-richtwert')['value']==25
          and f('b-schnitthoehe-richtwert')['modality']=='definition','20 cm minimum versus 25 cm guide')
    check(f('st-d-bodenbearbeitung')['modality']=='obligation'
          and (f('st-d-bearbeitungsanteil')['value'],f('st-d-bearbeitungsanteil')['max_value'])==(25,40)
          and (f('st-d-bearbeitungsfenster')['value'],f('st-d-bearbeitungsfenster')['max_value'])==('04-01','04-15'),'ST option d needs annual alternate tillage on 25–40% in April window')
    check((f('st-bc-schnittanteil')['value'],f('st-bc-schnittanteil')['max_value'])==(30,70),'ST b/c share is distinct from d')
    check(rule('st-pflegeoptionen','st-pflegeoption-auswahl')['kind']=='any','ST care options are alternatives')
    check(rule('st-pflegeoptionen','st-c-vorgaben')['condition']=={'op':'fact','fact_id':f('st-option-c')['id']},'Removal applies through ST option c only')
    check(f('st-trift-erlaubt')['modality']=='permission' and f('st-trift-erlaubt').get('conditional'),'ST permitted approved trift, not mandatory grazing')
    check(f('r-rodentizidverzicht')['subject']['normalized']['material']=='rodenticide','R bans rodenticides, not all PSM')
    check(f('r-kulturwahl')['value']==['Luzerne','Klee','Kleegras'],'R crop alternatives')
    check((f('r-standzeit')['value'],f('r-standzeit')['unit'],f('r-standzeit')['scope']['time_basis'])==(2,'period','Vegetationsperioden'),'R two vegetation periods, not calendar years')
    check(f('r-flaechenwechsel')['modality']=='permission' and f('r-flaechenwechsel').get('conditional'),'R relocation only after standing requirement')
    check(f('u-dauerhafte-umwandlung')['subject']['normalized']['action']=='convert_arable_to_grassland','U is permanent conversion')
    check('auch nach Ablauf' in f('u-foerderung-rueckzahlen')['temporal']['reference_period'],'U repayment persists beyond payment term')
    check(f('u-kontrollspanne')['value']==12 and 'kein Ende' in f('u-kontrollspanne')['scope']['interpretation'],'12 years is monitoring span, not end of permanent commitment')
    check(f('u-verlaengerungsverbot')['operator']=='prohibited','U cannot be extended')
    check(rule('u-jaehrliche-nutzung','u-nutzungsalternativen')['kind']=='any','U mow/graze/mixed alternatives')
    check(f('u-nutzungsfrequenz')['value']==1 and f('u-nutzungsfrequenz')['temporal']['recurrence']=='year','U annual minimum one use')
    check(f('u-ansaaterfolg-frist')['value']=='09-30','U establishment by September 30 first year')
    check(not any(x['subject']['normalized'].get('topic')=='fertilisation' and x.get('operator')=='prohibited'
                  for q in data['requirements'] if q['id'].startswith('req-th-u-') for x in q['structured']['facts']),'No invented U fertiliser ban')
    check(f('u-saatgut-grasarten-min')['value']==6 and f('u-saatgut-kraeuterarten-min')['value']==20,'U six grass and twenty herb species')
    check(f('u-saatgut-zertifiziert-empfohlen')['modality']=='definition','U certified native seed is recommendation in annex')
    check(rule('u-etablierung','u-etablierungsalternativen')['kind']=='any','U transfer remains alternative to seed mixtures')
    check(len(f('u-katalog-1')['value'])==13 and len(f('u-katalog-2')['value'])==14
          and len(f('u-katalog-3')['value'])==46 and len(f('u-katalog-4')['value'])==45,'Complete four U seed catalogues')
    check(f('b-mischung-5-artenangabe')['value']==25
          and sum(x['subject']['id'].startswith('b-mischung-5-art-') and x['subject']['id'].endswith('-base') for x in ff.values())==26
          and any(x['id']=='open-th-b-mischung-5-artenwiderspruch-2023' for x in data['open_contexts']), 'Keep original 25/26 seed-table discrepancy open')
    animal_assertions = [a for a in data['assertions'] if a['scheme'] == 'eurostat_animals']
    check(all(a['measure_ids'] == [MIDS['ST']]
              and a.get('requirement_id') == 'req-th-st-trift-2023'
              and a['class_id'] == 'eurostat:animals:A4000'
              and a['context']['meaning'] == 'permission'
              and a['context']['applicability'] == 'conditional'
              for a in animal_assertions),
          'Only the expressly permitted ST sheep/goat passage creates an animal category')
    check(not any(a.get('context', {}).get('role') in {'stocking_requirement', 'conservation_target', 'input_origin'}
                  for a in data['assertions']), 'No wild-animal, record-code or seed-ingredient categories')
    check(all(a['status']=='proposed' and a['context']['review']['human']=='not_reviewed' for a in data['assertions']),'Machine proposals are not human approval')
    return errors


class ThueringenKULAPFirstPublication2023Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.measures=[json.loads(p.read_text(encoding='utf-8')) for p in (ROOT/'data/measures').glob('*.json')]
        cls.own=[m for m in cls.measures if m['id'] in MIDS.values()]
        cls.requirements=read('requirements.json')
        cls.reqs={r['id']:r for r in cls.requirements if r['id'].startswith('req-th-') and r['id'].endswith('-2023')}
        cls.ff=facts({'requirements':list(cls.reqs.values())})
        cls.annotations={a['id']:a for a in read('annotations.json')}
        cls.documents={d['id']:d for d in read('documents.json')}
        cls.assertion_model=read('classification_assertions.json')
        cls.assertions=[a for a in cls.assertion_model['assertions'] if set(a.get('measure_ids',[]))&set(MIDS.values())]
        cls.applicability=read('requirement_applicability.json')
        cls.review=read('classification_review.json')
        cls.relations=expand_relations(read('relations.json'),read('relation_contexts.json') if (ROOT/'data/relation_contexts.json').is_file() else None)
        cls.snapshot={'measures':cls.own,'requirements':list(cls.reqs.values()),'annotations':list(cls.annotations.values()),
                      'assertions':cls.assertions,'open_contexts':[x for x in cls.review['open_contexts'] if set(x.get('measure_ids',[]))&set(MIDS.values())],
                      'relations':[r for r in cls.relations if r.get('from') in MIDS.values()]}

    def f(self,slug): return self.ff['fact-th-'+slug+'-2023']
    def req(self,slug): return self.reqs['req-th-'+slug+'-2023']
    def rule(self,req,slug): return next(r for r in self.req(req)['structured']['rules'] if r['id']=='rule-th-'+slug+'-2023')

    def test_source_semantic_boundaries(self):
        self.assertEqual(len(self.own),4)
        self.assertEqual(domain_errors(self.snapshot),[])

    def test_review_dates_remain_separate_from_source_edition(self):
        # Scope dates to the documented batches, not future TH imports. Shared
        # requirements retain their original review date when reused by package 01.
        dates = {key: '2026-10-21' for m in self.own for key in m['requirement_ids']}
        dates.update({key: '2026-10-23' for key in self.reqs if key.startswith('req-th-p01-')})
        rechecked = {
            'req-th-foerderflaechen-thueringen-2023', 'req-th-unb-abstimmung-2023',
            'req-th-unb-beweidung-2023', 'req-th-leistungsparameter-aenderung-2023',
            'req-th-ausnahmeverfahren-2023',
            'req-th-dokumentation-acker-2023',
            'req-th-flaechenkonstanz-b-u-2023',
            'req-th-anlage-4-massnahmenwechsel-2023',
            'req-th-review-gak-entsprechungen-anlage5-2023',
            'req-th-dokumentation-u-gruenland-2023', 'req-th-dokumentation-u-weidecodes-2023',
            'req-th-p01-f1-stoppelruhe-2023', 'req-th-p01-f1-guelle-2023',
            'req-th-p01-f1-dokumentation-2023', 'req-th-p01-f2-bluehstreifen-2023',
            'req-th-p01-f2-dokumentation-2023', 'req-th-p01-f3-breite-ansaat-2023',
            'req-th-p01-f3-wechselhalbe-2023', 'req-th-p01-f3-bewirtschaftungsruhe-2023',
            'req-th-p01-f3-dokumentation-2023',
            'req-th-p01-f1-massnahmenwechsel-f2-f3-2023',
        }
        dates.update({key: '2026-10-28' for key in rechecked})
        for key, expected in dates.items():
            with self.subTest(requirement=key):
                self.assertEqual(self.reqs[key]['review']['reviewed_at'], expected)
                self.assertEqual(self.reqs[key]['review']['human'],'not_reviewed')
        self.assertTrue(any(x['id']=='open-th-edition-2023-2023' for x in self.snapshot['open_contexts']))

    def test_payment_cards_cite_annual_basis_and_catalogue_amount(self):
        pages={'B':12,'ST':13,'R':14,'U':15}
        for m in self.own:
            for p in m['payments']:
                with self.subTest(payment=p['id']):
                    anchors=[self.annotations[a] for a in p['source_refs']]
                    self.assertTrue(any(a['doc']==DOC and a['page']==3 and 'jähr' in a['quote'] for a in anchors))
                    source_amount='2.297' if p['amount']==2297 else str(p['amount'])
                    self.assertTrue(any(a['page']==pages[m['code']] and source_amount+' €/ha' in a['quote'] for a in anchors))

    def test_st_options_have_distinct_truth_tables(self):
        pairs=[('st-a-vorgaben','a'),('st-b-vorgaben','b'),('st-c-vorgaben','c'),('st-d-vorgaben','d')]
        for slug,letter in pairs:
            rule=self.rule('st-pflegeoptionen',slug)
            for selected in ['a','b','c','d']:
                with self.subTest(rule=slug,selected=selected):
                    self.assertEqual(evaluate(rule['condition'],{self.f('st-option-'+selected)['id']}), selected==letter)
        d=self.rule('st-pflegeoptionen','st-d-vorgaben')['then']
        needed={self.f(x)['id'] for x in ['st-d-bodenbearbeitung','st-d-bearbeitungsfenster','st-d-bearbeitungsanteil','st-d-keine-weitere-pflege']}
        self.assertTrue(evaluate(d,needed))
        for missing in needed: self.assertFalse(evaluate(d,needed-{missing}))

    def test_r_rate_choice_is_replacement_and_same_area_condition(self):
        eco=self.f('r-oer2-gleiche-flaeche')['id']
        r0=self.rule('r-praemie','r-praemie-ohne-oer2')
        r1=self.rule('r-praemie','r-praemie-mit-oer2')
        for present in [set(),{eco}]:
            self.assertNotEqual(evaluate(r0['condition'],present),evaluate(r1['condition'],present))
        self.assertIn('auf der- selben Fläche',self.f('r-oer2-gleiche-flaeche')['evidence']['quote'])

    def test_unb_performance_register_excludes_r_without_waiving_consultation(self):
        f=self.f('unb-leistungsparameter-b-st-u')
        for m in self.own:self.assertEqual(fact_applies(f,m),m['code'] in {'B','ST','U'})
        self.assertTrue(all(fact_applies(self.f('unb-vorab-abstimmen'),m) for m in self.own))

    def test_u_annual_use_and_establishment_are_alternatives(self):
        for req,slug,choices in [('u-jaehrliche-nutzung','u-nutzungsalternativen',['u-nutzung-mahd','u-nutzung-weide','u-nutzung-maehweide']),
                                  ('u-etablierung','u-etablierungsalternativen',['u-etablierung-saatgut','u-etablierung-uebertragung'])]:
            r=self.rule(req,slug)
            tree={'op':r['kind'],'args':r['args']}
            self.assertFalse(evaluate(tree,set()))
            for c in choices:self.assertTrue(evaluate(tree,{self.f(c)['id']}))

    def test_matrix_pairwise_exclusions_and_oer_special_cases(self):
        internal=[r for r in self.snapshot['relations']
                  if r.get('from') in MIDS.values() and r.get('to') in MIDS.values()]
        self.assertEqual(len(internal),6)
        self.assertTrue(all(r['type']=='incompatible' and r['scope']=='same_area' for r in internal))
        external={(r['from'],r.get('target_external',{}).get('code')):r for r in self.snapshot['relations'] if r['to'] is None}
        for c in ['B','ST','R','U']:
            self.assertEqual(external[(MIDS[c],'ÖR7')]['type'],'combinable')
        self.assertEqual(external[(MIDS['R'],'ÖR2')]['combination']['mode'],'deduction')
        self.assertEqual(external[(MIDS['R'],'ÖR2')]['combination']['adjustment'],45)
        self.assertEqual(external[(MIDS['R'],'ÖR6')]['type'],'combinable')
        for c in ['B','ST','U']:self.assertEqual(external[(MIDS[c],'ÖR6')]['type'],'incompatible')
        # Previously external exact-family targets have now been resolved to their
        # present canonical records; only variant targets ÖL1GL/ÖL2GL remain external.
        def mapped(c, target):
            k=(MIDS[c],target)
            if k in external:return external[k]
            dest='th-2023-kulap-'+target.lower()+'-2023'
            matches=[r for r in self.snapshot['relations'] if r['from']==MIDS[c] and r.get('to')==dest]
            self.assertEqual(len(matches),1, (c,target))
            return matches[0]
        for c in ['B','ST','R']:self.assertEqual(mapped(c,'SG')['combination']['mode'],'higher_only')
        for target in ['M','W','H','G','ÖL1GL','ÖL2GL']:self.assertEqual(mapped('U',target)['combination']['mode'],'higher_only')
        # This original regression covers the four B/ST/R/U rows. The complete
        # later matrix is checked in the combination/applicability test module.
        row_prefixes=tuple(f'a-th-matrix-{system}-{code.lower()}-'
                           for system in ['kulap','oer'] for code in MIDS)
        gray=[a for a in self.annotations.values()
              if a['id'].startswith(row_prefixes) and a['quote']=='']
        self.assertEqual(len(gray),52)
        self.assertTrue(all(a['text_runs']==[] and a['locator_status']=='visually_verified_table_cell' for a in gray))

    def test_exceptions_and_classifier_rule_context_are_not_detached(self):
        d={'measures':self.measures,'requirements':self.requirements,'annotations':list(self.annotations.values()),
           'vocabularies':read('vocabularies.json'),'classification_assertions':{**self.assertion_model,'assertions':self.assertions},
           'requirement_applicability':self.applicability}
        self.assertEqual(validate_compact_facts({'requirements':list(self.reqs.values()),'annotations':list(self.annotations.values())}),[])
        self.assertEqual(validate_classification_assertions(d),[])
        for a in self.assertions:self.assertEqual(a['rule_context'],rule_context(self.reqs[a['requirement_id']],a['fact_id']))
        broken=copy.deepcopy(d)
        req=next(r for r in broken['requirements'] if r['id']=='req-th-b-duengung-pflanzenschutz-2023')
        req['structured']['facts'][0]['exceptions'][0].pop('concept')
        self.assertTrue(any('typed concept' in e for e in validate_compact_facts(broken)))

    def test_plausible_source_mutations_are_rejected(self):
        mutations=[
            ('2024 duration imported',lambda d:facts(d)['fact-th-verpflichtung-fuenf-jahre-2023'].update(value=4)),
            ('R rodenticide ban broadened',lambda d:facts(d)['fact-th-r-rodentizidverzicht-2023']['subject']['normalized'].update(material='plant_protection_product')),
            ('R vegetation periods made years',lambda d:facts(d)['fact-th-r-standzeit-2023'].update(unit='year')),
            ('B optional care made obligation',lambda d:facts(d)['fact-th-b-schroepfschnitt-folgejahre-2023'].update(modality='obligation')),
            ('ST options made simultaneous',lambda d:next(r for q in d['requirements'] for r in q['structured']['rules'] if r['id']=='rule-th-st-pflegeoption-auswahl-2023').update(kind='all')),
            ('ST d uses b/c share',lambda d:facts(d)['fact-th-st-d-bearbeitungsanteil-2023'].update(value=30,max_value=70)),
            ('U seed recommendation made obligatory',lambda d:facts(d)['fact-th-u-saatgut-zertifiziert-empfohlen-2023'].update(modality='obligation')),
            ('U twenty herbs reduced to six',lambda d:facts(d)['fact-th-u-saatgut-kraeuterarten-min-2023'].update(value=6)),
            ('B table discrepancy silently corrected',lambda d:facts(d)['fact-th-b-mischung-5-artenangabe-2023'].update(value=26)),
            ('human review invented',lambda d:d['assertions'][0]['context']['review'].update(human='reviewed')),
            ('R payments added',lambda d:next(m for m in d['measures'] if m['id']==MIDS['R'])['payments'][0].update(amount=355)),
            ('parcel minimum invented',lambda d:facts(d)['fact-th-b-mindestfoerderbetrag-2023']['scope'].update(not_field_minimum=False)),
            ('one B approval waives both inputs',lambda d:facts(d)['fact-th-b-psmverzicht-2023']['exceptions'][0].update(condition_fact_ids=facts(d)['fact-th-b-duengeverzicht-2023']['exceptions'][0]['condition_fact_ids'])),
            ('care-date approval waives share too',lambda d:next(r for q in d['requirements'] if q['id']=='req-th-b-pflege-folgejahre-2023' for r in q['structured']['rules'] if r['kind']=='unless')['body']['args'].append({'op':'fact','fact_id':'fact-th-b-pflegeanteil-2023'})),
        ]
        for label,mutate in mutations:
            with self.subTest(mutation=label):
                bad=copy.deepcopy(self.snapshot);mutate(bad)
                self.assertTrue(domain_errors(bad),label)


if __name__=='__main__': unittest.main()
