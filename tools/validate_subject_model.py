"""Validate the additive V7 subject vocabulary and role-safe subject indexes.

Uses only the standard library so it runs in the dashboard's normal --check.
The JSON Schema contains the matching structural restrictions for editors.
"""
import math
import re


def canonical_token(value):
    return re.sub(r'\s+', ' ', str(value).strip()).casefold()


def validate_subject_model(data):
    vocabulary = data.get('vocabularies', {})
    subject_vocab = vocabulary.get('subject_model')
    filter_vocab = vocabulary.get('filter_vocabulary')
    if subject_vocab is None and filter_vocab is None:
        # V6 and older test fixtures remain valid. A V7 release cannot disable
        # these checks by deleting the vocabulary sections.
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
    require(subject_vocab.get('version') == '1', 'subject_model: unsupported version')
    roles = {}
    for name in ('topics', 'actions', 'objects', 'properties', 'references'):
        rows = subject_vocab.get(name, [])
        require(isinstance(rows, list) and bool(rows), 'subject_model: empty or invalid ' + name)
        rows = rows if isinstance(rows, list) else []
        ids = [r.get('id') for r in rows if isinstance(r, dict)]
        labels = [r.get('label') for r in rows if isinstance(r, dict)]
        require(len(ids) == len(rows) and all(isinstance(x, str) and bool(x) for x in ids), name + ': missing identifier')
        require(len(ids) == len(set(ids)), name + ': duplicate identifier')
        require(all(isinstance(x, str) and bool(x) for x in labels), name + ': missing German label')
        require(len(labels) == len(set(labels)), name + ': duplicate display label')
        roles[name] = set(ids)
    # The same ID cannot be accepted as an action and as its affected object.
    role_names = ('actions', 'objects', 'properties', 'references')
    for index, name in enumerate(role_names):
        for other in role_names[index + 1:]:
            require(not (roles[name] & roles[other]), f'Role vocabulary collision: {name}/{other}')

    aliases, rows_by_kind = {}, {}
    for kind in ('dimensions', 'animals', 'units'):
        rows = filter_vocab.get(kind, [])
        require(isinstance(rows, list) and bool(rows), 'filter_vocabulary: empty or invalid ' + kind)
        rows = rows if isinstance(rows, list) else []
        by_id = {row.get('id'): row for row in rows if isinstance(row, dict)}
        require(len(by_id) == len(rows), kind + ': duplicate ID')
        labels = [canonical_token(row.get('label', '')) for row in rows]
        require(all(labels) and len(labels) == len(set(labels)), kind + ': empty or duplicate display label')
        lookup = {}
        for row in rows:
            require(isinstance(row.get('id'), str) and bool(row['id']), kind + ': missing identifier')
            require(isinstance(row.get('aliases', []), list), kind + ': aliases must be a list')
            for value in [row.get('id', ''), row.get('label', '')] + row.get('aliases', []):
                token = canonical_token(value)
                prior = lookup.get(token)
                require(prior is None or prior == row['id'], f'{kind}: alias {value!r} refers to two concepts')
                lookup[token] = row['id']
        aliases[kind], rows_by_kind[kind] = lookup, by_id
    animals = rows_by_kind['animals']
    for animal in animals.values():
        for parent in animal.get('parents', []):
            require(parent in animals and parent != animal['id'], 'animals: invalid parent ' + str(parent))
        visited = set()

        def walk(identifier):
            if identifier in visited:
                return False
            visited.add(identifier)
            for parent in animals.get(identifier, {}).get('parents', []):
                if not walk(parent):
                    return False
            visited.remove(identifier)
            return True

        require(walk(animal['id']), 'animals: parent cycle at ' + animal['id'])

    def validate_model(model, path):
        if not isinstance(model, dict):
            errors.append(path + ': missing subject model')
            return
        allowed = {'version', 'status', 'topic', 'display_label', 'action', 'object', 'property',
                   'reference', 'aggregation', 'qualifiers', 'exceptions'}
        require(not (set(model) - allowed), path + ': unknown or misplaced field')
        require(model.get('version') == '1', path + ': unsupported version')
        require(model.get('status') in ('grouped', 'decomposed', 'verbatim'), path + ': invalid status')
        require(isinstance(model.get('topic'), str) and model['topic'] in roles['topics'], path + ': unknown topic')
        for field, vocab in [('action', 'actions'), ('object', 'objects'), ('property', 'properties'), ('reference', 'references')]:
            if field in model:
                require(isinstance(model[field], str) and model[field] in roles[vocab], path + ': invalid ' + field + ' role')
        if 'display_label' in model:
            require(isinstance(model['display_label'], str) and bool(model['display_label'].strip()), path + ': empty display label')
        if 'aggregation' in model:
            require(model['aggregation'] == 'mean', path + ': invalid aggregation')
            require('property' in model, path + ': aggregation requires a measured property')
        if model.get('status') == 'verbatim':
            require(model.get('topic') == 'other', path + ': verbatim status uses topic other')
            require(not (set(model) & {'action', 'object', 'property', 'reference', 'aggregation', 'qualifiers', 'exceptions'}), path + ': verbatim subjects cannot assert typed roles')
        if model.get('status') == 'grouped':
            require(not (set(model) & {'action', 'object', 'property', 'reference', 'aggregation', 'qualifiers', 'exceptions'}), path + ': grouped subjects cannot assert typed roles')
        if model.get('status') == 'decomposed':
            require(bool(set(model) & {'action', 'object', 'property', 'qualifiers'}), path + ': decomposed status needs a typed role')
        if 'exceptions' in model:
            require(bool(model.get('action')), path + ': action exceptions need an action')
            values = model['exceptions']
            require(isinstance(values, list) and bool(values), path + ': exceptions must be a nonempty list')
            seen_actions = set()
            for exception in values if isinstance(values, list) else []:
                require(isinstance(exception, dict) and set(exception) == {'action'}, path + ': exception needs exactly an action role')
                if isinstance(exception, dict):
                    action = exception.get('action')
                    require(isinstance(action, str) and action in roles['actions'], path + ': invalid exception action')
                    if isinstance(action, str):
                        require(action != model.get('action'), path + ': an action cannot exclude itself')
                        require(action not in seen_actions, path + ': duplicate exception action')
                        seen_actions.add(action)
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
                require(qualifier.get('reference') in roles['references'], path + ': invalid qualifier reference')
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
