"""Hamburg AUKM boundaries from the supplied directive and dated 2026 offer.

These regressions check material source distinctions: territorial exclusions,
application status, payment alternatives, seed origin and classification context.
They deliberately do not treat a passing catalogue build as a PDF review.
"""
from pathlib import Path
import hashlib
import json
import os
import unittest


ROOT = Path(os.environ.get('DEJA_METT_TEST_ROOT', Path(__file__).resolve().parents[1]))
RL = 'doc-supp-ni-aukm-richtlinie-2025'
MB = 'doc-supp-ni-aukm-merkblaetter-2026'
OFFER = 'doc-supp-ni-aukm-angebot-2026'
COMBO = 'doc-supp-ni-hh-aukm-oer-kombinationen'
CODES = {'BV1', 'AN2', 'AN3', 'AN8', 'BF1', 'BF2', 'GN5', 'BK1'}


def read(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))


class HamburgAukmTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.measures = {}
        for path in (ROOT / 'data/measures').glob('hh-*-aukm-*.json'):
            measure = json.loads(path.read_text(encoding='utf-8'))
            cls.measures[measure['code'].replace(' ', '')] = measure
        cls.requirements = {r['id']: r for r in read('requirements.json')}
        cls.annotations = {a['id']: a for a in read('annotations.json')}
        cls.assignments = read('requirement_applicability.json')['assignments']
        cls.assertions = [a for a in read('classification_assertions.json')['assertions']
                          if any(mid.startswith('hh-2023-aukm-') for mid in a['measure_ids'])]
        cls.open_contexts = read('classification_review.json')['open_contexts']

    def req(self, code, section):
        return self.requirements[f'req-ni-{code.lower()}-{section}-2026']

    def hh_req(self, section):
        return self.requirements[f'req-hh-aukm-{section}-2026']

    def fact(self, code, section, subject):
        return next(f for f in self.req(code, section)['structured']['facts']
                    if f['subject']['id'] == subject)

    def classes(self, code):
        return [a for a in self.assertions if self.measures[code]['id'] in a['measure_ids']]

    def test_documented_inventory_is_eight_core_measures(self):
        self.assertEqual(set(self.measures), CODES)
        for code, measure in self.measures.items():
            self.assertEqual(measure['id'], f'hh-2023-aukm-{code.lower()}-2026')
            self.assertEqual(measure['region'], 'HH')
            self.assertEqual(measure['program'], 'AUKM')
            self.assertEqual(measure['period_id'], 'p2023')
            self.assertEqual(measure['record_scope'], 'measure')
            self.assertEqual(measure['extraction_status'], 'partial')
            self.assertIn(COMBO, measure['source_documents'])
            self.assertTrue(all(p['id'].startswith('pay-hh-') for p in measure['payments']))

    def test_dated_hamburg_offer_is_separate_from_directive_inventory(self):
        expected = {'BV1': ['Erstantrag', 'Folgeantrag', 'Neuantrag'],
                    'AN2': ['Folgeantrag'], 'BF1': ['Folgeantrag'],
                    'BF2': ['Folgeantrag'], 'GN5': ['Folgeantrag']}
        for code in CODES:
            req = self.hh_req(code.lower() + '-angebot')
            fact = req['structured']['facts'][0]
            self.assertEqual(fact['value'], expected.get(code, 'Kein HH-Angebot dokumentiert'))
            self.assertIn('11.02.2026', fact['scope']['applies_when'])
            self.assertIn('kein aktuelles Antragsfenster', fact['scope']['applies_when'])
            self.assertIn(req['id'], self.measures[code]['requirement_ids'])
        self.assertIn('nur Niedersachsen', self.measures['AN8']['summary'])
        self.assertIn('Niedersachsen und Bremen', self.measures['BK1']['summary'])
        self.assertIn('nicht angeboten', self.measures['AN3']['summary'])

    def test_unb_exclusion_removes_bf_addon_a_but_preserves_b(self):
        exclusion = self.hh_req('geltung')
        self.assertIn('keine Beteiligung der Unteren Naturschutzbehörde', exclusion['text'])
        for code in ['BF1', 'BF2']:
            measure = self.measures[code]
            self.assertIn(exclusion['id'], measure['requirement_ids'])
            self.assertFalse(any(p['amount'] == 107 for p in measure['payments']))
            self.assertFalse(any('Zuschlag A' in p['label'] for p in measure['payments']))
        self.assertEqual([p['amount'] for p in self.measures['BF2']['payments']
                          if p['kind'] == 'addon'], [242, 205])
        self.assertNotIn('req-ni-bf2-63-10-2026', self.measures['BF2']['requirement_ids'])
        self.assertNotIn('req-ni-bf1-59-13-2026', self.measures['BF1']['requirement_ids'])

    def test_ni_holding_caps_do_not_become_hamburg_parcel_caps(self):
        for code, old_section in [('AN2', '25-1'), ('AN8', '49-1'),
                                  ('BF1', '58-1'), ('BF2', '62')]:
            self.assertNotIn(f'req-ni-{code.lower()}-{old_section}-2026',
                             self.measures[code]['requirement_ids'])
            req = self.hh_req(code.lower() + '-bemessung')
            self.assertEqual(req['structured']['facts'], [])
            self.assertIn('Sitz', req['text'])
            self.assertIn('Betriebssitz', req['structured']['coverage_note'])

    def test_an3_non_peat_rate_and_seven_year_term_are_retained(self):
        rates = self.measures['AN3']['payments']
        self.assertEqual([p['amount'] for p in rates], [2569, 2021])
        self.assertTrue(all('nicht additiv' in p['conditions'] for p in rates))
        self.assertIn('nicht für Betriebe mit Sitz in Niedersachsen', rates[1]['conditions'])
        self.assertNotIn('req-ni-an3-29-4-2026', self.measures['AN3']['requirement_ids'])
        facts = self.hh_req('laufzeit')['structured']['facts']
        self.assertEqual([f['value'] for f in facts], [5, 7])
        self.assertIn('AN 3', facts[0]['applies_to']['excluded_measure_codes'])
        self.assertIn('AN 3', facts[1]['applies_to']['measure_codes'])

    def test_bv1_rates_control_costs_and_unresolved_oer1d_are_separate(self):
        payments = self.measures['BV1']['payments']
        self.assertEqual([p['amount'] for p in payments[:8]],
                         [548, 609, 630, 1546, 314, 284, 630, 987])
        cap = next(p for p in payments if p['kind'] == 'cap')
        self.assertEqual((cap['amount'], cap['unit'], cap['basis']), (600, 'operation', 'holding'))
        facts = self.hh_req('bv1-oer')['structured']['facts']
        exclusion = next(f for f in facts if f['subject']['id'] == 'or-exclusion')
        self.assertEqual(exclusion['value'], ['ÖR 1a', 'ÖR 1b'])
        conflict = self.hh_req('bv1-oer1d-konflikt')
        self.assertEqual(conflict['structured']['facts'], [])
        self.assertEqual(conflict['review']['status'], 'reviewed_ambiguous')
        self.assertEqual({self.annotations[a]['doc'] for a in conflict['source_refs']}, {RL, MB})
        self.assertTrue(any(o['id'] == 'open-hh-aukm-bv1-oer1d' for o in self.open_contexts))

    def test_bv1_combination_rates_are_explicitly_organic_variants(self):
        for code, expected in [('AN8', {1165, 1341}), ('BF1', {1320}), ('BF2', {1181})]:
            variants = [p for p in self.measures[code]['payments']
                        if p['kind'] in {'base', 'variant'} and 'geförderter Ökolandbau' in p['label']]
            self.assertEqual({p['amount'] for p in variants}, expected)
            for payment in variants:
                self.assertIn('Bei Förderung der Einführung oder Beibehaltung', payment['conditions'])
                self.assertIn('keine zusätzliche Auszahlung für BV 1', payment['conditions'])

    def test_bf2_addon_b_keeps_net_area_denominator(self):
        original = self.fact('BF2', '63-11', 'original-field')
        flower = self.fact('BF2', '63-11', 'flower-share')
        result = self.fact('BF2', '63-11', 'new-field-share')
        self.assertEqual((original['value'], original['operator'], original['unit']), (5, 'gt', 'ha'))
        self.assertEqual((flower['value'], flower['operator']), (10, 'gte'))
        self.assertEqual((result['value'], result['max_value']), (30, 70))
        self.assertIn('abzüglich Blühstreifenfläche', result['scope']['denominator'])
        self.assertTrue(all(f['conditional'] for f in [original, flower, result]))

    def test_hamburg_seed_origin_is_ug1_and_lists_are_choices(self):
        origin = self.hh_req('hamburg-ug1')
        self.assertEqual(origin['structured']['facts'][0]['value'], 'UG 1')
        anchor = self.annotations[origin['source_refs'][0]]
        self.assertEqual((anchor['doc'], anchor['page']), (RL, 83))
        self.assertEqual(anchor['quote'], 'Freie und Hansestadt Hamburg UG 1')
        for code in ['BF1', 'BF2']:
            ids = self.measures[code]['requirement_ids']
            self.assertIn(origin['id'], ids)
            self.assertFalse(any('ug6' in rid or 'annex6-regions' in rid for rid in ids))
            species = self.hh_req(code.lower() + '-ug1-artenliste')
            self.assertEqual(species['role'], 'source_context')
            self.assertEqual(species['structured']['facts'], [])
        facts = self.hh_req('bf1-ug1-mischung')['structured']['facts']
        self.assertEqual([f['value'] for f in facts], [20, 12, 75, 5])
        self.assertEqual(self.fact('BF2', 'annex8-ug1', 'seed-species')['value'], 29)
        self.assertEqual(self.fact('BF2', 'annex8-ug1', 'required-species')['value'], 20)

    def test_gn5_species_groups_and_six_eight_variants_are_not_duplicated(self):
        self.assertEqual([p['amount'] for p in self.measures['GN5']['payments']], [351, 459])
        catalogue = self.hh_req('gn5-kennartenkatalog')
        self.assertEqual(catalogue['structured']['facts'], [])
        pages = {self.annotations[a]['page'] for a in catalogue['source_refs']}
        self.assertEqual(pages, set(range(106, 114)))
        self.assertIn('zusammengenommen als ein Fund', catalogue['text'])
        self.assertIn('Gewöhnlicher Wiesen-', catalogue['text'])
        self.assertEqual(self.fact('GN5', '88-2', 'sow')['modality'], 'prohibition')

    def test_grassland_mowing_and_grazing_remain_alternatives(self):
        for code, section in [('AN3', '30-5'), ('GN5', '88-6'), ('BK1', '92-6')]:
            rule = self.req(code, section)['structured']['rules'][0]['body']
            self.assertEqual(rule['op'], 'any')
            self.assertEqual({a['fact_id'] for a in rule['args']},
                             {self.fact(code, section, action)['id'] for action in ['mow', 'graze']})
            assertions = [a for a in self.classes(code) if a['class_id'] in {'jrc:G21', 'jrc:G1X'}]
            self.assertEqual(len(assertions), 2)
            for assertion in assertions:
                self.assertTrue(assertion['context']['conditional'])
                self.assertEqual(assertion['context']['position'], 'alternative')
                self.assertTrue(any(r['alternative'] for r in assertion['rule_context']))

    def test_context_classification_does_not_invent_animals_or_arable_direct_drilling(self):
        gn = {a['class_id']: a for a in self.classes('GN5')}
        self.assertIn('jrc:G25', gn)
        self.assertNotIn('jrc:S12', gn)
        self.assertEqual(gn['jrc:G24']['context']['meaning'], 'permission')
        for code in ['AN8', 'BF1', 'BF2']:
            self.assertFalse(any(a['scheme'] == 'eurostat_animals' for a in self.classes(code)))
        for code in ['BF1', 'BF2']:
            self.assertIn('jrc:L211', {a['class_id'] for a in self.classes(code)})
        for assertion in self.assertions:
            self.assertEqual(assertion['status'], 'proposed')
            self.assertEqual(assertion['context']['review']['human'], 'not_reviewed')

    def test_an8_organic_fertiliser_conflict_is_not_an_unqualified_rule(self):
        conflict = self.hh_req('an8-organik-konflikt')
        self.assertEqual(conflict['structured']['facts'], [])
        self.assertEqual(conflict['review']['status'], 'reviewed_ambiguous')
        self.assertIn('organischen Düngemitteln', conflict['text'])
        self.assertIn('req-ni-an8-50-6-2026', self.measures['AN8']['requirement_ids'])
        self.assertTrue(any(o['id'] == 'open-hh-aukm-an8-organik' for o in self.open_contexts))

    def test_bk1_water_levels_and_use_window_keep_distinct_references(self):
        influence = self.fact('BK1', '91-2', 'water-influence')
        relief = self.fact('BK1', '92-2', 'relief')
        normal = self.fact('BK1', '92-7', 'water-depth')
        temporary = self.fact('BK1', '92-8', 'drawdown-depth')
        window = self.fact('BK1', '92-6', 'only-use-window')
        self.assertEqual((influence['value'], influence['operator'], influence['unit']), (50, 'gte', '%'))
        self.assertEqual((relief['value'], relief['unit']), (50, 'cm'))
        self.assertEqual((normal['value'], normal['unit']), (20, 'cm'))
        self.assertEqual((temporary['value'], temporary['unit']), (40, 'cm'))
        self.assertEqual((window['value'], window['max_value']), ('04-20', '09-30'))
        self.assertIn('im Zeitraum nach Nummer 92.6', self.req('BK1', '92-8')['text'])
        self.assertIn('20. April', self.req('BK1', '92-6')['text'])
        self.assertIn('30. September', self.req('BK1', '92-6')['text'])

    def test_an2_island_rest_includes_15_august_of_the_following_year(self):
        # Directive 26.14/26.15 (physical pages 31/32) includes 15 August
        # in the prohibition: the earliest permitted date is 16 August.
        for section in ['26-14', '26-15']:
            fact = self.fact('AN2', section, 'island-rest')
            self.assertEqual(('gte', '08-16', 'month_day'),
                             (fact['operator'], fact['value'], fact['unit']))
            self.assertEqual(1, fact['temporal']['year_offset'])
            self.assertIn('Befahren', fact['subject']['label'])

    def test_an8_oer2_keeps_the_legume_sowing_condition(self):
        relation = next(r for r in read('relations.json')
                        if r['id'] == 'rel-hh-aukm-matrix-an8-oer2')
        self.assertTrue(relation['conditional'])
        self.assertIn('nur bei Leguminoseneinsaat', relation['description'])
        self.assertEqual('not_determined', relation['combination']['mode'])
        anchor = self.annotations['a-ni-2026-306801b096936349']
        self.assertIn(anchor['id'], relation['source_refs'])
        self.assertEqual((MB, 18), (anchor['doc'], anchor['page']))
        self.assertIn('nur bei Leguminoseneinsaat', anchor['quote'])

    def test_bk1_blank_water_authority_forms_are_not_unb_approval(self):
        forms = self.hh_req('bk1-antragsanlagen')
        self.assertEqual(forms['role'], 'source_context')
        self.assertEqual(forms['structured']['facts'], [])
        self.assertIn('Untere Wasserbehörde', forms['text'])
        self.assertIn('UWB ist keine UNB', forms['structured']['coverage_note'])
        sources = {self.annotations[a]['doc'] for a in forms['source_refs']}
        self.assertEqual(sources, {f'doc-supp-ni-hh-bk1-anlage{i}-2026' for i in range(1, 5)})
        self.assertTrue(sources <= set(self.measures['BK1']['source_documents']))
        self.assertEqual(self.hh_req('bk1-angebot')['structured']['facts'][0]['value'],
                         'Kein HH-Angebot dokumentiert')

    def test_every_requirement_has_explicit_hamburg_applicability(self):
        for measure in self.measures.values():
            for rid in measure['requirement_ids']:
                links = [a for a in self.assignments if a['requirement_id'] == rid
                         and measure['id'] in a['measure_ids']]
                self.assertTrue(links, (measure['id'], rid))
                self.assertTrue(any('a-hh-aukm-hh-ausschluss-p9' in a['source_refs'] for a in links))
                self.assertIn(rid, self.requirements)

    def test_new_source_anchors_are_real_page_line_rectangles(self):
        new_annotations = [a for a in self.annotations.values() if a['id'].startswith('a-hh-aukm-')]
        self.assertTrue(new_annotations)
        for annotation in new_annotations:
            self.assertEqual(annotation['locator_status'], 'source_lines')
            self.assertGreater(annotation['page'], 0)
            self.assertEqual(len(annotation['boxes']), len(annotation['text_runs']))
            self.assertEqual(annotation['quote'], ' '.join(r['text'] for r in annotation['text_runs']))
            for box, run in zip(annotation['boxes'], annotation['text_runs']):
                self.assertEqual(box, run['box'])
                self.assertTrue(0 <= box[0] < box[2])
                self.assertTrue(0 <= box[1] < box[3])
                self.assertLess(box[3] - box[1], 45)  # Text lines, no whole-page placeholder.
        for req in self.requirements.values():
            if req['id'].startswith('req-hh-aukm-'):
                self.assertEqual(req['review']['input_sha256'], hashlib.sha256(req['text'].encode()).hexdigest())


if __name__ == '__main__':
    unittest.main()
