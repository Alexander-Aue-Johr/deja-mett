"""Edition-specific FAKT II regressions; no automatic approval of farms.

The expected codes and boundaries come from the linked 2026 originals. These
checks protect actual source decisions, not merely a successful import count.
"""
from pathlib import Path
import unittest

from tools.build_catalog import load_catalogue


ROOT = Path(__file__).resolve().parents[1]
# The GA treats G1.1/G1.2 separately; the overview PDF groups them as G1.
BASE_CODES = {
    'A2', 'A3', 'B1.2', 'B3.2', 'B4', 'B5', 'B6', 'B7', 'C1', 'C2', 'C3', 'D2',
    'E1.2', 'E3', 'E4', 'E5', 'E6', 'E7', 'E8', 'E9', 'E10', 'E11', 'E12',
    'E13.1', 'E13.2', 'E14', 'E15', 'F3', 'F4', 'G1.1', 'G1.2', 'G2.1', 'G2.2',
    'G3.1', 'G3.2', 'G3.3', 'G4.1', 'G4.2', 'G5', 'G6', 'G7',
}
# Explicitly printed C3 variants, not a runtime code-prefix hierarchy.
C3_TYPES = {
    'C3.1.1': 'dairy', 'C3.1.2': 'suckler', 'C3.1.3': 'bull',
    'C3.1.4': 'dairy', 'C3.1.5': 'suckler', 'C3.1.6': 'bull',
    'C3.1.7': 'dairy', 'C3.1.8': 'suckler', 'C3.1.9': 'bull',
    'C3.1.10': 'dairy', 'C3.1.11': 'suckler', 'C3.1.12': 'bull',
    'C3.2.1': 'horse', 'C3.2.2': 'horse', 'C3.2.3': 'horse', 'C3.2.4': 'horse',
    'C3.3.1': 'sow', 'C3.3.2': 'boar', 'C3.3.3': 'sow', 'C3.3.4': 'boar',
    'C3.3.5': 'sow', 'C3.3.6': 'boar',
}
BW_DOCUMENTS = {
    'doc-supp-bw-ga-2026', 'doc-supp-bw-fakt-brochure-2026',
    'doc-supp-bw-fakt-codes-2026', 'doc-supp-bw-fakt-nutzcodes-2026',
    'doc-supp-bw-fakt-combinations-2026', 'doc-supp-bw-fakt-tierwohl-faq-2026',
    'doc-supp-bw-fakt-zweinutzung-2026', 'doc-supp-bw-fakt-saatgut-2026',
    'doc-supp-bw-fakt-kennarten-nachweis-2026', 'doc-supp-bw-fakt-kennarten-2025',
    'doc-supp-bw-ffh-maehwiesen-2024',
}


