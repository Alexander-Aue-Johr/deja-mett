"""Cross-procedure applicability, sanctions and combination links."""
import unittest
from th_kulap_2023_support import GrasslandData, AuditData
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
