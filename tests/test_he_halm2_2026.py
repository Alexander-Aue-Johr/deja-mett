"""Source-specific HALM 2 regressions for the 2025 directive / 2026 material.

Printed variants and source boundaries are explicit expectations. A successful
build or an assigned review flag alone does not establish source coverage.
"""
from pathlib import Path
import re
import unittest

from tools.build_catalog import load_catalogue
from tools.land_use_codes import structured_land_use_codes


ROOT = Path(__file__).resolve().parents[1]
RL = 'doc-supp-he-halm2-richtlinie-2025'
OVERVIEW = 'doc-supp-he-halm2-uebersicht-2026'
NC = 'doc-supp-he-halm2-nutzcodes-2026'
EXPECTED_CODES = {
    'A.1', 'A.2', 'B.1', 'C.1', 'C.1 A', 'C.1 B', 'C.1 C', 'C.1 D', 'C.1 E',
    'C.3.2', 'C.3.3', 'C.3.5', 'C.3.6',
    'D.1', 'D.1 A', 'D.1 B', 'D.1 C', 'D.1 D', 'D.1 E',
    'E.1', 'E.2.1', 'E.2.2', 'E.3', 'G.2',
    'H.1', 'H.1 A', 'H.1 B', 'H.2', 'H.2.SB', 'H.3 A',
}


def code_key(code):
    # The directive prints "H.3 A", the overview "H.3.A". This is only a
    # comparison helper, never a source of hierarchy or additional records.
    return re.sub(r'[^A-Z0-9]', '', code.upper())


def ast_fact_ids(node):
    if not isinstance(node, dict):
        return set()
    if node.get('op') == 'fact':
        return {node['fact_id']}
    return set().union(*(ast_fact_ids(child) for value in node.values()
                         for child in (value if isinstance(value, list) else [value])
                         if isinstance(child, dict)))


def ast_nodes(node):
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from ast_nodes(value)
    elif isinstance(node, list):
        for child in node:
            yield from ast_nodes(child)


