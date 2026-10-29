"""Hamburg source identity, applicability and catalogue projection boundaries."""
from pathlib import Path
import unittest

from tools.build_catalog import load_catalogue
from tools.relational_projection import build_relational_projection, open_projection_database


ROOT = Path(__file__).resolve().parents[1]
AUKM = {
    f'hh-2023-aukm-{code}-2026'
    for code in ('bv1', 'an2', 'an3', 'an8', 'bf1', 'bf2', 'gn5', 'bk1')
}
HAMBURG = AUKM | {
    'hh-2023-vns-2024',
    'hh-2023-ea-pflanzenschutz-2023',
    'hh-2023-sommerweide-milchkuehe-2025',
}
MATRIX = 'doc-supp-ni-hh-aukm-oer-kombinationen'


class HamburgIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load_catalogue(ROOT)
        cls.measures = {item['id']: item for item in cls.catalogue['measures']}
        cls.annotations = {item['id']: item for item in cls.catalogue['annotations']}
        cls.db = open_projection_database(build_relational_projection(cls.catalogue))

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def test_eleven_measures_remain_partial_and_do_not_create_variant_records(self):
        rows = self.db.execute(
            "SELECT id, record_scope, extraction_status FROM measures WHERE region='HH'").fetchall()
        self.assertEqual(HAMBURG, {row[0] for row in rows})
        self.assertTrue(all(row[1:] == ('measure', 'partial') for row in rows))
        for mid in HAMBURG:
            self.assertEqual([('HH',)], self.db.execute(
                'SELECT region FROM measure_regions WHERE measure_id=?', (mid,)).fetchall())

    def test_shared_document_names_do_not_widen_the_regional_measure_scope(self):
        for mid in AUKM:
            documents = {row[0] for row in self.db.execute(
                'SELECT document_id FROM measure_documents WHERE measure_id=?', (mid,))}
            self.assertIn('doc-supp-ni-aukm-richtlinie-2025', documents)
            self.assertIn('doc-supp-ni-aukm-angebot-2026', documents)
            self.assertIn(MATRIX, documents)
        self.assertFalse(self.db.execute(
            "SELECT 1 FROM measure_regions WHERE measure_id LIKE 'hh-%' AND region <> 'HH'").fetchall())

    def test_hamburg_assignments_and_classifications_do_not_change_other_countries(self):
        assignments = self.catalogue['requirement_applicability']['assignments']
        for assignment in assignments:
            mids = set(assignment['measure_ids'])
            if mids & HAMBURG:
                self.assertLessEqual(mids, HAMBURG)
        assertions = self.catalogue['classification_assertions']['assertions']
        own = [item for item in assertions if set(item.get('measure_ids', [])) & HAMBURG]
        self.assertTrue(own)
        for item in own:
            self.assertLessEqual(set(item['measure_ids']), HAMBURG)
            self.assertEqual('not_reviewed', item['context']['review']['human'])

    def test_niedersachsen_water_law_and_eea_do_not_become_hamburg_relations(self):
        excluded_documents = {
            'doc-supp-ni-hh-aukm-kombinationen-tws',
            'doc-supp-ni-hh-aukm-eea-kombination',
        }
        relations = [item for item in self.catalogue['relations']
                     if item.get('from') in HAMBURG or item.get('to') in HAMBURG]
        for relation in relations:
            documents = {self.annotations[ref]['doc'] for ref in relation['source_refs']}
            self.assertFalse(documents & excluded_documents, relation['id'])
        tws = next(item for item in self.catalogue['documents']
                   if item['id'] == 'doc-supp-ni-hh-aukm-kombinationen-tws')
        self.assertNotIn('HH', tws.get('region_ids', [tws['region']]))
        self.assertIn('20.01.2026', tws['provenance']['edition'])

    def test_matrix_cells_have_their_own_symbol_and_row_column_evidence(self):
        pairs = [item for item in self.catalogue['relations']
                 if item['id'].startswith('rel-hh-aukm-matrix-')]
        self.assertEqual(108, len(pairs))
        self.assertEqual(28, sum(item['to'] is not None for item in pairs))
        for relation in pairs:
            evidence = self.annotations[relation['source_refs'][0]]
            self.assertEqual((MATRIX, 1), (evidence['doc'], evidence['page']))
            self.assertGreaterEqual(len(evidence['text_runs']), 3)
            self.assertIn(evidence['text_runs'][-1]['text'], {'+', '-', 'D', '+1'})
            self.assertIn('a-hh-aukm-matrix-legende-p1', relation['source_refs'])


if __name__ == '__main__':
    unittest.main()
