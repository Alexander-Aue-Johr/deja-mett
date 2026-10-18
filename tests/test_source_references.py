import unittest

from tools.validate_source_references import (validate_source_references,
                                              validate_annotation_reachability)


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
        for value in ('a-current', None, [None], ['missing'], {'a-current': []}):
            with self.subTest(value=value):
                self.assertTrue(validate_source_references(self.catalogue({'source_refs': value})))

    def test_reference_checks_cover_annotation_links_and_metadata(self):
        data = {'annotations': [{'id': 'a-current', 'parent_source_refs': ['missing']}],
                'metadata': {'source_annotation_id': 'missing'}}
        self.assertEqual(len(validate_source_references(data)), 2)

    def test_evidence_parents_are_retained_but_a_detached_cycle_is_not(self):
        data = {'requirements': [{'source_refs': ['current']}], 'annotations': [
            {'id': 'current', 'parent_source_refs': ['parent']}, {'id': 'parent'},
            {'id': 'old-1', 'parent_source_refs': ['old-2']},
            {'id': 'old-2', 'parent_source_refs': ['old-1'], 'owners': [{'measure_id': 'm'}]}]}
        errors = validate_annotation_reachability(data)
        self.assertEqual(len(errors), 2)
        self.assertTrue(all('old-' in error for error in errors))

    def test_plain_text_does_not_keep_an_unused_annotation_alive(self):
        data = {'annotations': [{'id': 'unused'}], 'notes': ['unused']}
        self.assertEqual(len(validate_annotation_reachability(data)), 1)


if __name__ == '__main__':
    unittest.main()