class HessenHalm2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_catalogue(ROOT)
        cls.measures = {code_key(m['code']): m for m in cls.data['measures']
                        if m['region'] == 'HE' and m['program'] == 'HALM 2'
                        and m['id'].endswith('-2026')}
        cls.requirements = {r['id']: r for r in cls.data['requirements']}
        cls.assertions = {a['id']: a for a in cls.data['classification_assertions']['assertions']}
        cls.contexts = cls.data['classification_context_index']['by_measure']
        cls.sources = {a['id']: a for a in cls.data['annotations']}
        cls.documents = {d['id']: d for d in cls.data['documents']}

    def measure(self, code):
        return self.measures[code_key(code)]

    def facts(self, code):
        return [(self.requirements[rid], fact)
                for rid in self.measure(code)['requirement_ids']
                for fact in self.requirements[rid].get('structured', {}).get('facts', [])]

    def records(self, code):
        return [(self.assertions[aid], context) for aid, context
                in self.contexts.get(self.measure(code)['id'], {}).items()]

    def test_printed_current_procedures_and_variants_are_present_once(self):
        actual = [m for m in self.data['measures']
                  if m['region'] == 'HE' and m['program'] == 'HALM 2'
                  and m['id'].endswith('-2026')]
        self.assertEqual(len(actual), 30)
        self.assertEqual(set(self.measures), {code_key(c) for c in EXPECTED_CODES})
        self.assertEqual(len({m['id'] for m in actual}), len(actual))
        for m in actual:
            self.assertEqual(m['period_id'], 'p2023')
            self.assertIn('2026', m['edition'])
            self.assertIn('2025', m['edition'])
            self.assertEqual(m['program'], 'HALM 2')
            self.assertNotIn(m['status'], {'external', 'placeholder'})

    def test_unoccupied_codes_and_old_only_table_columns_are_not_new_measures(self):
        for code in ['B.2', 'C.2', 'C.3.1', 'C.3.4', 'D.2', 'D.3', 'F', 'G.1', 'AGZ']:
            self.assertNotIn(code_key(code), self.measures)

    def test_real_variant_parents_are_explicit_relations(self):
        relations = {(r['from'], r['to']) for r in self.data['relations'] if r['type'] == 'extends'}
        for parent, suffixes in [('C.1', 'ABCDE'), ('D.1', 'ABCDE'), ('H.1', 'AB')]:
            for suffix in suffixes:
                child = self.measure(parent + ' ' + suffix)
                self.assertIn((child['id'], self.measure(parent)['id']), relations)
        he_ids = {m['id'] for m in self.measures.values()}
        for child, parent in relations:
            if child in he_ids:
                self.assertIn(parent, he_ids)
                self.assertFalse(parent.startswith(('jrc:', 'capri:', 'jrc-csp:', 'eurostat:')))

    def test_b1_classes_remain_bound_to_the_actual_payment_row_or_crop_definition(self):
        own = [a for a, c in self.records('B.1') if c['origin'] == 'measure']
        for phase in ['einf-hrung', 'beibehaltung']:
            prefix = 'fact-he-b-1-rates-' + phase + '-'
            row_assertions = [a for a in own if a.get('fact_id', '').startswith(prefix)]
            grouped = {name: {a['class_id'] for a in row_assertions
                              if a['fact_id'] == prefix + name + '-2026'}
                       for name in ['arable', 'grass', 'vegetables']}
            self.assertEqual(grouped, {
                'arable': {'capri:regio_row:ARAB', 'jrc-csp:ARAB'},
                'grass': {'capri:regio_row:GRAS', 'jrc-csp:GRAS'},
                'vegetables': {'capri:regio_row:VEGE', 'jrc-csp:HORT'},
            }, phase)
            arable_facts = {a['fact_id'] for a in row_assertions if a['class_id'] == 'capri:regio_row:ARAB'}
            grass_facts = {a['fact_id'] for a in row_assertions if a['class_id'] == 'jrc-csp:GRAS'}
            self.assertTrue(arable_facts.isdisjoint(grass_facts),
                            'Different payment rows cannot become one combined classification fact.')
        orchard = {a['fact_id'] for a in own if a['class_id'] in {'capri:regio_row:FRUI', 'jrc-csp:ORCH'}}
        vine = {a['fact_id'] for a in own if a['class_id'] in {'capri:regio_row:VINE', 'jrc-csp:VINE'}}
        self.assertEqual(orchard, {'fact-he-b-1-permanent-definition-orchard-2026'})
        self.assertEqual(vine, {'fact-he-b-1-permanent-definition-vine-2026'})
        self.assertTrue(orchard.isdisjoint(vine))

    def test_d1_variant_payments_keep_their_distinct_amounts(self):
        for suffix, amount in [('A', 150), ('B', 120), ('C', 120), ('D', 60), ('E', 50)]:
            payments = self.measure('D.1 ' + suffix)['payments']
            self.assertTrue(any(p['amount'] == amount and p['unit'] == 'ha' for p in payments), suffix)
            self.assertFalse(any(p['amount'] not in {amount, None} for p in payments), suffix)
        self.assertEqual(self.measure('D.1')['payments'], [])

    def test_d1_annual_use_is_grazing_or_mowing_with_removal(self):
        req = self.requirements['req-he-d-1-annual-use-2026']
        actions = {fact['id']: fact['subject']['normalized'].get('action')
                   for fact in req['structured']['facts']}
        alternatives = [rule['body'] for rule in req['structured']['rules']
                        if rule.get('body', {}).get('op') == 'any']
        self.assertEqual(len(alternatives), 1)
        branches = alternatives[0]['args']
        single = [actions[branch['fact_id']] for branch in branches if branch['op'] == 'fact']
        combined = [{actions[node['fact_id']] for node in branch['args']}
                    for branch in branches if branch['op'] == 'all']
        self.assertEqual(single, ['graze'])
        self.assertEqual(combined, [{'mow', 'remove_cuttings'}])
        for code in ['D.1', 'D.1 A', 'D.1 B', 'D.1 C', 'D.1 D', 'D.1 E']:
            grazing = [(a, c) for a, c in self.records(code)
                       if a.get('requirement_id') == req['id'] and a['class_id'] == 'jrc:G1X']
            self.assertTrue(grazing, code)
            for _, context in grazing:
                self.assertEqual(context['position'], 'alternative')
                self.assertTrue(context['default_visible'])
                self.assertEqual(context['origin'], 'measure' if code == 'D.1' else 'direct_parent')
                if code != 'D.1':
                    self.assertEqual(context['inheritance_path'],
                                     [self.measure(code)['id'], self.measure('D.1')['id']])

    def test_d1_liming_exception_requires_individual_approval_and_keeps_the_ban(self):
        for code in ['D.1 A', 'D.1 B', 'D.1 D', 'D.1 E']:
            bans = [(req, fact) for req, fact in self.facts(code)
                    if fact['subject']['normalized'].get('action') == 'lime'
                    and fact.get('modality') == 'prohibition'
                    and any(ex.get('concept') == {'role': 'action', 'id': 'lime'}
                            for ex in fact.get('exceptions', []))]
            self.assertTrue(bans, code)
            for req, fact in bans:
                self.assertEqual(fact['exception_status'], 'documented')
                local = {f['id']: f for f in req['structured']['facts']}
                rules = {r['id']: r for r in req['structured']['rules']}
                for exception in fact['exceptions']:
                    self.assertTrue(exception['conditional'])
                    self.assertTrue(exception['condition_fact_ids'])
                    self.assertTrue(all(local[fid]['modality'] == 'condition'
                                        for fid in exception['condition_fact_ids']))
                    self.assertTrue(all(rules[rid]['kind'] == 'unless' for rid in exception['rule_ids']))
                    self.assertRegex(exception['evidence']['quote'], r'Antrag|genehmigt')
                self.assertTrue(any(f.get('modality') == 'prohibition'
                                    and 'Branntkalk' in f['subject']['label']
                                    for f in local.values()), 'CaO/Mischkalk remain prohibited.')

    def test_d1_fertiliser_classes_do_not_claim_a_ban_on_grazing_deposits(self):
        for code in ['D.1 A', 'D.1 B', 'D.1 D', 'D.1 E']:
            own = {a['class_id'] for a, context in self.records(code)
                   if context['origin'] == 'measure'}
            self.assertFalse({'jrc:F11X', 'jrc:F111'} & own, code)
        for code in ['D.1 B', 'D.1 E']:
            exceptions = [ex for _, fact in self.facts(code) for ex in fact.get('exceptions', [])
                          if ex.get('concept') == {'role': 'material', 'id': 'solid_manure'}]
            self.assertTrue(exceptions, code)
            self.assertFalse(any(a['scheme'] == 'eurostat_animals' and c['default_visible']
                                 for a, c in self.records(code)))

    def test_d1_c_maintenance_fertilisation_retains_the_five_year_and_soil_test_limits(self):
        req = self.requirements['req-he-d-1-c-conservation-fertilisation-2026']
        facts = req['structured']['facts']
        self.assertTrue(any(f.get('operator') == 'lte' and f.get('value') == 24
                            and f.get('unit') == 'month' for f in facts))
        once = [f for f in facts if f.get('operator') == 'lte' and f.get('value') == 1
                and f.get('dimension') == 'frequency']
        self.assertEqual(len(once), 1)
        self.assertEqual(once[0]['temporal']['period'], {'value': 5, 'unit': 'year'})
        conditions = [f['id'] for f in facts if f.get('modality') == 'condition'
                      and 'Gehaltsklasse C' in str(f.get('value'))]
        self.assertTrue(conditions)
        self.assertTrue(any(r['kind'] == 'if' and set(conditions) <= ast_fact_ids(r.get('condition'))
                            for r in req['structured']['rules']))

    def test_payment_additions_use_the_existing_addon_contract(self):
        for measure in self.measures.values():
            for payment in measure['payments']:
                self.assertIn(payment['kind'], {'base', 'variant', 'addon', 'cap', 'deduction', 'reduction'})
        payments = self.measure('G.2')['payments']
        self.assertEqual(sorted(p['amount'] for p in payments if p['kind'] == 'variant'),
                         [30, 30, 60, 200, 200])
        additions = [p for p in payments if p['kind'] == 'addon']
        self.assertEqual(sorted(p['amount'] for p in additions), [30, 30, 60, 200, 200])
        self.assertTrue(all('männlich' in p['conditions'] for p in additions))
        self.assertTrue(all(p['unit'] == 'head' for p in payments))
        self.assertTrue(any(f.get('value') == '07-01' and f.get('dimension') == 'date'
                            for _, f in self.facts('G.2')))

    def test_g2_species_options_do_not_become_a_holding_of_all_breeds(self):
        records = self.records('G.2')
        self.assertTrue(any(a['class_id'] == 'jrc:Z22' and c['default_visible'] for a, c in records))
        animals = [(a, c) for a, c in records if a['scheme'] in {'capri', 'jrc_csp', 'eurostat_animals'}]
        self.assertTrue(animals)
        self.assertTrue(any(a['scheme'] == 'eurostat_animals' for a, _ in animals))
        for assertion, context in animals:
            self.assertFalse(context['default_visible'], assertion['id'])
            self.assertEqual(assertion['context']['role'], 'payment_variant')
        equids = [(a, c) for a, c in records if a['class_id'] == 'capri:regio_row:EUQI']
        self.assertEqual(len(equids), 1)
        assertion, context = equids[0]
        self.assertEqual(assertion['fact_id'], 'fact-he-g-2-breed-horse-breeds-2026')
        self.assertEqual(context['origin'], 'linked_source')
        self.assertEqual(context['applicability'], 'conditional')
        req = self.requirements[assertion['requirement_id']]
        breeds = next(f for f in req['structured']['facts'] if f['id'] == assertion['fact_id'])
        self.assertEqual(breeds['animal_types'], ['horse'])
        self.assertTrue(any((self.sources[ref]['doc'], self.sources[ref]['page']) == (RL, 65)
                            for ref in breeds['evidence']['source_refs']))
        self.assertTrue(any(rule['kind'] == 'if' for rule in req['structured']['rules']))

    def test_sheep_and_goat_alternatives_do_not_split_the_joint_stocking_minimum(self):
        req = self.requirements['req-he-h-2-sb-grazing-2026']
        facts = req['structured']['facts']
        density = [f for f in facts if f.get('dimension') == 'stocking_density']
        self.assertEqual(len(density), 1)
        self.assertEqual((density[0]['operator'], density[0]['value'], density[0]['unit']),
                         ('gte', 0.3, 'rgv/ha'))
        self.assertEqual(set(density[0]['animal_types']), {'sheep', 'goat'})
        self.assertTrue(any((self.sources[ref]['doc'], self.sources[ref]['page']) == (OVERVIEW, 24)
                            for ref in density[0]['evidence']['source_refs']))
        choices = {f['animal_types'][0]: f for f in facts
                   if f['kind'] == 'action' and len(f.get('animal_types', [])) == 1}
        self.assertEqual(set(choices), {'sheep', 'goat'})
        choice_ids = {f['id'] for f in choices.values()}
        self.assertTrue(any(node.get('op') == 'any' and ast_fact_ids(node) == choice_ids
                            for rule in req['structured']['rules'] for node in ast_nodes(rule['body'])))
        for animal, code in [('sheep', 'SHEP'), ('goat', 'GOAT')]:
            target = choices[animal]
            self.assertNotIn('value', target, 'The group minimum is not a separate species minimum.')
            self.assertIn('Schafen und/oder Ziegen', target['evidence']['quote'])
            self.assertTrue(any((self.sources[ref]['doc'], self.sources[ref]['page']) ==
                                ('doc-supp-he-ga-2026', 60) for ref in target['evidence']['source_refs']))
            claims = [(a, c) for a, c in self.records('H.2.SB')
                      if a['class_id'] == 'capri:regio_row:' + code]
            self.assertEqual(len(claims), 1)
            assertion, context = claims[0]
            self.assertEqual(assertion['fact_id'], target['id'])
            self.assertEqual(assertion['context']['role'], 'management')
            self.assertEqual(context['position'], 'alternative')
            self.assertTrue(context['default_visible'])
        he_ids = {m['id'] for m in self.measures.values()}
        self.assertFalse(any(a['class_id'] == 'capri:regio_row:SHGO'
                             and he_ids.intersection(a['measure_ids'])
                             for a in self.assertions.values()),
                         'CAPRI SHGO is not an established animal-stock superclass.')

    def test_h1_sheep_and_goat_options_stay_inside_the_selected_contract_option(self):
        for prefix in ['h-1-nsl-c4-s1', 'h-1-nsl-c4-s3', 'h-1-nsl-c4-s5', 'h-1-b-nsl-c4-s6']:
            req = self.requirements['req-he-' + prefix + '-2026']
            local = {f['id']: f for f in req['structured']['facts']}
            claims = [a for a in self.assertions.values() if a.get('requirement_id') == req['id']
                      and a['class_id'] in {'capri:regio_row:SHEP', 'capri:regio_row:GOAT'}]
            self.assertEqual({a['class_id'] for a in claims},
                             {'capri:regio_row:SHEP', 'capri:regio_row:GOAT'})
            ids = {a['fact_id'] for a in claims}
            self.assertEqual(len(ids), 2)
            for assertion in claims:
                context = assertion['context']
                self.assertEqual(context['role'], 'payment_variant')
                self.assertEqual(context['source_kind'], 'linked_source')
                self.assertEqual(context['applicability'], 'conditional')
                self.assertEqual(context['position'], 'alternative')
                self.assertEqual(len(local[assertion['fact_id']]['animal_types']), 1)
            guarded = [r for r in req['structured']['rules'] if r['kind'] == 'if'
                       and any(n.get('op') == 'any' and ast_fact_ids(n) == ids
                               for n in ast_nodes(r.get('then')))]
            self.assertTrue(guarded, prefix)
            self.assertTrue(all(local[fid]['modality'] == 'condition'
                                for r in guarded for fid in ast_fact_ids(r['condition'])))

    def test_sheep_protection_voltage_is_bound_to_the_electric_fence_condition(self):
        matches = [(req, f) for req, f in self.facts('H.2.SB') if f.get('dimension') == 'electric_voltage']
        self.assertEqual(len(matches), 1)
        req, fact = matches[0]
        self.assertEqual((fact['operator'], fact['value'], fact['unit']), ('gte', 3000, 'V'))
        conditions = {f['id'] for f in req['structured']['facts']
                      if f.get('modality') == 'condition' and f.get('value') == 'Elektrozaun'}
        rules = [r for r in req['structured']['rules']
                 if r['kind'] == 'if' and r.get('condition', {}).get('fact_id') in conditions]
        self.assertTrue(rules)
        self.assertTrue(any(fact['id'] in {n.get('fact_id') for n in r['then'].get('args', [])}
                            for r in rules))

    def test_nc577_is_only_eligible_for_sheep_and_goat_protection(self):
        found = []
        for measure in self.measures.values():
            if any('577' in structured_land_use_codes(f, req)[0] for req, f in self.facts(measure['code'])):
                found.append(code_key(measure['code']))
        self.assertEqual(found, [code_key('H.2.SB')])
        for req, fact in self.facts('H.2.SB'):
            if '577' in structured_land_use_codes(fact, req)[0]:
                self.assertRegex(fact['evidence']['quote'], r'nur für HALM\s*2\s*SB')
                self.assertTrue(all(self.sources[ref]['doc'] in {NC, 'doc-supp-he-ga-2026'}
                                    for ref in fact['evidence']['source_refs']))

    def test_nitrogen_only_bans_do_not_become_bans_on_every_fertiliser(self):
        for code in ['C.3.2', 'C.3.3', 'C.3.6']:
            bans = [f for req, f in self.facts(code)
                    if f['subject']['normalized'].get('action') == 'fertilise'
                    and f.get('modality') == 'prohibition'
                    and req['id'].startswith('req-he-' + code.lower().replace('.', '-') + '-inputs')]
            self.assertTrue(bans, code)
            self.assertTrue(all(f['subject']['normalized']['material'] == 'nitrogen_fertiliser' for f in bans))
        broader = [f for req, f in self.facts('C.3.5')
                   if req['id'] == 'req-he-c-3-5-inputs-2026'
                   and f['subject']['normalized'].get('action') == 'fertilise']
        self.assertTrue(broader)
        self.assertTrue(all(f['subject']['normalized']['material'] == 'fertiliser_material' for f in broader))

    def test_orchard_new_applications_are_suspended_without_removing_existing_commitments(self):
        for code, page in [('E.2.1', 16), ('E.2.2', 17)]:
            measure = self.measure(code)
            self.assertNotIn(measure['status'], {'external', 'placeholder'})
            suspensions = [(req, f) for req, f in self.facts(code)
                           if 'new-applications-suspended' in req['id']]
            self.assertTrue(suspensions)
            for _, fact in suspensions:
                self.assertEqual(fact['modality'], 'prohibition')
                self.assertIn('Neuanträge', fact['scope']['extent'])
                self.assertIn('nicht bestehende', fact['scope']['extent'])
                self.assertTrue(any((self.sources[ref]['doc'], self.sources[ref]['page']) == (OVERVIEW, page)
                                    for ref in fact['evidence']['source_refs']))

    def test_required_orchard_maintenance_is_not_a_taxonomic_or_measure_parent(self):
        younger, maintenance = self.measure('E.2.2')['id'], self.measure('E.2.1')['id']
        relations = [r['type'] for r in self.data['relations']
                     if r['from'] == younger and r['to'] == maintenance]
        self.assertIn('requires', relations)
        self.assertNotIn('extends', relations)
        self.assertFalse(any(c.get('origin_measure_id') == maintenance
                             and c['origin'] in {'direct_parent', 'ancestor'}
                             for _, c in self.records('E.2.2')))

    def test_orchard_height_exceptions_do_not_invert_the_minimum_condition(self):
        for code in ['E.2.1', 'E.2.2']:
            heights = [(req, f) for req, f in self.facts(code)
                       if f.get('operator') == 'gte' and f.get('value') == 1.8
                       and f.get('unit') == 'm']
            self.assertTrue(heights, code)
            for req, height in heights:
                self.assertNotIn('applies_when', height.get('scope', {}))
                rules = [r for r in req['structured']['rules']
                         if r['kind'] == 'unless' and height['id'] in ast_fact_ids(r.get('body'))]
                self.assertTrue(rules, 'The original minimum needs its source-bound exception.')
                local = {f['id']: f for f in req['structured']['facts']}
                self.assertTrue(all(local[fid]['modality'] == 'exception'
                                    for rule in rules for fid in ast_fact_ids(rule.get('exception'))))

    def test_h3_wildlife_beneficiaries_are_not_livestock_husbandry_labels(self):
        records = self.records('H.3 A')
        self.assertTrue(any(a['scheme'] == 'jrc' and c['default_visible'] for a, c in records))
        for assertion, context in records:
            if assertion['scheme'] == 'eurostat_animals':
                self.assertFalse(context['default_visible'])
                self.assertIn(assertion['context']['role'], {'conservation_target', 'definition', 'incidental'})
        self.assertFalse({a['class_id'] for a, c in records if c['default_visible']} & {
            'jrc-csp:DCOW', 'jrc-csp:OCAT', 'jrc-csp:SHGT', 'jrc-csp:PIGS',
            'jrc-csp:HENS', 'jrc-csp:OPOU', 'jrc-csp:OANI',
        })
        self.assertTrue(any(p['amount'] == 70 and p['unit'] == 'ha'
                            for p in self.measure('H.3 A')['payments']))

    def test_h3_original_minimum_cutting_height_is_eight_centimetres(self):
        facts = [(req, f) for req, f in self.facts('H.3 A')
                 if f.get('unit') == 'cm' and f.get('value') == 8]
        self.assertTrue(facts)
        for req, fact in facts:
            self.assertEqual(fact['operator'], 'gte')
            anchors = [self.sources[a] for a in fact['evidence']['source_refs']]
            self.assertTrue(any((a['doc'], a['page']) in {(RL, 27), (OVERVIEW, 25)} for a in anchors))

    def test_sources_are_of_the_own_edition_and_human_approval_is_not_invented(self):
        he_docs = {d['id'] for d in self.data['documents'] if d.get('region') == 'HE'}
        self.assertTrue({RL, OVERVIEW, NC} <= he_docs)
        for key, measure in self.measures.items():
            self.assertTrue(measure['source_documents'])
            self.assertTrue(set(measure['source_documents']) <= he_docs)
            for req, fact in self.facts(measure['code']):
                evidence = fact['evidence']; span = evidence['source_span']
                self.assertEqual(evidence['quote'], req['text'][span['start']:span['end']])
                self.assertTrue(evidence['source_refs'])
                for ref in evidence['source_refs']:
                    anchor = self.sources[ref]
                    self.assertIn(anchor['doc'], measure['source_documents'])
                    self.assertTrue(1 <= anchor['page'] <= self.documents[anchor['doc']]['page_count'])
            for assertion, context in self.records(measure['code']):
                self.assertEqual(assertion['context']['review']['human'], 'not_reviewed')
                self.assertTrue(assertion['source_refs'])
                self.assertTrue(all(self.sources[ref]['doc'] in he_docs for ref in assertion['source_refs']))


if __name__ == '__main__':
    unittest.main()
