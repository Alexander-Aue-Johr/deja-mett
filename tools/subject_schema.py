"""JSON Schema definitions for the optional subject-normalization extension."""
from .subject_vocabulary import TOPICS, ACTIONS, OBJECTS, PROPERTIES, REFERENCES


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
    roles = ['action', 'object', 'property', 'reference', 'aggregation', 'qualifiers', 'exceptions']
    model = {
        'type': 'object', 'additionalProperties': False,
        'required': ['version', 'status', 'topic'],
        'description': 'Additiver Suchindex mit getrennten Rollen. Original-ID, Originalbezeichnung, Kontext, Faktwert und Quellenbelege bleiben maßgeblich. Der Status beschreibt nur diese Zerlegung, keine fachliche Freigabe.',
        'properties': {
            'version': {'const': '1'},
            'status': {'enum': ['decomposed', 'grouped', 'verbatim']},
            'topic': {'enum': list(TOPICS)},
            'display_label': {'type': 'string', 'minLength': 1, 'description': 'Nur eine Anzeigeübersetzung technischer Altbezeichner; das Original bleibt in subject.label.'},
            'action': {'enum': list(ACTIONS), 'description': 'Was wird getan? Ausschließlich Tätigkeits-IDs.'},
            'object': {'enum': list(OBJECTS), 'description': 'Welcher Gegenstand wird beschrieben oder bewirtschaftet? Keine Tätigkeiten.'},
            'property': {'enum': list(PROPERTIES), 'description': 'Welche Eigenschaft wird gemessen? Der Wert steht im zugehörigen Fakt.'},
            'reference': {'enum': list(REFERENCES), 'description': 'Von welchem Referenzpunkt wird aus gemessen?'},
            'aggregation': {'const': 'mean', 'description': 'Mittelwert der Eigenschaft. Zeitbezüge bleiben im bestehenden temporal/scope-Modell.'},
            'qualifiers': {'type': 'array', 'minItems': 1, 'items': {'$ref': '#/$defs/subject_qualifier'}},
            'exceptions': {'type': 'array', 'minItems': 1, 'uniqueItems': True, 'items': {
                'type': 'object', 'additionalProperties': False, 'required': ['action'],
                'properties': {'action': {'enum': list(ACTIONS)}},
            }, 'description': 'Ausgenommene Tätigkeit; daraus wird kein eigener Verbotsfakt erzeugt.'},
        },
        'dependentRequired': {'exceptions': ['action'], 'aggregation': ['property']},
        'allOf': [
            {'if': {'properties': {'status': {'const': 'verbatim'}}}, 'then': {
                'properties': {'topic': {'const': 'other'}},
                'not': {'anyOf': [{'required': [role]} for role in roles]},
            }},
            {'if': {'properties': {'status': {'const': 'decomposed'}}}, 'then': {
                'anyOf': [{'required': [role]} for role in ('action', 'object', 'property', 'qualifiers')],
            }},
            {'if': {'properties': {'status': {'const': 'grouped'}}}, 'then': {
                'not': {'anyOf': [{'required': [role]} for role in roles]},
            }},
            {'if': {'required': ['qualifiers'], 'properties': {'qualifiers': {
                'contains': {'properties': {'role': {'const': 'assessment_distance'}}, 'required': ['role']},
            }}}, 'then': {'required': ['property'], 'properties': {'property': {'const': 'slope'}}}},
        ],
    }
    # Standard JSON Schema has no cross-value comparison keyword. The closed
    # action vocabulary permits explicit guards without a custom extension.
    model['allOf'].extend({'if': {'required': ['action'], 'properties': {'action': {'const': action}}},
                          'then': {'properties': {'exceptions': {'items': {
                              'properties': {'action': {'not': {'const': action}}},
                          }}}}} for action in ACTIONS)
    row = {'type': 'object', 'required': ['id', 'label'], 'properties': {
        'id': {'type': 'string', 'minLength': 1}, 'label': {'type': 'string', 'minLength': 1},
        'aliases': {'type': 'array', 'items': {'type': 'string'}},
        'parents': {'type': 'array', 'items': {'type': 'string'}},
    }}
    subject_vocabulary = {
        'type': 'object', 'required': ['version', 'topics', 'actions', 'objects', 'properties', 'references'],
        'properties': {'version': {'const': '1'}, **{key: {'type': 'array', 'minItems': 1, 'items': row}
                       for key in ('topics', 'actions', 'objects', 'properties', 'references')}},
    }
    filter_vocabulary = {
        'type': 'object', 'required': ['dimensions', 'animals', 'units'],
        'properties': {key: {'type': 'array', 'minItems': 1, 'items': row}
                       for key in ('dimensions', 'animals', 'units')},
    }
    return {'subject_normalization': model, 'subject_qualifier': qualifier,
            'subject_vocabulary': subject_vocabulary, 'filter_vocabulary': filter_vocabulary}
