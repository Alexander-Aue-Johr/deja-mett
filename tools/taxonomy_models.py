"""Display-only 3D illustrations, independent of classification assertions.

Canonical assets and assignments remain small JSON tables. The catalogue stores
their validated join; optional binary files are checked by the download command,
not by a normal catalogue build.
"""
import json
import math
import re
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse
import ipaddress

SCHEMA_VERSION = '1.0'  # Asset provenance contract; unchanged.
ASSIGNMENTS_SCHEMA_VERSION = '1.1'
MAX_COMPONENTS = 16
SCOPE = ('capri', 'jrc', 'eurostat_animals')
CAPRI_OVERVIEW_PANELS = ('landuse', 'activities', 'animals', 'products', 'inputs', 'statistics')
ANIMAL_OVERVIEW_PANELS = ('grazing', 'bovine', 'sheep_goat', 'equidae', 'swine', 'poultry', 'other')
PRIMITIVES = ('plot', 'water', 'tank', 'cross', 'ring', 'arrow', 'cycle',
              'clock', 'limit', 'document', 'chart', 'coins', 'shield',
              'thermometer', 'fence', 'soil', 'seed', 'leaf', 'sun', 'snow',
              'droplet', 'barn', 'magnifier', 'gear', 'flame', 'wall', 'rocks',
              'terraces', 'wind-turbine', 'solar-panel', 'beehive', 'check',
              'mushroom', 'granules', 'bottle', 'weight', 'map')
LICENSES = ('CC0-1.0', 'CC-BY-3.0', 'CC-BY-4.0')
KINDS = ('illustration', 'representative', 'symbolic', 'unavailable', 'structural')
ID_PATTERN = r'^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$'
FILE_SUFFIXES = ('.glb', '.gltf', '.bin', '.png', '.jpg', '.jpeg')


def public_https_url(value):
    """Require public HTTPS provenance/download URLs, without credentials."""
    if not isinstance(value, str) or any(ord(c) < 33 for c in value):
        return False
    try:
        url = urlparse(value)
        host = url.hostname
        if (url.scheme != 'https' or not host or url.username or url.password
                or url.fragment or url.port not in (None, 443)):
            return False
        if host.lower() == 'localhost' or host.lower().endswith(('.localhost', '.local')):
            return False
        try:
            return ipaddress.ip_address(host).is_global
        except ValueError:
            return '.' in host and bool(re.fullmatch(r'[A-Za-z0-9.-]+', host))
    except ValueError:
        return False


def safe_asset_path(value, asset_id=None, legacy=False):
    if not isinstance(value, str) or not value or '\\' in value or '%' in value:
        return False
    path = PurePosixPath(value)
    if (path.is_absolute() or path.as_posix() != value
            or any(p in ('.', '..') or not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_. -]*', p)
                   for p in path.parts)
            or path.suffix not in FILE_SUFFIXES):
        return False
    prefix = ('assets', 'animals') if legacy else ('assets', 'taxonomy-models', asset_id)
    return path.parts[:len(prefix)] == prefix and len(path.parts) > len(prefix)


def safe_archive_member(value):
    if not isinstance(value, str) or not value or '\\' in value or '%' in value:
        return False
    path = PurePosixPath(value)
    return (not path.is_absolute() and path.as_posix() == value
            and all(p not in ('.', '..') for p in path.parts))