class BadenWuerttembergFakt2026Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_catalogue(ROOT)
        cls.measures = {m['code']: m for m in cls.data['measures']
                        if m['region'] == 'BW' and m['program'] == 'FAKT II'}
        cls.requirements = {r['id']: r for r in cls.data['requirements']}
        cls.assertions = {a['id']: a for a in cls.data['classification_assertions']['assertions']}
        cls.contexts = cls.data['classification_context_index']['by_measure']
        cls.sources = {a['id']: a for a in cls.data['annotations']}
        cls.documents = {d['id']: d for d in cls.data['documents']}

    def records(self, code):
        return [(self.assertions[aid], context) for aid, context
                in self.contexts[self.measures[code]['id']].items()]

    def facts(self, code):
        return [(r, f) for rid in self.measures[code]['requirement_ids']
                for r in [self.requirements[rid]] for f in r.get('structured', {}).get('facts', [])]

    def test_all_printed_codes_and_actual_child_variants_are_present_once(self):
        self.assertEqual(len(BASE_CODES), 41)
        self.assertEqual(len(C3_TYPES), 22)
        self.assertEqual(set(self.measures), BASE_CODES | set(C3_TYPES))
        self.assertEqual(len(self.measures), 63)
        mids = {m['id'] for m in self.measures.values()}
        parent_ids = {r['to'] for r in self.data['relations']
                      if r['type'] == 'extends' and r['from'] in mids and r['to'] in mids}
        self.assertEqual(parent_ids, {self.measures['C3']['id']})
        self.assertEqual(len(mids - parent_ids), 62)
        for m in self.measures.values():
            self.assertEqual(m['period_id'], 'p2023')
            self.assertIn('2026', m['edition'])
            self.assertNotIn(m['status'], {'external', 'placeholder'})
        self.assertFalse({'AZL', 'HWB', 'LPR-A'} & set(self.measures),
                         'Other GA programs remain import inventory entries.')

    def test_c3_parent_has_only_own_breed_conservation_without_child_species(self):
        own = [(a, c) for a, c in self.records('C3') if c['origin'] == 'measure']
        self.assertEqual({(a['scheme'], a['class_id']) for a, _ in own}, {('jrc', 'jrc:Z22')})
        self.assertTrue(all(c['default_visible'] for _, c in own))
        self.assertEqual(self.measures['C3']['payments'], [])
        self.assertFalse(self.measures['C3'].get('animal_types'))

    def test_c3_children_inherit_only_the_actual_parent_conservation(self):
        taxa = {
            'dairy': ('capri:regio_row:DCOW', 'jrc-csp:DCOW', 'eurostat:animals:A2300F'),
            'suckler': ('capri:spel_activity:CALV', 'jrc-csp:OCAT', 'eurostat:animals:A2300H'),
            'bull': ('capri:regio_row:CATT', 'jrc-csp:OCAT', 'eurostat:animals:A2100'),
            'horse': ('capri:regio_row:EUQI', 'jrc-csp:OANI', 'eurostat:animals:A1100'),
            'sow': ('capri:regio_row:SOW2', 'jrc-csp:PIGS', 'eurostat:animals:A3120_3133'),
            'boar': ('capri:regio_row:BOAR', 'jrc-csp:PIGS', 'eurostat:animals:A3133'),
        }
        parent = self.measures['C3']['id']
        for code, kind in C3_TYPES.items():
            with self.subTest(code=code):
                records = self.records(code)
                actual = {a['class_id'] for a, c in records
                          if a['scheme'] in {'capri', 'jrc_csp', 'eurostat_animals'}}
                self.assertEqual(actual, set(taxa[kind]))
                inherited = [(a, c) for a, c in records if c['origin'] == 'direct_parent']
                self.assertEqual({a['class_id'] for a, _ in inherited}, {'jrc:Z22'})
                for _, context in inherited:
                    self.assertEqual(context['origin_measure_id'], parent)
                    self.assertEqual(context['inheritance_path'], [self.measures[code]['id'], parent])
                    self.assertTrue(context['default_visible'])
                self.assertTrue(all(c['origin'] == 'measure' for a, c in records
                                    if a['scheme'] in {'capri', 'jrc_csp', 'eurostat_animals'}))

    def test_identical_c3_payment_lines_still_point_to_their_own_page_position(self):
        payment_source_sets = []
        for code in ['C3.3.4', 'C3.3.6']:
            req = self.requirements['req-bw-' + code.lower().replace('.', '-') + '-specific-2026']
            own = [self.sources[ref] for ref in req['source_refs']
                   if self.sources[ref]['doc'] == 'doc-supp-bw-ga-2026']
            own_boxes = {tuple(box) for source in own for box in source['boxes']}
            payment = self.measures[code]['payments'][0]
            refs = {ref for ref in payment['source_refs']
                    if self.sources[ref]['doc'] == 'doc-supp-bw-ga-2026'}
            self.assertTrue(refs)
            payment_source_sets.append(refs)
            for ref in refs:
                source = self.sources[ref]
                self.assertEqual(source['page'], 61)
                self.assertTrue({tuple(box) for box in source['boxes']} <= own_boxes)
        self.assertFalse(payment_source_sets[0] & payment_source_sets[1],
                         'Repeated text at another location is a different source anchor.')

    def test_heumilk_and_rgv_do_not_invent_a_dairy_cow_species(self):
        classes = {a['class_id'] for a, _ in self.records('A2')}
        self.assertIn('capri:regio_row:MILK', classes)
        self.assertFalse({'capri:regio_row:DCOW', 'jrc-csp:DCOW', 'eurostat:animals:A2300F'} & classes)
        self.assertFalse(any(a['scheme'] == 'eurostat_animals' for a, _ in self.records('A2')))

    def test_nc020_and_nc460_are_options_and_never_default_sheep_husbandry(self):
        sheep = {'capri:regio_row:SHEP', 'jrc-csp:SHGT', 'eurostat:animals:A4100'}
        for code in ['B1.2', 'B3.2', 'B4', 'B5']:
            with self.subTest(code=code):
                options = [(a, c) for a, c in self.records(code) if a['class_id'] in sheep]
                self.assertEqual({nc for _, c in options for nc in c['land_use_codes']}, {'020', '460'})
                self.assertEqual({a['scheme'] for a, _ in options}, {'capri', 'jrc_csp', 'eurostat_animals'})
                for assertion, context in options:
                    self.assertEqual(assertion['context']['role'], 'eligible_land_use')
                    self.assertEqual(context['meaning'], 'eligibility')
                    self.assertEqual(context['origin'], 'linked_source')
                    self.assertFalse(context['default_visible'])
                    self.assertEqual(context['scope'], 'land_use')
                    fact = next(f for f in self.requirements[assertion['requirement_id']]['structured']['facts']
                                if f['id'] == assertion['fact_id'])
                    self.assertEqual(fact['subject']['id'], 'land_use_code')
                    self.assertIn(fact['value'], {'020', '460'})
                    self.assertTrue(all(self.sources[ref]['doc'] == 'doc-supp-bw-fakt-nutzcodes-2026'
                                        and self.sources[ref]['page'] == 1 for ref in assertion['source_refs']))

    def test_b32_does_not_borrow_new_sowing_codes_from_neighboring_table_columns(self):
        codes = {nc for _, context in self.records('B3.2') for nc in context['land_use_codes']}
        self.assertTrue({'020', '451', '460'} <= codes)
        self.assertFalse({'441', '442', '443'} & codes)
        self.assertFalse(any(f.get('subject', {}).get('id') == 'land_use_code'
                             and f.get('value') in {'441', '442', '443'} for _, f in self.facts('B3.2')))

    def test_nc925_is_a_code_option_without_an_invented_grassland_class(self):
        for code in ['B1.2', 'B3.2', 'B4', 'B5']:
            with self.subTest(code=code):
                rid = 'req-bw-' + code.lower().replace('.', '-') + '-nc-925-2026'
                req = self.requirements[rid]
                self.assertIn(rid, self.measures[code]['requirement_ids'])
                self.assertIn('Biotope mit landwirtschaftlicher Nutzung', req['text'])
                self.assertEqual([f['value'] for f in req['structured']['facts']], ['925'])
                self.assertFalse(any(a.get('requirement_id') == rid for a in self.assertions.values()),
                                 'This generic biotope code alone does not identify a grassland class.')

    def test_biomass_measures_do_not_acquire_an_unsupported_arable_class(self):
        for code in ['E14', 'E15']:
            self.assertFalse({a['class_id'] for a, _ in self.records(code)} & {
                'capri:regio_row:ARAB', 'capri:landuse_aggregate:ARAB', 'jrc-csp:ARAB'})
            self.assertTrue(any(a['scheme'] == 'jrc' and c['origin'] == 'measure'
                                for a, c in self.records(code)))

    def test_program_rule_remains_shared_and_g2_area_condition_is_not_given_to_g1(self):
        for code in self.measures:
            sewage = [(a, c) for a, c in self.records(code) if a['class_id'] == 'jrc:F115']
            self.assertTrue(sewage, code)
            self.assertTrue(all(c['origin'] == 'shared_rule' and not c['default_visible'] for _, c in sewage))
        rid = next(rid for rid in self.requirements if rid.endswith('-common-g-min-area-2026'))
        actual = {code for code, m in self.measures.items() if rid in m['requirement_ids']}
        self.assertEqual(actual, {'G2.1', 'G2.2', 'G3.1', 'G3.2', 'G3.3', 'G4.1', 'G4.2', 'G5', 'G6', 'G7'})

    def test_kennarten_method_distinguishes_measurement_advice_from_binding_counts(self):
        method = self.requirements['req-bw-b3-2-kennarten-method-2026']
        facts = {f['id'].split('-kennarten-method-')[1]: f for f in method['structured']['facts']}
        self.assertEqual((facts['margin-2026']['value'], facts['margin-2026']['unit']), (3, 'm'))
        self.assertEqual(facts['thirds-2026']['value'], 3)
        self.assertNotIn('value', facts['arm-reach-2026'], 'Approximately 80 cm is not an exact threshold.')
        photos = self.requirements['req-bw-b3-2-kennarten-photocount-2026']['structured']['facts']
        self.assertEqual({(f['subject']['normalized']['property'], f['operator'], f['value']) for f in photos},
                         {('count', 'gte', 18), ('species_count', 'gte', 6)})
        advice = self.requirements['req-bw-b3-2-kennarten-advice-2026']
        self.assertEqual(advice['role'], 'source_context')
        self.assertEqual(advice['review']['status'], 'reviewed_context')
        self.assertFalse(advice['structured']['facts'])

    def test_ffh_advice_never_becomes_a_generic_fertilisation_ban_or_animal_holding(self):
        advice = self.requirements['req-bw-b5-ffh-guidance-2026']
        self.assertEqual(advice['role'], 'source_context')
        self.assertEqual(advice['review']['status'], 'reviewed_context')
        self.assertEqual(advice['structured']['facts'], [])
        self.assertFalse(any(a.get('requirement_id') == advice['id'] for a in self.assertions.values()))
        forbidden = {'capri:regio_row:CATT', 'capri:regio_row:PIGS', 'jrc-csp:OCAT', 'jrc-csp:PIGS'}
        self.assertFalse(forbidden & {a['class_id'] for a, _ in self.records('B5')})

    def test_brother_rooster_duration_and_weight_are_alternatives(self):
        req = self.requirements['req-bw-g3-3-mastabschluss-2026']
        facts = {f['id']: f for f in req['structured']['facts']}
        alternatives = [r for r in req['structured']['rules'] if r['kind'] == 'any']
        self.assertEqual(len(alternatives), 1)
        values = {(facts[n['fact_id']]['value'], facts[n['fact_id']]['unit'])
                  for n in alternatives[0].get('args', alternatives[0].get('body', {}).get('args', []))}
        self.assertEqual(values, {(90, 'day'), (1.5, 'kg')})

    def test_current_piglet_exit_weight_has_no_invented_historical_upper_bound(self):
        facts = self.requirements['req-bw-g6-ausstallgewicht-2026']['structured']['facts']
        self.assertEqual(len(facts), 1)
        self.assertEqual((facts[0]['operator'], facts[0]['value'], facts[0]['unit']), ('gte', 25, 'kg'))
        self.assertNotIn('max_value', facts[0])

    def test_poultry_premiums_keep_the_original_hundred_animal_denominator(self):
        for code, amount in [('G3.1', 25), ('G3.2', 65), ('G3.3', 130), ('G4.1', 130)]:
            payments = [p for p in self.measures[code]['payments'] if p['kind'] == 'base']
            self.assertEqual([(p['amount'], p['unit'], p['basis']) for p in payments], [(amount, '100_head', 'animal')])

    def test_tierwohl_calculation_groups_and_application_year_conditions_are_separate(self):
        initial_id = 'req-bw-g2-1-common-g-initial-placement-2026'
        average_id = 'req-bw-g4-2-common-g-year-average-2026'
        self.assertEqual({code for code, m in self.measures.items() if initial_id in m['requirement_ids']},
                         {'G2.1', 'G2.2', 'G3.1', 'G3.2', 'G3.3', 'G4.1', 'G6', 'G7'})
        self.assertEqual({code for code, m in self.measures.items() if average_id in m['requirement_ids']},
                         {'G4.2', 'G5'})
        initial = self.requirements[initial_id]
        facts = {f['id']: f for f in initial['structured']['facts']}
        rules = initial['structured']['rules']
        self.assertEqual(len(rules), 2)
        self.assertTrue(all(r['kind'] == 'if' for r in rules))
        consequences = [facts[r['then']['fact_id']] for r in rules]
        self.assertEqual({f['kind'] for f in consequences}, {'date', 'category'})
        date = next(f for f in consequences if f['kind'] == 'date')
        self.assertEqual((date['value'], date['operator']), ('01-01', 'gte'))
        self.assertEqual(next(f for f in consequences if f['kind'] == 'category')['modality'], 'permission')
        average = self.requirements[average_id]['structured']['facts']
        self.assertEqual([(f['value'], f['modality']) for f in average], [('Jahresdurchschnittsbestand', 'definition')])
        for rid in [initial_id, average_id]:
            self.assertTrue(all(self.sources[ref]['doc'] == 'doc-supp-bw-ga-2026'
                                and self.sources[ref]['page'] == 51 for ref in self.requirements[rid]['source_refs']))
            self.assertFalse(any(a.get('requirement_id') == rid for a in self.assertions.values()))

    def test_seed_quality_threshold_is_a_condition_not_an_admixture_obligation(self):
        req = self.requirements['req-bw-e1-2-common-seed-quality-2026']
        facts = {f['id']: f for f in req['structured']['facts']}
        rules = req['structured']['rules']
        self.assertEqual(len(rules), 1)
        rule = rules[0]
        self.assertEqual(rule['kind'], 'if')
        condition = facts[rule['condition']['fact_id']]
        self.assertEqual((condition['operator'], condition['value'], condition['modality']), ('gt', 3, 'condition'))
        self.assertTrue(condition['conditional'])
        self.assertEqual(rule['then']['op'], 'all')
        consequences = [facts[n['fact_id']] for n in rule['then']['args']]
        self.assertEqual({(f['operator'], f['value']) for f in consequences}, {('gte', 60), ('gte', 90)})
        self.assertTrue(all(f['modality'] == 'obligation' and f['conditional'] for f in consequences))

    def test_eleven_originals_have_provenance_geometry_and_actual_measure_links(self):
        actual = {d['id'] for d in self.data['documents'] if d.get('region') == 'BW'}
        self.assertEqual(actual, BW_DOCUMENTS)
        supplements = {s['document_id']: s for s in self.data['source_supplements']['sources']}
        for did in BW_DOCUMENTS:
            with self.subTest(document=did):
                doc = self.documents[did]
                self.assertRegex(doc['sha256'], r'^[a-f0-9]{64}$')
                self.assertEqual(doc['page_count'], len(doc['pages']))
                self.assertEqual([p['number'] for p in doc['pages']], list(range(1, doc['page_count'] + 1)))
                for field in ['publisher', 'original_title', 'edition', 'original_url', 'download_url', 'retrieved_at']:
                    self.assertTrue(doc['provenance'][field])
                self.assertIn('landwirtschaft-bw.de/', doc['provenance']['download_url'])
                linked = {m['id'] for m in self.measures.values() if did in m['source_documents']}
                self.assertTrue(linked)
                self.assertEqual(set(supplements[did]['measure_ids']), linked)
                self.assertTrue(any(a['doc'] == did for a in self.sources.values()))

    def test_bw_facts_and_assertions_point_to_the_own_edition_with_exact_spans(self):
        for code, measure in self.measures.items():
            for req, fact in self.facts(code):
                with self.subTest(code=code, fact=fact['id']):
                    ev = fact['evidence']; span = ev['source_span']
                    self.assertEqual(ev['quote'], req['text'][span['start']:span['end']])
                    self.assertTrue(ev['source_refs'])
                    for ref in ev['source_refs']:
                        source = self.sources[ref]
                        self.assertIn(source['doc'], BW_DOCUMENTS)
                        self.assertIn(source['doc'], measure['source_documents'])
                        self.assertTrue(1 <= source['page'] <= self.documents[source['doc']]['page_count'])
            for assertion, _ in self.records(code):
                self.assertEqual(assertion['context']['review']['human'], 'not_reviewed')
                self.assertTrue(assertion['source_refs'])
                self.assertTrue(all(self.sources[ref]['doc'] in BW_DOCUMENTS for ref in assertion['source_refs']))


if __name__ == '__main__':
    unittest.main()
