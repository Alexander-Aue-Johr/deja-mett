"""Scientific integrity gates for the evidence-backed CAPRI atlas graph."""
import copy
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest

from tools.taxonomy_sources.capri_graph import (
    EVIDENCE_DIR, build_capri_graph, crosswalk_rows, publish_capri_evidence,
    validate_capri_graph,
)
from tools.validate_source_references import (
    validate_source_references, reachable_annotations, validate_annotation_reachability,
)

ROOT = Path(__file__).resolve().parents[1]


class CapriGraphTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tree = json.loads((ROOT / 'data/taxonomies.json').read_text(encoding='utf-8'))['schemes']['capri']
        cls.graph = build_capri_graph(copy.deepcopy(cls.tree))
        cls.with_graph = {**cls.tree, 'graph': cls.graph}

    def related(self, source, kind=None):
        return [r for r in self.graph['relations'] if r['from'] == source and (kind is None or r['type'] == kind)]

    def test_all_endpoints_contexts_and_evidence_are_valid(self):
        self.assertEqual(validate_capri_graph(self.with_graph), [])
        manifest = json.loads((EVIDENCE_DIR / 'manifest.json').read_text(encoding='utf-8'))['sources']
        for filename, source in manifest.items():
            self.assertEqual(source['sha256'], sha256((EVIDENCE_DIR / filename).read_bytes()).hexdigest())
        for source in self.graph['sources'].values():
            self.assertTrue(source['locator'])
            self.assertTrue(source['url'].startswith('https://www.capri-model.org/'))
            self.assertEqual(source['local_url'], source['local_path'])
            self.assertEqual(source['sha256'], sha256((ROOT / source['snapshot']).read_bytes()).hexdigest())

    def test_existing_qualified_definitions_and_labels_are_preserved(self):
        before = copy.deepcopy(self.tree)
        tree = copy.deepcopy(before)
        build_capri_graph(tree)
        self.assertEqual(len(tree['nodes']), 472)
        for left, right in zip(before['nodes'], tree['nodes']):
            for field in ['id', 'code', 'parent_id', 'original_label', 'labels', 'namespace', 'kind']:
                self.assertEqual(left.get(field), right.get(field), (left['id'], field))
        # Generated annotations may add source notes; no scientific class is new.
        self.assertEqual({n['id'] for n in before['nodes']}, {n['id'] for n in tree['nodes']})

    def test_oliv_has_different_groups_and_an_explicit_landuse_mapping(self):
        rel = self.related('capri:supply_activity:OLIV')
        self.assertIn(('member_of', 'capri:table:supply_activity:oilseeds'), {(r['type'], r['to']) for r in rel})
        self.assertIn(('member_of', 'capri:activity_group:OILS'), {(r['type'], r['to']) for r in rel})
        mapping = next(r for r in rel if r['type'] == 'mapped_to')
        self.assertEqual(mapping['to'], 'capri:landuse:OLIVGR')
        self.assertIn('database-landuse', mapping['source_refs'])
        self.assertIn('annex-figure48', mapping['source_refs'])
        parts = {(r['from'], r['to']) for r in self.graph['relations'] if r['type'] == 'component_of'}
        for a, b in [('landuse:OLIVGR', 'landuse_aggregate:FRUN'), ('landuse_aggregate:FRUN', 'landuse_aggregate:CROP'), ('landuse_aggregate:CROP', 'landuse_aggregate:UAAR')]:
            self.assertIn(('capri:' + a, 'capri:' + b), parts)

    def test_multiple_memberships_are_not_forced_to_one_parent(self):
        sow = self.related('capri:supply_activity:SOWS', 'member_of')
        self.assertTrue({'capri:activity_group:PIG', 'capri:activity_group:DENNY'} <= {r['to'] for r in sow})
        grass = self.related('capri:supply_activity:GRAS', 'member_of')
        self.assertEqual({r['to'] for r in grass}, {'capri:activity_group:SETT', 'capri:table:supply_activity:fodder_production'})

    def test_source_discrepancies_and_unresolved_names_are_visible(self):
        anomaly = next(r for r in self.related('capri:supply_activity:PARI', 'member_of') if r['to'] == 'capri:activity_group:OILS')
        self.assertEqual(anomaly['evidence_status'], 'source_anomaly')
        self.assertIn('keine Behauptung', anomaly['note'])
        unknown = {u['source_code'] for u in self.graph['unresolved']}
        self.assertEqual(unknown, {'YBUL', 'YCOW', 'PORK', 'OWIN'})
        self.assertFalse(any(r['from'].startswith('capri:database_item:') and r['to'].startswith('capri:activity_group:') for r in self.graph['relations']))
        note = next(n for n in self.graph['notes'] if n['id'] == 'capri:note:HEIF-HEIR')
        self.assertIn('activities-list', note['source_refs'])
        self.assertIn('database-cattle', note['source_refs'])
        self.assertEqual(len(note['definition_ids']), 2)

    def test_mapping_rows_keep_all_roles_columns_blanks_and_unresolved_tokens(self):
        rows = {m['row']['spel_code']: m for m in self.graph['mappings']}
        self.assertEqual(len(rows), 49)
        self.assertEqual(rows['OLIV']['row']['regio_columns'], ['', 'OLIV', 'PERM', ''])
        self.assertEqual(rows['HEIF']['row']['regio_columns'], ['H2SL', 'H2BR', 'H3SL', 'H3BR'])
        self.assertEqual([p['column'] for p in rows['HEIF']['participants']], [0, 1, 2, 3, 4])
        self.assertEqual(rows['PORK']['row']['regio_columns'], ['PIG3', 'PIG2', 'PIG1', ''])
        self.assertEqual(rows['MUTM']['unresolved_participants'], [{'code': 'HEP', 'column': 2, 'namespace': 'regio_row'}])
        self.assertEqual(rows['FALL']['unresolved_participants'], [{'code': 'FALL', 'column': 3, 'namespace': 'regio_row'}])
        self.assertFalse(any(r['type'] in {'component_of', 'subclass_of', 'member_of'} and r['from'].startswith('capri:spel_activity:') for r in self.graph['relations']))

    def test_gras_homonyms_have_no_inferred_equivalence_or_assignment(self):
        definitions = {n['id'] for n in self.tree['nodes'] if n['kind'] == 'class' and n['code'] == 'GRAS'}
        self.assertEqual(len(definitions), 5)
        lexical = [r for r in self.graph['relations'] if r['from'] in definitions and r['to'] in definitions]
        self.assertEqual(len(lexical), 10)
        self.assertTrue(all(r['type'] == 'same_code' and r['direction'] == 'none' for r in lexical))
        self.assertFalse(any(r['type'] == 'equivalent_to' for r in self.graph['relations']))
        source = next(m for m in self.graph['mappings'] if m['id'] == 'capri:mapping:annex3:GRAS')
        self.assertEqual([p['definition_id'] for p in source['participants']], ['capri:spel_activity:GRAS', 'capri:regio_row:GRAS'])

    def test_graph_has_no_layout_coordinates_occurrences_or_camera_state(self):
        forbidden = {'x', 'y', 'z', 'positions', 'occurrences', 'camera', 'selected', 'assigned', 'layout'}
        def walk(value):
            if isinstance(value, dict):
                self.assertFalse(forbidden & set(value), forbidden & set(value))
                for child in value.values(): walk(child)
            elif isinstance(value, list):
                for child in value: walk(child)
        walk(self.graph)

    def test_graph_and_offline_source_publication_are_deterministic(self):
        self.assertEqual(self.graph, build_capri_graph(copy.deepcopy(self.tree)))
        with tempfile.TemporaryDirectory() as output:
            publish_capri_evidence(output, self.graph)
            p = Path(output) / 'web/assets/taxonomy-sources/capri-evidence.html'
            first = p.read_bytes()
            publish_capri_evidence(output, self.graph)
            self.assertEqual(first, p.read_bytes())
            text = first.decode()
            for source in self.graph['sources'].values():
                self.assertIn('id="' + source['local_url'].split('#')[-1] + '"', text)
            self.assertNotIn('<script', text)
            self.assertNotIn('src="http', text)

    def test_corrupted_edges_sources_columns_and_cycles_are_rejected(self):
        for mutation in ['endpoint', 'evidence', 'cycle', 'column', 'direction']:
            tree = copy.deepcopy(self.with_graph); graph = tree['graph']
            if mutation == 'endpoint': graph['relations'][0]['from'] = 'capri:missing:CODE'
            elif mutation == 'evidence': graph['relations'][0]['source_refs'] = ['nonexistent-source']
            elif mutation == 'column': graph['mappings'][0]['row']['regio_columns'] = []
            elif mutation == 'direction': next(r for r in graph['relations'] if r['type'] == 'same_code')['direction'] = 'forward'
            else:
                edge = copy.deepcopy(next(r for r in graph['relations'] if r['type'] == 'component_of'))
                edge['id'] += '-reverse'; edge['from'], edge['to'] = edge['to'], edge['from']; graph['relations'].append(edge)
            self.assertTrue(validate_capri_graph(tree), mutation)

    def test_taxonomy_evidence_never_becomes_a_measure_pdf_reference(self):
        # A colliding identifier proves source registries remain separate in
        # both validity checks and reachability (which can otherwise hide an
        # orphaned annotation).
        graph = copy.deepcopy(self.graph)
        data = {'taxonomies': {'schemes': {'capri': {**self.tree, 'graph': graph}}},
                'annotations': [{'id': 'annex-table4'}, {'id': 'measure-pdf'}],
                'measures': [{'id': 'm', 'source_refs': ['measure-pdf']}]}
        self.assertEqual(validate_source_references(data), [])
        self.assertEqual(reachable_annotations(data), {'measure-pdf'})
        self.assertEqual(validate_annotation_reachability(data), ['annex-table4: annotation has no current source reference'])
        self.assertEqual(validate_capri_graph(data['taxonomies']['schemes']['capri']), [])

    def test_pdf_source_scope_exception_is_exact_and_does_not_hide_measure_errors(self):
        data = {'taxonomies': {'schemes': {'capri': self.with_graph}},
                'annotations': [{'id': 'valid-pdf'}],
                'requirements': [{'source_refs': ['missing-requirement-pdf'],
                    'taxonomies': {'schemes': {'capri': {'graph': {'relations': [{'source_refs': ['missing-nested-pdf']}]}}}}}],
                'measures': [{'graph': {'notes': [{'source_refs': ['missing-measure-pdf']}]}}]}
        errors = validate_source_references(data)
        self.assertEqual(len(errors), 3)
        for ident in ['missing-requirement-pdf', 'missing-nested-pdf', 'missing-measure-pdf']:
            self.assertTrue(any(ident in error for error in errors), ident)
        # PDF fields inside the genuine taxonomy graph are not definition refs.
        data = copy.deepcopy(data)
        data['taxonomies']['schemes']['capri']['graph']['relations'][0]['source_annotation_id'] = 'bad-explicit-pdf'
        self.assertTrue(any('bad-explicit-pdf' in error for error in validate_source_references(data)))

    def test_graph_validator_owns_notes_and_unresolved_sources_and_endpoints(self):
        for mutation in ['note-source', 'note-definition', 'unresolved-source', 'unresolved-group']:
            tree = copy.deepcopy(self.with_graph)
            if mutation == 'note-source': tree['graph']['notes'][0]['source_refs'] = ['unknown-taxonomy-document']
            elif mutation == 'note-definition': tree['graph']['notes'][0]['definition_ids'] = ['missing-definition']
            elif mutation == 'unresolved-source': tree['graph']['unresolved'][0]['source_refs'] = []
            else: tree['graph']['unresolved'][0]['group_id'] = 'missing-group'
            data = {'taxonomies': {'schemes': {'capri': tree}}, 'annotations': []}
            self.assertEqual(validate_source_references(data), [], mutation)
            self.assertTrue(validate_capri_graph(tree), mutation)


if __name__ == '__main__': unittest.main()