def _schemas():
    text = {'type': 'string', 'minLength': 1}
    identity = {'type': 'string', 'pattern': ID_PATTERN}
    bilingual = {'type': 'object', 'additionalProperties': False,
                 'required': ['de', 'en'], 'properties': {'de': text, 'en': text}}
    https = {'type': 'string', 'pattern': r'^https://[^/]+(?:/|$)'}
    archive = {'type': 'object', 'additionalProperties': False,
               'required': ['provider', 'page_url', 'upload_id', 'member', 'sha256', 'bytes'],
               'properties': {'provider': {'const': 'itch-zip'}, 'page_url': https,
                              'upload_id': {'type': 'integer', 'minimum': 1}, 'member': text,
                              'sha256': {'type': 'string', 'pattern': r'^[a-f0-9]{64}$'},
                              'bytes': {'type': 'integer', 'minimum': 1}}}
    file = {'type': 'object', 'additionalProperties': False,
            'required': ['path', 'sha256', 'bytes'], 'properties': {
                'path': {'type': 'string', 'pattern': r'^assets/(?:taxonomy-models|animals)/.+\.(?:glb|gltf|bin|png|jpe?g)$'},
                'download_url': https, 'archive': archive,
                'sha256': {'type': 'string', 'pattern': r'^[a-f0-9]{64}$'},
                'bytes': {'type': 'integer', 'minimum': 1}},
            'not': {'required': ['download_url', 'archive']}}
    asset = {'type': 'object', 'additionalProperties': False,
             'required': ['id', 'title', 'author', 'source_url', 'license',
                          'entry_path', 'files', 'animation_clip'], 'properties': {
                 'id': identity, 'title': text, 'author': text, 'source_url': https,
                 'license': {'type': 'object', 'additionalProperties': False,
                             'required': ['id', 'url', 'attribution'], 'properties': {
                                 'id': {'enum': list(LICENSES)}, 'url': https, 'attribution': text}},
                 'entry_path': file['properties']['path'],
                 'files': {'type': 'array', 'minItems': 1, 'items': file},
                 'animation_clip': {'type': ['string', 'null'], 'minLength': 1},
                 'legacy': {'type': 'boolean'}, 'notes': text},
             'allOf': [{'if': {'not': {'required': ['legacy'], 'properties': {'legacy': {'const': True}}}},
                        'then': {'properties': {'files': {'items': {'anyOf': [
                            {'required': ['download_url']}, {'required': ['archive']}]}}}}}]}
    number = {'type': 'number', 'minimum': -10, 'maximum': 10}
    vector = {'type': 'array', 'minItems': 3, 'maxItems': 3, 'items': number}
    scale = {'type': 'number', 'minimum': 0.0001, 'maximum': 10}
    component = {'type': 'object', 'additionalProperties': False,
                 'oneOf': [{'required': ['asset_id'], 'not': {'required': ['primitive']}},
                           {'required': ['primitive'], 'not': {'required': ['asset_id']}}],
                 'properties': {
                     'asset_id': identity, 'primitive': {'enum': list(PRIMITIVES)},
                     'position': vector,
                     'rotation': {**vector, 'items': {'type': 'number', 'minimum': -2*math.pi, 'maximum': 2*math.pi}},
                     'scale': {'oneOf': [scale, {**vector, 'items': scale}]},
                     'placement': {'enum': ['ground', 'surface']},
                     'motion': {'const': 'rise'},
                     'material': {'type': 'object', 'additionalProperties': False,
                                  'properties': {'color': {'type': 'string', 'pattern': r'^#[a-fA-F0-9]{6}$'},
                                                 **{k: {'type': 'number', 'minimum': 0, 'maximum': 1}
                                                    for k in ('roughness', 'metalness', 'opacity')}}}},
                 'allOf': [
                     {'if': {'required': ['placement']},
                      'then': {'not': {'required': ['motion']}}},
                     {'if': {'required': ['placement'], 'properties': {'placement': {'const': 'ground'}}},
                      'then': {'required': ['asset_id']}},
                     {'if': {'required': ['placement'], 'properties': {'placement': {'const': 'surface'}}},
                      'then': {'properties': {'position': {'prefixItems': [{}, {'minimum': 0}, {}]}}}},
                     {'if': {'required': ['motion']}, 'then': {'required': ['asset_id']}}]}
    recipe = {'type': 'object', 'additionalProperties': False,
              'required': ['id', 'label', 'components'], 'properties': {
                  'id': identity, 'label': bilingual, 'note': bilingual, 'legend': bilingual,
                  'components': {'type': 'array', 'minItems': 1, 'maxItems': MAX_COMPONENTS,
                                 'items': component,
                                 'contains': {'required': ['placement'], 'properties': {'placement': {'const': 'ground'}}},
                                 'minContains': 0, 'maxContains': 1}}}
    assignment = {'type': 'object', 'additionalProperties': False,
                  'required': ['class_id', 'recipe_id', 'kind', 'note'], 'properties': {
                      'class_id': text, 'recipe_id': {'type': ['string', 'null'], 'pattern': ID_PATTERN},
                      'kind': {'enum': list(KINDS)}, 'note': bilingual},
                  'allOf': [{'if': {'properties': {'kind': {'enum': ['unavailable', 'structural']}}},
                             'then': {'properties': {'recipe_id': {'type': 'null'}}},
                             'else': {'properties': {'recipe_id': identity}}}]}
    return asset, recipe, assignment


