"""Cross-procedure applicability, sanctions and combination links."""
import unittest
from th_kulap_2023_support import GrasslandData, AuditData, read
from th_kulap_2023_arable_support import ArableData


class CombinationAndApplicabilityTests(GrasslandData, unittest.TestCase):
    def test_oel1_oel2_s_payments_do_not_turn_into_be_base(self):
        for slug in ('oel1', 'oel2'):
            rows = self.measures[slug]['payments']
            gl = [p for p in rows if 'gl-base' in p['id']]
            self.assertEqual(len(gl), 1)
            self.assertEqual(gl[0]['kind'], 'base')
            self.assertTrue(any('gl-oer4' in p['id'] and p['kind']=='alternative' for p in rows))
            self.assertTrue(any('al-oer6' in p['id'] and p['kind']=='alternative' for p in rows))
        self.assertEqual(self.measures['s']['payments'][0]['unit'], 'tree')
        self.assertEqual(self.measures['s']['payments'][0]['amount'], 20)
        self.assertNotEqual(self.measures['s']['payments'][0]['unit'], self.measures['be']['payments'][0]['unit'])


    def test_common_applicability_is_scoped_and_every_p02_text_has_link(self):
        active = {(mid, a['requirement_id']) for a in self.applicability['assignments']
                  if a.get('lifecycle', {}).get('status') != 'superseded' for mid in a['measure_ids']}
        for fam in ('m', 'w', 'h', 'be', 'g', 'k'):
            m = self.measures[fam]
            self.assertTrue(all((m['id'], rid) in active for rid in m['requirement_ids']))
            self.assertTrue(any(rid.startswith('req-th-p02-'+fam+'-') for rid in m['requirement_ids']))
            for irrelevant in ('req-th-kultur-hauptfruchtstellung-2023', 'req-th-private-beschraenkungen-2023',
                               'req-th-definitionen-ackerland-2023', 'req-th-dokumentation-acker-2023'):
                self.assertNotIn(irrelevant, m['requirement_ids'])
                self.assertNotIn((m['id'], irrelevant), active)
        self.assertIn('req-th-unb-abstimmung-2023', self.measures['m']['requirement_ids'])
        self.assertNotIn('req-th-unb-abstimmung-2023', self.measures['sg']['requirement_ids'])


    def test_cross_package_source_footnotes_replace_or_add_not_both(self):
        s=self.requirements['req-th-p01-kulap-kombination-s-be-2023']
        o=self.requirements['req-th-p01-kulap-kombination-oelgl-be-2023']
        self.assertEqual(s['structured']['rules'][0]['kind'], 'if')
        self.assertEqual(o['structured']['rules'][0]['kind'], 'if')
        self.assertIn('additiv', s['text'])
        self.assertIn('anstelle der Zuwendung', o['text'])
        self.assertIn('zuzüglich', o['text'])
        self.assertIn('ÖLGL-Zuwendung', self.measures['be']['payments'][0]['conditions'])
        self.assertIn('ERSETZT', self.measures['be']['payments'][0]['conditions'])
        for fam in ('m','w','h','be'):
            self.assertIn(s['id'], self.measures[fam]['requirement_ids'])
            self.assertIn(o['id'], self.measures[fam]['requirement_ids'])
        self.assertIn(s['id'], self.measures['s']['requirement_ids'])
        self.assertIn(o['id'], self.measures['oel1']['requirement_ids'])
        self.assertIn(o['id'], self.measures['oel2']['requirement_ids'])



class AidScopeTests(ArableData, unittest.TestCase):
    def test_part_two_aid_conditions_do_not_spread_to_part_one(self):
        for slug, measure in self.measures.items():
            with self.subTest(slug=slug):
                self.assertEqual('req-th-p01-teil2-kmu-aid-2023' in measure['requirement_ids'],
                                 slug in ('f1', 'f2', 'f3', 's'))



