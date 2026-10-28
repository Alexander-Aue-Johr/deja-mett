"""Regression cases for the V8 source-bound classification index."""
import copy
import hashlib
import json
from pathlib import Path
import unittest

from tools.classification_rules import rule_context, related_facts, species_from_text, fact_applies, fact_terms
from tools.validate_classification_assertions import validate_classification_assertions
from tools.classification_schema import add_classification_schema
from tools.build_catalog import load_catalogue

ROOT=Path(__file__).resolve().parents[1]

def read(name):
    return json.loads((ROOT/name).read_text(encoding='utf-8'))

class ClassificationAssertionsV8Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.requirements=read('data/requirements.json')
        cls.canonical_measures=[json.loads(p.read_text(encoding='utf-8')) for p in sorted((ROOT/'data/measures').glob('*.json'))]
        cls.catalogue=load_catalogue()
        cls.measures=cls.catalogue['measures']
        cls.vocab=read('data/vocabularies.json');cls.index=read('data/classification_assertions.json')
        cls.requirement_map={r['id']:r for r in cls.requirements}
        cls.measure_map={m['id']:m for m in cls.measures}
        cls.data={'release_version':read('data/metadata.json')['release_version'],'requirements':cls.requirements,'measures':cls.measures,'vocabularies':cls.vocab,
                  'annotations':read('data/annotations.json'),'requirement_applicability':read('data/requirement_applicability.json'),
                  'classification_assertions':cls.index}

    def assertions(self, class_id, fact_id=None):
        return [x for x in self.index['assertions'] if x['class_id']==class_id and (fact_id is None or x.get('fact_id')==fact_id)]

    def test_complete_index_validates(self):
        self.assertEqual([],validate_classification_assertions(self.data))

    def test_every_scheme_uses_one_canonical_statement_context(self):
        self.assertEqual('2.0.0', self.index['schema_version'])
        self.assertEqual('1.0.0', self.index['context_model_version'])
        self.assertNotIn('animal_model_version', self.index)
        self.assertTrue(all('context' in a and 'animal_context' not in a for a in self.index['assertions']))
        self.assertTrue(all('classifications' not in m and 'classification_hints' not in m for m in self.canonical_measures))
        self.assertTrue(all(a['context']['review']['human'] == 'not_reviewed' for a in self.index['assertions']))


    def test_original_list_is_exact_and_has_fourteen_distinct_codes(self):
        source=read('docs/sources/jrc_csp.json')
        flat=[entry for group in source['capri_codes'].values() for entry in group.values()]
        self.assertEqual(14,len(flat));self.assertEqual(14,len(self.vocab['jrc_csp']))
        self.assertEqual({x['code'] for x in flat},{x['code'] for x in self.vocab['jrc_csp']})
        self.assertEqual(source['_metadata']['sources'],self.vocab['jrc_csp_metadata']['sources'])
        self.assertEqual(hashlib.sha256((ROOT/'docs/sources/jrc_csp.json').read_bytes()).hexdigest(),self.vocab['jrc_csp_metadata']['source_sha256'])
        self.assertIn('GVE',next(x for x in self.vocab['jrc_csp'] if x['code']=='OPOU')['aliases'])

    def test_g24_finds_real_prohibitions_without_positive_reclassification(self):
        # These three individually reviewed regressions belong to the original
        # BY/NW corpus. A newly added state can have its own supported G24 cases.
        assertions=[a for a in self.assertions('jrc:G24')
                    if any(self.measure_map[mid]['region'] in {'BY','NW'} for mid in a['measure_ids'])]
        self.assertEqual(3,len(assertions))
        expected={'fact-6811783ca9da4e75','fact-53d6d8a6b8ff9317','fact-f237fbe1f0ac084d'}
        self.assertEqual(expected,{a['fact_id'] for a in assertions})
        self.assertIn('nw-2023-vns-5121',{m for a in assertions for m in a['measure_ids']})
        for a in assertions:
            req=self.requirement_map[a['requirement_id']]
            fact=next(f for f in req['structured']['facts'] if f['id']==a['fact_id'])
            self.assertEqual('prohibition',fact['modality']);self.assertEqual('prohibited',fact['operator'])
            self.assertEqual('practice_reference',a['relation'])
            self.assertEqual(['action:resow'],[t['id'] for t in a['facet_terms']['action']])
        projection=self.catalogue['classification_context_index']['by_measure']
        self.assertTrue(all(not projection[mid][a['id']]['default_visible']
                            for a in assertions for mid in a['measure_ids']))
        self.assertTrue(all(projection[mid][a['id']]['marker']=='prohibition'
                           for a in assertions for mid in a['measure_ids']))

    def test_reseeding_exception_arable_fallow_and_sanction_are_not_g24(self):
        forbidden={'req-465fe09bdc98cf7a','req-7755120837703e85','req-ec7682a1e769d58e','req-8c39b8a9173a2224','req-6814adf396811d60'}
        self.assertTrue(all(a.get('requirement_id') not in forbidden for a in self.assertions('jrc:G24')))
        self.assertFalse(any('nw-2023-aum-e' in a['measure_ids'] for a in self.assertions('jrc:G24')))
        self.assertFalse(any('by-2023-g24' in a['measure_ids'] for a in self.assertions('jrc:G24')))

    def test_g2x_keeps_mechanical_pasture_care_timing(self):
        a=self.assertions('jrc:G2X','fact-26f604346bff8b57')[0]
        self.assertEqual(['nw-2023-vns-5170'],a['measure_ids'])
        self.assertEqual(['method:mechanical'],[t['id'] for t in a['facet_terms']['method']])
        f=next(f for f in self.requirement_map[a['requirement_id']]['structured']['facts'] if f['id']==a['fact_id'])
        self.assertEqual('06-15',f['value']);self.assertEqual('date',f['kind'])
        self.assertFalse(any(t['id']=='action:roll' for a in self.assertions('jrc:G2X') for t in a.get('facet_terms',{}).get('action',[])))

    def test_arable_rolling_permissions_keep_original_context(self):
        ids={'fact-cec42bd6e48faaf7','fact-c33d63f58f9268fc'}
        found=[a for a in self.index['assertions'] if a.get('fact_id') in ids]
        self.assertTrue(found)
        self.assertTrue(all(a['class_id']!='jrc:G2X' for a in found))
        for a in found:
            f=next(f for f in self.requirement_map[a['requirement_id']]['structured']['facts'] if f['id']==a['fact_id'])
            self.assertEqual('permission',f['modality'])

    def test_poultry_manure_and_generic_livestock_units_create_no_poultry_class(self):
        for text in ['Geflügelmist einsetzen','Festmist außer Geflügelkot','1,2 RGV/ha','GVE','RGV','Wald','Agroforst']:
            self.assertEqual([],species_from_text(text),text)
        original_measures=[m for m in self.measures if m['region'] in {'BY','NW'}]
        self.assertFalse(any('jrc-csp:OPOU' in c['class_ids'] or 'jrc-csp:HENS' in c['class_ids'] for m in original_measures for c in m['classifications']))
        self.assertFalse([a for a in self.assertions('jrc-csp:OPOU')
                          if any(self.measure_map[mid]['region'] in {'BY','NW'} for mid in a['measure_ids'])])
        t10=next(c for c in self.measure_map['by-2023-t10']['classifications'] if c['scheme']=='jrc_csp')
        # Generic cattle still cannot supply a DCOW/OCAT split. The recovered
        # March 2023 leaflet independently names specific non-dairy groups B/C/D.
        self.assertNotIn('jrc-csp:DCOW', t10['class_ids'])
        generic=next(a for a in self.index['assertions'] if a['id']=='cla-context-80963b69efc9fb0d')
        self.assertIsNone(generic['class_id'])
        self.assertEqual('unmapped', generic['context']['mapping_status'])
        specific=[a for a in self.assertions('jrc-csp:OCAT') if 'by-2023-t10' in a['measure_ids']]
        self.assertEqual(['cla-supp-by-t10-2023-ocat'], [a['id'] for a in specific])
        self.assertEqual('payment_variant', specific[0]['context']['role'])
        self.assertEqual(['a-supp-by-t10-2023-weidegruppen'], specific[0]['source_refs'])
        self.assertEqual('not_reviewed', specific[0]['context']['review']['human'])

    def test_typed_animal_facets_remain_within_selected_animal_class(self):
        for a in self.assertions('jrc-csp:OCAT'):
            self.assertTrue({t['id'] for t in a.get('facet_terms',{}).get('species',[])} <= {'species:water_buffalo','species:suckler_cow'})
        for a in self.assertions('capri:regio_row:SHEP'):
            self.assertTrue({t['id'] for t in a.get('facet_terms',{}).get('species',[])} <= {'species:sheep','species:mother_sheep'})

    def test_original_sheep_goat_combined_count_is_not_split(self):
        a=self.assertions('jrc-csp:SHGT','fact-f3be66feae31c2ba')[0]
        f=next(f for f in self.requirement_map[a['requirement_id']]['structured']['facts'] if f['id']==a['fact_id'])
        self.assertEqual(10,f['value']);self.assertEqual('gte',f['operator']);self.assertEqual('head',f['unit'])
        self.assertEqual({'species:sheep','species:goat','species:mother_sheep','species:mother_goat'}, {t['id'] for t in a['facet_terms']['species']})
        self.assertNotIn('value',a);self.assertNotIn('modality',a)

    def test_no_promotion_of_negated_premise_or_alternative_to_obligation(self):
        req={'structured':{'facts':[{'id':'weather'},{'id':'act'},{'id':'other'}], 'rules':[
            {'id':'if1','kind':'if','condition':{'op':'not','arg':{'op':'fact','fact_id':'weather'}},
             'then':{'op':'any','args':[{'op':'fact','fact_id':'act'},{'op':'fact','fact_id':'other'}]}}]}}
        self.assertEqual([{'rule_id':'if1','branch':'condition','negated':True,'alternative':False}],rule_context(req,'weather'))
        self.assertEqual([{'rule_id':'if1','branch':'then','negated':False,'alternative':True}],rule_context(req,'act'))

    def test_unrelated_sibling_date_cannot_be_a_classification_facet(self):
        data=copy.deepcopy(self.data);a=next(a for a in data['classification_assertions']['assertions'] if a['class_id']=='jrc:G24')
        req=next(r for r in data['requirements'] if r['id']==a['requirement_id'])
        unrelated=next(f for f in req['structured']['facts'] if f['id']!=a['fact_id'])
        self.assertNotIn(unrelated['id'],related_facts(req,a['fact_id']))
        a['facet_fact_ids']=[unrelated['id']]
        self.assertTrue(any('unrelated sibling' in error for error in validate_classification_assertions(data)))

    def test_unknown_or_inapplicable_fact_references_fail(self):
        data=copy.deepcopy(self.data);a=next(a for a in data['classification_assertions']['assertions'] if a.get('fact_id'))
        a['fact_id']='invented'
        self.assertTrue(any('unknown fact' in error for error in validate_classification_assertions(data)))
        self.assertFalse(fact_applies({'applies_to':{'measure_codes':['G24']}},{'code':'G25'}))
        self.assertFalse(fact_applies({'applies_to':{'excluded_measure_codes':['G24']}},{'code':'G24'}))

    def test_ast_context_cannot_be_silently_discarded(self):
        data=copy.deepcopy(self.data);a=next(a for a in data['classification_assertions']['assertions'] if a['rule_context'])
        a['rule_context']=[]
        self.assertTrue(any('AST occurrence' in e for e in validate_classification_assertions(data)))

    def test_term_role_swaps_are_rejected(self):
        data=copy.deepcopy(self.data);a=next(a for a in data['classification_assertions']['assertions'] if a.get('facet_terms',{}).get('action'))
        a['facet_terms']['action'][0]['id']='object:arable_land'
        self.assertTrue(any('namespace differs from role' in e for e in validate_classification_assertions(data)))

    def test_specific_actions_are_not_confused_with_a_timing_reference(self):
        expected={'fact-83db802c01bc0c0f':'action:prune',
                  'fact-d913cfc8891b2549':'action:mulch','fact-69cf14d2e53a60ea':'action:mulch',
                  'fact-20f10b3a30e6f37e':'action:control_problem_plants','fact-v4-00a1d00d2af79b88':'action:control_problem_plants'}
        facts={f['id']:(r,f) for r in self.requirements for f in r.get('structured',{}).get('facts',[])}
        for fid,action in expected.items():
            with self.subTest(fact=fid):
                self.assertIn(fid,facts)
                req,fact=facts[fid]
                # The bound subject distinguishes pruning, mulching and problem
                # plant control from a nearby mowing date. A classification need
                # not duplicate these terms or exist for every permitted action.
                self.assertEqual([action],[t['id'] for t in fact_terms(fact,req,self.vocab)['action']])
                for a in self.index['assertions']:
                    if a.get('fact_id')!=fid:
                        continue
                    self.assertEqual(req['id'],a['requirement_id'])
                    self.assertTrue(set(fact['evidence']['source_refs']) & set(a['source_refs']),a['id'])
                    explicit_actions=a.get('facet_terms',{}).get('action')
                    if explicit_actions is not None:
                        self.assertEqual([action],[t['id'] for t in explicit_actions],a['id'])
                if action=='action:control_problem_plants':
                    self.assertEqual('permission',fact['modality'])
                    self.assertEqual('permitted',fact['operator'])
                    self.assertFalse(self.assertions('jrc:G21',fid))
        self.assertTrue(self.assertions('jrc-csp:ORCH','fact-83db802c01bc0c0f'))

    def test_first_cut_mulching_bans_keep_their_source_and_restriction_class(self):
        for fid in ('fact-d913cfc8891b2549','fact-69cf14d2e53a60ea'):
            with self.subTest(fact=fid):
                records=self.assertions('jrc:G223',fid)
                self.assertTrue(records)
                self.assertFalse(self.assertions('jrc:G21',fid))
                for a in records:
                    req=self.requirement_map[a['requirement_id']]
                    fact=next(f for f in req['structured']['facts'] if f['id']==fid)
                    self.assertEqual('prohibition',fact['modality'])
                    self.assertEqual('prohibited',fact['operator'])
                    self.assertIn('beim ersten Schnitt',fact['evidence']['quote'])
                    self.assertTrue(set(fact['evidence']['source_refs']) & set(a['source_refs']))
                    self.assertEqual('prohibition',a['context']['meaning'])

    def test_unreviewed_conflicting_actions_are_not_new_classification_claims(self):
        bad={'fact-1ab87783f381613c','fact-e581647f7d494dd6'}
        self.assertFalse(any(a.get('fact_id') in bad for a in self.index['assertions']))
        for fid in bad:
            self.assertTrue(any(fid==f['id'] for r in self.requirements for f in r.get('structured',{}).get('facts',[])))

    def test_document_references_are_not_procedures(self):
        names={t['label'] for a in self.index['assertions'] for t in a.get('facet_terms',{}).get('method',[])}
        self.assertFalse(names & {'Anlage 1','Anlage 2','Artenliste der Anlage 2'})
        self.assertIn('Nicht mechanisch',names)

    def test_exception_flag_requires_an_explicit_exception_rule(self):
        records=[a for a in self.index['assertions'] if any(t['id']=='exception:explicit_rule' for t in a.get('facet_terms',{}).get('exception',[]))]
        self.assertTrue(records)
        for a in records:
            req=self.requirement_map[a['requirement_id']]
            relevant={c['rule_id'] for c in a['rule_context'] if c['branch'] in {'body','then'}}
            self.assertTrue(any(r['id'] in relevant and r.get('kind')=='unless' for r in req['structured']['rules']))

    def test_v8_requires_index_legacy_fixture_does_not(self):
        self.assertTrue(validate_classification_assertions({'release_version':'8.0.0'}))
        self.assertEqual([],validate_classification_assertions({'release_version':'7.0.0'}))

    def test_schema_is_idempotent_and_validates_actual_index(self):
        schema=read('schema/catalog.schema.json')
        self.assertEqual(schema,add_classification_schema(schema))
        try:
            import jsonschema
        except ImportError:
            self.skipTest('jsonschema optional development dependency unavailable')
        jsonschema.Draft202012Validator.check_schema(schema)
        fragment={'$schema':schema['$schema'],'$defs':schema['$defs'],'$ref':'#/$defs/classification_assertions'}
        self.assertEqual([],list(jsonschema.Draft202012Validator(fragment).iter_errors(self.index)))

    def test_th_first_publication_has_source_bound_classifications_for_all_families(self):
        measures = {m['id'] for m in self.canonical_measures
                    if m['id'].startswith('th-2023-kulap-') and m['id'].endswith('-2023')}
        self.assertEqual(20, len(measures))
        records = [a for a in self.index['assertions'] if set(a['measure_ids']) & measures]
        self.assertEqual(measures, {mid for a in records for mid in a['measure_ids']})
        annotations = {a['id']: a for a in self.data['annotations']}
        for assertion in records:
            with self.subTest(assertion=assertion['id']):
                self.assertEqual('not_reviewed', assertion['context']['review']['human'])
                self.assertTrue(all(annotations[ref]['doc'] == 'doc-th-kulap-2022-erstfassung-2023'
                                    for ref in assertion['source_refs']))

    def test_th_organic_conversion_and_maintenance_keep_original_jrc_codes(self):
        for suffix, class_id in [('oel1', 'jrc:012'), ('oel2', 'jrc:O11')]:
            mid = 'th-2023-kulap-' + suffix + '-2023'
            records = [a for a in self.index['assertions'] if mid in a['measure_ids'] and a['scheme'] == 'jrc']
            self.assertEqual({class_id}, {a['class_id'] for a in records})
            self.assertTrue(all(a['context']['role'] == 'funding_object' for a in records))
            # Practices already covered by organic farming are not duplicated;
            # the taxonomy's conversion code starts with the digit zero.
            self.assertFalse(any(a['class_id'] in {'jrc:F1X', 'jrc:P2X', 'jrc:O12'} for a in records))

    def test_th_animals_keep_alternatives_priorities_and_generic_cattle_separate(self):
        projection = self.catalogue['classification_context_index']['by_measure']
        for suffix in ['k', 'oel1', 'oel2']:
            mid = 'th-2023-kulap-' + suffix + '-2023'
            records = [a for a in self.index['assertions'] if mid in a['measure_ids'] and a['scheme'] == 'eurostat_animals']
            self.assertTrue(records)
            for assertion in records:
                self.assertEqual('other', assertion['context']['role'])
                self.assertEqual('description', assertion['context']['meaning'])
                self.assertEqual('conditional', assertion['context']['applicability'])
                self.assertFalse(projection[mid][assertion['id']]['default_visible'])
        for suffix in ['m', 'w', 'g']:
            mid = 'th-2023-kulap-' + suffix + '-2023'
            csp = [a for a in self.index['assertions'] if mid in a['measure_ids'] and a['scheme'] == 'jrc_csp']
            self.assertTrue(any(a['class_id'] is None and a['context']['mapping_status'] == 'unmapped' for a in csp))
            self.assertFalse(any(a['class_id'] in {'jrc-csp:DCOW', 'jrc-csp:OCAT'} for a in csp))
        h = [a for a in self.index['assertions'] if 'th-2023-kulap-h-2023' in a['measure_ids'] and a['scheme'] == 'eurostat_animals']
        self.assertEqual({'eurostat:animals:A4000'}, {a['class_id'] for a in h})
        self.assertTrue(all(a['context']['role'] == 'stocking_requirement' for a in h))

    def test_th_jrc_timing_and_land_use_boundaries_follow_the_definitions(self):
        assertions = {a['id']: a for a in self.index['assertions']}
        st = assertions['cla-th-46c8eb13cb92b949']
        self.assertEqual('jrc:G21', st['class_id'])
        self.assertEqual('fact-th-st-bc-pflegeschnitt-2023', st['fact_id'])
        self.assertEqual(['fact-th-st-bc-schnittfenster-2023'], st['facet_fact_ids'])
        self.assertEqual('conditional', st['context']['applicability'])
        self.assertEqual('jrc:G25', assertions['cla-th-c483b6b10a354063']['class_id'])
        for assertion in assertions.values():
            if not any(mid.startswith('th-2023-kulap-') for mid in assertion['measure_ids']):
                continue
            if assertion['class_id'] in {'jrc:F1X', 'jrc:P2X'}:
                self.assertEqual('conditional', assertion['context']['applicability'])
                self.assertIn('Gewässerrand', assertion['context']['qualification'])

    def test_th_classification_source_and_taxonomy_wording_independently(self):
        try:
            import fitz
        except ImportError:
            self.skipTest('PyMuPDF unavailable: original PDF classification check not executed')
        source = ROOT / 'sources/pdf/doc-th-kulap-2022-erstfassung-2023.pdf'
        with fitz.open(source) as document:
            self.assertIn('Pflegeschnitt', document[12].get_text().replace('ﬂ', 'fl'))
            self.assertIn('VO (EU) 2018/848', document[19].get_text())
            self.assertIn('Beibehaltung', document[20].get_text())
            self.assertIn('Stoppelruhe', document[21].get_text())
        taxonomy = read('data/taxonomies.json')
        nodes = {node['id']: node for node in taxonomy['schemes']['jrc']['nodes']}
        self.assertIn('labelled under mowing obligations', nodes['jrc:G221']['description'])
        self.assertIn('conversion of conventional systems', nodes['jrc:012']['description'])
        self.assertIn('maintain organic farming', nodes['jrc:O11']['description'])

if __name__=='__main__':unittest.main()