def taxonomy_model_assets_schema():
    return {'type': 'object', 'additionalProperties': False,
            'required': ['schema_version', 'assets'], 'properties': {
                'schema_version': {'const': SCHEMA_VERSION},
                'assets': {'type': 'array', 'items': _schemas()[0]}}}


def taxonomy_model_assignments_schema():
    _, recipe, assignment = _schemas()
    bilingual = recipe['properties']['label']
    overview = {'type': 'object', 'additionalProperties': False,
                'required': ['scheme', 'panel_id', 'recipe_id', 'note'],
                'properties': {'scheme': {'enum': list(SCOPE)},
                               'panel_id': {'type': 'string', 'minLength': 1},
                               'recipe_id': {'type': 'string', 'pattern': ID_PATTERN},
                               'note': bilingual}}
    return {'type': 'object', 'additionalProperties': False,
            'required': ['schema_version', 'scope', 'recipes', 'assignments', 'overview_assignments'], 'properties': {
                'schema_version': {'const': ASSIGNMENTS_SCHEMA_VERSION},
                'scope': {'type': 'array', 'uniqueItems': True, 'minItems': 3, 'maxItems': 3,
                          'items': {'enum': list(SCOPE)}},
                'recipes': {'type': 'array', 'items': recipe},
                'assignments': {'type': 'array', 'items': assignment},
                'overview_assignments': {'type': 'array', 'items': overview}}}


def taxonomy_models_schema():
    assets = taxonomy_model_assets_schema()
    assignments = taxonomy_model_assignments_schema()
    return {**assignments, 'required': assignments['required'] + ['assets'],
            'properties': {**assignments['properties'], 'assets': assets['properties']['assets']}}


def project_taxonomy_models(data, root):
    """Read the two canonical tables once; never rewrite original taxonomies."""
    paths = [Path(root)/'data'/name for name in ('taxonomy_model_assets.json', 'taxonomy_model_assignments.json')]
    if not any(path.exists() for path in paths):
        return
    if not all(path.exists() for path in paths):
        raise ValueError('taxonomy_models: assets and assignments must be supplied together')
    tables = [json.loads(path.read_text(encoding='utf-8')) for path in paths]
    assets, assignments = tables
    if not isinstance(assets, dict) or set(assets) != {'schema_version', 'assets'}:
        raise ValueError('taxonomy_models: invalid canonical asset table')
    if not isinstance(assignments, dict) or set(assignments) != {'schema_version', 'scope', 'recipes', 'assignments', 'overview_assignments'}:
        raise ValueError('taxonomy_models: invalid canonical assignment table')
    if assets.get('schema_version') != SCHEMA_VERSION or assignments.get('schema_version') != ASSIGNMENTS_SCHEMA_VERSION:
        raise ValueError('taxonomy_models: unsupported table version')
    if not isinstance(data.get('taxonomies'), dict):
        raise ValueError('taxonomy_models: taxonomy registry is required')
    data['taxonomies']['model_illustrations'] = {**assignments, 'assets': assets['assets']}


