"""Fachliche Regressionen zur abgeschlossenen NiB-AUM-GL-Fassung 01.03.2021.

Die Tabellenwerte wurden an der 2020 neu gefassten Anlage 10 (physische
Seiten 12–15) geprüft. Sie sichern insbesondere die Trennung von Punkten,
Geldbeträgen, echten Nullwerten und leeren Zellen. Ein privater Merge-Entwurf
kann vor der Integration über DEJA_METT_GL_FRAGMENT geprüft werden.
"""
import json
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.classification_rules import fact_applies  # noqa: E402

MAIN = 'doc-ni-nib-aum-2014-fassung-2021'
POINT_SOURCE = 'doc-supp-ni-nib-aum-aenderung-2020'
CODES = ('GL1', 'GL1.1', 'GL1.2', 'GL2', 'GL2.1', 'GL2.2',
         'GL3', 'GL3.1', 'GL3.2', 'GL4', 'GL5', 'GL5.1', 'GL5.2', 'GL5.3')

# a–e: A1/A2 (Moor-/Mineralboden). f–q: A, dann die vorhandenen
# Kompensationsspalten F, G, ...; fehlende Tupelpositionen sind keine Nullen.
POINT_VALUES = {
    'a': (6, 4), 'b': (7, 2), 'c': (5, 4), 'd': (3, 2), 'e': (3, 0),
    'f': (20,), 'g': (23, 4), 'h': (21, 3, 0), 'i': (22, 5, 0, 0),
    'j': (20, 0, 0, 0, 0), 'k': (12, 0, 0, 0, 0, 0),
    'l': (12, 2, 0, 0, 0, 3, 3), 'm': (8, 0, 3, 4, 3, 0, 5, 4),
    'n': (3, 0, 3, 3, 3, 3, 3, 3, 3),
    'o': (3, 2, 0, 0, 3, 3, 3, 3, 3, 3),
    'p': (4, 2, 4, 4, 2, 2, 3, 2, 4, 4, 4),
    'q': (40, 16, 17, 19, 18, 20, 28, 28, 32, 28, 37, 36),
}


def mid(code):
    return 'ni-2014-nib-aum-' + code.lower().replace('.', '-') + '-2021'


def walk(value):
    """Traverse stored calculation/AST data, without evaluating legal claims."""
    yield value
    children = value.values() if isinstance(value, dict) else value if isinstance(value, list) else ()
    for child in children:
        yield from walk(child)


def fact_ids(ast):
    return {v['fact_id'] for v in walk(ast) if isinstance(v, dict) and v.get('op') == 'fact'}


