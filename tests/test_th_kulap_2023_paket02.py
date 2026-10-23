"""Quellenbasierte, fehlinterpretationssensitive TH-2023-Grünlandregressionen.

Datenstand: KULAP-Erstfassung 21.12.2022, ThürStAnz 6/2023.
Diese Tests prüfen Modellsemantik; sie sind keine behördliche Fachfreigabe.
"""
from __future__ import annotations
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


class TH2023Paket02SemanticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.requirements = {r['id']: r for r in read('data/requirements.json')}
        cls.applicability = read('data/requirement_applicability.json')
        cls.measures = {family: read(f'data/measures/th-2023-kulap-{family}-2023.json')
                        for family in ['b', 'st', 'r', 'u', 'ra', 'sg', 'e1', 'e2', 'f1', 'f2', 'f3', 's', 'oel1', 'oel2', 'm', 'w', 'h', 'be', 'g', 'k']}

    def req(self, fam, num):
        return self.requirements[f'req-th-p02-{fam}-{num:02d}-2023']

    def fact(self, fam, num, suffix):
        return next(f for f in self.req(fam, num)['structured']['facts']
                    if f['id'] == f'fact-th-p02-{fam}-{suffix}-2023')

    @staticmethod
    def matches(facts, slope):
        for f in facts:
            if not any(k in f['id'] for k in ('hang-min', 'hang-max')):
                continue
            val = f['value']
            result = {'lt': slope < val, 'lte': slope <= val, 'gte': slope >= val, 'gt': slope > val}[f['operator']]
            if not result:
                return False
        return True

    def test_slope_stage_boundary_15_25_and_payments_are_exclusive(self):
        cases = {
            'm': ([(9, 22), (10, 23), (11, 24)], [325, 375, 400, 450, 500, 550]),
            'w': ([(9, 23), (10, 24), (11, 25)], [300, 350, 350, 400, 425, 475]),
            'h': ([(10, 25), (11, 26), (12, 27)], [400, 450, 475, 550, 575, 625]),
        }
        for fam, (stages, expected_amounts) in cases.items():
            pay = self.measures[fam]['payments']
            self.assertEqual([x['amount'] for x in pay], expected_amounts, fam)
            self.assertTrue(all(x['kind'] == 'alternative' and 'nicht additiv' in x['conditions'] for x in pay))
            for slope, expected_stage in [(0, 0), (14.9999, 0), (15, 1), (24.999, 1), (25, 2), (47, 2)]:
                eligible = [i for i, pair in enumerate(stages)
                            if self.matches(self.req(fam, pair[0])['structured']['facts'], slope)]
                self.assertEqual(eligible, [expected_stage], (fam, slope, eligible))
                for num in stages[expected_stage]:
                    self.assertTrue(self.matches(self.req(fam, num)['structured']['facts'], slope))

    def test_w_species_are_disjunction_not_four_concurrent_herds(self):
        f = self.fact('w', 12, 'weidetiere-alternativ')
        self.assertEqual(f['operator'], 'in')
        self.assertEqual(set(f['value']), {'Rinder', 'Pferde', 'Schafe', 'Ziegen'})
        for species in f['value']:
            self.assertIn(species, f['value'])
        self.assertNotIn('required simultaneously', str(f).lower())
        self.assertEqual(self.fact('w', 12, 'nutzung-frequenz')['value'], 1)
        self.assertEqual(self.fact('w', 12, 'nutzung-frequenz')['scope']['time_basis'], 'je Kalenderjahr')

    def test_h_livestock_density_species_annual_usage_and_one_time_care(self):
        f = self.fact('h', 8, 'tierbesatz-min')
        self.assertEqual((f['operator'], f['value'], f['unit']), ('gte', 0.5, 'GVE/ha'))
        self.assertIn('H-Verpflichtungsfläche', f['scope']['denominator'])
        self.assertEqual(set(self.fact('h', 8, 'schafe-ziegen-alternativ')['value']), {'Schafe', 'Ziegen'})
        self.assertEqual(self.fact('h', 13, 'huete-frist')['value'], '08-30')
        self.assertEqual(self.fact('h', 14, 'zweitschnitt-ab')['value'], '07-01')
        self.assertEqual(self.fact('h', 23, 'nachpflege-einmal-laufzeit')['scope']['time_basis'],
                         'gesamter Verpflichtungszeitraum, nicht jährlich')

    def test_m_two_altitude_windows_and_schonflaeche_per_einzelflaeche(self):
        low = self.fact('m', 14, 'tiefland-altitude')
        high = self.fact('m', 14, 'mittelgebirge-altitude')
        self.assertEqual((low['operator'], low['value'], high['operator'], high['value']), ('lt', 400, 'gte', 400))
        self.assertEqual(self.fact('m', 14, 'tiefland-ruhe-ende')['value'], '06-10')
        self.assertEqual(self.fact('m', 14, 'mittelgebirge-ruhe-ende')['value'], '06-20')
        self.assertEqual(self.fact('m', 16, 'schonruhe-ende-tief')['value'], '07-10')
        self.assertEqual(self.fact('m', 16, 'schonruhe-ende-berg')['value'], '07-20')
        f = self.fact('m', 16, 'schonflaeche-anteil')
        self.assertEqual((f['operator'], f['value'], f['unit']), ('gte', 10, 'percent'))
        self.assertIn('Einzelfläche', f['scope']['denominator'])
        self.assertTrue(self.fact('m', 30, 'management-schon-20')['conditional'])
        self.assertTrue(self.fact('m', 30, 'management-schon-30')['conditional'])
        self.assertIn('ODER', self.fact('m', 30, 'management-schon-30')['scope']['applies_when'])

    def test_m_management_options_are_selected_not_a_fivefold_obligation(self):
        options = [self.fact('m', i, 'management-option-'+str(i)) for i in range(27, 32)]
        self.assertTrue(all(f['conditional'] and f['operator'] == 'permitted' for f in options))
        self.assertTrue(all('mindestens eine Option aus a–e, nicht alle fünf' in f['scope']['applies_when'] for f in options))

    def test_w_h_g_management_variants_conditional_on_selected_level(self):
        for fam, selector, choices, variants in (
            ('w', 26, (27, 28), 'W12/W22/W32'),
            ('h', 28, (29, 30), 'H12/H22/H32'),
            ('g', 24, (25, 26), 'G2'),
        ):
            self.assertEqual(self.fact(fam, selector, 'management-nur-zusatz')['scope']['applies_when'], variants)
            for num in choices:
                f = self.fact(fam, num, f'management-option-{num}')
                self.assertTrue(f['conditional'])
                self.assertIn(variants, f['scope']['applies_when'])

    def test_g_site_density_mowing_limit_and_strict_high_altitude(self):
        self.assertEqual(self.fact('g', 8, 'foerderobjekt-min')['value'], 5)
        f = self.fact('g', 12, 'besatzdichte-unter-und-ober')
        self.assertEqual((f['operator'], f['value'], f['max_value'], f['unit']), ('between', 0.1, 0.8, 'GVE/ha'))
        high = self.fact('g', 12, 'hoehenlage-sonderregel')
        self.assertEqual((high['operator'], high['value']), ('gt', 400))
        self.assertFalse(400 > high['value'])  # at exactly 400m the special >400m rule does NOT trigger
        self.assertTrue(400.01 > high['value'])
        f = self.fact('g', 13, 'mahd-anteil-max')
        self.assertEqual((f['operator'], f['value']), ('lte', 20))
        self.assertIn('Nettogrünlandfläche', f['scope']['denominator'])
        self.assertEqual((self.fact('g', 13, 'mahd-schnitte-max')['value'],
                          self.fact('g', 13, 'mahd-schnitte-max')['unit']), (2, 'event'))

    def test_be_requires_parent_m_or_w_or_h_and_identical_term_for_both_stages(self):
        be = self.measures['be']['payments'][0]
        self.assertEqual((be['kind'], be['amount'], be['unit']), ('supplement', 50, 'ha'))
        for rid, prefix in [(4, 'antrag'), (7, 'auszahlung')]:
            rules = self.req('be', rid)['structured']['rules']
            self.assertEqual(len(rules), 1)
            self.assertEqual(rules[0]['body']['op'], 'all')
            fact_ids = {x['fact_id'] for x in rules[0]['body']['args']}
            eligible = self.fact('be', rid, 'beantragte-grundmassnahme' if rid == 4 else 'bewilligte-grundmassnahme')
            term = self.fact('be', rid, 'gleiche-laufzeit-beantragt' if rid == 4 else 'gleiche-laufzeit-bewilligt')
            self.assertEqual(set(eligible['value']), {'M', 'W', 'H'})
            self.assertEqual((term['operator'], term['value']), ('eq', 'identisch'))
            self.assertEqual(fact_ids, {eligible['id'], term['id']})
            for parent in ('M', 'W', 'H'):
                self.assertTrue((parent in eligible['value']) and term['value'] == 'identisch')
            for other in ('B', 'K', 'ÖL1', 'F2'):
                self.assertFalse(other in eligible['value'])
        r = self.req('be', 5)['structured']['rules'][0]
        self.assertEqual(r['body']['op'], 'any')
        self.assertEqual(self.fact('be', 5, 'baumbestand-min')['value'], 30)
        self.assertEqual(self.fact('be', 5, 'ersteinrichtung-max-alter')['value'], 3)

    def test_k6_k8_alt_and_proof_are_not_independent_payments(self):
        self.assertEqual((self.fact('k', 9, 'k1-kennarten-min')['value'], self.fact('k', 9, 'k2-kennarten-min')['value']), (6, 8))
        self.assertIn('Liste A', self.fact('k', 9, 'k1-kennarten-min')['scope']['basis'])
        self.assertIn('Liste B', self.fact('k', 9, 'k2-kennarten-min')['scope']['basis'])
        self.assertEqual(self.fact('k', 6, 'kennarten-nachweis-frist')['value'], '07-15')
        self.assertEqual(set(self.fact('k', 8, 'nutzungsalternativen')['value']), {'Beweidung', 'Mahd', 'Mähweide'})
        self.assertEqual((self.fact('k', 5, 'mindestfoerderbetrag-k1-k2')['value'],
                          [p['amount'] for p in self.measures['k']['payments']]), (120, [60, 120]))
        self.assertTrue(all(p['kind'] == 'alternative' for p in self.measures['k']['payments']))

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

    def test_original_edition_and_links_not_reassigned_to_modern_rules(self):
        for fam in ('b','st','r','u','ra','sg','e1','e2','f1','f2','f3','s','oel1','oel2','m','w','h','be','g','k'):
            m=self.measures[fam]
            self.assertIn('Erstveröffentlichung 2023', m['edition'])
            self.assertIn('21.12.2022', m['edition'])
            self.assertIn('Änderung vom 14.05.2024 nicht eingearbeitet', m['edition'])
            self.assertEqual(m['region'], 'TH')
            self.assertTrue(m['id'].endswith('-2023'))

    def test_every_p02_fact_has_exact_evidence_and_non_fabricated_review(self):
        for r in self.requirements.values():
            if not r['id'].startswith('req-th-p02-'):continue
            self.assertTrue(r['review']['reason'])
            self.assertTrue(r['source_fidelity']['reason'])
            for f in r['structured']['facts']:
                span=f['evidence']['source_span']
                self.assertEqual(f['evidence']['quote'],r['text'][span['start']:span['end']])
                self.assertTrue(f['evidence']['source_refs'])
                self.assertIn(f['subject']['normalized']['topic'],
                              {row['id'] for row in read('data/vocabularies.json')['subject_model']['topics']})


    def test_antrag_fertiliser_and_pesticide_prohibitions_have_narrow_unb_exception(self):
        for fam, n in (('m', 7), ('w', 7), ('h', 7), ('g', 9)):
            for action in ('fertilise', 'apply_pesticides'):
                f = self.fact(fam, n, 'unb-verzicht-'+action)
                self.assertEqual((f['operator'], f['modality']), ('prohibited', 'prohibition'))
            unb = self.fact(fam, n, 'duengung-psm-unb-ausnahme')
            self.assertTrue(unb['conditional'])
            self.assertEqual(unb['subject']['normalized']['action'], 'obtain_approval')

    def test_m_rest_prohibits_grazing_but_w_h_g_allow_it(self):
        f = self.fact('m', 13, 'bewirtschaftungsruhe-verbot-weide')
        self.assertEqual((f['operator'], f['modality']), ('prohibited', 'prohibition'))
        for fam, n in (('w', 14), ('h', 15), ('g', 14)):
            permitted = self.fact(fam, n, 'ruhe-weide-erlaubt')
            self.assertEqual((permitted['operator'], permitted['modality']), ('permitted', 'permission'))
            banned = self.fact(fam, n, 'ruhe-mahd-verbot')
            self.assertEqual((banned['operator'], banned['modality']), ('prohibited', 'prohibition'))

    def test_neophyte_and_resowing_exceptions_require_both_authority_steps(self):
        for fam, n in (('m', 15), ('m', 17), ('w', 15), ('h', 16), ('g', 15),
                       ('m', 20), ('w', 21), ('h', 22), ('g', 21)):
            rules = self.req(fam, n)['structured']['rules']
            rules = [r for r in rules if 'neophyten-bedingungen' in r['id'] or 'nachsaat-bedingungen' in r['id']]
            self.assertEqual(len(rules), 1)
            self.assertEqual(rules[0]['body']['op'], 'all')
            involved = {x['fact_id'] for x in rules[0]['body']['args']}
            facts = {f['id']:f for f in self.req(fam,n)['structured']['facts']}
            self.assertEqual({facts[i]['subject']['normalized']['action'] for i in involved},
                             {'obtain_approval', 'report'})
            self.assertTrue(all(facts[i]['conditional'] for i in involved))

    def test_g_parasite_management_and_h_penning_do_not_become_general_permission(self):
        self.assertEqual((self.fact('g', 16, 'parasiten-prophylaxe-verbot')['operator'],
                          self.fact('g', 16, 'parasiten-einzeltier-diagnose')['conditional']),
                         ('prohibited', True))
        self.assertEqual(self.fact('h', 18, 'pferchen-verbot')['operator'], 'prohibited')
        self.assertTrue(self.fact('h', 19, 'ausnahme-unb')['conditional'])
        self.assertTrue(self.fact('h', 19, 'ausnahme-anzeige')['conditional'])

    def test_k1_animal_priority_is_not_a_payment_or_eligibility_threshold(self):
        for n, value in ((15, 20), (16, 10), (17, 20)):
            r=self.req('k', n)
            self.assertEqual(r['kind'], 'selection')
            f=self.fact('k', n, 'prioritaet-tierzahl-'+str(n))
            self.assertEqual(f['value'], value)
            self.assertIn('keine Fördervoraussetzung', f['scope']['applies_to'])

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

    def test_be_new_establishment_mechanical_care_own_or_contractor(self):
        f1=self.fact('be',6,'be-eigene-technik')
        f2=self.fact('be',6,'be-dienstleister')
        r=self.req('be',6)['structured']['rules']
        self.assertEqual(len(r),1)
        self.assertEqual(r[0]['body']['op'],'any')
        self.assertEqual({x['fact_id'] for x in r[0]['body']['args']},{f1['id'],f2['id']})
        self.assertTrue(f1['conditional'] and f2['conditional'])


if __name__ == '__main__':
    unittest.main()