def validate_model_assets(table):
    """Validate metadata without requiring optional local binary assets."""
    errors = []
    def check(ok, message):
        if not ok:
            errors.append('taxonomy_models: ' + message)
    if not isinstance(table, dict):
        return ['taxonomy_models: asset table must be an object']
    check(table.get('schema_version') == SCHEMA_VERSION, 'unsupported version')
    assets = table.get('assets')
    if not isinstance(assets, list):
        return errors + ['taxonomy_models: assets must be an array']
    ids, paths, archives = set(), set(), {}
    required = {'id', 'title', 'author', 'source_url', 'license', 'entry_path', 'files', 'animation_clip'}
    for asset in assets:
        if not isinstance(asset, dict):
            check(False, 'asset must be an object'); continue
        aid = asset.get('id')
        valid_id = isinstance(aid, str) and bool(re.fullmatch(ID_PATTERN, aid))
        check(valid_id and aid not in ids, f'invalid or duplicate asset ID {aid!r}')
        if valid_id:
            ids.add(aid)
        check(required <= set(asset) <= required | {'legacy', 'notes'}, f'{aid}: unknown or missing asset field')
        for key in ('title', 'author'):
            check(isinstance(asset.get(key), str) and bool(asset[key].strip()), f'{aid}: missing {key}')
        if 'notes' in asset:
            check(isinstance(asset['notes'], str) and bool(asset['notes'].strip()), f'{aid}: empty notes')
        check(public_https_url(asset.get('source_url')), f'{aid}: public HTTPS source_url required')
        check(type(asset.get('legacy', False)) is bool, f'{aid}: legacy must be boolean')
        legacy = asset.get('legacy') is True
        animation = asset.get('animation_clip')
        check(animation is None or isinstance(animation, str) and bool(animation.strip()), f'{aid}: invalid animation_clip')
        license = asset.get('license')
        if not isinstance(license, dict):
            check(False, f'{aid}: license metadata required')
        else:
            check(set(license) == {'id', 'url', 'attribution'}, f'{aid}: incomplete license metadata')
            check(license.get('id') in LICENSES, f'{aid}: unsupported license ID')
            check(public_https_url(license.get('url')), f'{aid}: public license URL required')
            check(isinstance(license.get('attribution'), str) and bool(license['attribution'].strip()), f'{aid}: attribution required')
        files = asset.get('files')
        if not isinstance(files, list) or not files:
            check(False, f'{aid}: files must be a nonempty array'); continue
        own_paths = set()
        for file in files:
            if not isinstance(file, dict):
                check(False, f'{aid}: invalid file'); continue
            check({'path', 'sha256', 'bytes'} <= set(file) <= {'path', 'sha256', 'bytes', 'download_url', 'archive'}, f'{aid}: unknown or missing file field')
            path = file.get('path')
            valid_path = safe_asset_path(path, aid, legacy)
            check(valid_path, f'{aid}: unsafe or unsupported path {path!r}')
            if isinstance(path, str):
                check(path not in paths, f'{aid}: duplicate resource path {path!r}')
                own_paths.add(path); paths.add(path)
            check(type(file.get('bytes')) is int and file['bytes'] > 0, f'{aid}: positive file byte count required')
            check(isinstance(file.get('sha256'), str) and bool(re.fullmatch(r'[a-f0-9]{64}', file['sha256'])), f'{aid}: SHA-256 required')
            check(not ('download_url' in file and 'archive' in file), f'{aid}: select a direct URL or an archive, not both')
            if 'download_url' in file:
                check(public_https_url(file['download_url']), f'{aid}: public HTTPS download_url required')
            elif 'archive' not in file:
                check(legacy, f'{aid}: public HTTPS download_url or archive required')
            if 'archive' in file:
                archive = file['archive']
                if not isinstance(archive, dict):
                    check(False, f'{aid}: invalid archive metadata'); continue
                check(set(archive) == {'provider', 'page_url', 'upload_id', 'member', 'sha256', 'bytes'}, f'{aid}: incomplete archive metadata')
                check(archive.get('provider') == 'itch-zip', f'{aid}: unsupported archive provider')
                page = archive.get('page_url')
                public = public_https_url(page)
                check(public and urlparse(page).hostname.endswith('.itch.io'), f'{aid}: public itch.io project page required')
                check(type(archive.get('upload_id')) is int and archive['upload_id'] > 0, f'{aid}: positive itch upload ID required')
                check(safe_archive_member(archive.get('member')), f'{aid}: unsafe archive member')
                check(isinstance(archive.get('sha256'), str) and bool(re.fullmatch(r'[a-f0-9]{64}', archive['sha256'])), f'{aid}: archive SHA-256 required')
                check(type(archive.get('bytes')) is int and archive['bytes'] > 0, f'{aid}: archive byte count required')
                if public and type(archive.get('upload_id')) is int:
                    key = (page, archive['upload_id'])
                    digest = (archive.get('sha256'), archive.get('bytes'))
                    check(key not in archives or archives[key] == digest, f'{aid}: conflicting archive identity')
                    archives[key] = digest
        entry = asset.get('entry_path')
        check(isinstance(entry, str) and entry in own_paths and PurePosixPath(entry).suffix.lower() in ('.glb', '.gltf'), f'{aid}: entry_path must name a declared GLB/glTF file')
    return errors