class AuditedScopeTests(AuditData, unittest.TestCase):
    def test_unb_performance_parameters_keep_the_explicit_exceptions(self):
        requirement = self.reqs['req-th-unb-abstimmung-2023']
        fact = next(f for f in requirement['structured']['facts']
                    if f['id'] == 'fact-th-unb-leistungsparameter-b-st-u-2023')
        expected = {'b', 'ra', 'st', 'u', 'm', 'w', 'h', 'be', 'g', 's'}
        self.assertEqual(set(fact['applies_to']['measure_ids']),
                         {'th-2023-kulap-' + code + '-2023' for code in expected})
        # The performance-parameter exception does not remove the separate
        # advance consultation requirement, and it must not pull K1 into K2.
        for code in ('R', 'F1', 'F2', 'F3'):
            self.assertIn(requirement['id'], self.measures[code]['requirement_ids'])
        self.assertNotIn(requirement['id'], self.measures['K']['requirement_ids'])

    def test_annual_activity_keeps_flower_and_fallow_area_alternatives(self):
        requirement = self.reqs['req-th-foerderflaechen-thueringen-2023']
        facts = {f['id']: f for f in requirement['structured']['facts']}
        excluded = {'th-2023-kulap-' + code + '-2023' for code in ('b', 'st', 'f3')}
        expected = {measure['id'] for measure in self.measures.values()} - excluded
        for fid in ('fact-th-landwirtschaftliche-taetigkeit-2023',
                    'fact-th-taetigkeit-vor-16nov-2023'):
            with self.subTest(fact=fid):
                self.assertTrue(facts[fid]['conditional'])
                self.assertEqual(set(facts[fid]['applies_to']['measure_ids']), expected)
                self.assertIn('F2 außerhalb', facts[fid]['scope']['applies_when'])
        alternative = facts['fact-th-blueh-schonflaechen-sonderzweig-2023']
        self.assertEqual(set(alternative['applies_to']['measure_ids']),
                         {'th-2023-kulap-' + code + '-2023' for code in ('b', 'st', 'f2', 'f3')})
        self.assertIn('Bei F2 ausschließlich Blühstreifen', alternative['scope']['applies_when'])

    def test_annual_measure_area_uses_strict_fifteen_percent_adjustment_boundary(self):
        for slug, codes in [('sg-e2', {'SG', 'E2'}), ('oel', {'ÖL1', 'ÖL2'})]:
            with self.subTest(group=slug):
                requirement = self.reqs[self.request(slug + '-jahresumfang')]
                expected = {self.measures[code]['id'] for code in codes}
                assigned = {mid for assignment in self.assignments
                            if assignment['requirement_id'] == requirement['id']
                            and assignment.get('lifecycle', {}).get('status') != 'superseded'
                            for mid in assignment['measure_ids']}
                linked = {measure['id'] for measure in self.measures.values()
                          if requirement['id'] in measure['requirement_ids']}
                self.assertEqual(assigned, expected)
                self.assertEqual(linked, expected)
                facts = {fact['id']: fact for fact in requirement['structured']['facts']}
                prefix = 'fact-th-audit-' + slug + '-'
                permitted = facts[prefix + 'jahresvariation-2023']
                limit = facts[prefix + 'unterschreitung-bis15-2023']
                trigger = facts[prefix + 'unterschreitung-ueber15-2023']
                adjustment = facts[prefix + 'bewilligung-anpassen-2023']
                # Exactly 15 percent is still within the source tolerance; the
                # authority adjustment applies only to a greater shortfall.
                self.assertEqual((limit['operator'], limit['value'], limit['unit']),
                                 ('lte', 15, 'percent'))
                self.assertEqual((trigger['operator'], trigger['value'], trigger['unit']),
                                 ('gt', 15, 'percent'))
                self.assertEqual(permitted['modality'], 'permission')
                self.assertTrue(permitted['conditional'])
                self.assertTrue(all(fact['temporal']['recurrence'] == 'year'
                                    for fact in facts.values()))
                self.assertIn('bewilligte', limit['scope']['denominator'])
                self.assertEqual(adjustment['scope']['actor'], 'Bewilligungsbehörde')
                self.assertEqual(adjustment['scope']['target'],
                                 'im Auszahlungsantrag beantragte Fläche')
                rules = {rule['id']: rule for rule in requirement['structured']['rules']}
                necessary = rules['rule-th-audit-' + slug + '-jahresvariation-grenze-2023']
                self.assertEqual(necessary['implication'], 'necessary_condition')
                self.assertEqual(necessary['condition']['fact_id'], permitted['id'])
                self.assertEqual(necessary['then']['fact_id'], limit['id'])
                consequence = rules['rule-th-audit-' + slug + '-jahresumfang-anpassung-2023']
                self.assertEqual(consequence['condition']['fact_id'], trigger['id'])
                self.assertEqual(consequence['then']['fact_id'], adjustment['id'])
                self.assertTrue(all(rule['evaluation'] == 'requires_context'
                                    for rule in rules.values()))
                if slug == 'oel':
                    self.assertIn('Gesamtzahl', limit['scope']['denominator'])
                    self.assertIn('über alle Zahlungskulturgruppen', limit['scope']['denominator'])
                else:
                    # Preserve the printed cross-reference anomaly instead of
                    # moving these expressly named procedures into Part 2.
                    self.assertIn('SG und E2 des Teils 2', requirement['text'])

    def test_organic_excess_area_keeps_lowest_rate_order_and_discretion(self):
        requirement = self.reqs[self.request('oel-ueberschreitungsreihenfolge')]
        expected = {self.measures[code]['id'] for code in ('ÖL1', 'ÖL2')}
        assigned = {mid for assignment in self.assignments
                    if assignment['requirement_id'] == requirement['id']
                    and assignment.get('lifecycle', {}).get('status') != 'superseded'
                    for mid in assignment['measure_ids']}
        self.assertEqual(assigned, expected)
        self.assertEqual({measure['id'] for measure in self.measures.values()
                          if requirement['id'] in measure['requirement_ids']}, expected)
        facts = {fact['id']: fact for fact in requirement['structured']['facts']}
        trigger = facts['fact-th-audit-oel-beantragte-summe-ueber-bewilligt-2023']
        excluded = facts['fact-th-audit-oel-geringster-satz-nicht-beihilfefaehig-2023']
        self.assertTrue(trigger['value'])
        self.assertIn('bewilligter Gesamtzahl', trigger['scope']['comparison'])
        self.assertEqual(excluded['value'], 'nicht beihilfeberechtigt')
        self.assertIn('Beihilfesatz am geringsten', excluded['scope']['selection'])
        self.assertTrue(excluded['conditional'])
        rule = requirement['structured']['rules'][0]
        self.assertEqual(rule['condition']['fact_id'], trigger['id'])
        self.assertEqual(rule['then']['fact_id'], excluded['id'])
        self.assertEqual(rule['evaluation'], 'requires_context')
        # A higher annual payout remains subject to the existing discretion
        # clause; no positive payment entitlement follows from these facts.
        self.assertIn('nur unter Maßgabe der Nummer 1.3', requirement['text'])
        self.assertTrue(all(fact['modality'] == 'condition' for fact in facts.values()))

    def test_matrix_payment_footnotes_do_not_become_unconditional_sums(self):
        for rid in ('rel-th-kulap-f2-e1-2023', 'rel-th-kulap-f2-e2-2023',
                    'rel-th-kulap-be-s-2023', 'rel-th-kulap-be-oel1gl-2023',
                    'rel-th-kulap-ra-erschwernisausgleich-pflanzenschutz-2023'):
            with self.subTest(relation=rid):
                self.assertEqual(self.rels[rid]['scope'], 'same_area')
                self.assertEqual(self.rels[rid]['combination']['mode'], 'not_determined')
                self.assertTrue(self.rels[rid]['source_refs'])
        self.assertIn('ANSTELLE', self.rels['rel-th-kulap-be-oel1gl-2023']['description'])
        self.assertIn('bewilligtes Förderobjekt', self.rels['rel-th-kulap-be-s-2023']['description'])
        ra = self.rels['rel-th-kulap-ra-erschwernisausgleich-pflanzenschutz-2023']['description']
        self.assertIn('RA12, RA22 und RA32', ra)
        self.assertIn('RA11, RA21 und RA31 sind ausgeschlossen', ra)
        self.assertEqual(self.rels['rel-th-kulap-e1-e2-2023']['type'], 'incompatible')

    def test_oer_f2_exclusion_and_be_base_area_are_explicit(self):
        relations = {r['id']: r for r in read('relations.json')}
        f2 = relations['rel-th-oer-f2-oer2-2023']
        self.assertEqual(f2['combination']['mode'], 'not_determined')
        self.assertIn('auf genau diesen F2-Blühteilflächen', f2['description'])
        for code in ('oer4', 'oer5', 'oer7'):
            relation = relations['rel-th-oer-be-' + code + '-2023']
            self.assertEqual(relation['combination']['mode'], 'not_determined')
            self.assertIn('bewilligten Vorhaben M, W oder H', relation['description'])
            self.assertIn('gleicher Laufzeit', relation['description'])

    def test_variant_tables_and_k_label_uncertainty_remain_visible(self):
        for family, code in (('oel1', 'ÖL1'), ('oel2', 'ÖL2')):
            requirement = self.reqs['req-th-review-' + family + '-kombinationsmatrix-2023']
            self.assertIn(requirement['id'], self.measures[code]['requirement_ids'])
            for variant in ('AL', 'GL', 'FH', 'DK'):
                self.assertIn(code + variant, requirement['text'])
            self.assertEqual(requirement['structured']['rules'], [])
        k = self.reqs['req-th-review-k-kombinationsmatrix-2023']
        self.assertEqual(k['review']['status'], 'reviewed_ambiguous')
        self.assertIn('K2-Reichweite bleibt offen', k['review']['reason'])
        self.assertEqual(self.rels['rel-th-kulap-sg-k-2023']['status'], 'unresolved')

    def test_change_matrix_is_directed_and_distinct_from_management_steps(self):
        text = self.reqs['req-th-anlage-4-massnahmenwechsel-2023']['text']
        lines = text.splitlines()
        header = next(line for line in lines if line.startswith('von / zu\t'))
        columns = header.split('\t')[1:]
        rows = {parts[0]: parts[1:] for line in lines
                if '\t' in line and (parts := line.split('\t'))[0] in columns}
        self.assertEqual(len(columns), 20)
        self.assertEqual(set(rows), set(columns))
        self.assertTrue(all(len(values) == 20 for values in rows.values()))
        self.assertEqual(rows['M11'][columns.index('W12')], 'X')
        self.assertEqual(rows['W12'][columns.index('M11')], '')
        self.assertIn('2028', text)
        self.assertIn('für die Restlaufzeit', text)
        specific = self.reqs['req-th-p01-f1-massnahmenwechsel-f2-f3-2023']
        self.assertIn('F1 in jeweils ein Förderobjekt', specific['text'])
        self.assertIn('F2 oder F3', specific['text'])
        self.assertNotIn('ÖL1', specific['text'])

    def test_k1_conversion_columns_keep_age_scope_and_production_units(self):
        requirement = self.reqs['req-th-p02-k-17-2023']
        factors = {f['id']: f for f in requirement['structured']['facts']
                   if f['id'].startswith('fact-th-review-k1-')}
        self.assertEqual(len(factors), 31)  # 18 GVE + 13 populated RGV source cells.
        expected = {'gve-tierklasse-01': 0.30, 'rgv-tierklasse-01': 0.10,
                    'gve-tierklasse-06': 0.50, 'rgv-tierklasse-06': 0.25}
        for suffix, value in expected.items():
            self.assertEqual(factors['fact-th-review-k1-' + suffix + '-2023']['value'], value)
        for index in range(8, 13):
            self.assertNotIn(f'fact-th-review-k1-rgv-tierklasse-{index:02d}-2023', factors)
        for fact in factors.values():
            self.assertEqual(fact['modality'], 'definition')
            self.assertEqual(fact['scope']['applies_when_variant'], 'K1')
            self.assertEqual(fact['scope']['not_applicable_variant'], 'K2')
            self.assertIn('Auswahlreihung', fact['scope']['phase'])
            if 'Prod.einheit' in fact['scope']['applies_to']:
                self.assertTrue(fact['unit'].endswith('/production_unit'))
        self.assertNotIn(requirement['id'], self.measures['H']['requirement_ids'])

    def test_stage5_scope_and_full_holding_recovery(self):
        rid=self.request('sanktion-stufe5-gesamtbewilligung')
        assigned={m for a in self.assignments if a['requirement_id']==rid for m in a['measure_ids']}
        self.assertEqual(assigned,{'th-2023-kulap-'+slug+'-2023' for slug in ('sg','e2','oel1','oel2')})
        rule=self.reqs[rid]['structured']['rules'][0]
        self.assertEqual((rule['kind'],rule['condition']['op'],rule['then']['op']),('if','fact','all'))
        self.assertEqual(self.reqs[rid]['structured']['facts'][0]['value'],5)


    def test_unb_stated_for_k2_but_not_unconditionally_for_k1(self):
        mid=self.measures['K']
        self.assertNotIn('req-th-unb-abstimmung-2023',mid['requirement_ids'])
        rid=self.request('k2-unb-abstimmung-variantenbindung')
        self.assertIn(rid,mid['requirement_ids'])
        f=self.reqs[rid]['structured']['facts'][0]
        self.assertEqual((f['scope']['applies_when_variant'],f['scope']['not_applicable_variant']),('K2','K1'))


    def test_relations_resolve_only_exact_family_codes_keep_prohibitions_and_payment_rules(self):
        for code in ('sg','ra','f1','f2','f3','e1','e2','m','w','h','be','g','k','s'):
            for from_code in ('b','st','r','u'):
                rid='rel-th-kulap-'+from_code+'-'+code+'-2023'
                # Some pairs absent from source matrix due to self/inapplicable context.
                if rid in self.rels:
                    rel=self.rels[rid]
                    self.assertEqual(rel['to'],'th-2023-kulap-'+code+'-2023')
                    self.assertNotIn('target_external',rel)
                    self.assertTrue(rel['source_refs'])
        for rid,rel in self.rels.items():
            if rel.get('target_external',{}).get('code','').startswith(('ÖL1','ÖL2','ÖR')):
                self.assertIsNone(rel['to'],rid+' was erroneously flattened from a conditional variant')
        rel=self.rels['rel-th-kulap-r-sg-2023']
        self.assertEqual((rel['type'],rel['combination']['mode']),('combinable','higher_only'))
        self.assertEqual(self.rels['rel-th-kulap-r-ra-2023']['type'],'incompatible')



if __name__ == '__main__':
    unittest.main()
