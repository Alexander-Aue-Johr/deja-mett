"""D.1 classification regressions against HALM 2 and JRC133862 originals.

HALM 2 D.1.3.1 B/E and D.1.3.2 distinguish permissions from duties and
new drainage from maintenance. JRC Tables 2 and 11 define the corresponding
class boundaries. The tests use the production catalogue and SQL projection;
they do not change the global policy for which labels are visible by default.
"""
from pathlib import Path
import os
import sys
import unittest

sys.dont_write_bytecode = True
ROOT = Path(os.environ.get('DEJAMETT_TEST_ROOT', Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(ROOT))

from tools.build_catalog import load_catalogue
from tools.classification_context import validate_classification_context_index
from tools.relational_projection import build_relational_projection, open_projection_database
from tools.validate_classification_assertions import validate_classification_assertions


BASE = 'he-2023-halm2-d-1-2026'
VARIANTS = {letter: f'he-2023-halm2-d-1-{letter}-2026' for letter in 'abcde'}
RL = 'doc-supp-he-halm2-richtlinie-2025'


class HessenHalm2D1ClassificationReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_catalogue(ROOT)
        cls.assertions = {row['id']: row for row in cls.data['classification_assertions']['assertions']}
        cls.measures = {row['id']: row for row in cls.data['measures']}
        cls.requirements = {row['id']: row for row in cls.data['requirements']}
        cls.annotations = {row['id']: row for row in cls.data['annotations']}
        cls.contexts = cls.data['classification_context_index']['by_measure']
        cls.db = open_projection_database(build_relational_projection(cls.data))

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def classes(self, measure_id):
        return {cid for row in self.measures[measure_id]['classifications']
                if row['scheme'] == 'jrc' for cid in row['class_ids']}

    def test_drainage_restriction_does_not_claim_abandonment_of_existing_systems(self):
        # JRC physical pp. 56–57: W171 requires abandonment of maintenance;
        # W172 explicitly includes a ban on installing new drainage systems.
        aid = 'cla-he-d-1-soil-water-2-2026'
        rows = self.db.execute('''
            SELECT mc.measure_id, a.class_id, mc.origin
            FROM assertions a JOIN measure_classes mc ON mc.assertion_id = a.id
            WHERE a.id = ? ORDER BY mc.measure_id
        ''', (aid,)).fetchall()
        expected = [(mid, 'jrc:W172', 'measure' if mid == BASE else 'direct_parent')
                    for mid in sorted([BASE, *VARIANTS.values()])]
        self.assertEqual(rows, expected)
        for mid in [BASE, *VARIANTS.values()]:
            self.assertIn('jrc:W172', self.classes(mid))
            self.assertNotIn('jrc:W171', self.classes(mid))
        req = self.requirements['req-he-d-1-soil-water-2026']
        fact = next(row for row in req['structured']['facts']
                    if row['id'] == 'fact-he-d-1-soil-water-maintain-existing-2026')
        self.assertEqual((fact['modality'], fact['operator']), ('permission', 'permitted'))

    def test_solid_manure_reference_stays_an_exception_in_details_and_sql(self):
        # JRC physical p. 24 F421 describes manure application. The project's
        # practice_reference contract also permits explicit prohibitions or
        # permissions as marked details (see KLASSIFIKATIONEN_UND_FACETTEN_V8).
        # HALM 2 physical p. 18 B.a/E.a does not require this practice.
        for variant, ordinal in [('b', 3), ('e', 2)]:
            aid = f'cla-he-d-1-{variant}-fertiliser-{ordinal}-2026'
            assertion = self.assertions[aid]
            self.assertEqual(assertion['class_id'], 'jrc:F421')
            self.assertEqual(assertion['relation'], 'practice_reference')
            self.assertEqual(assertion['context']['meaning'], 'exception')
            req = self.requirements[assertion['requirement_id']]
            fact = next(row for row in req['structured']['facts']
                        if row['id'] == assertion['fact_id'])
            self.assertEqual((fact['modality'], fact['operator']), ('exception', 'permitted'))
            self.assertEqual(fact['subject']['normalized']['material'], 'solid_manure')
            context = self.contexts[VARIANTS[variant]][aid]
            self.assertEqual(context['position'], 'exception')
            self.assertFalse(context['characterizing'])
            self.assertFalse(context['default_visible'])
            rows = self.db.execute('''
                SELECT a.class_id, a.meaning, mc.meaning, mc.default_visible
                FROM assertions a JOIN measure_classes mc ON mc.assertion_id = a.id
                WHERE a.id = ? AND mc.measure_id = ?
            ''', (aid, VARIANTS[variant])).fetchall()
            self.assertEqual(rows, [('jrc:F421', 'exception', 'exception', 0)])

    def test_species_conservation_keeps_the_class_and_its_actual_purpose_evidence(self):
        assertion = self.assertions['cla-he-d-1-funding-object-2-2026']
        self.assertEqual(assertion['class_id'], 'jrc:Z23')
        sources = [self.annotations[ref] for ref in assertion['source_refs']]
        self.assertTrue(any(row['doc'] == RL and row['page'] == 16
                            and 'artenreichen Grünlandbeständen' in row['quote']
                            for row in sources),
                        'The D.1 purpose on p. 16 supports Z23; p. 17 alone does not.')
        self.assertEqual(assertion['context']['role'], 'conservation_target')

    def test_mowing_option_is_not_replaced_by_a_timing_only_or_livestock_class(self):
        # JRC physical pp. 46–47 directs an annual mowing obligation within
        # two dates to G21. D.1 permits grazing OR mowing with removal.
        aid = 'cla-he-d-1-annual-use-1-2026'
        self.assertEqual(self.assertions[aid]['class_id'], 'jrc:G21')
        for mid in [BASE, *VARIANTS.values()]:
            self.assertEqual(self.contexts[mid][aid]['position'], 'alternative')
            self.assertEqual(self.contexts[mid][aid]['meaning'], 'obligation')
        for variant in 'be':
            own = [row for row in self.assertions.values()
                   if VARIANTS[variant] in row['measure_ids']]
            self.assertFalse(any(row['scheme'] == 'eurostat_animals' for row in own),
                             'Manure origin does not establish livestock ownership.')

    def test_existing_context_validators_accept_the_changes(self):
        self.assertEqual(validate_classification_assertions(self.data), [])
        self.assertEqual(validate_classification_context_index(self.data), [])


if __name__ == '__main__':
    unittest.main()
