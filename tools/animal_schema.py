"""Eurostat taxonomy extension; all statement contexts use classification_context.

Original Eurostat codes, vocabulary and pinned taxonomy versions remain intact.
There is no separately maintained animal context model.
"""
import copy

SCHEME = 'eurostat_animals'


def add_animal_schema(schema):
    result = copy.deepcopy(schema)
    assertion = result['$defs']['classification_assertion']
    props = assertion['properties']
    if SCHEME not in props['scheme']['enum']:
        props['scheme']['enum'].append(SCHEME)
    props['relation']['enum'] = ['practice_reference', 'category_assignment', 'animal_reference']
    props['taxonomy_version'] = {'type': 'string', 'minLength': 1}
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
        'then': {'required': ['taxonomy_version'], 'properties': {'class_id': {'anyOf': [
            {'type': 'string', 'pattern': '^eurostat:animals:[A-Z0-9_]+$'}, {'type': 'null'}]}}},
    })
    result['properties']['vocabularies']['properties'][SCHEME] = {
        'type': 'array', 'items': {'type': 'object', 'required': ['id', 'code', 'label', 'labels', 'taxonomy_version'],
        'properties': {'id': {'type': 'string', 'pattern': '^eurostat:animals:[A-Z0-9_]+$'},
                       'code': {'type': 'string'}, 'label': {'type': 'string'},
                       'labels': {'type': 'object', 'required': ['de', 'en']}}}}
    return result
