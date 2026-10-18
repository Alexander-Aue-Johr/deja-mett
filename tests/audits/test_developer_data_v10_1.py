import copy
import json
import tempfile
import unittest
from pathlib import Path

from tools.validate_developer_data import validate_developer_data
from tools.version_measures_v10_1 import run


def fixture():
    return {'catalog_version': '0.10', 'changelog': {
        'current_version': '0.10', 'version_scheme': 'catalog',
        'entries': [{'version': v, 'title': 'Titel', 'summary': 'Zusammenfassung', 'changes': ['Änderung']}
                    for v in ('0.1', '0.10')]},
        'measures': [{'id': 'm', 'version': '0.10'}], 'requirements': []}


class DeveloperDataValidation(unittest.TestCase):
    def test_version_tenth_is_not_first_and_is_a_string(self):
        data = fixture()
        self.assertEqual(validate_developer_data(data), [])
        data['measures'][0]['version'] = 0.1
        self.assertTrue(validate_developer_data(data))
        data['measures'][0]['version'] = '0.11'
        self.assertTrue(validate_developer_data(data))

    def test_older_catalogues_without_version_are_compatible(self):
        self.assertEqual(validate_developer_data({'measures': [{'id': 'old'}]}), [])

    def test_missing_duplicate_changelog_entries_fail(self):
        data = fixture()
        data['changelog']['entries'].pop()
        self.assertTrue(validate_developer_data(data))
        data = fixture()
        data['changelog']['entries'].append(copy.deepcopy(data['changelog']['entries'][0]))
        self.assertTrue(validate_developer_data(data))

    def test_retired_fact_cannot_remain_active_or_point_outside_requirement(self):
        data = fixture()
        history = {'original_index': 1, 'replacement_fact_id': 'current', 'original_fact': {'id': 'old'},
                   'reason': 'Gleiche Quellenbedingung.', 'version': '0.10', 'source_release': '10.0.0'}
        data['requirements'] = [{'id': 'req', 'structured': {'facts': [{'id': 'current'}], 'fact_history': [history]}}]
        self.assertEqual(validate_developer_data(data), [])
        history['replacement_fact_id'] = 'missing'
        self.assertTrue(validate_developer_data(data))
        history['replacement_fact_id'] = 'current'
        data['requirements'][0]['structured']['facts'].append({'id': 'old'})
        self.assertTrue(validate_developer_data(data))

    def test_version_initialization_preserves_measure_content_and_refuses_downgrade(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory) / 'data/measures'
            folder.mkdir(parents=True)
            path = folder / 'm.json'
            before = {'id': 'm', 'title': 'Äcker', 'payments': [{'amount': 10}]}
            path.write_text(json.dumps(before), encoding='utf-8')
            self.assertEqual(run(directory)['missing_versions'], 1)
            run(directory, apply=True)
            after = json.loads(path.read_text(encoding='utf-8'))
            self.assertEqual(after.pop('version'), '0.10')
            self.assertEqual(after, before)
            self.assertEqual(run(directory, apply=True)['missing_versions'], 0)
            after['version'] = '0.11'
            path.write_text(json.dumps(after), encoding='utf-8')
            with self.assertRaises(ValueError):
                run(directory, apply=True)


if __name__ == '__main__':
    unittest.main()