def overview_panel_ids(data):
    """Presentation panels only: these IDs never create taxonomy parents."""
    schemes = data.get('taxonomies', {}).get('schemes', {})
    result = set()
    if schemes.get('capri', {}).get('nodes'):
        result.update(('capri', 'capri:view:' + key) for key in CAPRI_OVERVIEW_PANELS)
    if schemes.get('eurostat_animals', {}).get('nodes'):
        result.update(('eurostat_animals', 'eurostat:animals:view:' + key) for key in ANIMAL_OVERVIEW_PANELS)
    result.update(('jrc', node['id']) for node in schemes.get('jrc', {}).get('nodes', [])
                  if node.get('kind') == 'section' and isinstance(node.get('id'), str))
    return result


def validate_taxonomy_models(data):
    registry = data.get('taxonomies', {}).get('model_illustrations')
    if registry is None:
        return []
    if not isinstance(registry, dict):
        return ['taxonomy_models: registry must be an object']
    # The compiled assignment registry has its own version. Asset provenance
    # retains its unchanged 1.0 contract rather than inheriting that version.
    errors = validate_model_assets({'schema_version': SCHEMA_VERSION, 'assets': registry.get('assets')})
    def check(ok, message):
        if not ok:
            errors.append('taxonomy_models: ' + message)
    def bilingual(value):
        return isinstance(value, dict) and set(value) == {'de', 'en'} and all(isinstance(v, str) and v.strip() for v in value.values())
    def finite(value, low, high):
        return type(value) in (int, float) and math.isfinite(value) and low <= value <= high
    def vector(value, low, high):
        return isinstance(value, list) and len(value) == 3 and all(finite(v, low, high) for v in value)
    check(registry.get('schema_version') == ASSIGNMENTS_SCHEMA_VERSION, 'unsupported assignment version')
    check(set(registry) == {'schema_version', 'scope', 'assets', 'recipes', 'assignments', 'overview_assignments'}, 'unknown or missing registry field')
    scope = registry.get('scope')
    check(isinstance(scope, list) and len(scope) == 3 and all(isinstance(v, str) for v in scope) and set(scope) == set(SCOPE), 'scope must cover exactly CAPRI, JRC and Eurostat animals')
    assets = registry.get('assets', [])
    asset_ids = {a['id'] for a in assets if isinstance(a, dict) and isinstance(a.get('id'), str)} if isinstance(assets, list) else set()
    recipes = registry.get('recipes')
    if not isinstance(recipes, list):
        return errors + ['taxonomy_models: recipes must be an array']
    recipe_ids = set()
    for recipe in recipes:
        if not isinstance(recipe, dict):
            check(False, 'recipe must be an object'); continue
        rid = recipe.get('id')
        valid_id = isinstance(rid, str) and bool(re.fullmatch(ID_PATTERN, rid))
        check(valid_id and rid not in recipe_ids, f'invalid or duplicate recipe ID {rid!r}')
        if valid_id:
            recipe_ids.add(rid)
        check({'id', 'label', 'components'} <= set(recipe) <= {'id', 'label', 'components', 'note', 'legend'}, f'{rid}: unknown or missing recipe field')
        check(bilingual(recipe.get('label')), f'{rid}: German and English label required')
        check('note' not in recipe or bilingual(recipe['note']), f'{rid}: invalid bilingual note')
        check('legend' not in recipe or bilingual(recipe['legend']), f'{rid}: invalid bilingual legend')
        components = recipe.get('components')
        if not isinstance(components, list) or not 1 <= len(components) <= MAX_COMPONENTS:
            check(False, f'{rid}: one to {MAX_COMPONENTS} components required'); continue
        check(sum(isinstance(c, dict) and c.get('placement') == 'ground' for c in components) <= 1,
              f'{rid}: at most one ground component is allowed')
        for component in components:
            if not isinstance(component, dict):
                check(False, f'{rid}: invalid component'); continue
            check(set(component) <= {'asset_id', 'primitive', 'position', 'rotation', 'scale', 'material', 'placement', 'motion'}, f'{rid}: unknown component field')
            check(('asset_id' in component) != ('primitive' in component), f'{rid}: exactly one asset or primitive required')
            if 'asset_id' in component:
                check(isinstance(component['asset_id'], str) and component['asset_id'] in asset_ids, f'{rid}: unknown component asset')
            if 'primitive' in component:
                check(component['primitive'] in PRIMITIVES, f'{rid}: unknown primitive')
            if 'placement' in component:
                check(component['placement'] in ('ground', 'surface') and 'motion' not in component,
                      f'{rid}: unsupported placement or moving surface component')
                if component['placement'] == 'ground':
                    check('asset_id' in component, f'{rid}: ground must be a stationary asset')
                elif component['placement'] == 'surface' and 'position' in component:
                    position = component['position']
                    check(vector(position, -10, 10) and position[1] >= 0,
                          f'{rid}: surface clearance must be non-negative')
            if 'motion' in component:
                check(component['motion'] == 'rise' and 'asset_id' in component,
                      f'{rid}: unsupported asset motion')
            for field, low, high in (('position', -10, 10), ('rotation', -2*math.pi, 2*math.pi)):
                check(field not in component or vector(component[field], low, high), f'{rid}: invalid {field}')
            if 'scale' in component:
                scale = component['scale']
                check(finite(scale, 0.0001, 10) or vector(scale, 0.0001, 10), f'{rid}: scale must be finite and positive')
            if 'material' in component:
                material = component['material']
                if not isinstance(material, dict):
                    check(False, f'{rid}: invalid material'); continue
                check(set(material) <= {'color', 'roughness', 'metalness', 'opacity'}, f'{rid}: unknown material field')
                for key, value in material.items():
                    check(isinstance(value, str) and bool(re.fullmatch(r'#[a-fA-F0-9]{6}', value)) if key == 'color' else finite(value, 0, 1), f'{rid}: invalid material {key}')
    nodes = {node['id']: node for scheme in SCOPE
             for node in data.get('taxonomies', {}).get('schemes', {}).get(scheme, {}).get('nodes', [])}
    assignments = registry.get('assignments')
    if not isinstance(assignments, list):
        return errors + ['taxonomy_models: assignments must be an array']
    seen = set()
    for assignment in assignments:
        if not isinstance(assignment, dict):
            check(False, 'assignment must be an object'); continue
        cid = assignment.get('class_id')
        valid = isinstance(cid, str) and cid in nodes
        check(valid and cid not in seen, f'unknown, excluded or duplicate class {cid!r}')
        if isinstance(cid, str):
            seen.add(cid)
        check(set(assignment) == {'class_id', 'recipe_id', 'kind', 'note'}, f'{cid}: unknown or missing assignment field')
        kind, rid = assignment.get('kind'), assignment.get('recipe_id')
        check(kind in KINDS, f'{cid}: invalid illustration kind')
        check(bilingual(assignment.get('note')), f'{cid}: individual German and English explanation required')
        if kind in ('unavailable', 'structural'):
            check(rid is None, f'{cid}: unavailable/structural nodes cannot refer to a recipe')
        else:
            check(isinstance(rid, str) and rid in recipe_ids, f'{cid}: unknown recipe')
        if valid:
            is_class = nodes[cid].get('kind') == 'class'
            check(is_class != (kind == 'structural'), f'{cid}: structural status must match taxonomy node kind')
    missing = nodes.keys() - seen
    check(not missing, 'missing explicit class/structural decisions: ' + ', '.join(sorted(missing)[:12]) + (f' ({len(missing)} total)' if missing else ''))
    overviews = registry.get('overview_assignments')
    if not isinstance(overviews, list):
        return errors + ['taxonomy_models: overview_assignments must be an array']
    expected_panels, seen_panels = overview_panel_ids(data), set()
    for row in overviews:
        if not isinstance(row, dict):
            check(False, 'overview assignment must be an object'); continue
        scheme, panel = row.get('scheme'), row.get('panel_id')
        check(set(row) == {'scheme', 'panel_id', 'recipe_id', 'note'}, 'unknown or missing overview field')
        valid = isinstance(scheme, str) and isinstance(panel, str)
        key = (scheme, panel) if valid else None
        check(valid and key in expected_panels, f'unknown or excluded overview panel {panel!r}')
        check(valid and key not in seen_panels, f'duplicate or invalid overview panel {panel!r}')
        if valid:
            seen_panels.add(key)
        check(isinstance(row.get('recipe_id'), str) and row['recipe_id'] in recipe_ids, f'{panel}: unknown overview recipe')
        check(bilingual(row.get('note')), f'{panel}: individual bilingual overview explanation required')
    missing_panels = expected_panels - seen_panels
    check(not missing_panels, 'missing overview illustrations: ' + ', '.join(panel for _, panel in sorted(missing_panels)))
    return errors


