"""Validate controlled concept roles and statement-bound subject profiles.

Standard-library checks run with the normal catalogue --check. They separate
mapping completeness from fact/source quality and never assign review status.
"""
import math
try:
    from .subject_vocabulary import ROLE_GROUPS, concept_token
except ImportError:
    from subject_vocabulary import ROLE_GROUPS, concept_token


def canonical_token(value):
    return concept_token(str(value))


def validate_subject_model(data):
    vocabulary = data.get('vocabularies', {})
    subject_vocab = vocabulary.get('subject_model')
    filter_vocab = vocabulary.get('filter_vocabulary')
    if subject_vocab is None and filter_vocab is None:
        major = str(data.get('release_version', '')).split('.', 1)[0]
        if major.isdigit() and int(major) >= 7:
            return ['V7 requires subject_model and filter_vocabulary; missing vocabularies cannot disable validation.']
        return []
    errors = []

    def require(condition, message):
        if not condition:
            errors.append(message)

    if not isinstance(subject_vocab, dict) or not isinstance(filter_vocab, dict):
        return ['V7 requires both subject_model and filter_vocabulary objects.']
    require(subject_vocab.get('version') == '2', 'subject_model: unsupported version')
    require(set(subject_vocab) <= {'version', *ROLE_GROUPS.values()}, 'subject_model: unknown concept group')
    roles = {}

    def vocabulary_rows(rows, name, role=None):
        require(isinstance(rows, list) and bool(rows), name + ': empty or invalid vocabulary')
        rows = rows if isinstance(rows, list) else []
        by_id, lookup = {}, {}
        for row in rows:
            if not isinstance(row, dict):
                errors.append(name + ': concept must be an object')
                continue
            identifier = row.get('id')
            if not isinstance(identifier, str) or not identifier.strip():
                errors.append(name + ': missing identifier')
                continue
            require(identifier not in by_id, name + ': duplicate identifier')
            by_id[identifier] = row
            required_texts = ('label', 'definition', 'scope_note') if role else ('label',)
            for key in required_texts:
                require(isinstance(row.get(key), str) and bool(row[key].strip()), name + ': missing ' + key + ' for ' + identifier)
            if role:
                require(row.get('role') == role, name + ': invalid concept role for ' + identifier)
                require(set(row) <= {'id', 'role', 'label', 'definition', 'scope_note', 'aliases', 'hidden_aliases', 'parents'}, name + ': unknown concept field')
                require({'aliases', 'hidden_aliases', 'parents'} <= set(row), name + ': incomplete concept vocabulary row')
            tokens = [identifier, row.get('label')]
            for field in ('aliases', 'hidden_aliases', 'parents'):
                values = row.get(field, [])
                valid = isinstance(values, list) and all(isinstance(v, str) and bool(v.strip()) for v in values)
                require(valid, name + ': ' + field + ' must be a list of names')
                if not valid:
                    continue
                normalized = [canonical_token(v) for v in values] if role else values
                require(len(normalized) == len(set(normalized)), name + ': duplicate ' + field + ' for ' + identifier)
                if field != 'parents':
                    tokens.extend(values)
            for value in tokens:
                if not isinstance(value, str) or not value.strip():
                    continue
                token = canonical_token(value)
                prior = lookup.get(token)
                require(prior is None or prior == identifier, f'{name}: alias {value!r} refers to two concepts')
                lookup[token] = identifier
        for identifier, row in by_id.items():
            parents = row.get('parents', [])
            if not isinstance(parents, list):
                continue
            for parent in parents:
                require(isinstance(parent, str) and parent in by_id and parent != identifier,
                        name + ': invalid parent ' + str(parent))
        visiting, visited = set(), set()

        def walk(identifier):
            if identifier in visiting:
                return False
            if identifier in visited:
                return True
            visiting.add(identifier)
            parents = by_id.get(identifier, {}).get('parents', [])
            valid = all(walk(parent) for parent in parents if isinstance(parent, str) and parent in by_id) if isinstance(parents, list) else False
            visiting.remove(identifier)
            visited.add(identifier)
            return valid

        for identifier in by_id:
            require(walk(identifier), name + ': parent cycle at ' + identifier)
        return by_id, lookup

    for role, group in ROLE_GROUPS.items():
        by_id, _ = vocabulary_rows(subject_vocab.get(group, []), group, role)
        roles[group] = set(by_id)
    # Role is always part of a concept reference. Existing semantic action,
    # object, property and reference IDs additionally remain disjoint.
    role_names = ('actions', 'objects', 'properties', 'references')
    for index, name in enumerate(role_names):
        for other in role_names[index + 1:]:
            require(not (roles[name] & roles[other]), f'Role vocabulary collision: {name}/{other}')

    aliases = {}
    for group in ('dimensions', 'animals', 'units'):
        _, aliases[group] = vocabulary_rows(filter_vocab.get(group, []), group)

    def validate_model(model, path):
        if not isinstance(model, dict):
            errors.append(path + ': missing subject model')
            return
        typed = {'action', 'object', 'property', 'reference', 'material', 'method', 'aggregation', 'qualifiers'}
        allowed = {'version', 'status', 'mapping_status', 'topic', 'display_label'} | typed
        require(not (set(model) - allowed), path + ': unknown or misplaced field; exceptions belong only to fact.exceptions')
        require(model.get('version') == '2', path + ': unsupported version')
        require(model.get('status') in ('grouped', 'decomposed', 'verbatim'), path + ': invalid status')
        require(model.get('mapping_status') in ('mapped', 'partial', 'unresolved'), path + ': invalid mapping status')
        require(isinstance(model.get('topic'), str) and model['topic'] in roles['topics'], path + ': unknown topic')
        for field in ('action', 'object', 'property', 'reference', 'material', 'method'):
            if field in model:
                require(isinstance(model[field], str) and model[field] in roles[ROLE_GROUPS[field]], path + ': invalid ' + field + ' role')
        if 'display_label' in model:
            require(isinstance(model['display_label'], str) and bool(model['display_label'].strip()), path + ': empty display label')
        if 'aggregation' in model:
            require(model['aggregation'] == 'mean', path + ': invalid aggregation')
            require('property' in model, path + ': aggregation requires a measured property')
        if model.get('status') == 'verbatim':
            require(model.get('topic') == 'other', path + ': verbatim status uses topic other')
            require(model.get('mapping_status') == 'unresolved', path + ': verbatim mapping remains unresolved')
            require(not (set(model) & typed), path + ': verbatim subjects cannot assert typed roles')
        if model.get('status') == 'grouped':
            require(model.get('mapping_status') == 'partial', path + ': grouped mapping remains partial')
            require(not (set(model) & typed), path + ': grouped subjects cannot assert typed roles')
        if model.get('status') == 'decomposed':
            require(bool(set(model) & {'action', 'object', 'property', 'material', 'method', 'qualifiers'}), path + ': decomposed status needs a typed role')
            require(model.get('mapping_status') in ('mapped', 'partial'), path + ': decomposed mapping must be mapped or partial')
        if 'qualifiers' in model:
            values = model['qualifiers']
            require(isinstance(values, list) and bool(values), path + ': qualifiers must be a nonempty list')
            for qualifier in values if isinstance(values, list) else []:
                if not isinstance(qualifier, dict):
                    errors.append(path + ': qualifier must be an object')
                    continue
                require(set(qualifier) <= {'role', 'operator', 'value', 'max_value', 'unit', 'reference'}, path + ': unknown qualifier field')
                require({'role', 'operator', 'value', 'unit', 'reference'} <= set(qualifier), path + ': incomplete qualifier')
                require(qualifier.get('role') in ('assessment_distance', 'measurement_height'), path + ': invalid qualifier role')
                operator = qualifier.get('operator')
                require(operator in ('eq', 'lt', 'lte', 'gt', 'gte', 'between'), path + ': invalid qualifier comparison')
                number = qualifier.get('value')
                is_number = isinstance(number, (int, float)) and not isinstance(number, bool) and math.isfinite(number)
                require(is_number and number >= 0, path + ': qualifier value must be finite and nonnegative')
                require(qualifier.get('unit') in ('m', 'cm', 'mm'), path + ': qualifier must use a length unit')
                require(isinstance(qualifier.get('reference'), str) and qualifier['reference'] in roles['references'], path + ': invalid qualifier reference')
                if operator == 'between':
                    maximum = qualifier.get('max_value')
                    valid_max = isinstance(maximum, (int, float)) and not isinstance(maximum, bool) and math.isfinite(maximum)
                    require(valid_max and is_number and maximum >= number, path + ': invalid qualifier interval')
                else:
                    require('max_value' not in qualifier, path + ': only between may have max_value')
                if qualifier.get('role') == 'assessment_distance':
                    require(model.get('property') == 'slope', path + ': assessment distance must qualify slope, not replace it')
                    require(qualifier.get('reference') in ('water_body', 'bank_top'), path + ': slope assessment needs water/bank reference')
                if qualifier.get('role') == 'measurement_height':
                    require(qualifier.get('reference') == 'ground_level', path + ': measurement height needs ground reference')
                    require(operator == 'eq', path + ': measurement height is an exact measurement position')

    def check_tokens(item, path, include_dimension=True):
        if include_dimension:
            dimension = item.get('dimension') or item.get('kind')
            if dimension:
                require(canonical_token(dimension) in aliases['dimensions'], path + ': unlabeled dimension ' + str(dimension))
        if item.get('unit'):
            require(canonical_token(item['unit']) in aliases['units'], path + ': unlabeled unit ' + item['unit'])
        for key in ('animal_types', 'animal_labels'):
            for animal in item.get(key, []):
                require(canonical_token(animal) in aliases['animals'], path + ': unlabeled animal ' + animal)

    for requirement in data.get('requirements', []):
        if requirement.get('lifecycle', {}).get('status') == 'superseded':
            continue
        rid = requirement['id']
        facts = requirement.get('structured', {}).get('facts', [])
        by_id = {f['id']: f for f in facts}
        for fact in facts:
            validate_model(fact.get('subject', {}).get('normalized'), rid + '/' + fact['id'])
            for index, item in enumerate(fact.get('subject', {}).get('items', [])):
                if isinstance(item, dict):
                    validate_model(item.get('normalized'), rid + '/' + fact['id'] + '/subject/items/' + str(index))
            check_tokens(fact, rid + '/' + fact['id'])
        for index, constraint in enumerate(requirement.get('constraints', [])):
            path = rid + '/constraint/' + str(index)
            validate_model(constraint.get('subject_model'), path)
            check_tokens(constraint, path)
            fact = by_id.get(constraint.get('fact_id'))
            if fact:
                require(constraint.get('subject_model') == fact.get('subject', {}).get('normalized'), path + ': facet subject model differs from its fact')
        for animal in requirement.get('animals', []):
            for key in ('id', 'label'):
                if animal.get(key):
                    require(canonical_token(animal[key]) in aliases['animals'], rid + ': unlabeled animal facet')
    for measure in data.get('measures', []):
        if measure.get('status') in ('placeholder', 'external'):
            continue
        check_tokens(measure, measure.get('id', 'measure'), include_dimension=False)
        for payment in measure.get('payments', []):
            check_tokens(payment, payment.get('id', 'payment'), include_dimension=False)
    return errors
