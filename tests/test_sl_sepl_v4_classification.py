"""Source-semantic classification regressions for Saarland SEPL 4.0.

These checks protect the distinctions in physical PDF pages 105–124 and 148–154
and the pinned taxonomy definitions. They read canonical project data and use
existing context validators and the real relational query projection. They are
not an eligibility engine or a completeness certificate.
"""
from pathlib import Path
import copy
import json
import os
import sys
import unittest

sys.dont_write_bytecode = True
ROOT = Path(os.environ.get('DEJAMETT_TEST_ROOT', Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(ROOT))

from tools.build_catalog import load_catalogue
from tools.classification_rules import rule_context
from tools.validate_classification_assertions import validate_classification_assertions
from tools.classification_context import validate_classification_context_index
from tools.relational_projection import build_relational_projection, open_projection_database

MIDS = {key: f'sl-2023-{key}-2026' for key in ('akul', 'mblueh', 'legu', 'n2k')}
DOC = 'doc-sl-sepl-2023-2027-v4'


class SaarlandSeplV4ClassificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_catalogue(ROOT)
        cls.requirements = {row['id']: row for row in cls.data['requirements']}
        cls.facts = {fact['id']: fact for req in cls.requirements.values()
                     for fact in req.get('structured', {}).get('facts', [])}
        cls.measures = {row['id']: row for row in cls.data['measures']}
        cls.annotations = {row['id']: row for row in cls.data['annotations']}
        cls.assertions = [row for row in cls.data['classification_assertions']['assertions']
                          if set(row['measure_ids']) & set(MIDS.values())]
        cls.contexts = cls.data['classification_context_index']['by_measure']
        cls.db = open_projection_database(build_relational_projection(cls.data))

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def records(self, key, scheme=None, class_id=None):
        return [row for row in self.assertions if MIDS[key] in row['measure_ids']
                and (scheme is None or row['scheme'] == scheme)
                and (class_id is None or row['class_id'] == class_id)]

    def assertion(self, identifier):
        return next(row for row in self.assertions if row['id'] == identifier)

    def test_existing_classification_validators_accept_integrated_model(self):
        self.assertEqual(validate_classification_assertions(self.data), [])
        self.assertEqual(validate_classification_context_index(self.data), [])

    def test_new_statements_keep_the_own_v4_source_and_machine_review(self):
        for key, code in [('akul', '421'), ('mblueh', '422'), ('legu', '423'), ('n2k', '427')]:
            measure = self.measures[MIDS[key]]
            self.assertEqual(measure['code'], code)
            canonical_path = ROOT / 'data' / 'measures' / f"{MIDS[key]}.json"
            canonical = json.loads(canonical_path.read_text(encoding='utf-8'))
            self.assertNotIn('classifications', canonical)
            self.assertNotIn('classification_hints', canonical)
            self.assertTrue(self.records(key))
            for row in self.records(key):
                self.assertEqual(row['status'], 'proposed')
                self.assertEqual(row['context']['review']['human'], 'not_reviewed')
                self.assertEqual({self.annotations[s]['doc'] for s in row['source_refs']}, {DOC})
                self.assertEqual(self.contexts[MIDS[key]][row['id']]['origin'], 'measure')
                req = self.requirements[row['requirement_id']]
                self.assertIn(req['id'], measure['requirement_ids'])
                self.assertEqual(row['rule_context'], rule_context(req, row['fact_id']))

    def test_nonproductive_habitat_seed_is_not_product_or_livestock_production(self):
        for key in ['akul', 'mblueh']:
            self.assertTrue(self.records(key, 'jrc', 'jrc:L211'))
            self.assertEqual({row['class_id'] for row in self.records(key, 'capri')},
                             {'capri:regio_row:ARAB'})
            self.assertEqual({row['class_id'] for row in self.records(key, 'jrc_csp')},
                             {'jrc-csp:ARAB'})
            self.assertEqual(self.records(key, 'eurostat_animals'), [])
            self.assertFalse(self.records(key, 'jrc', 'jrc:R122'))
        optional = self.assertion('cla-sl-v4-akul-optional-grass-strip-jrc')
        self.assertEqual(optional['class_id'], 'jrc:L21X')
        self.assertEqual(optional['context']['scope'], 'option')
        self.assertTrue(optional['context']['conditional'])
        self.assertEqual(self.contexts[MIDS['akul']][optional['id']]['applicability'], 'conditional')

    def test_taxonomy_area_limits_do_not_rewrite_the_source_input_bans(self):
        pairs = [
            ('akul', 'cla-sl-v4-akul-fertiliser-ban-jrc', 'jrc:F11X', 'akul-duengeverbot'),
            ('akul', 'cla-sl-v4-akul-synthetic-pesticides-jrc', 'jrc:P2X', 'akul-psmverbot'),
            ('mblueh', 'cla-sl-v4-mblueh-nitrogen-fertiliser-ban-jrc', 'jrc:F1X', 'mblueh-stickstoffverbot'),
            ('mblueh', 'cla-sl-v4-mblueh-pesticide-ban-jrc', 'jrc:P21X', 'mblueh-psmverbot'),
        ]
        for key, aid, class_id, slug in pairs:
            row = self.assertion(aid)
            fact = self.facts['fact-sl-v4-' + slug]
            self.assertEqual(row['class_id'], class_id)
            self.assertEqual(row['context']['mapping_status'], 'qualified')
            self.assertEqual(row['context']['meaning'], 'prohibition')
            # A qualified taxonomy assertion has its own partial scope; it must
            # not turn the source's unconditional prohibition into a condition.
            self.assertTrue(row['context']['conditional'])
            self.assertEqual(row['context']['applicability'], 'conditional')
            self.assertTrue(row['context']['qualification'].strip())
            self.assertEqual((fact['modality'], fact['operator']), ('prohibition', 'prohibited'))
            self.assertFalse(fact.get('conditional', False))
            self.assertNotIn('geography', fact.get('scope', {}))
        self.assertFalse(self.records('mblueh', 'jrc', 'jrc:F11X'))
        self.assertFalse(self.records('akul', 'jrc', 'jrc:P21X'))

    def test_flower_strip_tillage_exception_stays_on_its_actual_component(self):
        row = self.assertion('cla-sl-v4-akul-flower-strip-tillage-jrc')
        self.assertEqual(row['class_id'], 'jrc:S13')
        fact = self.facts[row['fact_id']]
        self.assertEqual(fact['scope']['area'], 'Blühstreifen')
        self.assertTrue(fact.get('exceptions'))
        self.assertTrue(any(c['rule_id'] == 'rule-sl-v4-akul-blueh-neuansaat-ausnahme'
                            and c['branch'] == 'body' for c in row['rule_context']))
        self.assertFalse(self.records('akul', 'jrc', 'jrc:S12'))
        self.assertFalse(self.records('mblueh', 'jrc', 'jrc:S12'))

    def test_invasive_species_are_only_the_relevant_part_of_problem_plant_rule(self):
        for key in ['akul', 'mblueh']:
            row = self.assertion(f'cla-sl-v4-{key}-invasive-control-jrc')
            self.assertEqual(row['class_id'], 'jrc:Z13')
            self.assertEqual(row['context']['mapping_status'], 'qualified')
            self.assertIn('Jakobskreuzkraut', row['context']['qualification'])
            self.assertTrue(row['context']['conditional'])
        self.assertEqual(self.facts['fact-sl-v4-akul-invasive-beseitigen']['subject']
                         ['normalized']['method'], 'mechanical')
        self.assertNotEqual(self.facts['fact-sl-v4-mblueh-invasive-beseitigen']['subject']
                            ['normalized'].get('method'), 'mechanical')

    def test_legume_diversity_is_annual_and_mixed_cropping_remains_an_option(self):
        for class_id in ['jrc:R14', 'jrc:R121']:
            rows = self.records('legu', 'jrc', class_id)
            self.assertTrue(rows)
            for row in rows:
                self.assertEqual(row['context']['scope'], 'branch')
                self.assertEqual(row['context']['meaning'], 'obligation')
        self.assertFalse(any((row['class_id'] or '').startswith('jrc:R11')
                             for row in self.records('legu', 'jrc')))
        mixture = self.assertion('cla-sl-v4-legu-mixture-option-jrc')
        self.assertEqual(mixture['class_id'], 'jrc:R15')
        self.assertEqual(mixture['context']['meaning'], 'permission')
        self.assertTrue(mixture['context']['conditional'])
        self.assertEqual(mixture['context']['position'], 'alternative')
        self.assertTrue(any(c['rule_id'] == 'rule-sl-v4-legu-gemenge-bedingungen'
                            and c['branch'] == 'condition' for c in mixture['rule_context']))
        self.assertEqual(self.contexts[MIDS['legu']][mixture['id']]['applicability'], 'conditional')
        self.assertEqual({row['class_id'] for row in self.records('legu', 'capri')},
                         {'capri:regio_row:ARAB'})

    def test_natura_examples_are_not_general_farming_practices(self):
        self.assertEqual({row['class_id'] for row in self.records('n2k', 'jrc')}, {'jrc:Z17'})
        row = self.assertion('cla-sl-v4-n2k-natura-area-option-jrc')
        self.assertEqual(row['context']['position'], 'alternative')
        self.assertEqual(row['context']['applicability'], 'conditional')
        self.assertIn('Natura-2000-Alternative', row['context']['qualification'])
        self.assertEqual(self.facts[row['fact_id']]['value'],
                         ['Natura 2000-Gebiet', 'Naturschutzgebiet des Landes'])
        self.assertEqual({row['class_id'] for row in self.records('n2k', 'jrc_csp')},
                         {'jrc-csp:ARAB', 'jrc-csp:GRAS'})
        for row in self.records('n2k', 'jrc_csp'):
            self.assertEqual(row['context']['position'], 'alternative')
            self.assertEqual(row['context']['applicability'], 'conditional')

    def test_unspecified_grassland_does_not_become_capri_permanent_grassland(self):
        rows = self.records('n2k', 'capri')
        self.assertNotIn('capri:regio_row:GRAS', {row['class_id'] for row in rows})
        unresolved = self.assertion('cla-sl-v4-n2k-grassland-duration-open-capri')
        self.assertIsNone(unresolved['class_id'])
        self.assertEqual(unresolved['context']['mapping_status'], 'open')
        self.assertEqual(unresolved['context']['review']['taxonomy'], 'open')
        self.assertFalse(self.contexts[MIDS['n2k']][unresolved['id']]['default_visible'])
        self.assertIn('open-sl-v4-n2k-capri-gruenlanddauer',
                      {row['id'] for row in self.data['classification_review']['open_contexts']})

    def test_sql_keeps_source_facts_separate_from_classification_conditions(self):
        # The JRC spatial scope does not introduce a new grant condition into facts.
        for key, slug in [('akul', 'akul-duengeverbot'), ('mblueh', 'mblueh-stickstoffverbot')]:
            rows = self.db.execute('''
                SELECT mf.applicability,mf.conditional
                FROM measure_facts mf
                WHERE mf.measure_id=? AND mf.fact_id=?
            ''', (MIDS[key], 'fact-sl-v4-' + slug)).fetchall()
            self.assertEqual(rows, [('applicable', 0)])
        records = self.db.execute('''
            SELECT a.class_id,mc.applicability,a.meaning,a.scope
            FROM assertions a
            JOIN measure_classes mc ON mc.assertion_id=a.id
            WHERE mc.measure_id=? AND a.class_id IN ('jrc:R14','jrc:R121','jrc:R15')
            ORDER BY a.class_id
        ''', (MIDS['legu'],)).fetchall()
        self.assertEqual(records, [
            ('jrc:R121', 'applicable', 'obligation', 'branch'),
            ('jrc:R14', 'applicable', 'obligation', 'branch'),
            ('jrc:R15', 'conditional', 'permission', 'option'),
        ])
        placeholders = ','.join('?' for _ in MIDS)
        count = self.db.execute(f'''
            SELECT COUNT(*) FROM assertions a
            JOIN measure_classes mc ON mc.assertion_id=a.id
            WHERE mc.measure_id IN ({placeholders}) AND a.scheme='eurostat_animals'
        ''', tuple(MIDS.values())).fetchone()[0]
        self.assertEqual(count, 0)

    def test_validator_rejects_a_lost_exception_branch_or_missing_actual_scope(self):
        # Mutate only the relevant top-level tables, leaving the large source arrays shared.
        broken = dict(self.data)
        model = copy.deepcopy(self.data['classification_assertions'])
        broken['classification_assertions'] = model
        target = next(row for row in model['assertions']
                      if row['id'] == 'cla-sl-v4-akul-flower-strip-tillage-jrc')
        target['rule_context'] = []
        errors = validate_classification_assertions(broken)
        self.assertTrue(any('rule context omits or changes' in error for error in errors))

        broken = dict(self.data)
        applicability = dict(self.data['requirement_applicability'])
        applicability['assignments'] = [row for row in applicability['assignments']
                                        if row['requirement_id'] != 'req-sl-v4-akul-pflichtbestandteile']
        broken['requirement_applicability'] = applicability
        errors = validate_classification_assertions(broken)
        self.assertTrue(any('missing declared applicability' in error for error in errors))


if __name__ == '__main__':
    unittest.main()
