"""Illustrations must cover exact classes without changing their semantics."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from tools.build_catalog import canonical_paths
from tools.taxonomy_models import (SCOPE, SCHEMA_VERSION, ASSIGNMENTS_SCHEMA_VERSION,
                                   MAX_COMPONENTS, overview_panel_ids, project_taxonomy_models, public_https_url,
                                   taxonomy_models_schema, validate_model_assets,
                                   validate_taxonomy_models, validate_legacy_model_metadata)


def fixture():
    asset = {'id': 'wheat', 'title': 'Wheat', 'author': 'Creator',
             'source_url': 'https://example.org/wheat',
             'license': {'id': 'CC0-1.0', 'url': 'https://creativecommons.org/publicdomain/zero/1.0/',
                         'attribution': 'Wheat by Creator (CC0).'},
             'entry_path': 'assets/taxonomy-models/wheat/model.glb', 'animation_clip': None,
             'files': [{'path': 'assets/taxonomy-models/wheat/model.glb',
                        'download_url': 'https://example.org/model.glb', 'sha256': 'a'*64, 'bytes': 200}]}
    recipe = {'id': 'wheat', 'label': {'de': 'Weizen', 'en': 'Wheat'},
              'components': [{'asset_id': 'wheat'}]}
    table = {'schema_version': ASSIGNMENTS_SCHEMA_VERSION, 'scope': list(SCOPE), 'assets': [asset],
             'recipes': [recipe], 'assignments': [], 'overview_assignments': []}
    data = {'taxonomies': {'schemes': {}, 'model_illustrations': table}}
    for scheme in SCOPE:
        data['taxonomies']['schemes'][scheme] = {'nodes': [
            {'id': f'{scheme}:root', 'kind': 'root'}, {'id': f'{scheme}:example', 'kind': 'class'}]}
        table['assignments'].extend([
            {'class_id': f'{scheme}:root', 'recipe_id': None, 'kind': 'structural',
             'note': {'de': 'Gliederung, keine Sachklasse.', 'en': 'Structural node, not a class.'}},
            {'class_id': f'{scheme}:example', 'recipe_id': 'wheat', 'kind': 'representative',
             'note': {'de': 'Veranschaulicht einen Vertreter der Gruppe.',
                      'en': 'Illustrates one representative of the group.'}}])
    table['overview_assignments'] = [
        {'scheme': scheme, 'panel_id': panel, 'recipe_id': 'wheat',
         'note': {'de': 'Symbol für die Übersicht.', 'en': 'Symbol for the overview.'}}
        for scheme, panel in sorted(overview_panel_ids(data))]
    return data


def asset_table(table):
    """Asset provenance and presentation assignments have independent versions."""
    return {'schema_version': SCHEMA_VERSION, 'assets': table['assets']}


class TaxonomyModelMetadataTests(unittest.TestCase):
    def test_bundled_models_and_textures_match_their_manifest(self):
        root = Path(__file__).resolve().parents[1]
        table = json.loads((root/'data/taxonomy_model_assets.json').read_text(encoding='utf-8'))
        for asset in table['assets']:
            for item in asset['files']:
                with self.subTest(asset=asset['id'], file=item['path']):
                    payload = (root/'web'/item['path']).read_bytes()
                    self.assertEqual(len(payload), item['bytes'])
                    self.assertEqual(hashlib.sha256(payload).hexdigest(), item['sha256'])
                    if item['path'].endswith('.glb'):
                        self.assertEqual(payload[:4], b'glTF')

    def test_absent_optional_registry_and_valid_static_registry(self):
        self.assertEqual([], validate_taxonomy_models({}))
        data = fixture(); before = copy.deepcopy(data)
        self.assertEqual([], validate_taxonomy_models(data))
        self.assertEqual(before, data)

    def test_exact_coverage_excludes_csp_unknown_and_duplicate_class_ids(self):
        for mutation in ('missing', 'duplicate', 'csp', 'unknown'):
            data = fixture(); rows = data['taxonomies']['model_illustrations']['assignments']
            if mutation == 'missing': rows.pop()
            elif mutation == 'duplicate': rows.append(copy.deepcopy(rows[1]))
            elif mutation == 'csp': rows[1]['class_id'] = 'jrc-csp:ARAB'
            else: rows[1]['class_id'] = 'capri:invented'
            self.assertTrue(validate_taxonomy_models(data), mutation)

    def test_all_three_schemes_required_and_structural_nodes_are_not_classes(self):
        data = fixture(); table = data['taxonomies']['model_illustrations']
        table['scope'] = ['capri', 'jrc', 'jrc_csp']
        self.assertTrue(validate_taxonomy_models(data))
        data = fixture(); rows = data['taxonomies']['model_illustrations']['assignments']
        rows[0].update(kind='illustration', recipe_id='wheat')
        self.assertTrue(validate_taxonomy_models(data))
        data = fixture(); rows = data['taxonomies']['model_illustrations']['assignments']
        rows[1].update(kind='structural', recipe_id=None)
        self.assertTrue(validate_taxonomy_models(data))

    def test_negative_decision_needs_reason_but_no_invented_recipe(self):
        data = fixture(); row = data['taxonomies']['model_illustrations']['assignments'][1]
        row.update(kind='unavailable', recipe_id=None)
        self.assertEqual([], validate_taxonomy_models(data))
        row['note']['de'] = ' '
        self.assertTrue(validate_taxonomy_models(data))

    def test_recipe_and_asset_references_must_exist(self):
        data = fixture(); table = data['taxonomies']['model_illustrations']
        table['recipes'][0]['components'][0]['asset_id'] = 'invented'
        self.assertTrue(validate_taxonomy_models(data))
        data = fixture(); data['taxonomies']['model_illustrations']['assignments'][1]['recipe_id'] = 'invented'
        self.assertTrue(validate_taxonomy_models(data))

    def test_components_and_transforms_are_bounded_and_finite(self):
        mutations = [
            {'asset_id': 'wheat', 'primitive': 'plot'}, {'primitive': 'unknown'},
            {'asset_id': 'wheat', 'position': [float('nan'), 0, 0]},
            {'asset_id': 'wheat', 'rotation': [0, float('inf'), 0]},
            {'asset_id': 'wheat', 'scale': 0}, {'asset_id': 'wheat', 'scale': [-1, 1, 1]},
            {'asset_id': 'wheat', 'material': {'opacity': 2}},
            {'asset_id': 'wheat', 'material': {'color': 'red'}},
            {'asset_id': 'wheat', 'clone_original_material': False},
        ]
        for component in mutations:
            data = fixture(); data['taxonomies']['model_illustrations']['recipes'][0]['components'] = [component]
            self.assertTrue(validate_taxonomy_models(data), component)
        data = fixture(); data['taxonomies']['model_illustrations']['recipes'][0]['components'] *= MAX_COMPONENTS + 1
        self.assertTrue(validate_taxonomy_models(data))

    def test_one_stationary_ground_asset_and_explicit_rising_models(self):
        data = fixture(); recipe = data['taxonomies']['model_illustrations']['recipes'][0]
        recipe['components'] = [{'asset_id': 'wheat', 'placement': 'ground'},
                                {'asset_id': 'wheat', 'motion': 'rise', 'material': {'opacity': 0.35}}]
        recipe['legend'] = {'de': 'Ein Symbol steht für ein Jahr.', 'en': 'One symbol stands for one year.'}
        self.assertEqual([], validate_taxonomy_models(data))
        for invalid in ([{'asset_id': 'wheat', 'placement': 'ground'}] * 2,
                        [{'primitive': 'plot', 'placement': 'ground'}],
                        [{'asset_id': 'wheat', 'placement': 'ground', 'motion': 'rise'}],
                        [{'asset_id': 'wheat', 'motion': 'bounce'}],
                        [{'primitive': 'clock', 'motion': 'rise'}]):
            changed = copy.deepcopy(data)
            changed['taxonomies']['model_illustrations']['recipes'][0]['components'] = invalid
            self.assertTrue(validate_taxonomy_models(changed), invalid)

    def test_sixteen_components_allow_full_weight_range_without_unbounded_clones(self):
        data = fixture(); recipe = data['taxonomies']['model_illustrations']['recipes'][0]
        recipe['components'] = [{'primitive': 'weight'}] * MAX_COMPONENTS
        self.assertEqual([], validate_taxonomy_models(data))
        recipe['components'].append({'primitive': 'weight'})
        self.assertTrue(validate_taxonomy_models(data))

    def test_surface_placement_supports_several_assets_and_symbols_without_multiple_grounds(self):
        data = fixture(); recipe = data['taxonomies']['model_illustrations']['recipes'][0]
        recipe['components'] = [{'asset_id': 'wheat', 'placement': 'ground'},
                                {'asset_id': 'wheat', 'placement': 'surface', 'position': [0, 0, 0]},
                                {'primitive': 'weight', 'placement': 'surface', 'position': [0.3, 0, 0.4]},
                                {'primitive': 'clock', 'placement': 'surface', 'position': [-0.3, 0.1, 0.4]}]
        self.assertEqual([], validate_taxonomy_models(data))
        for invalid in ({'asset_id': 'wheat', 'placement': 'surface', 'motion': 'rise'},
                        {'primitive': 'weight', 'placement': 'surface', 'position': [0, -0.1, 0]},
                        {'asset_id': 'wheat', 'placement': 'floating'}):
            changed = copy.deepcopy(data)
            changed['taxonomies']['model_illustrations']['recipes'][0]['components'][1] = invalid
            self.assertTrue(validate_taxonomy_models(changed), invalid)

    def test_overview_panels_are_complete_unique_and_separate_from_class_decisions(self):
        for mutation in ('missing', 'duplicate', 'unknown', 'wrong_scheme', 'csp', 'recipe'):
            data = fixture(); table = data['taxonomies']['model_illustrations']
            rows = table['overview_assignments']
            if mutation == 'missing': rows.pop()
            elif mutation == 'duplicate': rows.append(copy.deepcopy(rows[0]))
            elif mutation == 'unknown': rows[0]['panel_id'] = 'capri:example'
            elif mutation == 'wrong_scheme': rows[0]['scheme'] = 'jrc'
            elif mutation == 'csp': rows[0]['scheme'] = 'jrc_csp'
            else: rows[0]['recipe_id'] = 'missing'
            self.assertTrue(validate_taxonomy_models(data), mutation)
        data = fixture(); before = copy.deepcopy(data['taxonomies']['schemes'])
        self.assertEqual([], validate_taxonomy_models(data))
        self.assertEqual(before, data['taxonomies']['schemes'])

    def test_new_jrc_sections_require_their_own_overview_without_inventing_a_class(self):
        data = fixture(); table = data['taxonomies']['model_illustrations']
        data['taxonomies']['schemes']['jrc']['nodes'].append({'id': 'jrc:section', 'kind': 'section'})
        table['assignments'].append({'class_id': 'jrc:section', 'recipe_id': None, 'kind': 'structural',
                                     'note': {'de': 'Abschnitt.', 'en': 'Section.'}})
        self.assertTrue(any('missing overview' in error for error in validate_taxonomy_models(data)))
        table['overview_assignments'].append({'scheme': 'jrc', 'panel_id': 'jrc:section', 'recipe_id': 'wheat',
                                              'note': {'de': 'Überblick.', 'en': 'Overview.'}})
        self.assertEqual([], validate_taxonomy_models(data))

    def test_legacy_without_reproducible_url_allowed_but_new_downloads_require_one(self):
        data = fixture(); table = data['taxonomies']['model_illustrations']; asset = table['assets'][0]
        asset['files'][0].pop('download_url')
        self.assertTrue(validate_model_assets(asset_table(table)))
        asset['legacy'] = True
        asset['entry_path'] = asset['files'][0]['path'] = 'assets/animals/gobkit/wheat.glb'
        self.assertEqual([], validate_model_assets(asset_table(table)))

    def test_paths_hashes_license_and_provenance_are_checked(self):
        for field, value in [('path', '../model.glb'), ('path', 'assets/taxonomy-models/other/model.glb'),
                             ('path', 'assets/taxonomy-models/wheat/../model.glb'),
                             ('path', 'assets/taxonomy-models/wheat/%2e%2e/model.glb'),
                             ('sha256', 'a'*63), ('bytes', True), ('download_url', 'http://example.org/a.glb')]:
            data = fixture(); table = data['taxonomies']['model_illustrations']
            table['assets'][0]['files'][0][field] = value
            self.assertTrue(validate_model_assets(asset_table(table)), (field, value))
        data = fixture(); table = data['taxonomies']['model_illustrations']
        table['assets'][0]['license']['id'] = 'free'
        self.assertTrue(validate_model_assets(asset_table(table)))
        table['assets'][0]['license']['id'] = 'CC-BY-4.0'; table['assets'][0]['license']['attribution'] = ''
        self.assertTrue(validate_model_assets(asset_table(table)))

    def test_archive_manifest_requires_public_provider_exact_identity_and_safe_member(self):
        table = fixture()['taxonomies']['model_illustrations']; file = table['assets'][0]['files'][0]
        file.pop('download_url')
        file['archive'] = {'provider': 'itch-zip', 'page_url': 'https://creator.itch.io/free-pack',
                           'upload_id': 123, 'member': 'pack/model.glb', 'sha256': 'f'*64, 'bytes': 500}
        self.assertEqual([], validate_model_assets(asset_table(table)))
        for field, value in [('member', '../escape.glb'), ('page_url', 'https://example.org/fake-itch'),
                             ('provider', 'unreviewed-zip'), ('upload_id', False), ('sha256', 'hash-missing')]:
            changed = copy.deepcopy(table)
            changed['assets'][0]['files'][0]['archive'][field] = value
            self.assertTrue(validate_model_assets(asset_table(changed)), (field, value))
        file['download_url'] = 'https://example.org/direct.glb'
        self.assertTrue(validate_model_assets(asset_table(table)), 'Archive and direct URL cannot both control the same file')

    def test_public_urls_reject_credentials_private_hosts_and_controls(self):
        for url in ['http://example.org/model.glb', 'https://localhost/a', 'https://127.0.0.1/a',
                    'https://[::1]/a', 'https://u:p@example.org/a', 'https://example.org:8123/a',
                    'https://example.org/a\nHeader:value', 'file:///tmp/a', 'https://example.org/a#hash']:
            self.assertFalse(public_https_url(url), url)
        self.assertTrue(public_https_url('https://cdn.poly.pizza/models/model.glb'))

    def test_projection_uses_current_tables_without_changing_taxonomy_source(self):
        data = fixture(); tables = data['taxonomies'].pop('model_illustrations')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); (root/'data').mkdir()
            source = root/'data/taxonomies.json'; source.write_text(json.dumps(data['taxonomies']))
            before = source.read_bytes()
            assets = asset_table(tables)
            assignments = {key: value for key, value in tables.items() if key != 'assets'}
            (root/'data/taxonomy_model_assets.json').write_text(json.dumps(assets))
            with self.assertRaisesRegex(ValueError, 'supplied together'):
                project_taxonomy_models(data, root)
            (root/'data/taxonomy_model_assignments.json').write_text(json.dumps(assignments))
            project_taxonomy_models(data, root)
            self.assertEqual(tables, data['taxonomies']['model_illustrations'])
            self.assertEqual(before, source.read_bytes())
            self.assertEqual([], validate_taxonomy_models(data))
            paths = {path.relative_to(root).as_posix() for path in canonical_paths(root)}
            self.assertIn('data/taxonomy_model_assets.json', paths)
            self.assertIn('data/taxonomy_model_assignments.json', paths)
            self.assertFalse((root/'web').exists(), 'No binary asset is required for metadata projection')

    def test_published_schema_describes_same_contract(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest('Optional jsonschema package is not installed')
        schema = taxonomy_models_schema()
        jsonschema.Draft202012Validator.check_schema(schema)
        table = fixture()['taxonomies']['model_illustrations']
        jsonschema.validate(table, schema)
        recipe = table['recipes'][0]
        recipe['components'] = [{'asset_id': 'wheat', 'placement': 'ground'},
                                {'asset_id': 'wheat', 'placement': 'surface'},
                                {'primitive': 'weight', 'placement': 'surface'}]
        jsonschema.validate(table, schema)
        for invalid in ({'asset_id': 'wheat', 'placement': 'ground'},
                        {'primitive': 'weight', 'placement': 'surface', 'position': [0, -0.1, 0]},
                        {'asset_id': 'wheat', 'placement': 'surface', 'motion': 'rise'}):
            changed = copy.deepcopy(table)
            changed['recipes'][0]['components'][1] = invalid
            with self.assertRaises(jsonschema.ValidationError):
                jsonschema.validate(changed, schema)
        table['recipes'][0]['components'][0]['scale'] = -1
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(table, schema)

    def test_legacy_metadata_exactly_matches_original_manifests_without_binary_files(self):
        root = Path(__file__).resolve().parents[1]
        table = json.loads((root/'data/taxonomy_model_assets.json').read_text(encoding='utf-8'))
        data = {'taxonomies': {'model_illustrations': table}}
        self.assertEqual([], validate_legacy_model_metadata(data, root))
        for field in ('path', 'sha256', 'bytes', 'animation_clip'):
            changed = copy.deepcopy(data)
            legacy = next(row for row in changed['taxonomies']['model_illustrations']['assets'] if row.get('legacy'))
            if field == 'animation_clip': legacy[field] = 'invented-clip'
            else: legacy['files'][0][field] = 'wrong' if field != 'bytes' else 1
            self.assertTrue(validate_legacy_model_metadata(changed, root), field)
        changed = copy.deepcopy(data)
        changed['taxonomies']['model_illustrations']['assets'] = [
            row for row in table['assets'] if not row.get('legacy')]
        self.assertTrue(validate_legacy_model_metadata(changed, root), 'Original models must not silently disappear')


if __name__ == '__main__':
    unittest.main()