class NiBAumGLCompletion2021(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.measures = {code: json.loads((ROOT / 'data/measures' / f'{mid(code)}.json').read_text())
                        for code in CODES}
        fragment = os.environ.get('DEJA_METT_GL_FRAGMENT')
        if fragment:
            data = json.loads(Path(fragment).read_text())
            cls.requirements = {r['id']: r for r in data['requirements']}
            cls.assertions = data['assertions']
            cls.assignments = data['assignments']
            cls.relations = data['relations']
            cls.annotations = {a['id']: a for a in data['annotations']}
        else:
            cls.requirements = {r['id']: r for r in json.loads((ROOT / 'data/requirements.json').read_text())}
            cls.assertions = json.loads((ROOT / 'data/classification_assertions.json').read_text())['assertions']
            cls.assignments = json.loads((ROOT / 'data/requirement_applicability.json').read_text())['assignments']
            cls.relations = json.loads((ROOT / 'data/relations.json').read_text())
            cls.annotations = {a['id']: a for a in json.loads((ROOT / 'data/annotations.json').read_text())}

    def req(self, suffix):
        return self.requirements['req-ni-nib-2021-' + suffix]

    def fact(self, suffix, subject):
        matches = [f for f in self.req(suffix)['structured']['facts'] if f['subject']['id'] == subject]
        self.assertEqual(len(matches), 1, (suffix, subject))
        return matches[0]

    def effective(self, code):
        m = self.measures[code]
        return [f for rid in m['requirement_ids'] if rid in self.requirements
                for f in self.requirements[rid]['structured']['facts'] if fact_applies(f, m)]

    def cells(self, row):
        return {c['column']: c for c in self.fact('annex10-row-' + row, 'selected-condition')['table_cells']}

    def test_historical_identity_and_groups_without_duplicate_grants(self):
        self.assertEqual({m['code'] for m in self.measures.values()}, set(CODES))
        for m in self.measures.values():
            self.assertEqual(m['period_id'], 'p2014')
            self.assertEqual(m['legal_metadata']['enactment_date'], '2015-07-15')
            self.assertEqual(m['legal_metadata']['version_date'], '2021-03-01')
            self.assertEqual(m['legal_metadata']['version_valid_to'], '2023-12-31')
        for code in ('GL1', 'GL2', 'GL3', 'GL5'):
            self.assertEqual(self.measures[code]['record_scope'], 'program_group')
            self.assertEqual(self.measures[code]['payments'], [])

    def test_full_point_table_retains_all_17_rows_and_88_exact_values(self):
        rows = {r['id'].rsplit('-', 1)[-1]: r for r in self.requirements.values()
                if r['id'].startswith('req-ni-nib-2021-annex10-row-')}
        self.assertEqual(set(rows), set(POINT_VALUES))
        numeric = []
        for row, expected in POINT_VALUES.items():
            columns = ['A1', 'A2'] if row < 'f' else ['A'] + list('FGHIJKLMNOP')
            actual = {f['point_table']['column']: f['value']
                      for f in rows[row]['structured']['facts'] if 'point_table' in f}
            self.assertEqual(actual, dict(zip(columns, expected)), row)
            fs = [f for f in rows[row]['structured']['facts'] if 'point_table' in f]
            self.assertTrue(all(f['unit'] == 'point' for f in fs))
            self.assertTrue(all(f['conditional'] == (row not in ('e', 'o')) for f in fs))
            numeric.extend(fs)
        self.assertEqual(len(numeric), 88)
        self.assertEqual(sum(f['value'] == 0 for f in numeric), 21)

    def test_footnote_one_rows_are_source_context_without_selectable_payment(self):
        for row in ('e', 'o'):
            requirement = self.req('annex10-row-' + row)
            self.assertEqual(requirement['role'], 'source_context')
            self.assertEqual(requirement['structured']['rules'], [])
            for fact in requirement['structured']['facts']:
                self.assertEqual(fact['modality'], 'definition')
                for code in ('GL1.2', 'GL4'):
                    self.assertFalse(fact_applies(fact, self.measures[code]))
        for code in ('GL1.2', 'GL4'):
            for payment in self.measures[code]['payments']:
                calculation = payment.get('calculation', {})
                if calculation.get('point_unit') == 'point':
                    self.assertEqual(calculation['excluded_table_rows'], ['e', 'o'])
                    self.assertIn(self.req('annex10-footnote-1')['id'], calculation['exclusion_requirement_ids'])

    def test_baseline_cells_do_not_become_additional_gl12_points(self):
        for row in ('b', 'd'):
            for fact in self.req('annex10-row-' + row)['structured']['facts']:
                if 4 in fact.get('point_table', {}).get('footnote_numbers', []):
                    self.assertFalse(fact_applies(fact, self.measures['GL1.2']))
                    self.assertTrue(fact_applies(fact, self.measures['GL4']))
        for payment in self.measures['GL1.2']['payments']:
            calculation = payment.get('calculation', {})
            if calculation.get('point_unit') == 'point':
                self.assertEqual(set(calculation['informational_cells_by_measure'][mid('GL1.2')]),
                                 {'b/A1', 'b/A2', 'd/A1', 'd/A2', 'e/A1'})

    def test_blank_cells_are_neither_zero_points_nor_individual_ea_assessments(self):
        for row in POINT_VALUES:
            cells = self.cells(row)
            for column in ('X', 'Y'):
                self.assertEqual(cells[column]['status'], 'blank_entry_field')
                self.assertIsNone(cells[column]['value'])
            fs = [f for f in self.req('annex10-row-' + row)['structured']['facts'] if 'point_table' in f]
            numeric_columns = {f['point_table']['column'] for f in fs}
            for column, cell in cells.items():
                if cell['status'] != 'numeric':
                    self.assertIsNone(cell['value'], (row, column))
                    self.assertNotIn(column, numeric_columns)
        self.assertEqual((self.cells('e')['A2']['status'], self.cells('e')['A2']['value']), ('numeric', 0))
        self.assertEqual((self.cells('h')['G']['status'], self.cells('h')['G']['value']), ('numeric', 0))
        self.assertEqual(self.cells('f')['F']['status'], 'blank_not_applicable')

    def test_point_coefficient_is_not_a_flat_payment_or_a_later_period_multiplier(self):
        self.assertEqual([p['amount'] for p in self.measures['GL1.1']['payments'] if p['kind'] == 'base'], [170])
        for code in ('GL1.2', 'GL4'):
            payments = self.measures[code]['payments']
            self.assertEqual([p['amount'] for p in payments if p['kind'] == 'addon'], [85])
            coefficient = [p for p in payments if p['kind'] == 'calculation_coefficient']
            self.assertEqual(len(coefficient), 1)
            self.assertEqual(coefficient[0]['amount'], 13)
            self.assertEqual(coefficient[0]['basis'], 'calculation')
            self.assertFalse(any(p['amount'] == 13 and p['kind'] in ('base', 'addon') for p in payments))
            point_calcs = [p['calculation'] for p in payments if p.get('calculation', {}).get('point_unit') == 'point']
            self.assertTrue(point_calcs)
            for calc in point_calcs:
                self.assertEqual(calc['coefficient'], 13)
                self.assertEqual(calc['coefficient_unit'], 'EUR/ha_point')
                self.assertEqual(calc['area_unit'], 'ha')
                self.assertTrue(calc['requires_individual_inputs'])
                self.assertFalse(calc['automatic_amount_available'])
                self.assertNotIn(1.5, [v for v in walk(calc) if isinstance(v, (int, float))])
                self.assertNotRegex(calc['expression'], r'\b1[.,]5\b')
        self.assertTrue(all(p['amount'] is None for code in ('GL1.2', 'GL4')
                            for p in self.measures[code]['payments'] if p['kind'] == 'calculated'))

    def test_points_use_soil_column_then_first_selected_compensation_column(self):
        soil = self.fact('annex10-appendix-b-2a', 'soil-column')['calculation']
        self.assertEqual(soil['operation'], 'select_by_soil')
        self.assertEqual(soil['input_rows'], list('abcde'))
        self.assertEqual(soil['columns'], {'moor': 'A1', 'mineral': 'A2'})
        first = self.fact('annex10-appendix-b-2b', 'first-selected-column')['calculation']
        self.assertEqual(first['operation'], 'first_selected_then_column')
        self.assertEqual(first['first_point_column'], 'A')
        self.assertEqual(first['following_point_column'], 'uppercase(first_selected_row)')
        self.assertEqual(first['row_order'], list('fghijklmnopq'))
        # The published table and its unrevised appendix disagree: preserve both.
        self.assertEqual(first['literal_row_range'], ['f', 'p'])
        self.assertEqual(first['published_table_row_range'], ['f', 'q'])
        self.assertEqual(first['literal_column_range'], ['F', 'O'])
        self.assertEqual(first['published_table_column_range'], ['F', 'P'])
        self.assertEqual(first['source_conflict'], 'table_vs_appendix_ranges')

    def test_ea_deduction_remains_points_minus_points(self):
        gross = self.fact('annex10-appendix-b-3', 'gross-points')['calculation']
        net = self.fact('annex10-appendix-b-4', 'net-points')['calculation']
        self.assertEqual((gross['operation'], gross['column'], gross['unit']), ('sum', 'X', 'point'))
        self.assertEqual((net['operation'], net['left'], net['right'], net['unit']),
                         ('subtract', 'gross_points_X', 'EA_points_Y', 'point'))
        limits = self.fact('annex10-footnote-2', 'no-fertiliser-exclusivity')['calculation']
        self.assertEqual(limits, {'operation': 'first_only', 'if_first_row': 'f', 'among_rows': list('ghijkl')})
        gl4 = [p for p in self.measures['GL4']['payments'] if p['kind'] == 'calculated']
        self.assertEqual(len(gl4), 2)
        self.assertEqual(len({p['alternative_group'] for p in gl4}), 1)
        self.assertFalse(any(r['from'] == mid('GL4') and r['to'] == mid('GL2.2')
                             and r['type'] in ('extends', 'requires') for r in self.relations))

    def test_all_seven_footnotes_keep_informational_values_and_reduction_conditions(self):
        for n in range(1, 8):
            self.assertTrue(self.req(f'annex10-footnote-{n}')['source_refs'])
        for row in ('e', 'o'):
            self.assertIn(1, self.fact('annex10-row-' + row, 'selected-condition')['table_row_footnotes'])
        baseline = self.fact('annex10-footnote-4', 'gl11-baseline')
        self.assertTrue(fact_applies(baseline, self.measures['GL1.2']))
        self.assertFalse(fact_applies(baseline, self.measures['GL4']))
        reduction = self.fact('annex10-footnote-5', 'maximum-reduction')
        self.assertEqual(reduction['modality'], 'condition')
        self.assertNotIn('value', reduction)  # no invented individual reduction
        self.assertIn('unresolved', reduction['scope'])
        # Follow visible superscripts, not hidden PDF text-layer artefacts.
        for row, column in (('a', 'A1'), ('a', 'A2'), ('c', 'A1'), ('c', 'A2'), ('e', 'A2')):
            self.assertNotIn(5, self.cells(row)[column]['footnote_numbers'])
        self.assertEqual(self.cells('i')['F']['footnote_numbers'], [5])

    def test_row_k_substitutes_first_cut_timing_for_the_displayed_80_kg_heading(self):
        row = self.req('annex10-row-k')
        self.assertIn('80 kg N/ha/a', row['text'])
        self.assertIn(6, self.fact('annex10-row-k', 'selected-condition')['table_row_footnotes'])
        timing = self.fact('annex10-footnote-6', 'fertiliser-after-cut')
        self.assertEqual(timing['subject']['normalized']['action'], 'fertilise')
        self.assertEqual((timing['temporal']['relative_to'], timing['temporal']['direction']), ('first_cut', 'after'))
        self.assertTrue(timing['conditional'])
        self.assertFalse(any(f.get('value') == 80 and f['kind'] == 'quantity' for f in row['structured']['facts']))

    def test_point_margin_ban_includes_grazing_and_other_use_and_water_needs_a_plan(self):
        width = self.fact('annex10-row-p', 'margin-width')
        self.assertEqual((width['value'], width['unit']), (2.5, 'm'))
        for action in ('mow', 'graze', 'use_biomass'):
            f = self.fact('annex10-row-p', 'margin-ban-' + action)
            self.assertEqual((f['modality'], f['temporal']['within']), ('prohibition', '01-01/07-31 inclusive'))
            self.assertTrue(f['conditional'])
        plan = self.fact('annex10-footnote-7', 'water-protocol')
        self.assertTrue(plan['conditional'])
        self.assertIn('genehmigt', plan['subject']['label'])
        self.assertIn('UNB', plan['subject']['label'])
        self.assertIn('unresolved', plan['scope'])

    def test_gl21_stocking_is_an_or_within_the_rest_period(self):
        head = self.fact('gl2-1-102-1', 'head-limit')
        gve = self.fact('gl2-1-102-1', 'gve-limit')
        self.assertEqual((head['value'], head['unit'], head['operator']), (3, 'head/ha', 'lte'))
        self.assertEqual((gve['value'], gve['unit'], gve['operator']), (1.5, 'GVE/ha', 'lte'))
        for f in (head, gve):
            self.assertEqual(f['temporal']['within'], '03-21/06-05 inclusive')
            self.assertIn('Maßnahmenfläche', f['scope']['denominator'])
        rules = self.req('gl2-1-102-1')['structured']['rules']
        alternatives = [v for rule in rules for v in walk(rule)
                        if isinstance(v, dict) and v.get('op') == 'any'
                        and fact_ids(v) == {head['id'], gve['id']}]
        self.assertTrue(alternatives)
        liquid = self.fact('gl2-1-102-1', 'liquid-manure')
        self.assertEqual(liquid['subject']['normalized']['material'], 'liquid_organic_fertiliser')
        self.assertFalse(any(f['subject']['normalized'].get('action') == 'graze' and f['modality'] == 'prohibition'
                             for f in self.req('gl2-1-102-1')['structured']['facts']))

    def test_dairy_exception_shortens_activity_and_stocking_limits_with_real_definition(self):
        for key in ('soil', 'care', 'mow', 'resow', 'liquid-manure', 'head-limit', 'gve-limit'):
            f = self.fact('gl2-1-102-1', key)
            self.assertEqual(f['exception_status'], 'documented')
            self.assertTrue(f['exceptions'])
            self.assertIn('req-ni-nib-2021-gl2-1-102-2', json.dumps(f, ensure_ascii=False))
        end = self.fact('gl2-1-102-2', 'dairy-end')
        self.assertEqual((end['value'], end['operator']), ('05-20', 'eq'))
        self.assertTrue(end['temporal']['end_inclusive'])
        cows = self.fact('annex11-milk-producers', 'dairy-cows')
        self.assertEqual((cows['value'], cows['operator'], cows['unit']), (10, 'gte', 'head'))
        delivery = self.fact('annex11-milk-producers', 'milk-delivery')
        processing = self.fact('annex11-milk-producers', 'own-processing')
        rule = self.req('annex11-milk-producers')['structured']['rules'][0]['body']
        self.assertEqual(rule['op'], 'all')
        self.assertIn(cows['id'], fact_ids(rule))
        self.assertTrue(any(v.get('op') == 'any' and fact_ids(v) == {delivery['id'], processing['id']}
                            for v in walk(rule) if isinstance(v, dict)))
        refuge = self.fact('gl2-1-102-2-1', 'refuge-share')
        self.assertEqual((refuge['value'], refuge['operator'], refuge['scope']['denominator']), (10, 'gte', 'Schlaggröße'))
        self.assertEqual(self.fact('gl2-1-102-2-1', 'refuge-use')['value'], '06-06')

    def test_gl22_packages_are_alternative_and_do_not_inherit_dairy_shortening(self):
        links = self.measures['GL2.2']['requirement_ids']
        self.assertNotIn('req-ni-nib-2021-gl2-1-102-1', links)
        self.assertFalse(any(rid.startswith('req-ni-nib-2021-gl2-1-102-2') for rid in links))
        packages = [p for p in self.measures['GL2.2']['payments'] if 'package-' in p['id']]
        self.assertEqual({p['amount'] for p in packages}, {160, 205})
        self.assertEqual(len({p['alternative_group'] for p in packages}), 1)
        water = [p for p in self.measures['GL2.2']['payments'] if 'water-' in p['id']]
        self.assertEqual([p['amount'] for p in water], [265, 265])
        self.assertEqual(len({p['alternative_group'] for p in water}), 1)
        self.assertNotEqual(water[0]['alternative_group'], packages[0]['alternative_group'])
        pairs = self.fact('gl2-2-104-2-3', 'allowed-addon-pairs')['value']
        self.assertEqual(pairs, [['104.2.1', '104.2.3'], ['104.2.2', '104.2.3']])

    def test_gl22_activity_bans_and_staggered_grazing_have_distinct_windows(self):
        for suffix, end, horse in [('gl2-2-106-1', '06-15', '06-16'), ('gl2-2-106-2', '06-20', '06-21')]:
            for key in ('soil', 'care', 'mow', 'resow', 'mineral_fertiliser', 'organic_fertiliser'):
                f = self.fact(suffix, key)
                self.assertEqual((f['modality'], f['temporal']['within']), ('prohibition', '03-16/' + end + ' inclusive'))
                self.assertTrue(f['conditional'])
            ban = self.fact(suffix, 'no-grazing-before-april16')
            self.assertEqual((ban['subject']['normalized']['action'], ban['modality'], ban['temporal']['within']),
                             ('graze', 'prohibition', '03-16/04-15 inclusive'))
            horses = self.fact(suffix, 'horse-rest-ban')
            self.assertEqual(horses['animal_types'], ['horse'])
            self.assertEqual(horses['temporal']['within'], '03-16/' + end + ' inclusive')
            self.assertEqual(self.fact(suffix, 'horse-earliest')['value'], horse)
        self.assertEqual(self.fact('gl2-2-106-1', 'stocking-04-16')['value'], 2)
        for start, end, count in [('04-16', '05-15', 1), ('05-16', '06-01', 2), ('06-02', '06-20', 3)]:
            f = self.fact('gl2-2-106-2', 'stocking-' + start)
            self.assertEqual((f['value'], f['unit'], f['temporal']['within']), (count, 'head/ha', start + '/' + end + ' inclusive'))

    def test_gl3_erosion_classes_are_not_slope_percentages_and_density_is_holding_wide(self):
        base = self.fact('gl3-1-109-2', 'erosion-class')
        addition = self.fact('gl3-2-113-2', 'erosion-class')
        self.assertEqual(base['value'], ['Enat4', 'Enat5'])
        self.assertEqual(addition['value'], 'Enat5')
        self.assertNotIn('unit', base)
        self.assertNotIn('unit', addition)
        density = self.fact('gl3-1-110-1', 'annual-holding-density')
        self.assertEqual((density['value'], density['operator'], density['unit']), (0.3, 'gte', 'RGV/ha'))
        self.assertEqual(density['aggregation'], 'annual_mean')
        self.assertEqual(density['scope']['holding'], 'gesamter Betrieb')
        self.assertEqual(density['scope']['denominator'], 'gesamte Dauergrünlandfläche des Betriebs')
        self.assertTrue(density['scope']['not_field_minimum'])
        self.assertEqual(density['temporal']['recurrence'], 'yearly')

    def test_gl3_portion_grazing_definition_is_not_a_required_daily_practice(self):
        ban = self.fact('gl3-1-110-4', 'portion-grazing-ban')
        self.assertEqual((ban['modality'], ban['subject']['normalized']['method']), ('prohibition', 'intensive_portion_grazing'))
        definition = self.fact('annex13-intensive-portion-grazing', 'daily-allocation')
        self.assertEqual((definition['modality'], definition['value'], definition['operator']), ('definition', 1, 'gte'))
        self.assertEqual(definition['temporal']['period'], {'value': 1, 'unit': 'day'})
        self.assertEqual(self.fact('gl3-1-110-3', 'grazing-required')['modality'], 'obligation')
        self.assertEqual(self.fact('gl3-1-110-3', 'extra-cut')['modality'], 'permission')

    def test_gl3_emergency_feeding_requires_authority_agreement_and_cut_has_no_october_start(self):
        emergency = self.fact('gl3-2-114-1', 'emergency')
        agreement = self.fact('gl3-2-114-1', 'authority-agreement')
        ban = self.fact('gl3-2-114-1', 'feeding-ban')
        self.assertTrue(any(set(e.get('condition_fact_ids', [])) == {emergency['id'], agreement['id']}
                            for e in ban['exceptions']))
        exceptions = self.req('gl3-2-114-1')['structured']['rules'][0]['exception']
        self.assertEqual(exceptions['op'], 'any')
        self.assertTrue(any(v.get('op') == 'all' and fact_ids(v) == {emergency['id'], agreement['id']}
                            for v in walk(exceptions) if isinstance(v, dict)))
        cut = self.fact('gl3-2-114-3', 'cut-window')
        self.assertEqual((cut['operator'], cut['value']), ('lte', '11-15'))
        self.assertIsNone(cut.get('max_value'))
        self.assertEqual(self.fact('gl3-2-114-4', 'delayed-grazing')['temporal']['within'], '01-01/07-15 inclusive')

    def test_gl5_tiers_have_only_their_own_threshold_and_rate(self):
        tier_requirement_ids = {f'req-ni-nib-2021-gl5-120-{i}' for i in (1, 2, 3)}
        for i, count, amount in ((1, 4, 190), (2, 6, 220), (3, 8, 310)):
            code = f'GL5.{i}'
            effective = self.effective(code)
            thresholds = [f for f in effective if f['subject']['normalized'].get('property') == 'species_count']
            self.assertEqual([(f['value'], f['operator']) for f in thresholds], [(count, 'gte')])
            rates = [f for f in effective if f['id'].endswith('-tier-rate')]
            self.assertEqual([f['value'] for f in rates], [amount])
            payments = self.measures[code]['payments']
            self.assertEqual([p['amount'] for p in payments], [amount])
            self.assertEqual(set(self.measures[code]['requirement_ids']) & tier_requirement_ids,
                             {f'req-ni-nib-2021-gl5-120-{i}'})
            parents = [a for a in self.assignments if mid(code) in a['measure_ids']
                       and a['requirement_id'] == 'req-ni-nib-2021-gl5-122-1']
            self.assertEqual(len(parents), 1)
            self.assertEqual(parents[0]['scope'], 'parent')
            self.assertEqual(parents[0]['parent_measure_id'], mid('GL5'))

    def test_gl5_indicator_nodes_are_a_proof_list_not_31_mandatory_crops(self):
        indicators = self.req('annex14-indicator-list')['structured']['facts']
        self.assertEqual(len(indicators), 31)
        self.assertEqual({f['indicator_number'] for f in indicators}, set(range(1, 32)))
        self.assertTrue(all(f['indicator_group'] and f['modality'] == 'definition' for f in indicators))
        self.assertTrue(all(f['subject']['normalized']['object'] == 'indicator_species' for f in indicators))
        self.assertFalse(any(f['subject']['normalized'].get('action') in ('sow', 'plant', 'cultivate') for f in indicators))
        method = self.fact('gl5-122-2', 'each-half')
        self.assertIn('jede Hälfte', method['scope']['denominator'])
        self.assertEqual(method['subject']['normalized']['method'], 'transect_survey')
        margin = self.fact('gl5-122-3', 'edge-exclusion')
        self.assertEqual((margin['value'], margin['unit'], margin['modality']), (3, 'm', 'definition'))
        self.assertIn('kein ungemähter', margin['scope']['interpretation'])
        self.assertIn('Alle Bewirtschaftungsmaßnahmen', self.fact('gl5-122-7', 'same-day')['subject']['label'])

    def test_animal_contexts_do_not_turn_general_roughage_units_into_single_species(self):
        density = [a for a in self.assertions if a.get('fact_id') == self.fact('gl3-1-110-1', 'annual-holding-density')['id']
                   and a['scheme'] == 'eurostat_animals']
        self.assertEqual({a['class_id'] for a in density}, {'eurostat:animals:A0011'})
        self.assertTrue(all(a['context']['mapping_status'] == 'qualified' for a in density))
        horse = [a for a in self.assertions if a['scheme'] == 'eurostat_animals'
                 and mid('GL2.2') in a['measure_ids'] and a['class_id'] == 'eurostat:animals:A1100']
        self.assertTrue(horse)
        self.assertTrue(all(a['context']['conditional'] and a['context']['role'] == 'payment_variant' for a in horse))
        related = [a for a in self.assertions if set(a['measure_ids']) & {mid(c) for c in CODES}]
        self.assertTrue(all(a['context']['review']['human'] == 'not_reviewed' for a in related))

    def test_point_sources_use_the_effective_2020_amendment_and_exact_spans(self):
        for row in POINT_VALUES:
            r = self.req('annex10-row-' + row)
            page = 12 if row < 'f' else 13 if row < 'p' else 14
            for f in r['structured']['facts']:
                if 'point_table' not in f:
                    continue
                evidence = f['evidence']
                span = evidence['source_span']
                self.assertEqual(evidence['quote'], r['text'][span['start']:span['end']])
                refs = [self.annotations[a] for a in evidence['source_refs']]
                self.assertTrue(refs)
                self.assertEqual({a['doc'] for a in refs}, {POINT_SOURCE})
                self.assertEqual({a['page'] for a in refs}, {page})
                self.assertTrue(all(a['boxes'] for a in refs))


if __name__ == '__main__':
    unittest.main()
