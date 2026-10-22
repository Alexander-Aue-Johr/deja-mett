"""A shared BB/BE programme is one measure with two explicit country links."""
import copy
import unittest
from tools.catalog_projection import measure_region_ids, validate_measure_regions
from tools.relational_projection import build_relational_projection, open_projection_database


def fixture():
    measures = [
        {'id': 'bb-only', 'region': 'BB'},
        {'id': 'shared', 'region': 'BB', 'region_ids': ['BB', 'BE']},
        {'id': 'be-only', 'region': 'BE'},
    ]
    for m in measures:
        m.update(code=m['id'], title=m['id'], period_id='p2007', status='recorded', program='KULAP',
                 edition='2007', family_id=m['id'], payments=[], requirement_ids=[], source_documents=[])
    return {'regions': [{'id': 'BB', 'name': 'Brandenburg'}, {'id': 'BE', 'name': 'Berlin'}],
            'periods': [{'id': 'p2007', 'label': '2007–2013', 'start_year': 2007, 'end_year': 2013}],
            'measures': measures, 'requirements': [], 'documents': [], 'annotations': [], 'relations': [],
            'vocabularies': {'subject_model': {}}, 'requirement_applicability': {'groups': [], 'assignments': []},
            'classification_assertions': {'assertions': []}}


class MeasureRegionTests(unittest.TestCase):
    def test_legacy_records_keep_their_primary_country(self):
        self.assertEqual(measure_region_ids({'region': 'BB'}), ['BB'])
        self.assertEqual(measure_region_ids({'region': 'BB', 'region_ids': ['BB', 'BE']}), ['BB', 'BE'])
        self.assertEqual(validate_measure_regions(fixture()), [])

    def test_invalid_explicit_country_scope_is_rejected(self):
        for value in [[], ['BB', 'BB'], ['BE'], ['BB', 'unknown'], ['BB', None], 'BB']:
            data = fixture()
            data['measures'][1]['region_ids'] = value
            self.assertTrue(validate_measure_regions(data), repr(value))

    def test_relational_membership_does_not_duplicate_measures(self):
        payload = build_relational_projection(fixture())
        db = open_projection_database(payload)
        try:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM measures').fetchone()[0], 3)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM measure_regions').fetchone()[0], 4)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM measures m WHERE EXISTS (SELECT 1 FROM measure_regions mr WHERE mr.measure_id=m.id AND mr.region='BE')").fetchone()[0], 2)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM measures m WHERE EXISTS (SELECT 1 FROM measure_regions mr WHERE mr.measure_id=m.id AND mr.region IN ('BB','BE'))").fetchone()[0], 3)
            self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(), [])
        finally:
            db.close()
        self.assertEqual({r['id'] for r in payload['facets']['regions']}, {'BB', 'BE'})

    def test_country_facets_include_secondary_country_without_extra_measures(self):
        data = fixture()
        data['measures'] = [data['measures'][1]]
        payload = build_relational_projection(data)
        self.assertEqual({r['id'] for r in payload['facets']['regions']}, {'BB', 'BE'})
        self.assertEqual(payload['stats']['measures'], 1)


if __name__ == '__main__':
    unittest.main()
