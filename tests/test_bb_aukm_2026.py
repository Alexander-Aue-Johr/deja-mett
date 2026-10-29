"""Source-bound regressions for the five Brandenburg A–E programmes.

Runs beside bundle.json during curation, or from tests/ after integration.
The tests exercise semantic distinctions that can change a funding conclusion.
"""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = Path(__file__).with_name('bundle.json')


def read(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))


def evaluate(node, true_facts):
    if node['op'] == 'fact':
        return node['fact_id'] in true_facts
    values = [evaluate(n, true_facts) for n in node['args']]
    return any(values) if node['op'] == 'any' else all(values)


class BrandenburgAUKM2026Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if BUNDLE.exists() and not (ROOT / 'data/measures').is_dir():
            b = json.loads(BUNDLE.read_text())
            measures, requirements, annotations, documents = (b[k] for k in ['measures','requirements','annotations','documents'])
            cls.assertions=b['assertions'];cls.issues=b['open_contexts'];cls.assignments=b['applicability_assignments'];cls.supplements=b['supplements'];cls.relations=b['relations']
        else:
            measures=[json.loads(p.read_text()) for p in (ROOT/'data/measures').glob('bb-2023-aukm-fp*-2026.json')]
            requirements=read('requirements.json');annotations=read('annotations.json');documents=read('documents.json')
            cls.assertions=read('classification_assertions.json')['assertions']
            cls.issues=read('classification_review.json')['open_contexts']
            cls.assignments=read('requirement_applicability.json')['assignments']
            cls.supplements=read('source_supplements.json')['sources']
            cls.relations=read('relations.json')
        cls.measures={m['code']:m for m in measures}
        cls.requirements={r['id']:r for r in requirements}
        cls.annotations={a['id']:a for a in annotations}
        cls.documents={d['id']:d for d in documents}

    def req(self, slug):
        return self.requirements[f'req-bb-{slug}-2026']

    def fact(self, slug, name):
        return next(f for f in self.req(slug)['structured']['facts'] if f['id']==f'fact-bb-{slug}-2026-{name}')

    def rules(self, slug):
        return self.req(slug)['structured']['rules']

    def test_only_five_actual_programmes_and_no_variant_inflation(self):
        self.assertEqual(set(self.measures), {'FP 3110','FP 3120','FP 3210','FP 3150','FP 3230'})
        self.assertEqual(sum(len(m['payments']) for m in self.measures.values()),22)
        for m in self.measures.values():
            self.assertEqual((m['region'],m['record_scope'],m['extraction_status']),('BB','measure','partial'))
            self.assertEqual(set(m['source_documents']), {
                'doc-supp-bb-aukm-biodiversitaet-2026',
                'doc-supp-bb-agrarfoerderantrag-2026',
                'doc-supp-bb-lds-maiantrag-2026',
            })
            self.assertTrue(all(p['conditions'] for p in m['payments']))

    def test_payment_rates_are_variant_bound_and_tree_payment_is_not_per_hectare(self):
        expected={'FP 3110':[40,49,59,97,104,111,130,146,165], 'FP 3120':[111,161,258,346],
                  'FP 3210':[150,156,170,180,305,320,1600], 'FP 3150':[8.5], 'FP 3230':[85]}
        for code,rates in expected.items():
            self.assertEqual(sorted(p['amount'] for p in self.measures[code]['payments']),rates)
        tree=self.measures['FP 3150']['payments'][0]
        self.assertEqual((tree['unit'],tree['basis'],tree['period']),('tree','tree','year'))
        self.assertEqual(self.fact('3150-payment','amount-tree')['unit'],'EUR/tree')
        self.assertEqual(sum(p['kind']=='addon' for p in self.measures['FP 3110']['payments']),8)
        self.assertEqual(sum(p['kind']=='addon' for p in self.measures['FP 3210']['payments']),2)

    def test_3110_base_requires_a_permitted_addon_and_addon_groups_are_incompatible(self):
        r=self.rules('3110-funding-structure')[0]
        self.assertEqual((r['kind'],r['implication']),('if','necessary_condition'))
        self.assertEqual(r['then']['fact_id'],self.fact('3110-funding-structure','addon-required')['id'])
        f=self.fact('3110-compatible-foundations','addon-group-exclusion')
        self.assertEqual(f['operator'],'prohibited')
        self.assertIn('Zusatz 1–3',f['scope']['basis'])
        self.assertIn('Zusatz 4–6',f['scope']['basis'])
        n=self.fact('3110-obligations','mineral-n-ban')
        self.assertEqual(n['subject']['normalized']['material'],'mineral_nitrogen_fertiliser')
        self.assertTrue(n['conditional'])

    def test_3110_dates_preserve_strict_before_after_boundaries(self):
        for name,value,op in [('z4-first-use','07-01','gt'),('z5-first-use','07-15','gt'),
                              ('z6-first-use','06-15','lt'),('z6-next-use','08-31','gt')]:
            f=self.fact('3110-zusatz-4-bis-6',name)
            self.assertEqual((f['value'],f['operator']),(value,op))
            self.assertTrue(f['conditional'])
        self.assertIn('in der Regel',self.fact('3110-care-date','care-date')['subject']['label'])
        shift=self.fact('3110-management-plans','shift-limit')
        self.assertEqual((shift['value'],shift['unit']),(4,'week'))
        self.assertIn('Naturschutzbehörde',shift['scope']['applies_when'])

    def test_3110_stocking_is_on_holding_grassland_only_for_sheep_goat_options(self):
        f=self.fact('3110-stocking','minimum-stocking')
        self.assertEqual((f['operator'],f['value'],f['unit']),('gte',0.3,'RGV/ha'))
        self.assertIn('Dauergrünlandfläche des Betriebs',f['scope']['basis'])
        self.assertIn('E1/E2',f['scope']['basis'])
        self.assertIn('3111B',f['scope']['applies_when']);self.assertIn('3111C',f['scope']['applies_when'])
        self.assertNotIn('3111A',f['scope']['applies_when'])
        classes={a['class_id'] for a in self.assertions if a.get('fact_id')==f['id'] and a['scheme']=='jrc'}
        self.assertEqual(classes,{'jrc:A8'})

    def test_jrc_classification_respects_grazing_and_partial_field_definitions(self):
        cases=[('3110-sward','tillage-ban','jrc:G25'),
               ('3110-zusatz-1-bis-3','z1-fert-ban','jrc:F1X'),
               ('3110-zusatz-1-bis-3','z3-fert-ban','jrc:F1X'),
               ('3210-bird-island-rest','fert-ban-rest','jrc:F14'),
               ('3210-bird-island-rest','psm-ban-rest','jrc:P24'),
               ('3210-light-field-rest','pesticide-ban','jrc:P2X'),
               ('3210-light-field-rest','mineral-fert-ban','jrc:F1X')]
        for slug,name,expected in cases:
            f=self.fact(slug,name)
            self.assertEqual({a['class_id'] for a in self.assertions if a.get('fact_id')==f['id'] and a['scheme']=='jrc'},{expected})

    def test_section_mowing_applies_to_first_use_with_finished_half_gap(self):
        share=self.fact('3110-section-mowing','mow-share');gap=self.fact('3110-section-mowing','mow-gap')
        self.assertEqual((share['value'],share['operator']),(50,'lte'))
        self.assertEqual((gap['value'],gap['operator'],gap['unit']),(10,'gte','day'))
        self.assertTrue(all('erste Nutzung' in f['scope']['applies_when'] for f in [share,gap]))
        exact=self.fact('3110-section-mowing-detail','completed-half-gap')
        self.assertIn('Abschluss',exact['subject']['label']);self.assertIn('Beginn',exact['subject']['label'])
        self.assertEqual(self.fact('3110-section-mowing-detail','grazing-not-substitute')['operator'],'prohibited')
        self.assertEqual(self.fact('3110-section-mowing-detail','later-use')['modality'],'permission')

    def test_grassland_use_is_grazing_or_mowing_and_removal_not_three_obligations(self):
        for slug in ['3110-annual-use','3210-temporary-grass-annual-use','3210-permanent-grass-annual-use']:
            r=self.req(slug)
            g=self.fact(slug,'graze');m=self.fact(slug,'mow');cut=self.fact(slug,'remove')
            main=next(x for x in r['structured']['rules'] if x['kind'] in {'require','if'})
            tree=main.get('body') or main['then']
            other={f['id'] for f in r['structured']['facts'] if f['id'] not in {g['id'],m['id'],cut['id']}}
            self.assertTrue(evaluate(tree,other|{g['id']}),slug)
            self.assertFalse(evaluate(tree,other|{m['id']}),slug)
            self.assertTrue(evaluate(tree,other|{m['id'],cut['id']}),slug)
            self.assertFalse(evaluate(tree,other),slug)
            for f in [g,m,cut]:
                self.assertTrue(f['conditional'])
                self.assertIn('Genutzter Teil',f['scope']['area'])
                self.assertIn('50 %' if slug.startswith('3210') else '10 %',f['scope']['area'])

    def test_3120_livestock_are_alternatives_and_general_cattle_stays_general(self):
        r=self.req('3120-variants')
        for prefix in ['heath-other','grass-other']:
            rule=next(x for x in r['structured']['rules'] if x['id'].endswith(prefix+'-requirements'))
            animals=[self.fact('3120-variants',prefix+'-'+a) for a in ['sheep','goat','equid']]
            base={f['id'] for f in r['structured']['facts'] if f['id'] not in {a['id'] for a in animals}}
            self.assertFalse(evaluate(rule['then'],base))
            for a in animals:self.assertTrue(evaluate(rule['then'],base|{a['id']}))
        mids={m['id'] for m in self.measures.values()}
        rows=[a for a in self.assertions if mids.intersection(a.get('measure_ids',[]))]
        self.assertFalse({'jrc-csp:DCOW','jrc-csp:OCAT','jrc-csp:HENS','jrc-csp:OPOU'} & {a['class_id'] for a in rows})
        equids=[a for a in rows if a['class_id']=='eurostat:animals:A1000']
        self.assertEqual(len(equids),2)
        self.assertTrue(all(a['context']['position']=='alternative' for a in equids))
        self.assertTrue(all(a['context']['applicability']=='conditional' for a in equids))

    def test_3120_gl_elp_exclusion_is_local_and_has_no_imported_fertiliser_ban(self):
        f=self.fact('3120-bindings','elp-exclusion')
        self.assertEqual(f['operator'],'prohibited')
        self.assertIn('NC 492',f['scope']['applies_when'])
        self.assertIn('3182',f['subject']['label']);self.assertIn('3111',f['subject']['label'])
        facts=[f for rid in self.measures['FP 3120']['requirement_ids'] for f in self.requirements[rid]['structured']['facts']]
        self.assertFalse(any(f['subject']['normalized'].get('action') in {'fertilise','apply_pesticides'} for f in facts))

    def test_fieldbird_island_geometry_keeps_parent_area_and_island_distinct(self):
        slug='3210-bird-island-geometry'
        p=self.fact(slug,'parent-area');i=self.fact(slug,'island-area')
        self.assertEqual((p['value'],p['unit'],p['operator']),(5,'ha','gte'))
        self.assertIn('Elternparzelle',p['scope']['basis'])
        self.assertEqual((i['value'],i['max_value'],i['unit']),(0.5,2,'ha'))
        self.assertIn('einzelne Feldvogelinsel',i['scope']['basis'])
        self.assertEqual((self.fact(slug,'island-width')['value'],self.fact(slug,'island-distance')['value']),(50,50))
        share=self.fact(slug,'island-share')
        self.assertEqual((share['operator'],share['value'],share['unit']),('lte',50,'percent'))
        self.assertIn('Summe',share['scope']['basis'])

    def test_light_field_requires_both_sowing_changes_and_width_only_for_strip(self):
        slug='3210-light-field'
        rows=self.fact(slug,'row-factor');seed=self.fact(slug,'seed-factor')
        self.assertEqual((rows['value'],seed['value']),(2,0.5))
        main=next(x for x in self.rules(slug) if x['id'].endswith('light-field-scope'))
        ids={f['id'] for f in self.req(slug)['structured']['facts']}
        self.assertTrue(evaluate(main['then'],ids))
        self.assertFalse(evaluate(main['then'],ids-{rows['id']}))
        self.assertFalse(evaluate(main['then'],ids-{seed['id']}))
        geometry=next(x for x in self.rules(slug) if x['id'].endswith('geometry-choice'))
        whole=self.fact(slug,'whole-plot');strip=self.fact(slug,'strip');width=self.fact(slug,'strip-width')
        self.assertTrue(evaluate(geometry['then'],{whole['id']}))
        self.assertFalse(evaluate(geometry['then'],{strip['id']}))
        self.assertTrue(evaluate(geometry['then'],{strip['id'],width['id']}))
        self.assertEqual((width['value'],width['max_value'],width['unit']),(10,50,'m'))
        limit=self.fact(slug,'holding-arable-ceiling')
        self.assertEqual(limit['value'],4);self.assertIn('Betriebs',limit['scope']['basis'])
        self.assertEqual(self.fact(slug,'maize-codes-excluded')['value'],['171','411'])

    def test_fieldbird_rest_begins_on_march_first_not_any_later_date(self):
        f=self.fact('3210-bird-island-rest','rest-start')
        self.assertEqual((f['operator'],f['value'],f['unit']),('eq','03-01','month_day'))
        self.assertIn('Ernte der angrenzenden Hauptfrucht',f['scope']['time_basis'])
        for name in ['fert-ban-rest','psm-ban-rest']:
            f=self.fact('3210-bird-island-rest',name)
            self.assertEqual(f['operator'],'prohibited')
            self.assertIn('Bewirtschaftungsruhe',f['scope']['time_basis'])
            self.assertTrue(f['conditional'])

    def test_conversion_has_nitrogen_ban_but_conditional_other_minerals(self):
        excluded=self.fact('3210-temporary-grass','previous-crop-exclusion')
        self.assertEqual(excluded['value'],['422','424','433'])
        self.assertIn('3214',excluded['scope']['applies_when'])
        for slug in ['3210-temporary-grass','3210-permanent-conversion']:
            f=self.fact(slug,'nitrogen-ban')
            self.assertEqual((f['operator'],f['subject']['normalized']['material']),('prohibited','nitrogen_fertiliser'))
        for slug in ['3210-temporary-grass-minerals','3210-permanent-grass-minerals']:
            f=self.fact(slug,'mineral-permission');age=self.fact(slug,'soil-test-age')
            self.assertEqual(f['value'],['P','K','Mg','Kalk','Mikronährstoffe'])
            self.assertEqual((age['operator'],age['value'],age['unit']),('lte',24,'month'))
            self.assertIn('unter Gehaltsklasse',self.fact(slug,'soil-below-c')['value'])
            self.assertTrue(f['conditional'] and age['conditional'])
        self.assertEqual(self.fact('3210-temporary-grass-land-status','land-status')['value'],'Ackerland')
        self.assertEqual(self.fact('3210-permanent-grass-land-status','land-status')['value'],'Dauergrünland')

    def test_orchard_density_expected_stem_height_and_cuttings_delay(self):
        f=self.fact('3150-eligibility','tree-density')
        self.assertEqual((f['operator'],f['value'],f['max_value'],f['unit']),('between',40,100,'tree/ha'))
        h=self.fact('3150-high-stem','stem-height')
        self.assertEqual((h['operator'],h['value'],h['unit']),('gte',1.8,'m'))
        self.assertIn('zu erwartende',h['scope']['basis'])
        self.assertIn('Nachpflanzung',h['scope']['applies_when'])
        delay=self.fact('3150-cuttings-delay','cuttings-delay')
        self.assertEqual((delay['operator'],delay['value'],delay['unit']),('gte',3,'day'))
        self.assertEqual(self.fact('3150-maintenance','first-cut-year')['value'],[1,2])

    def test_orchard_annual_understory_has_its_ten_percent_exception(self):
        f=self.fact('3150-maintenance','annual-understory')
        self.assertEqual(f['exception_status'],'documented')
        self.assertIn('10 %',f['scope']['area'])
        self.assertEqual(len(f['exceptions']),1)
        exception=f['exceptions'][0]
        self.assertIn('jährlich wechseln',exception['label'])
        self.assertIn('alle zwei Jahre',exception['label'])
        r=next(r for r in self.rules('3150-maintenance') if r['kind']=='unless')
        self.assertEqual(r['body']['fact_id'],f['id'])

    def test_legume_codes_remain_twelve_and_mixture_threshold_is_seed_weight(self):
        f=self.fact('3230-crops','land-use-code')
        self.assertEqual(f['operator'],'in')
        self.assertEqual(set(f['value']),{'210','211','212','220','221','222','230','240','250','330','635','645'})
        self.assertNotIn('213',f['value'])
        mix=self.fact('3230-mixture','legume-seed-share')
        self.assertEqual((mix['operator'],mix['value'],mix['unit']),('gte',60,'percent'))
        self.assertIn('Gewichtsanteil an Aussaatmenge',mix['scope']['basis'])
        self.assertIn('NC 250',mix['scope']['applies_when'])
        self.assertTrue(mix['conditional'])

    def test_legume_nitrogen_limit_is_only_for_establishment_and_organic_excluded(self):
        f=self.fact('3230-establishment-n','n-ceiling')
        self.assertEqual((f['operator'],f['value'],f['unit']),('lte',30,'kg_N/ha/year'))
        self.assertIn('Bestandsetablierung',f['scope']['applies_when'])
        self.assertTrue(f['conditional'])
        self.assertEqual(self.fact('3230-eligibility','organic-excluded')['operator'],'prohibited')
        self.assertEqual(self.fact('3230-non-n-minerals','soil-test-age')['value'],24)
        self.assertIn('S',self.fact('3230-non-n-minerals','allowed-minerals')['value'])

    def test_commitment_duration_depends_on_start_and_notice_is_working_days(self):
        for name,years in [('2023-2024',5),('2025',4),('2026',3)]:
            f=self.fact('all-commitment-duration','duration-'+name)
            self.assertEqual((f['value'],f['unit']),(years,'year'))
            self.assertTrue(f['conditional'])
        notice=self.fact('all-force-majeure','force-notice')
        self.assertEqual((notice['value'],notice['unit']),(15,'working_day'))
        self.assertIn('in der Lage',notice['scope']['time_basis'])
        self.assertEqual(self.fact('all-payment-date-2026','payment-date-2026')['value'],'2026-05-15')

    def test_advice_is_unequivocal_only_for_abc_and_conflicts_keep_both_sources(self):
        rid=self.req('abc-nature-advice')['id']
        assigned=next(a['measure_ids'] for a in self.assignments if a['requirement_id']==rid)
        self.assertEqual(set(assigned),{self.measures[c]['id'] for c in ['FP 3110','FP 3120','FP 3210']})
        for slug in ['3150-advice-edition-conflict','3230-nc213-edition-conflict',
                     '3210-conversion-edition-conflict','3210-conversion-sowing-conflict','all-late-application-conflict']:
            r=self.req(slug)
            self.assertEqual(r['review']['status'],'reviewed_ambiguous')
            self.assertFalse(r['structured']['facts'])
            self.assertEqual(len({self.annotations[a]['doc'] for a in r['source_refs']}),2)

    def test_matrix_relations_preserve_source_locations_and_unresolved_payment(self):
        issue=next(x for x in self.issues if x['id']=='open-bb-combination-matrix-2026')
        self.assertEqual(issue['status'],'applicability_open')
        self.assertIn('xlsx',issue['dependency'].casefold())
        mids={m['id'] for m in self.measures.values()}
        rows=[r for r in self.relations if any(mid in json.dumps(r,ensure_ascii=False) for mid in mids)]
        self.assertEqual(len(rows),93)
        for row in rows:
            self.assertEqual(row['source_locator']['format'],'xlsx')
            self.assertTrue(row['source_locator']['worksheet'])
            self.assertTrue(row['source_locator']['ranges'])
            self.assertEqual(row['combination']['mode'],'not_determined')
            self.assertTrue(row['conditional'])
            self.assertEqual(row['scope'],'same_area')

    def test_evidence_anchors_hashes_and_applicability_stay_on_original_sources(self):
        assigned={(m,a['requirement_id']) for a in self.assignments for m in a.get('measure_ids',[])}
        for m in self.measures.values():
            for rid in m['requirement_ids']:
                self.assertIn((m['id'],rid),assigned)
                r=self.requirements[rid]
                self.assertEqual(r['review']['input_sha256'],hashlib.sha256(r['text'].encode()).hexdigest())
                for f in r['structured']['facts']:
                    ev=f['evidence'];s=ev['source_span']
                    self.assertEqual(ev['quote'],r['text'][s['start']:s['end']])
                    for aid in ev['source_refs']:
                        a=self.annotations[aid]
                        self.assertIn(a['doc'],m['source_documents'])
                        self.assertTrue(a['text_runs'] and a['boxes'])
                        self.assertEqual(a['locator_status'],'source_lines')
        for a in self.assertions:
            if a['id'].startswith('cla-bb-'):
                self.assertEqual((a['status'],a['context']['review']['human']),('proposed','not_reviewed'))

    def test_source_inventory_records_five_imported_programmes_and_excludes_fgh(self):
        source=next(x for x in self.supplements if x['document_id']=='doc-supp-bb-aukm-biodiversitaet-2026')
        imported={x['code'] for x in source['inventory'] if x['status']=='already_present'}
        outside={x['code'] for x in source['inventory'] if x['status']=='not_imported'}
        self.assertEqual(imported,set(self.measures))
        self.assertEqual(outside,{'FP 3180','FP 3160','FP 3170'})
        self.assertEqual(self.documents[source['document_id']]['page_count'],33)
        self.assertEqual(self.documents['doc-supp-bb-agrarfoerderantrag-2026']['page_count'],120)


if __name__=='__main__':
    unittest.main()
