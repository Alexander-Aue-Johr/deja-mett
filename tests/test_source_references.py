import unittest

from tools.validate_source_references import validate_source_references


class SourceReferenceTests(unittest.TestCase):
    def catalogue(self, evidence):
        return {'annotations': [{'id': 'a-current'}], 'requirements': [evidence]}

    def test_nested_fact_exception_and_parent_references_are_checked(self):
        data = self.catalogue({'structured': {'facts': [{'exceptions': [
            {'evidence': {'source_refs': ['a-current'], 'parent_source_refs': ['missing']}}
        ]}]}})
        errors = validate_source_references(data)
        self.assertEqual(len(errors), 1)
        self.assertIn('parent_source_refs/0', errors[0])

    def test_animal_evidence_maps_are_checked(self):
        self.assertEqual(validate_source_references(self.catalogue({
            'animal_source_refs': {'sheep': ['a-current']}
        })), [])
        self.assertEqual(len(validate_source_references(self.catalogue({
            'animal_source_refs': {'sheep': ['missing']}
        }))), 1)

    def test_annotation_ids_must_be_strings_and_containers_are_not_silently_ignored(self):
        for value in ('a-current', None, [None], ['missing']):
            with self.subTest(value=value):
                self.assertTrue(validate_source_references(self.catalogue({'source_refs': value})))

    def test_reference_checks_cover_annotation_links_and_metadata(self):
        data = {'annotations': [{'id': 'a-current', 'parent_source_refs': ['missing']}],
                'metadata': {'source_annotation_id': 'missing'}}
        self.assertEqual(len(validate_source_references(data)), 2)


if __name__ == '__main__':
    unittest.main()
