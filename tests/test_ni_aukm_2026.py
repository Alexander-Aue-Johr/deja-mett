"""Source-specific NI AUKM regressions, editions 2025/2026.

Expected values below come from the official directive, offer and leaflet;
counting records or a build passing alone is not evidence of correct extraction.
The test also runs beside bundle.json before integration.
"""
from pathlib import Path
import hashlib
import json
import os
import re
import sys
import unittest


ROOT = Path(os.environ.get('DEJA_METT_TEST_ROOT', Path(__file__).resolve().parents[1]))
RL = 'doc-supp-ni-aukm-richtlinie-2025'
MB = 'doc-supp-ni-aukm-merkblaetter-2026'
OFFER = 'doc-supp-ni-aukm-angebot-2026'
AMEND = 'doc-supp-ni-aukm-aenderung-2025'
CODES = {'BV1', 'BV3', 'AN1', 'AN2', 'AN3', 'AN4', 'AN5', 'AN6', 'AN7',
         'AN8', 'AN9', 'BF1', 'BF2', 'BF8', 'GN1', 'GN2', 'GN3', 'GN4',
         'GN5', 'BK1', 'BB1', 'BB2', 'NGA', 'NGGL'}


def code_key(code):
    return re.sub(r'\s+', '', code)


def ast_fact_ids(node):
    if isinstance(node, dict):
        if node.get('op') == 'fact':
            return {node['fact_id']}
        return set().union(*(ast_fact_ids(v) for v in node.values()))
    if isinstance(node, list):
        return set().union(*(ast_fact_ids(v) for v in node))
    return set()


class NiedersachsenAukmTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if (ROOT / 'data/measures').is_dir() or (ROOT / 'tools/build_catalog.py').exists():
            sys.path.insert(0, str(ROOT))
            from tools.build_catalog import load_catalogue
            cls.data = load_catalogue(ROOT)
        else:
            bundle = json.loads((Path(__file__).parent / 'bundle.json').read_text())
            cls.data = {**bundle,
                        'classification_assertions': {'assertions': bundle['assertions']},
                        'requirement_applicability': {'assignments': bundle['applicability_assignments']},
                        'classification_review': {'documents': bundle['review_documents'],
                                                  'open_contexts': bundle['open_contexts']}}
        cls.measures = {code_key(m['code']): m for m in cls.data['measures']
                        if m['region'] == 'NI' and m['program'] == 'AUKM'
                        and m['id'].endswith('-2026')}
        cls.requirements = {r['id']: r for r in cls.data['requirements']}
        cls.annotations = {a['id']: a for a in cls.data['annotations']}
        cls.documents = {d['id']: d for d in cls.data['documents']}
        ids = {m['id'] for m in cls.measures.values()}
        cls.assertions = [a for a in cls.data['classification_assertions']['assertions']
                          if set(a['measure_ids']) & ids]

    def req(self, code, section):
        return self.requirements['req-ni-' + code.lower() + '-' + section.replace('.', '-') + '-2026']

    def fact(self, code, section, local):
        return next(f for f in self.req(code, section)['structured']['facts']
                    if f['subject']['id'] == local)

    def payments(self, code, kinds=None):
        return [p for p in self.measures[code]['payments']
                if kinds is None or p['kind'] in kinds]

    def test_basic_measures_and_states_are_not_inflated_by_variants(self):
        self.assertEqual(set(self.measures), CODES)
        self.assertEqual(len(self.measures), 24)
        self.assertNotIn('GN56', self.measures)
        self.assertNotIn('GN58', self.measures)
        for m in self.measures.values():
            self.assertEqual(m['region'], 'NI')
            self.assertEqual(m['period_id'], 'p2023')
            self.assertEqual(m['version'], '0.10')
            self.assertEqual(m['record_scope'], 'measure')
            self.assertEqual(m['extraction_status'], 'partial')

    def test_offer_2026_is_distinct_from_existing_commitments(self):
        closed = {'AN3', 'BF8', 'NGA', 'NGGL'}
        for code in CODES:
            r = self.req(code, 'offer-2026')
            value = r['structured']['facts'][0]['value']
            if code in closed:
                self.assertEqual(value, '2026 nicht angeboten')
                self.assertIn('bestehende Verpflichtungen', self.measures[code]['summary'])
            else:
                self.assertEqual(value, ['Erstantrag', 'Folgeantrag', 'Neuantrag']
                                 if code == 'BV1' else ['Folgeantrag'])
                self.assertTrue(any(self.annotations[a]['doc'] == OFFER for a in r['source_refs']))

    def test_bv1_introduction_is_two_years_and_vegetables_are_630(self):
        introduction = [p for p in self.payments('BV1') if p['label'].startswith('Einführung:')]
        continuation = [p for p in self.payments('BV1') if p['label'].startswith('Drittes')]
        self.assertEqual([p['amount'] for p in introduction], [548, 609, 630, 1546])
        self.assertEqual([p['amount'] for p in continuation], [314, 284, 630, 987])
        self.assertTrue(all('erstes und zweites' in p['conditions'] for p in introduction))
        self.assertFalse(any(p['amount'] == 485 for p in self.payments('BV1')))
        self.assertIn(AMEND, self.measures['BV1']['source_documents'])

    def test_bv1_transaction_cap_is_a_holding_amount(self):
        caps = self.payments('BV1', {'cap'})
        self.assertEqual([(p['amount'], p['unit'], p['basis']) for p in caps], [(600, 'operation', 'holding')])
        self.assertIn(40, [p['amount'] for p in self.payments('BV1', {'addon'})])

    def test_ni_an3_has_only_moor_price_and_existing_sward_option(self):
        self.assertEqual([p['amount'] for p in self.payments('AN3')], [2569])
        self.assertIn('Betriebe mit Sitz in Niedersachsen', self.fact('AN3', '29.4', 'ni-moor-only')['subject']['label'])
        rule = self.req('AN3', '30.4')['structured']['rules'][0]['body']
        self.assertEqual(rule['op'], 'any')
        self.assertEqual(len(rule['args']), 3)
        self.assertIn(self.fact('AN3', '30.4', 'existing-sward')['id'], ast_fact_ids(rule))

    def test_an1_sowing_year_is_not_forced_to_be_first_commitment_year(self):
        for section, local in [('22.5', 'fertilise'), ('22.8', 'harvest')]:
            fact = self.fact('AN1', section, local)
            self.assertIn('Aussaatjahr', fact['subject']['label'])
            self.assertNotIn('ersten Verpflichtungsjahr', fact['subject']['label'])
        pesticide = self.fact('AN1', '22.6', 'apply_pesticides')
        self.assertEqual(pesticide['operator'], 'prohibited')
        self.assertTrue(any('Aussaatjahr' in x['label'] for x in pesticide['exceptions']))

    def test_tramline_distance_is_two_metres_not_two_tramlines(self):
        for code, section, local in [('AN2', '26.13', 'window-tramline-distance'),
                                     ('AN2', '26.14', 'island-tramline'),
                                     ('AN2', '26.15', 'island-tramline'),
                                     ('AN8', '50.3', 'island-tramline')]:
            fact = self.fact(code, section, local)
            self.assertEqual((fact['value'], fact['unit'], fact['operator']), (2, 'm', 'gte'))
        density = self.fact('AN2', '26.13', 'windows-density')
        self.assertEqual((density['value'], density['unit']), (2, 'count/ha'))
        self.assertIn('Hektar', density['scope']['denominator'])

    def test_n_limit_and_minimum_width_keep_their_denominators(self):
        for code, section in [('AN2', '26.8'), ('AN4', '34.6'), ('AN6', '42.6'), ('AN7', '46.6')]:
            fact = self.fact(code, section, 'organic-n-share')
            self.assertEqual((fact['value'], fact['operator']), (50, 'lte'))
            self.assertIn('N-Düngebedarf', fact['scope']['denominator'])
        self.assertIn('einer Stelle', self.fact('AN6', '42.1', 'minimum-width')['subject']['label'])

    def test_an5_first_year_summer_and_an8_existing_islands_are_retained(self):
        summer = self.fact('AN5', '38.3', 'first-year-summer-crop')
        self.assertTrue(summer['conditional'])
        self.assertEqual(summer['scope']['applies_when'], 'Erstes Verpflichtungsjahr')
        self.assertIn('Sommergetreide-Leguminosen-Gemenge', summer['value'])
        self.assertIn('Getreidegemenge', self.fact('AN8', '50.2', 'surrounding-crop')['value'])
        for local in ['fallow', 'sow']:
            self.assertIn('Neuanlage', self.fact('AN8', '50.4', local)['scope']['applies_when'])
        self.assertIn('ohne erneute Aussaat', self.fact('AN8', '50.5', 'existing-island')['subject']['label'])

    def test_an6_changed_addon_date_and_prices(self):
        self.assertEqual(self.fact('AN6', '42.12', 'rest-through')['value'], '08-15')
        addon = next(p for p in self.payments('AN6', {'addon'}) if p['amount'] == 348)
        self.assertIn('15. August', addon['label'])
        self.assertIn(AMEND, self.measures['AN6']['source_documents'])

    def test_bv3_use_is_scoped_to_grassland_and_four_week_anchor_is_explicit(self):
        for f in self.req('BV3', '17.4')['structured']['facts']:
            self.assertEqual(f['scope']['area'], 'Dauergrünlandflächen')
            self.assertTrue(f['conditional'])
        f = self.fact('BV3', '17.3', 'legume-break')
        self.assertEqual((f['value'], f['unit'], f['operator']), (4, 'week', 'lte'))
        self.assertEqual(f['temporal']['relative_to'], 'Aussaat der Folgefrucht')
        self.assertEqual(f['temporal']['direction'], 'before')

    def test_an7_first_year_exception_and_optional_location_change(self):
        self.assertTrue(self.fact('AN7', '46.8', 'cut-window')['conditional'])
        self.assertEqual(self.fact('AN7', '46.8', 'first-year-cut')['value'], '07-31')
        self.assertIn('kann jährlich wechseln', self.fact('AN7', '46.9', 'refuge-share')['subject']['label'])

    def test_no_additional_bv1_payment_is_visible_with_relevant_prices(self):
        for code in ['AN1', 'AN8', 'AN9', 'BF1', 'BF2']:
            self.assertTrue(self.payments(code))
            for p in self.payments(code):
                self.assertIn('keine zusätzliche Auszahlung für BV 1', p['conditions'])

    def test_bf8_large_price_is_explicitly_annual(self):
        base = self.payments('BF8', {'base'})
        self.assertEqual([(p['amount'], p['unit'], p['period']) for p in base], [(12068, 'ha', 'year')])
        self.assertIn('jährlichen Zuwendung', self.req('BF8', '65.1')['text'])

    def test_bf2_seed_rules_and_staggered_mowing(self):
        self.assertEqual(self.fact('BF2', 'annex8-seed-quality', 'seed-rate')['value'], 5)
        retained = self.fact('BF2', 'annex8-seed-quality', 'retained-seed')
        self.assertEqual((retained['value'], retained['unit']), (50, 'g'))
        for section in ['annex8-ug1', 'annex8-ug6']:
            self.assertEqual(self.fact('BF2', section, 'seed-species')['value'], 29)
            self.assertEqual(self.fact('BF2', section, 'required-species')['value'], 20)
            self.assertEqual(self.fact('BF2', section, 'required-weight')['value'], 75)
        first = self.fact('BF2', '63.6', 'first-cut-share')
        gap = self.fact('BF2', '63.6', 'second-cut-gap')
        self.assertEqual((first['value'], first['max_value']), (40, 60))
        self.assertEqual((gap['value'], gap['max_value'], gap['unit']), (6, 8, 'week'))

    def test_gn1_three_head_or_two_rgv_are_alternatives(self):
        r = self.req('GN1', '72.6')
        head = self.fact('GN1', '72.6', 'grazing-head')
        rgv = self.fact('GN1', '72.6', 'grazing-rgv')
        self.assertEqual((head['value'], head['unit']), (3, 'head/ha'))
        self.assertEqual((rgv['value'], rgv['unit']), (2, 'rgv/ha'))
        self.assertTrue(any(rule['body']['op'] == 'any'
                            and ast_fact_ids(rule['body']) == {head['id'], rgv['id']}
                            for rule in r['structured']['rules']))
        fertiliser = self.fact('GN1', '72.6', 'fertilise')
        self.assertEqual(fertiliser['subject']['normalized']['material'], 'liquid_organic_fertiliser')

    def test_gn2_approved_stocking_and_altgrass_payment_variant(self):
        self.assertEqual(self.fact('GN2', '76.6', 'default-head')['value'], 2)
        self.assertEqual(self.fact('GN2', '76.6', 'approved-head')['value'], 3)
        self.assertTrue(self.fact('GN2', '76.6', 'approved-head')['conditional'])
        e = [p for p in self.payments('GN2', {'addon'}) if p['label'].startswith('Zuschlag E')]
        self.assertEqual(sorted(p['amount'] for p in e), [78, 161])
        self.assertIn('76.6 Satz 3', next(p for p in e if p['amount'] == 78)['conditions'])

    def test_gn4_amounts_remain_per_point_not_plain_per_hectare(self):
        base = self.payments('GN4', {'base', 'variant'})
        self.assertEqual(sorted(p['amount'] for p in base), [10, 13])
        self.assertTrue(all(p['unit'] == 'ha_point' and p['basis'] == 'points' for p in base))
        self.assertTrue(all('(X − Y)' in p['conditions'] for p in base))
        self.assertTrue(all('nicht nochmals abziehen' in p['conditions'] for p in base))
        self.assertEqual(self.fact('GN4', 'annex14-calculation', 'net-points')['value'], 'X − Y')

    def test_gn5_species_count_is_supported_by_actual_six_eight_wording(self):
        self.assertEqual(sorted(p['amount'] for p in self.payments('GN5')), [351, 459])
        for name in ['species-choice-six', 'species-choice-eight']:
            evidence = self.fact('GN5', '87.2', name)['evidence']['quote']
            self.assertIn('sechs oder acht', evidence)
        self.assertIn('Jede der beiden Hälften', self.fact('GN5', '88.3', 'species-six-per-half')['scope']['area'])
        self.assertEqual(self.fact('GN5', '88.3', 'edge-exclusion')['value'], 3)

    def test_mesophilic_biotopes_have_a_maximum_not_an_exact_two_uses(self):
        for code, section, local in [('BB1', '98.5.3', 'max-grazings'), ('BB2', '102.7.3', 'max-mows')]:
            f = self.fact(code, section, local)
            self.assertEqual((f['value'], f['operator']), (2, 'lte'))
            self.assertTrue(f['conditional'])
        self.assertEqual(self.fact('BB2', '102.7.3', 'cut-interval')['value'], 10)

    def test_bar_mower_scope_is_only_first_use_where_the_directive_says_so(self):
        for code, section in [('GN1', '72.10'), ('BB2', '102.11'), ('NGGL', '112.9')]:
            label = self.fact(code, section, 'mow')['subject']['label']
            self.assertNotIn('Erstnutzung', label)
            self.assertIn('Bewirtschaftung', label)
        for code, section in [('GN2', '76.13'), ('GN4', '84.5')]:
            self.assertIn('Erstnutzung', self.fact(code, section, 'mow')['subject']['label'])

    def test_bb1_difficult_grazing_addon_is_not_extended_to_heaths(self):
        label = self.fact('BB1', '98.8', 'difficult-conditions')['subject']['label']
        self.assertIn('Magerrasen, montanen Wiesen und mesophilem Grünland', label)
        self.assertNotIn('Heide', label)

    def test_bb2_refuge_has_grazing_or_mowing_with_removal(self):
        r = self.req('BB2', '102.12')
        body = r['structured']['rules'][0]['body']
        self.assertEqual(body['op'], 'any')
        self.assertEqual(body['args'][1]['op'], 'all')
        facts = {f['id']: f for f in r['structured']['facts']}
        acts = {facts[fid]['subject']['normalized']['action'] for fid in ast_fact_ids(body['args'][1])}
        self.assertEqual(acts, {'mow', 'remove_cuttings'})

    def test_nggl_ten_percent_of_rest_is_not_ten_percent_of_entire_contract(self):
        outer = self.fact('NGGL', '112.5', 'rest-share')
        inner = self.fact('NGGL', '112.5.1', 'subrefuge-share')
        self.assertEqual((outer['value'], inner['value']), (10, 10))
        self.assertIn('Gesamte', outer['scope']['denominator'])
        self.assertIn('Ruhefläche nach Nr. 112.5', inner['scope']['denominator'])
        self.assertIn('nicht die gesamte', inner['scope']['denominator'])

    def test_nggl_bonus_is_factor_and_does_not_double_count_c(self):
        p = next(p for p in self.payments('NGGL') if p['label'].startswith('G –'))
        self.assertIsNone(p['amount'])
        self.assertIn('1,5 ×', p['conditions'])
        self.assertIn('Zuschlag C ist bereits enthalten', p['conditions'])
        self.assertEqual(self.fact('NGGL', '110.9', 'bonus-factor')['value'], 1.5)
        self.assertEqual(self.fact('NGGL', '112.14', 'holding-share')['value'], 70)
        self.assertEqual(self.fact('NGGL', '112.14', 'impound-minimum')['value'], 5)

    def test_nga_sowing_exception_and_winter_cross_year_period(self):
        self.assertEqual(self.fact('NGA', '108.3', 'sowing-by')['value'], '10-15')
        self.assertEqual(self.fact('NGA', '108.3', 'late-sowing-exception')['value'], '10-30')
        winter = self.fact('NGA', '108.4', 'winter-rest')
        self.assertTrue(winter['temporal']['wraps_year'])
        self.assertEqual((winter['value'], winter['max_value']), ('11-01', '03-31'))

    def test_no_invented_organic_fertiliser_ban_for_an8(self):
        facts = self.req('AN8', '50.6')['structured']['facts']
        materials = {f['subject']['normalized'].get('material') for f in facts}
        self.assertEqual(materials, {'chemical_pesticide', 'chemical_synthetic_fertiliser'})
        own = [a for a in self.assertions if self.measures['AN8']['id'] in a['measure_ids']]
        self.assertFalse(any(a['class_id'] in {'jrc:F111', 'jrc:F112'} for a in own))

    def test_animals_are_not_derived_from_rgv_conversion_lists(self):
        animal = [a for a in self.assertions if a['scheme'] == 'eurostat_animals']
        self.assertTrue(animal)
        self.assertTrue(all('98-11' in a.get('requirement_id', '') for a in animal))
        self.assertTrue(all(a['context']['applicability'] == 'conditional' for a in animal))
        for a in self.assertions:
            self.assertNotIn('annex11', a.get('requirement_id', ''))
            self.assertEqual(a['context']['review']['human'], 'not_reviewed')

    def test_all_attached_requirements_have_declared_applicability_and_sources(self):
        assignments = {(mid, a['requirement_id'])
                       for a in self.data['requirement_applicability']['assignments']
                       for mid in a['measure_ids']}
        for m in self.measures.values():
            for rid in m['requirement_ids']:
                self.assertIn((m['id'], rid), assignments)
                r = self.requirements[rid]
                self.assertTrue(r['source_refs'])
                for f in r['structured']['facts']:
                    span = f['evidence']['source_span']
                    self.assertEqual(r['text'][span['start']:span['end']], f['evidence']['quote'])

    def test_pdf_anchors_are_real_and_documents_have_retrievable_originals(self):
        ids = {RL, MB, OFFER, AMEND}
        self.assertEqual({d for m in self.measures.values() for d in m['source_documents']}, ids)
        for ident in ids:
            d = self.documents[ident]
            self.assertRegex(d['sha256'], r'^[0-9a-f]{64}$')
            self.assertTrue(d['provenance']['download_url'].startswith('https://'))
            self.assertEqual(len(d['pages']), d['page_count'])
        relevant = [a for a in self.annotations.values() if a['doc'] in ids]
        self.assertTrue(relevant)
        for a in relevant:
            self.assertEqual(a['locator_status'], 'source_lines')
            self.assertTrue(a['boxes'])
            self.assertTrue(a['text_runs'])
            self.assertGreater(a['page'], 0)
            self.assertLessEqual(a['page'], self.documents[a['doc']]['page_count'])

    def test_source_disagreements_remain_open_instead_of_false_completion(self):
        contexts = {c['id']: c for c in self.data['classification_review']['open_contexts']}
        for name in ['bv1-or1d', 'an8-organic', 'nga-sowing', 'follow-fifty',
                     'biotope-maximum', 'ng-duration', 'gn4-points', 'bf8-gloez8', 'rgv-species']:
            context = contexts['open-ni-' + name + '-2026']
            self.assertTrue(context['source_refs'])
            self.assertTrue(context['secured'])
            self.assertTrue(context['dependency'])


if __name__ == '__main__':
    unittest.main()
