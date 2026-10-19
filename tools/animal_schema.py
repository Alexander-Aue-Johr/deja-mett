"""Additive, versioned contract for source-bound Eurostat animal statements.

The classification is an assertion facet. Quantities, dates, units and rule
trees stay in their existing facts. Unmappable mentions have no class ID.
"""
import copy

SCHEME = 'eurostat_animals'
MODEL_VERSION = '1.0.0'
ROLES = ('husbandry', 'management', 'stocking_requirement', 'eligible_land_use',
         'payment_variant', 'calculation', 'input_origin', 'conservation_target',
         'other', 'incidental')
MEANINGS = ('obligation', 'permission', 'prohibition', 'condition', 'consequence',
            'definition', 'exception', 'eligibility', 'eligibility_exclusion', 'example')
SCOPES = ('measure', 'branch', 'plot', 'variant', 'land_use', 'option', 'shared', 'appendix')
EVIDENCE_KINDS = ('explicit_mention', 'verified_synonym', 'linked_context', 'uncertain_mapping')
MAPPING_STATUSES = ('exact', 'qualified', 'unmapped', 'open')
REVIEW_STATUSES = ('unreviewed', 'machine_reviewed', 'human_reviewed')
SOURCE_BASES = ('retained_source_excerpt', 'pdf_text', 'pdf_text_and_layout')
CONTEXT_FIELDS = {'mention', 'role', 'meaning', 'scope', 'evidence_kind',
                  'mapping_status', 'review_status', 'source_basis', 'qualification',
                  'conditional', 'applicability'}


def add_animal_schema(schema):
    result = copy.deepcopy(schema)
    assertion = result['$defs']['classification_assertion']
    props = assertion['properties']
    if SCHEME not in props['scheme']['enum']:
        props['scheme']['enum'].append(SCHEME)
    props['class_id'] = {'type': ['string', 'null'], 'minLength': 1}
    props['relation']['enum'] = ['practice_reference', 'category_assignment', 'animal_reference']
    props['taxonomy_version'] = {'type': 'string', 'minLength': 1}
    fields = {key: {'enum': list(values)} for key, values in (
        ('role', ROLES), ('meaning', MEANINGS), ('scope', SCOPES),
        ('evidence_kind', EVIDENCE_KINDS), ('mapping_status', MAPPING_STATUSES),
        ('review_status', REVIEW_STATUSES), ('source_basis', SOURCE_BASES))}
    fields.update({
        'mention': {'type': 'string', 'minLength': 1},
        'qualification': {'type': 'string', 'minLength': 1},
        'conditional': {'type': 'boolean'},
        'applicability': {'enum': ['direct', 'parent', 'common', 'shared']},
    })
    props['animal_context'] = {
        'type': 'object', 'additionalProperties': False,
        'required': ['mention', 'role', 'scope', 'evidence_kind', 'mapping_status',
                     'review_status', 'source_basis'], 'properties': fields,
    }
    assertion['allOf'][0] = {
        'if': {'properties': {'scheme': {'const': 'jrc'}}},
        'then': {'properties': {'relation': {'const': 'practice_reference'}}},
        'else': {
            'if': {'properties': {'scheme': {'const': SCHEME}}},
            'then': {'properties': {'relation': {'const': 'animal_reference'}}},
            'else': {'properties': {'relation': {'const': 'category_assignment'}}},
        },
    }
    assertion['allOf'].append({
        'if': {'properties': {'scheme': {'const': SCHEME}}},
        'then': {'required': ['taxonomy_version', 'animal_context'],
                 'properties': {'class_id': {'anyOf': [
                     {'type': 'string', 'pattern': '^eurostat:animals:[A-Z0-9_]+$'},
                     {'type': 'null'}]}}},
        'else': {'properties': {'class_id': {'type': 'string', 'minLength': 1}},
                 'not': {'anyOf': [{'required': ['animal_context']}, {'required': ['taxonomy_version']}]}},
    })
    result['$defs']['classification_assertions']['properties']['animal_model_version'] = {'const': MODEL_VERSION}
    result['properties']['vocabularies']['properties'][SCHEME] = {
        'type': 'array', 'items': {'type': 'object', 'required': ['id', 'code', 'label', 'labels', 'taxonomy_version'],
        'properties': {'id': {'type': 'string', 'pattern': '^eurostat:animals:[A-Z0-9_]+$'},
                       'code': {'type': 'string'}, 'label': {'type': 'string'},
                       'labels': {'type': 'object', 'required': ['de', 'en']}}}}
    try:
        from .validate_animal_review import animal_review_schema
    except ImportError:
        from validate_animal_review import animal_review_schema
    result['properties']['animal_review'] = animal_review_schema()
    # These actual canonical files are also published by the existing build.
    canonical = result['$defs']['canonical_path']
    if 'animal_review|' not in canonical['pattern']:
        canonical['pattern'] = canonical['pattern'].replace('(?:requirement_applicability|', '(?:animal_review|taxonomies|relation_contexts|requirement_applicability|')
    return result


def validate_animal_context(assertion, known, annotations, data):
    """Extra checks beyond JSON Schema; never modify any authored statement."""
    errors = []
    prefix = 'classification_assertions: ' + str(assertion.get('id')) + ': '
    def check(condition, message):
        if not condition:
            errors.append(prefix + message)
    context = assertion.get('animal_context')
    if not isinstance(context, dict):
        return [prefix + 'animal_context is required']
    check(set(context) <= CONTEXT_FIELDS, 'unknown animal context fields')
    for key, values in [('role', ROLES), ('scope', SCOPES), ('evidence_kind', EVIDENCE_KINDS),
                        ('mapping_status', MAPPING_STATUSES), ('review_status', REVIEW_STATUSES),
                        ('source_basis', SOURCE_BASES)]:
        check(context.get(key) in values, 'invalid animal ' + key)
    check(isinstance(context.get('mention'), str) and bool(context.get('mention', '').strip()), 'animal mention missing')
    if 'meaning' in context:
        check(context['meaning'] in MEANINGS, 'invalid animal meaning')
    else:
        check(bool(assertion.get('fact_id')), 'animal meaning requires a referenced fact or an explicit context value')
    if 'conditional' in context:
        check(type(context['conditional']) is bool, 'conditional must be boolean')
    if context.get('mapping_status') in {'qualified', 'unmapped', 'open'}:
        check(bool(context.get('qualification')), 'qualified or unmapped mention needs an explanation')
    cid = assertion.get('class_id')
    check((cid is None) == (context.get('mapping_status') in {'unmapped', 'open'}),
          'unmapped/open mentions must have null class_id; mapped mentions need an official code')
    if cid is not None:
        check(cid in known, 'animal class is not in the pinned vocabulary')
    version = assertion.get('taxonomy_version')
    versions = {row.get('taxonomy_version') for row in data.get('vocabularies', {}).get(SCHEME, [])}
    check(bool(version) and version in versions, 'animal taxonomy version differs from the pinned source')
    check(bool(assertion.get('source_refs')) and all(ref in annotations for ref in assertion.get('source_refs', [])),
          'animal mention needs reachable original PDF evidence')
    return errors
