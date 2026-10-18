"""Durable integrity rules for shared, source-bound relation descriptors."""
import copy
import unittest

from tools.relation_contexts import compact_relations, expand_relations, validate_relation_contexts


def fixture():
    descriptor = {'type': 'combinable', 'status': 'documented', 'scope': 'same_area',
                  'description': 'Only in the cited edition.', 'source_refs': ['a', 'b'],
                  'combination': {'mode': 'deduction', 'adjustment': 30, 'payment_ids': ['p1', 'p2']},
                  'edition': '2023', 'conditional': True,
                  'eligibility_conditions': [{'habitats': ['C', 'E'], 'source_refs': ['footnote']}]}
    return [{'id': 'r1', 'from': 'm1', 'to': 'm2', **copy.deepcopy(descriptor)},
            {'id': 'r2', 'from': 'm1', 'to': 'm3', **copy.deepcopy(descriptor)},
            {'id': 'r3', 'from': 'm2', 'to': 'm3', **copy.deepcopy(descriptor), 'edition': '2025'}]


class RelationContextsTests(unittest.TestCase):
    def test_round_trip_preserves_every_edge_field_and_order(self):
        original = fixture()
        compact, model = compact_relations(original)
        expanded = expand_relations(compact, model)
        self.assertEqual([{k: v for k, v in r.items() if k != 'context_ref'} for r in expanded], original)
        self.assertEqual(len(model['contexts']), 1)
        self.assertEqual(set(compact[0]), {'id', 'from', 'to', 'context_ref'})
        self.assertNotIn('context_ref', compact[2])
        self.assertEqual(expand_relations(expanded, model), expanded)

    def test_only_complete_identical_bundles_share_a_context(self):
        for key, value in [('source_refs', ['b', 'a']), ('status', 'unresolved'),
                           ('combination', {'mode': 'sum'}), ('conditional', False),
                           ('eligibility_conditions', []), ('edition', 'other')]:
            relations = fixture()[:2]
            relations[1][key] = value
            compact, model = compact_relations(relations)
            self.assertEqual(compact, relations, key)
            self.assertEqual(model['contexts'], [], key)

    def test_missing_and_explicit_null_are_distinct(self):
        relations = fixture()[:2]
        relations[1]['extra'] = None
        compact, model = compact_relations(relations)
        self.assertEqual(compact, relations)
        self.assertFalse(model['contexts'])

    def test_expansion_does_not_alias_edges_or_inputs(self):
        compact, model = compact_relations(fixture())
        original = copy.deepcopy(model)
        expanded = expand_relations(compact, model)
        expanded[0]['combination']['payment_ids'].append('new')
        self.assertEqual(model, original)
        self.assertNotIn('new', expanded[1]['combination']['payment_ids'])

    def test_hashes_and_normalization_are_deterministic(self):
        compact, model = compact_relations(fixture())
        again, again_model = compact_relations(fixture())
        self.assertEqual((compact, model), (again, again_model))
        reordered = [{k: v for k, v in reversed(list(r.items()))} for r in fixture()]
        new_compact, _ = compact_relations(reordered)
        self.assertEqual(compact[0]['context_ref'], new_compact[0]['context_ref'])

    def test_unknown_references_and_inline_overrides_fail_closed(self):
        compact, model = compact_relations(fixture())
        for broken in ({**compact[0], 'context_ref': 'missing'},
                       {**compact[0], 'combination': {'mode': 'sum'}},
                       {**compact[0], 'conditional': 1},
                       {**compact[0], 'unexpected': 'value'}):
            with self.assertRaises(ValueError):
                expand_relations([broken, *compact[1:]], model)

    def test_context_must_not_redefine_identity_or_chain_contexts(self):
        compact, model = compact_relations(fixture())
        for key in ('id', 'from', 'to', 'context_ref'):
            bad = copy.deepcopy(model)
            bad['contexts'][0]['values'][key] = 'forbidden'
            self.assertTrue(validate_relation_contexts({'relations': compact, 'relation_contexts': bad}))

    def test_duplicate_empty_and_unused_contexts_are_rejected(self):
        compact, model = compact_relations(fixture())
        bad = copy.deepcopy(model)
        bad['contexts'].append(copy.deepcopy(bad['contexts'][0]))
        with self.assertRaises(ValueError):
            expand_relations(compact, bad)
        bad = copy.deepcopy(model)
        bad['contexts'][0]['values'] = {}
        with self.assertRaises(ValueError):
            expand_relations(compact, bad)
        with self.assertRaises(ValueError):
            expand_relations([], model)

    def test_legacy_unshared_relations_need_no_context_model(self):
        self.assertEqual(expand_relations(fixture()), fixture())
        self.assertEqual(validate_relation_contexts({'relations': fixture()}), [])
        with self.assertRaises(ValueError):
            compact_relations([{'id': 'r', 'context_ref': 'already-shared'}])

    def test_shared_context_cannot_drop_or_duplicate_its_evidence(self):
        compact, model = compact_relations(fixture())
        for refs in ([], ['a', 'a'], None, ['a', 3]):
            bad = copy.deepcopy(model)
            bad['contexts'][0]['values']['source_refs'] = refs
            self.assertTrue(validate_relation_contexts({'relations': compact, 'relation_contexts': bad}))
        bad = copy.deepcopy(model)
        del bad['contexts'][0]['values']['status']
        self.assertTrue(validate_relation_contexts({'relations': compact, 'relation_contexts': bad}))


if __name__ == '__main__':
    unittest.main()
