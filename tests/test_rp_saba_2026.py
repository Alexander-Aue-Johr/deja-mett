"""Semantic regressions for RP SaBa, with no claim to calculate eligibility.

Copy to project/tests for normal use. Before integration, point
DEJA_METT_SABA_FRAGMENT at the isolated fragment.json. DEJA_METT_TEST_ROOT
selects a staged project; neither mode writes any catalog data.
"""
import json
import os
from pathlib import Path
import unittest

ROOT = Path(os.environ.get('DEJA_METT_TEST_ROOT', Path(__file__).resolve().parents[1]))
FRAGMENT = os.environ.get('DEJA_METT_SABA_FRAGMENT')
MEASURE = 'rp-2023-gap-saba-2026'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def evaluate(node, true_facts):
    if node['op'] == 'fact':
        return node['fact_id'] in true_facts
    if node['op'] == 'all':
        return all(evaluate(arg, true_facts) for arg in node['args'])
    if node['op'] == 'any':
        return any(evaluate(arg, true_facts) for arg in node['args'])
    if node['op'] == 'not':
        return not evaluate(node['arg'], true_facts)
    raise AssertionError(node)


class RheinlandPfalzSaBa2026Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if FRAGMENT:
            data = read(Path(FRAGMENT))
        else:
            data = {
                'measures': [read(p) for p in (ROOT/'data/measures').glob('rp-2023-gap-saba-*.json')],
                'requirements': read(ROOT/'data/requirements.json'),
                'annotations': read(ROOT/'data/annotations.json'),
                'documents': read(ROOT/'data/documents.json'),
                'assertions': read(ROOT/'data/classification_assertions.json')['assertions'],
                'open_contexts': read(ROOT/'data/classification_review.json')['open_contexts'],
            }
        cls.measures = [m for m in data['measures'] if m['id'].startswith('rp-2023-gap-saba-')]
        cls.measure = next(m for m in cls.measures if m['id'] == MEASURE)
        cls.requirements = {r['id']: r for r in data['requirements'] if r['id'].startswith('req-rp-saba-')}
        cls.facts = {f['id']: f for r in cls.requirements.values() for f in r['structured']['facts']}
        cls.rules = {rule['id']: rule for r in cls.requirements.values() for rule in r['structured']['rules']}
        cls.assertions = [a for a in data['assertions'] if a['id'].startswith('cla-rp-saba-')]
        cls.contexts = {c['id']: c for c in data['open_contexts'] if c['id'].startswith('open-rp-saba-')}
        cls.documents = {d['id']: d for d in data['documents']}

    def fact(self, slug):
        return self.facts['fact-rp-saba-' + slug]

    def rule(self, slug):
        return self.rules['rule-rp-saba-' + slug]

    def req(self, slug):
        return self.requirements['req-rp-saba-' + slug]

    def assert_necessary(self, rule_slug, permission_slug, prerequisites):
        rule = self.rule(rule_slug)
        self.assertEqual(rule['implication'], 'necessary_condition')
        self.assertEqual(rule['condition'], {'op': 'fact', 'fact_id': self.fact(permission_slug)['id']})
        present = {self.fact(slug)['id'] for slug in prerequisites}
        self.assertTrue(evaluate(rule['then'], present))
        for omitted in present:
            self.assertFalse(evaluate(rule['then'], present - {omitted}), omitted)

    def test_one_program_and_two_alternative_annual_base_payments(self):
        self.assertEqual(len(self.measures), 1)
        payments = self.measure['payments']
        self.assertEqual({p['amount'] for p in payments}, {780, 690})
        self.assertEqual(len(payments), 2)
        for payment in payments:
            self.assertEqual((payment['currency'], payment['unit'], payment['period'], payment['kind']),
                             ('EUR', 'ha', 'year', 'base'))
            self.assertIn('Keine Addition', payment['conditions'])
        follow = next(p for p in payments if p['amount'] == 690)
        self.assertIn('Genehmigung', follow['conditions'])
        self.assertEqual(self.measure['record_scope'], 'measure')

    def test_twenty_percent_is_holding_arable_area_and_smallholding_has_own_limit(self):
        share = self.fact('betriebsanteil')
        self.assertEqual((share['operator'], share['value'], share['unit']), ('lte', 20, 'percent'))
        self.assertEqual(share['scope']['basis'], 'Gesamtackerfläche des Unternehmens')
        small = self.fact('kleinbetrieb')
        area = self.fact('kleinbetrieb-foerderflaeche')
        self.assertEqual((small['operator'], small['value'], small['unit']), ('lte', 10, 'ha'))
        self.assertEqual((area['operator'], area['value'], area['unit']), ('lte', 2, 'ha'))
        self.assertTrue(area['conditional'])
        self.assertEqual(self.rule('kleinbetrieb-grenze')['condition']['fact_id'], small['id'])

    def test_six_metre_width_and_two_hectares_belong_to_distinct_geometry_choices(self):
        width, whole = self.fact('streifenbreite'), self.fact('ganze-parzelle')
        self.assertEqual((width['operator'], width['value'], width['unit']), ('gte', 6, 'm'))
        self.assertIn('überwiegende Länge', width['scope']['basis'])
        self.assertIn('streifenförmige', width['scope']['applies_when'])
        self.assertEqual((whole['operator'], whole['value'], whole['unit']), ('lte', 2, 'ha'))
        self.assertIn('statt Streifen', whole['scope']['applies_when'])
        self.assertTrue(width['conditional'] and whole['conditional'])

    def test_sowing_waiver_needs_same_prior_program_appraisal_and_approval(self):
        self.assert_necessary('saatbefreiung-voraussetzungen', 'saatbefreiung',
                              ['vorfoerderung', 'begutachtung', 'anerkennung-genehmigung'])
        self.assertIn('gleichen Maßnahme', self.fact('vorfoerderung')['evidence']['quote'])
        self.assertTrue(self.fact('saatbefreiung')['conditional'])
        self.assertIn('Ampfer', self.fact('unerwuenschter-bestand-ausschluss')['value'])

    def test_rodent_control_is_not_permitted_by_a_request_alone(self):
        self.assert_necessary('schadnager-voraussetzungen', 'schadnager-erlaubnis',
                              ['schadnager-antrag', 'schadnager-zulassung'])
        ban = self.fact('pflanzenschutzverbot')
        self.assertEqual(ban['operator'], 'prohibited')
        self.assertEqual(ban['exceptions'][0]['concept'], {'role': 'material', 'id': 'rodenticide'})
        self.assertEqual(set(ban['exceptions'][0]['condition_fact_ids']),
                         {self.fact('schadnager-antrag')['id'], self.fact('schadnager-zulassung')['id']})

    def test_final_year_october_permission_retains_all_four_conditions(self):
        self.assert_necessary('folgekultur-voraussetzungen', 'folgekultur-massnahmen',
                              ['folgekultur-letztes-jahr', 'folgekultur-datum',
                               'folgekultur-begruendung', 'folgekultur-genehmigung'])
        date = self.fact('folgekultur-datum')
        self.assertEqual((date['operator'], date['value']), ('gte', '10-01'))
        self.assertIn('letztes', date['scope']['time_basis'])

    def test_regular_care_accepts_mowing_or_mulching_but_not_neither(self):
        rule = self.rule('pflege-alternativen')['body']
        fixed = {self.fact(slug)['id'] for slug in ['pflegefenster', 'pflegehaeufigkeit',
                                                  'pflegeanteil', 'rueckzugsanteil']}
        self.assertFalse(evaluate(rule, fixed))
        for action in ['pflegemahd', 'pflegemulchen']:
            self.assertTrue(evaluate(rule, fixed | {self.fact(action)['id']}))
        date = self.fact('pflegefenster')
        self.assertEqual((date['value'], date['max_value']), ('07-15', '10-31'))
        frequency = self.fact('pflegehaeufigkeit')
        self.assertEqual((frequency['value'], frequency['scope']['time_basis']), (1, 'jährlich'))
        self.assertEqual((self.fact('pflegeanteil')['value'], self.fact('pflegeanteil')['max_value']), (50, 70))
        self.assertEqual((self.fact('rueckzugsanteil')['value'], self.fact('rueckzugsanteil')['max_value']), (30, 50))
        self.assertIn('komplementär', self.fact('rueckzugsanteil')['scope']['basis'])

    def test_mown_biomass_may_be_distributed_or_removed_only_after_mowing(self):
        rule = self.rule('maehgut-alternative')
        self.assertEqual(rule['condition']['fact_id'], self.fact('maehgut-mahdwahl')['id'])
        deadline = self.fact('maehgut-frist')
        self.assertEqual((deadline['operator'], deadline['value'], deadline['unit']), ('lte', 14, 'day'))
        fixed = {deadline['id']}
        self.assertFalse(evaluate(rule['then'], fixed))
        for option in ['maehgut-verteilen', 'maehgut-entfernen']:
            self.assertTrue(evaluate(rule['then'], fixed | {self.fact(option)['id']}))
            self.assertTrue(self.fact(option)['conditional'])
            self.assertEqual(self.fact(option)['scope']['applies_when'], 'Mahd gewählt')

    def test_schroepfschnitt_threshold_is_strict_density_on_ten_square_metres(self):
        density = self.fact('disteln-kreuzkraeuter-schwelle-1')
        self.assertEqual((density['operator'], density['value'], density['unit']), ('gt', 5, 'shoot/m2'))
        area = self.fact('disteln-kreuzkraeuter-teilflaeche')
        self.assertEqual((area['operator'], area['value'], area['unit']), ('gte', 10, 'm2'))
        rule = self.rule('disteln-kreuzkraeuter-ausloeser')
        self.assertFalse(evaluate(rule['condition'], {density['id']}))
        self.assertFalse(evaluate(rule['condition'], {area['id']}))
        self.assertTrue(evaluate(rule['condition'], {area['id'], density['id']}))
        self.assertEqual(self.fact('schroepfschnitt-ausserhalb')['operator'], 'required')

    def test_seed_rates_are_conditional_minima_for_ten_alternatives(self):
        rates = {1: 8, 2: 8, 3: 8, 4: 8, 8: 15, 9: 12, 12: 15, 14: 10, 15: 15, 16: 10}
        choice = self.fact('mischungsauswahl')
        self.assertEqual(choice['operator'], 'in')
        self.assertEqual(set(choice['value']), {'M-' + str(i) for i in rates})
        for number, minimum in rates.items():
            tag = 'm-' + str(number)
            fact = self.fact('saatstaerke-' + tag)
            self.assertEqual((fact['operator'], fact['value'], fact['unit']), ('gte', minimum, 'kg/ha'))
            self.assertNotIn('max_value', fact)
            self.assertTrue(fact['conditional'])
            rule = self.rule('saatstaerke-' + tag)
            self.assertEqual(rule['condition']['fact_id'], self.fact('auswahl-' + tag)['id'])
            self.assertEqual(rule['then']['fact_id'], fact['id'])

    def test_organic_seed_share_is_label_definition_not_universal_obligation(self):
        organic = self.fact('oekoqualitaet-definition')
        self.assertEqual((organic['operator'], organic['value'], organic['modality']), ('gte', 70, 'definition'))
        self.assertTrue(organic['conditional'])
        self.assertIn('M-15', organic['scope']['applies_when'])
        self.assertIn('deklarierte Mischung', organic['scope']['basis'])

    def test_recommendations_and_form_examples_do_not_create_hard_limits(self):
        self.assertFalse(any(f.get('unit') == 'cm' and f['modality'] in {'obligation', 'condition'}
                             for f in self.facts.values()))
        for slug in ['pflege-hinweise', 'aufzeichnungsmuster', 'aufzeichnungsformular']:
            self.assertEqual(self.req(slug)['role'], 'source_context')
            self.assertFalse(self.req(slug)['structured']['facts'])
        recording = self.fact('aufzeichnungen')
        self.assertEqual(recording['scope']['time_basis'], 'unverzüglich')
        self.assertNotIn('value', recording)
        self.assertFalse(any(f.get('unit') == 'year' and f.get('value') == 3 for f in self.facts.values()))

    def test_real_mixture_conflicts_remain_open_and_original_repeated_rows_survive(self):
        self.assertEqual(self.contexts['open-rp-saba-m3-m4-kulturarten']['status'], 'open')
        self.assertEqual(self.contexts['open-rp-saba-m14-doppelzeilen']['status'], 'open')
        for slug in ['mischung-m-3', 'mischung-m-4']:
            self.assertIn('56 %', self.req(slug)['text'])
            self.assertIn('60 %', self.req(slug)['text'])
        m14 = self.req('mischung-m-14')['text']
        self.assertEqual(m14.count('Ägyptischer Klee Trifolium alexandrinum 3,5'), 2)
        self.assertEqual(m14.count('Borretsch Borago officinalis 3'), 2)
        self.assertIn('106,5 %', self.contexts['open-rp-saba-m14-doppelzeilen']['reason'])

    def test_crop_ingredients_and_wildlife_do_not_become_production_classifications(self):
        classes = {a['class_id'] for a in self.assertions}
        self.assertEqual(classes, {'capri:regio_row:ARAB', 'jrc-csp:ARAB', 'jrc:F1X', 'jrc:P2X', 'jrc:L21X'})
        self.assertFalse(any(a['scheme'] in {'eurostat_animals', 'eurostat_crops'} for a in self.assertions))
        self.assertEqual(self.contexts['open-rp-saba-pflege-interpretation']['status'], 'mapping_open')
        for assertion in self.assertions:
            self.assertEqual(assertion['status'], 'proposed')
            self.assertEqual(assertion['context']['review']['human'], 'not_reviewed')
        self.assertEqual(self.measure['extraction_status'], 'partial')
        self.assertNotIn('classifications', self.measure)

    def test_one_original_preserves_cover_and_imprint_dates(self):
        doc = self.documents['doc-supp-rp-saba-2023-03']
        self.assertEqual(doc['page_count'], 21)
        self.assertEqual(doc['sha256'], '0d82856cf246838e98477e53ac4aa82aca8c45c01e065074669d56dd62dcb530')
        self.assertIn('März 2023', doc['provenance']['edition'])
        self.assertIn('April 2023', doc['provenance']['edition'])

    @unittest.skipIf(bool(FRAGMENT), 'Unit vocabulary is integrated by the parent, not supplied by this fragment')
    def test_density_vocabulary_keeps_its_physical_unit(self):
        units = read(ROOT/'data/vocabularies.json')['filter_vocabulary']['units']
        unit = next(u for u in units if u['id'] == 'shoot/m2')
        self.assertEqual(unit['label'], 'Triebe/m²')


if __name__ == '__main__':
    unittest.main()
