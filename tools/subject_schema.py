"""JSON Schema definitions for the role-bound subject concept contract (V2)."""
from .subject_vocabulary import (
    TOPICS, ACTIONS, OBJECTS, PROPERTIES, REFERENCES, MATERIALS, METHODS, ROLE_GROUPS,
)


def subject_definitions():
    qualifier = {
        'type': 'object', 'additionalProperties': False,
        'required': ['role', 'operator', 'value', 'unit', 'reference'],
        'properties': {
            'role': {'enum': ['assessment_distance', 'measurement_height']},
            'operator': {'enum': ['eq', 'lt', 'lte', 'gt', 'gte', 'between']},
            'value': {'type': 'number', 'minimum': 0},
            'max_value': {'type': 'number', 'minimum': 0},
            'unit': {'enum': ['m', 'cm', 'mm']},
            'reference': {'enum': list(REFERENCES)},
        },
        'description': 'Zusätzlicher Messbereich oder Messort. Der Hauptwert des Fakts bleibt in fact.value/unit/operator; eine Messentfernung ist keine Hangneigung.',
        'allOf': [
            {'if': {'properties': {'operator': {'const': 'between'}}},
             'then': {'required': ['max_value']}, 'else': {'not': {'required': ['max_value']}}},
            {'if': {'properties': {'role': {'const': 'assessment_distance'}}},
             'then': {'properties': {'reference': {'enum': ['water_body', 'bank_top']}}}},
            {'if': {'properties': {'role': {'const': 'measurement_height'}}},
             'then': {'properties': {'operator': {'const': 'eq'}, 'reference': {'const': 'ground_level'}}}},
        ],
    }
    typed_roles = ['action', 'object', 'property', 'reference', 'material', 'method', 'aggregation', 'qualifiers']
    model = {
        'type': 'object', 'additionalProperties': False,
        'required': ['version', 'status', 'mapping_status', 'topic'],
        'description': 'Rollenbezogene Begriffszuordnung zur einzelnen Aussage. Original-ID, Originalbezeichnung, Faktwerte und Quellen bleiben maßgeblich. mapping_status bewertet ausschließlich die Begriffszuordnung, weder vollständige Formalisierung noch Quellenprüfung oder menschliche Freigabe. Ausnahmen stehen ausschließlich in fact.exceptions.',
        'properties': {
            'version': {'const': '2'},
            'status': {'enum': ['decomposed', 'grouped', 'verbatim']},
            'mapping_status': {'enum': ['mapped', 'partial', 'unresolved']},
            'topic': {'enum': list(TOPICS)},
            'display_label': {'type': 'string', 'minLength': 1, 'description': 'Anzeigeübersetzung technischer Altbezeichner; das Original bleibt in subject.label.'},
            'action': {'enum': list(ACTIONS), 'description': 'Was wird getan? Keine Modalität oder Stoffherkunft.'},
            'object': {'enum': list(OBJECTS), 'description': 'Gegenstand der einzelnen Aussage, getrennt von Tätigkeit und Material.'},
            'property': {'enum': list(PROPERTIES), 'description': 'Gemessene Eigenschaft; Wert und Einheit stehen am Fakt.'},
            'reference': {'enum': list(REFERENCES), 'description': 'Ausdrücklicher Messbezug.'},
            'material': {'enum': list(MATERIALS), 'description': 'Eindeutiges Hauptmaterial; mehrere Stoffalternativen bleiben in subject.items oder der Originalaussage.'},
            'method': {'enum': list(METHODS), 'description': 'Eindeutige Hauptmethode; keine Ableitung einer Pflicht oder Erlaubnis.'},
            'aggregation': {'const': 'mean', 'description': 'Mittelwert der Eigenschaft. Zeit- und Bezugsgrößen bleiben im bestehenden temporal/scope-Modell.'},
            'qualifiers': {'type': 'array', 'minItems': 1, 'items': {'$ref': '#/$defs/subject_qualifier'}},
        },
        'dependentRequired': {'aggregation': ['property']},
        'allOf': [
            {'if': {'properties': {'status': {'const': 'verbatim'}}}, 'then': {
                'properties': {'topic': {'const': 'other'}, 'mapping_status': {'const': 'unresolved'}},
                'not': {'anyOf': [{'required': [role]} for role in typed_roles]},
            }},
            {'if': {'properties': {'status': {'const': 'decomposed'}}}, 'then': {
                'properties': {'mapping_status': {'enum': ['mapped', 'partial']}},
                'anyOf': [{'required': [role]} for role in ('action', 'object', 'property', 'material', 'method', 'qualifiers')],
            }},
            {'if': {'properties': {'status': {'const': 'grouped'}}}, 'then': {
                'properties': {'mapping_status': {'const': 'partial'}},
                'not': {'anyOf': [{'required': [role]} for role in typed_roles]},
            }},
            {'if': {'required': ['qualifiers'], 'properties': {'qualifiers': {
                'contains': {'properties': {'role': {'const': 'assessment_distance'}}, 'required': ['role']},
            }}}, 'then': {'required': ['property'], 'properties': {'property': {'const': 'slope'}}}},
        ],
    }
    names = {'type': 'array', 'uniqueItems': True, 'items': {'type': 'string', 'minLength': 1}}
    concept_properties = {
        'id': {'type': 'string', 'minLength': 1},
        'label': {'type': 'string', 'minLength': 1},
        'definition': {'type': 'string', 'minLength': 1},
        'scope_note': {'type': 'string', 'minLength': 1},
        'aliases': names, 'hidden_aliases': names, 'parents': names,
    }
    subject_vocabulary = {
        'type': 'object', 'additionalProperties': False,
        'required': ['version', *ROLE_GROUPS.values()],
        'properties': {'version': {'const': '2'}, **{
            group: {'type': 'array', 'minItems': 1, 'items': {
                'type': 'object', 'additionalProperties': False,
                'required': ['id', 'role', 'label', 'definition', 'scope_note', 'aliases', 'hidden_aliases', 'parents'],
                'properties': {**concept_properties, 'role': {'const': role}},
            }} for role, group in ROLE_GROUPS.items()}},
    }
    filter_row = {'type': 'object', 'required': ['id', 'label'], 'properties': {
        'id': {'type': 'string', 'minLength': 1}, 'label': {'type': 'string', 'minLength': 1},
        'aliases': names, 'parents': names,
    }}
    filter_vocabulary = {
        'type': 'object', 'required': ['dimensions', 'animals', 'units'],
        'properties': {key: {'type': 'array', 'minItems': 1, 'items': filter_row}
                       for key in ('dimensions', 'animals', 'units')},
    }
    exception_concept = {
        'oneOf': [
            {'type': 'object', 'additionalProperties': False, 'required': ['role', 'id'],
             'properties': {'role': {'const': role}, 'id': {'enum': list(values)}}}
            for role, values in [('action', ACTIONS), ('material', MATERIALS), ('method', METHODS)]
        ],
        'description': 'Rolle und Begriff der quellengebundenen Ausnahme; keine unbedingte Erlaubnis und keine eigene Haupttätigkeit.',
    }
    return {'subject_normalization': model, 'subject_qualifier': qualifier,
            'subject_vocabulary': subject_vocabulary, 'filter_vocabulary': filter_vocabulary,
            'statement_exception_concept': exception_concept}