def validate_legacy_model_metadata(data, root):
    """Keep existing animal manifests authoritative for their unchanged bytes."""
    registry = data.get('taxonomies', {}).get('model_illustrations')
    if not isinstance(registry, dict):
        return []
    assets = registry.get('assets', [])
    legacy = {row['id']: row for row in assets
              if isinstance(row, dict) and row.get('legacy') is True and isinstance(row.get('id'), str)} if isinstance(assets, list) else {}
    collections = ('gobkit', 'quaternius')
    if not legacy and not any((Path(root)/f'web/assets/animals/{name}/manifest.json').exists()
                              for name in collections):
        return []
    expected, errors = {}, []
    for collection in collections:
        path = Path(root)/f'web/assets/animals/{collection}/manifest.json'
        try:
            manifest = json.loads(path.read_text(encoding='utf-8'))
            for item in manifest['assets']:
                expected[item['id']] = (f'assets/animals/{collection}/{item["file"]}', item)
        except (OSError, ValueError, KeyError, TypeError) as error:
            errors.append(f'taxonomy_models: legacy manifest {collection} cannot be read: {error}')
    for aid, asset in legacy.items():
        if aid not in expected:
            errors.append(f'taxonomy_models: unknown legacy asset {aid}')
            continue
        path, original = expected[aid]
        resources = asset.get('files', [])
        metadata = resources[0] if isinstance(resources, list) and len(resources) == 1 and isinstance(resources[0], dict) else {}
        license = asset.get('license')
        license_id = license.get('id') if isinstance(license, dict) else None
        fields_match = (asset.get('entry_path') == path and metadata.get('path') == path
                        and all(metadata.get(key) == original.get(key) for key in ('sha256', 'bytes'))
                        and asset.get('animation_clip') == original.get('animation_clip')
                        and asset.get('author') == original.get('author')
                        and license_id == original.get('license'))
        if not fields_match:
            errors.append(f'taxonomy_models: {aid}: legacy path/hash/size/clip/author/license differs from original manifest')
        if metadata.get('download_url') and metadata['download_url'] != original.get('source'):
            errors.append(f'taxonomy_models: {aid}: legacy download URL differs from original manifest')
    if expected.keys() - legacy.keys():
        errors.append('taxonomy_models: original legacy assets omitted: ' + ', '.join(sorted(expected.keys() - legacy.keys())))
    return errors
