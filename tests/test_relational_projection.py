"""Relational reading model: semantics, integrity and canonical isolation."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from tools.build_catalog import load_catalogue
from tools.fact_search import build_fact_search_index
from tools.relational_projection import (
    build_relational_projection, open_projection_database, write_relational_projection,
)


def fixture():
    def fact(fid, subject_id, action, **extra):
        value = {'id': fid, 'kind': 'action', 'modality': 'prohibition', 'operator': 'prohibited',
                 'subject': {'id': subject_id, 'label': subject_id, 'normalized': {
                     'version': '2', 'status': 'decomposed', 'mapping_status': 'mapped',
                     'topic': 'fertilisation', 'action': action}},
                 'extraction': {'method': 'source_semantic_review', 'confidence': 'high'},
                 'evidence': {'source_refs': ['s-own'], 'quote': 'Originalregel'}}
        value.update(extra)
        return value
    grouped = fact('grouped', 'group', 'fertilise')
    grouped['subject']['items'] = [
        {'id': 'mineral', 'label': 'Mineraldünger', 'normalized': {'material': 'mineral_fertiliser'}},
        {'id': 'organic', 'label': 'Organischer Dünger', 'normalized': {'material': 'organic_fertiliser'}},
    ]
    grouped['exceptions'] = [{'id': 'lime-exception', 'label': 'außer Kalkung',
                              'concept': {'role': 'action', 'id': 'lime'},
                              'applies_to': ['mineral'], 'evidence': {'source_refs': ['s-exception']}}]
    ruled = fact('ruled', 'fertilise', 'fertilise')
    condition = fact('condition', 'approval', 'approval', modality='condition')
    exception = fact('exception', 'lime', 'lime', modality='exception', evidence={'source_refs': ['s-exception'], 'quote': 'mit Freigabe'})
    facts = [grouped, ruled, condition, exception,
             fact('nc', 'usage', 'fertilise', kind='category', modality='eligibility',
                  evidence={'source_refs': ['s-own'], 'quote': 'NC 515 und 590–592'}),
             fact('restricted', 'restriction', 'fertilise', applies_to={'measure_ids': ['child']}),
             fact('foreign', 'foreign', 'fertilise', evidence={'source_refs': ['s-foreign'], 'quote': 'andere Fassung'}),
             fact('draft', 'draft', 'fertilise', extraction={'method': 'pattern', 'confidence': 'medium'})]
    requirement = {'id': 'own', 'kind': 'management', 'text': 'NC 515 und 590–592', 'source_refs': ['s-own'],
                   'structured': {'facts': facts, 'rules': [
                       {'id': 'r1', 'kind': 'if', 'condition': {'op': 'fact', 'fact_id': 'condition'},
                        'then': {'op': 'any', 'args': [{'op': 'fact', 'fact_id': 'ruled'}, {'op': 'not', 'arg': {'op': 'fact', 'fact_id': 'grouped'}}]},
                        'exception': {'op': 'fact', 'fact_id': 'exception'}, 'evidence': {'source_refs': ['s-own', 's-exception']}}]}}
    shared = {'id': 'shared', 'kind': 'general', 'text': 'Gemeinsame Regel', 'source_refs': ['s-own'],
              'structured': {'facts': [fact('shared-fact', 'shared', 'fertilise', applies_to={'excluded_measure_ids': ['child']})]}}
    measures = [{'id': mid, 'code': mid.upper(), 'title': mid, 'region': 'BY', 'period_id': 'p2023',
                 'edition': '2023', 'family_id': 'fam', 'program': 'P', 'status': 'recorded',
                 'requirement_ids': ['own', 'shared'], 'source_documents': ['doc', 'annex'],
                 'title_source_refs': ['s-own'], 'payments': []} for mid in ['base', 'child', 'grandchild']]
    assignments = [
        {'requirement_id': 'own', 'scope': 'direct', 'measure_ids': ['base']},
        {'requirement_id': 'own', 'scope': 'parent', 'measure_ids': ['child'], 'parent_measure_id': 'base'},
        {'requirement_id': 'own', 'scope': 'parent', 'measure_ids': ['grandchild'], 'parent_measure_id': 'base'},
        {'requirement_id': 'shared', 'scope': 'common', 'measure_ids': ['base', 'child', 'grandchild']},
    ]
    vocab = {'topics': [('fertilisation', 'Düngung')],
             'actions': [('fertilise', 'Düngung'), ('lime', 'Kalkung'), ('approval', 'Freigabe')],
             'materials': [('mineral_fertiliser', 'Mineraldünger'), ('organic_fertiliser', 'Organischer Dünger')]}
    concepts = {group: [{'id': cid, 'label': label, 'definition': label, 'aliases': ['Düngen'] if cid == 'fertilise' else []} for cid, label in values] for group, values in vocab.items()}
    data = {'regions': [{'id': 'BY', 'name': 'Bayern'}],
            'periods': [{'id': 'p2023', 'label': '2023–2027', 'start_year': 2023, 'end_year': 2027}],
            'documents': [{'id': did, 'title': did, 'url': did + '.pdf', 'page_count': 2} for did in ['doc', 'annex', 'foreign']],
            'annotations': [{'id': sid, 'doc': doc, 'page': page, 'quote': sid} for sid, doc, page in [('s-own', 'doc', 1), ('s-exception', 'annex', 2), ('s-foreign', 'foreign', 1)]],
            'measures': measures, 'requirements': [requirement, shared],
            'requirement_applicability': {'assignments': assignments, 'groups': []},
            'relations': [{'id': 'rel1', 'from': 'child', 'to': 'base', 'type': 'extends', 'status': 'documented'},
                          {'id': 'rel2', 'from': 'grandchild', 'to': 'child', 'type': 'extends', 'status': 'documented'}],
            'vocabularies': {'subject_model': concepts}, 'classification_assertions': {'assertions': []}}
    data['fact_search_index'] = build_fact_search_index(data)
    return data


class RelationalProjectionTests(unittest.TestCase):
    def setUp(self):
        self.data = fixture()
        self.payload = build_relational_projection(self.data)
        self.db = open_projection_database(self.payload)
        self.addCleanup(self.db.close)

    def test_distinct_own_parent_ancestor_and_shared_origins(self):
        rows = dict(self.db.execute("SELECT measure_id,origin FROM measure_requirements WHERE requirement_id='own'"))
        self.assertEqual(rows, {'base': 'measure', 'child': 'direct_parent', 'grandchild': 'ancestor'})
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM measure_requirements WHERE requirement_id='shared' AND origin='shared_rule'").fetchone()[0], 3)
        chain = [r[0] for r in self.db.execute("SELECT ancestor_measure_id FROM requirement_inheritance WHERE measure_id='grandchild' AND requirement_id='own' ORDER BY step")]
        self.assertEqual(chain, ['grandchild', 'child', 'base'])

    def test_not_applicable_shared_fact_does_not_become_general_measure_property(self):
        self.assertEqual(self.db.execute("SELECT applicability FROM measure_facts WHERE measure_id='child' AND fact_id='shared-fact'").fetchone()[0], 'not_applicable')
        self.assertEqual(self.db.execute("SELECT applicability FROM measure_facts WHERE measure_id='base' AND fact_id='restricted'").fetchone()[0], 'not_applicable')
        self.assertNotEqual(self.db.execute("SELECT applicability FROM measure_facts WHERE measure_id='child' AND fact_id='restricted'").fetchone()[0], 'not_applicable')

    def test_other_pdf_edition_does_not_gain_applicability(self):
        self.assertEqual(self.db.execute("SELECT DISTINCT applicability FROM measure_facts WHERE fact_id='foreign'").fetchall(), [('unresolved',)])

    def test_group_members_and_exception_binding_remain_independent(self):
        self.assertEqual(self.db.execute("SELECT subject_id,action,material FROM fact_subjects WHERE fact_id='grouped' ORDER BY subject_id").fetchall(), [
            ('mineral', 'fertilise', 'mineral_fertiliser'), ('organic', 'fertilise', 'organic_fertiliser')])
        self.assertEqual(self.db.execute("SELECT subject_id FROM exception_subjects WHERE exception_id='lime-exception'").fetchall(), [('mineral',)])
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM fact_subjects WHERE fact_id='grouped' AND action='lime'").fetchone()[0], 0)
        self.assertEqual(self.db.execute("SELECT s.document_id,s.page FROM exception_sources e JOIN sources s ON s.id=e.source_id WHERE exception_id='lime-exception'").fetchall(), [('annex', 2)])

    def test_fact_context_footnote_is_queryable_without_parent_evidence(self):
        data = copy.deepcopy(self.data)
        data['annotations'].append({'id': 's-context', 'doc': 'doc', 'page': 2,
                                    'quote': 'Fußnote zur Reichweite der bestehenden Regel'})
        fact = next(f for f in data['requirements'][0]['structured']['facts'] if f['id'] == 'ruled')
        fact['evidence']['context_source_refs'] = ['s-own', 's-context', 's-context']
        fact['evidence']['parent_source_refs'] = ['s-foreign']
        db = open_projection_database(build_relational_projection(data))
        self.addCleanup(db.close)
        sources = db.execute('''
            SELECT s.id,s.document_id,s.page
            FROM measure_facts mf
            JOIN fact_sources fs ON fs.requirement_id=mf.requirement_id AND fs.fact_id=mf.fact_id
            JOIN sources s ON s.id=fs.source_id
            WHERE mf.measure_id='base' AND mf.fact_id='ruled'
            ORDER BY s.id
        ''').fetchall()
        self.assertEqual(sources, [('s-context', 'doc', 2), ('s-own', 'doc', 1)])
        self.assertFalse(db.execute("SELECT 1 FROM fact_sources WHERE fact_id='ruled' AND source_id='s-foreign'").fetchall())

    def test_rule_branches_alternatives_and_negation_survive(self):
        self.assertEqual(self.db.execute("SELECT branch,alternative,negated FROM fact_positions WHERE fact_id='grouped'").fetchall(), [('then', 1, 1)])
        self.assertEqual(self.db.execute("SELECT branch FROM fact_positions WHERE fact_id='condition'").fetchone()[0], 'condition')
        self.assertEqual(self.db.execute("SELECT applicability,conditional FROM measure_facts WHERE measure_id='base' AND fact_id='ruled'").fetchone(), ('conditional', 1))
        nodes = self.db.execute("SELECT path,op,fact_id FROM rule_nodes WHERE rule_id='r1' ORDER BY path").fetchall()
        self.assertIn(('/then/args/1/arg', 'fact', 'grouped'), nodes)
        self.assertIn(('/exception', 'fact', 'exception'), nodes)
        self.assertEqual(self.db.execute("SELECT fact_id FROM exceptions WHERE origin='rule'").fetchall(), [('ruled',)])

    def test_exact_nc_tokens_never_expand_ranges_or_imply_eligibility(self):
        codes = self.db.execute("SELECT DISTINCT code,role,kind FROM land_use_codes WHERE fact_id='nc' ORDER BY code").fetchall()
        self.assertEqual(codes, [('515', 'mention', 'fact'), ('590–592', 'mention', 'fact')])
        self.assertFalse(self.db.execute("SELECT 1 FROM land_use_codes WHERE code='591'").fetchall())

    def test_separated_nc_table_cell_is_queryable_without_neighboring_rows(self):
        data = copy.deepcopy(self.data)
        data['vocabularies']['subject_model']['topics'].append({
            'id': 'land_use', 'label': 'Flächennutzung', 'definition': 'Flächennutzung', 'aliases': []})
        text = 'NC Bezeichnung\n020 Gemüse\n031 Sonstige Kulturen'
        requirement = {'id': 'nc-table', 'text': text, 'kind': 'eligibility', 'source_refs': ['s-own'],
            'structured': {'facts': [{'id': 'nc-cell', 'kind': 'category', 'operator': 'eq', 'modality': 'condition',
                'value': '020', 'subject': {'id': 'land_use_code', 'label': 'Nutzcode', 'normalized': {
                    'version': '2', 'status': 'grouped', 'mapping_status': 'partial', 'topic': 'land_use'}},
                'evidence': {'source_refs': ['s-own'], 'quote': text, 'source_span': {'start': 0, 'end': len(text)}},
                'extraction': {'method': 'source_semantic_review', 'confidence': 'high'}}], 'rules': []}}
        data['requirements'].append(requirement)
        data['measures'][0]['requirement_ids'].append('nc-table')
        data['requirement_applicability']['assignments'].append({
            'requirement_id': 'nc-table', 'measure_ids': ['base'], 'scope': 'direct'})
        data['fact_search_index'] = build_fact_search_index(data)
        db = open_projection_database(build_relational_projection(data))
        self.addCleanup(db.close)
        self.assertEqual(db.execute("SELECT measure_id,code FROM land_use_codes WHERE fact_id='nc-cell'").fetchall(), [('base', '020')])
        self.assertFalse(db.execute("SELECT 1 FROM land_use_codes WHERE code IN ('031','20')").fetchall())

    def test_indexability_is_not_inferred_from_mapped_concept(self):
        self.assertEqual(self.db.execute("SELECT mapping_status,indexable FROM facts WHERE id='draft'").fetchone(), ('mapped', 0))
        self.assertEqual(self.db.execute('PRAGMA foreign_key_check').fetchall(), [])
        self.assertEqual(self.db.execute('PRAGMA integrity_check').fetchone()[0], 'ok')

    def test_same_word_does_not_collapse_role_identity(self):
        self.assertEqual(self.db.execute("SELECT role,id FROM concepts WHERE label='Düngung' ORDER BY role").fetchall(), [('action', 'fertilise'), ('topic', 'fertilisation')])

    def test_dimension_and_unit_aliases_preserve_original_values(self):
        data = copy.deepcopy(self.data)
        data['vocabularies']['filter_vocabulary'] = {
            'dimensions': [{'id': 'livestock_units', 'label': 'Großvieheinheiten', 'aliases': ['animal_equivalent']}],
            'units': [{'id': 'gv', 'label': 'GV', 'aliases': ['GVE']}],
        }
        raw = data['requirements'][0]['structured']['facts'][0]
        raw.update(dimension='animal_equivalent', unit='GVE')
        with open_projection_database(build_relational_projection(data)) as db:
            self.assertEqual(db.execute("SELECT dimension,original_dimension,unit,original_unit FROM facts WHERE id='grouped'").fetchone(),
                             ('livestock_units', 'animal_equivalent', 'gv', 'GVE'))

    def test_deterministic_fingerprint_and_no_canonical_mutation(self):
        original = copy.deepcopy(self.data)
        repeated = build_relational_projection(self.data)
        self.assertEqual(self.payload, repeated)
        self.assertEqual(original, self.data)
        changed = copy.deepcopy(self.data)
        changed['requirements'][0]['structured']['facts'][0]['evidence']['quote'] = "Eine präzisere Originalstelle mit ' und ; DROP TABLE facts"
        updated = build_relational_projection(changed)
        self.assertNotEqual(self.payload['fingerprint'], updated['fingerprint'])
        with open_projection_database(updated) as db:
            self.assertEqual(db.execute("SELECT quote FROM facts WHERE id='grouped'").fetchone()[0], changed['requirements'][0]['structured']['facts'][0]['evidence']['quote'])

    def test_manifest_and_projection_published_without_database_file(self):
        with tempfile.TemporaryDirectory() as directory:
            output = write_relational_projection(directory, self.data)
            root = Path(directory) / 'web' / 'data'
            manifest = json.loads((root / 'query-manifest.json').read_text())
            self.assertEqual(manifest['fingerprint'], output['fingerprint'])
            self.assertEqual(manifest['url'], 'query-projection.json')
            self.assertEqual(set(p.name for p in root.iterdir()), {'query-manifest.json', 'query-projection.json'})


class CurrentCatalogueRelationalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.canonical = load_catalogue()
        cls.payload = build_relational_projection(cls.canonical)
        cls.db = open_projection_database(cls.payload)

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def test_complete_measure_fact_and_source_identity(self):
        self.assertEqual({row[0] for row in self.db.execute('SELECT id FROM measures')}, {m['id'] for m in self.canonical['measures']})
        expected = {(r['id'], f['id']) for r in self.canonical['requirements'] if r.get('lifecycle', {}).get('status') != 'superseded' for f in r.get('structured', {}).get('facts', [])}
        self.assertEqual(set(self.db.execute('SELECT requirement_id,id FROM facts')), expected)
        self.assertEqual({row[0] for row in self.db.execute('SELECT id FROM sources')}, {a['id'] for a in self.canonical['annotations']})
        self.assertEqual(self.db.execute('PRAGMA foreign_key_check').fetchall(), [])
        self.assertEqual(self.db.execute('PRAGMA integrity_check').fetchone()[0], 'ok')

    def test_existing_fertilisation_filter_result_is_preserved(self):
        result = self.db.execute("""
            SELECT COUNT(DISTINCT mf.measure_id)
            FROM facts f JOIN measure_facts mf ON mf.requirement_id=f.requirement_id AND mf.fact_id=f.id
            JOIN fact_subjects s ON s.requirement_id=f.requirement_id AND s.fact_id=f.id
            WHERE f.indexable=1 AND mf.applicability IN ('applicable','conditional')
              AND mf.measure_id IN (SELECT id FROM measures WHERE region IN ('BY','NW'))
              AND f.modality='prohibition' AND s.action='fertilise'
        """).fetchone()[0]
        self.assertEqual(result, 204)

    def test_corrected_k33_and_g11_are_not_fertilisation_obligations(self):
        for fid in ['fact-ef8127e125288544', 'fact-adf7232480e2a784']:
            self.assertFalse(self.db.execute("SELECT 1 FROM fact_subjects s JOIN facts f ON f.requirement_id=s.requirement_id AND f.id=s.fact_id WHERE f.id=? AND s.action='fertilise' AND f.modality IN ('obligation','prohibition')", (fid,)).fetchall())

    def test_quantity_denominator_is_queryable_on_a33(self):
        rows = self.db.execute("""SELECT f.value_number, f.dimension, t.concept_id FROM facts f
            JOIN fact_terms t ON t.requirement_id=f.requirement_id AND t.fact_id=f.id
            JOIN measure_facts mf ON mf.requirement_id=f.requirement_id AND mf.fact_id=f.id
            WHERE mf.measure_id='by-2007-a33-2012' AND t.role='basis' AND t.concept_id='tree_row_spacing'""").fetchall()
        self.assertIn((70.0, 'width_ratio', 'tree_row_spacing'), rows)

    def test_every_canonical_assertion_retains_independent_review_and_context(self):
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM assertions').fetchone()[0], len(self.canonical['classification_assertions']['assertions']))
        for mid, contexts in self.canonical['classification_context_index']['by_measure'].items():
            actual = {aid: (origin, applicability) for aid, origin, applicability in self.db.execute('SELECT assertion_id,origin,applicability FROM measure_classes WHERE measure_id=?', (mid,))}
            self.assertEqual(actual, {aid: (value['origin'], value['applicability']) for aid, value in contexts.items()})

    def test_database_is_not_a_claim_of_complete_source_extraction(self):
        stats = self.payload['stats']
        index = self.canonical['fact_search_index']
        self.assertEqual(stats['facts'], len(index['facts']))
        self.assertEqual(stats['indexableFacts'], sum(f['indexable'] for f in index['facts']))
        self.assertEqual(stats['excludedFacts'], sum(not f['indexable'] for f in index['facts']))
        self.assertEqual(stats['coverage'], index['coverage'])
        self.assertGreater(stats['excludedFacts'], 0, 'Existing excluded interpretations remain visible.')
        self.assertGreater(stats['coverage']['requirements_without_facts'], 0)
        self.assertGreater(stats['coverage']['unresolved'], 0)

    def test_structured_source_provenance_survives_without_invention(self):
        for document in self.canonical['documents']:
            expected = document.get('provenance', {})
            actual = self.db.execute('SELECT publisher,original_title,edition,original_url,download_url,retrieved_at FROM documents WHERE id=?', (document['id'],)).fetchone()
            self.assertEqual(actual, tuple(expected.get(key) for key in ['publisher', 'original_title', 'edition', 'original_url', 'download_url', 'retrieved_at']))

    def test_taxonomy_semantic_relations_are_not_display_parent_edges(self):
        expected = {(scheme, relation['id'], relation['from'], relation['to'], relation['type'])
                    for scheme, model in self.canonical['taxonomies']['schemes'].items()
                    for relation in model.get('graph', {}).get('relations', [])}
        actual = set(self.db.execute('SELECT scheme,id,from_class_id,to_class_id,type FROM class_relations'))
        self.assertEqual(actual, expected)
        self.assertTrue(self.db.execute("SELECT 1 FROM class_relations WHERE type='component_of' LIMIT 1").fetchone())
        self.assertFalse(self.db.execute("SELECT 1 FROM class_relations WHERE type='component_of' AND hierarchy_eligible=1 LIMIT 1").fetchone())

    def test_all_active_measure_requirements_and_rules_are_represented(self):
        active = {r['id'] for r in self.canonical['requirements'] if r.get('lifecycle', {}).get('status') != 'superseded'}
        expected_links = {(m['id'], rid) for m in self.canonical['measures'] for rid in m.get('requirement_ids', []) if rid in active}
        self.assertEqual(set(self.db.execute('SELECT measure_id,requirement_id FROM measure_requirements')), expected_links)
        expected_rules = {(r['id'], rule['id'], rule['kind']) for r in self.canonical['requirements'] if r['id'] in active for rule in r.get('structured', {}).get('rules', [])}
        self.assertEqual(set(self.db.execute('SELECT requirement_id,id,kind FROM rules')), expected_rules)

    def test_dimension_labels_and_known_conditional_permission_are_preserved(self):
        self.assertEqual(next(d['label'] for d in self.payload['facets']['dimensions'] if d['id'] == 'date'), 'Datum')
        self.assertEqual(next(d['label'] for d in self.payload['facets']['dimensions'] if d['id'] == 'width_ratio'), 'Breitenverhältnis')
        self.assertTrue(self.db.execute("SELECT 1 FROM measure_facts WHERE fact_id='fact-df9db4bc6e80c2c9' AND conditional=1 AND applicability='conditional'").fetchone())

    def test_relation_status_labels_do_not_promote_editorial_inference(self):
        statuses = {row['id']: row['label'] for row in self.payload['facets']['relationStatuses']}
        self.assertEqual(statuses, {'documented': 'Belegt', 'inferred': 'Inhaltlich abgeleitet', 'unresolved': 'Offen'})

    def test_date_kind_fallback_and_crop_alias_match_existing_fact_search(self):
        for kind in ('date', 'duration'):
            expected = {(r['id'], f['id']) for r in self.canonical['requirements']
                        if r.get('lifecycle', {}).get('status') != 'superseded'
                        for f in r.get('structured', {}).get('facts', [])
                        if f.get('kind') == kind and f.get('dimension') is None}
            actual = set(self.db.execute("SELECT requirement_id,id FROM facts WHERE kind=? AND original_dimension IS NULL AND dimension=?", (kind, kind)))
            self.assertEqual(actual, expected)
        self.assertEqual(self.db.execute("SELECT dimension,original_dimension FROM facts WHERE id='fact-872c03be2ad15138'").fetchone(), ('crop_species_count', 'crop_count'))
        options = {d['id'] for d in self.payload['facets']['dimensions']}
        self.assertIn('crop_species_count', options)
        self.assertNotIn('crop_count', options)


if __name__ == '__main__':
    unittest.main()
