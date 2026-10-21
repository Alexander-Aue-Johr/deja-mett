"""Validate grouped statements and their source-bound, typed exceptions.

The statement's operator/modality is shared by every subject.items entry. Items
are conjunctive, never alternatives. Exception targets are local subject IDs;
their conditions reuse local facts and rules instead of duplicating a rule AST.
"""

try:
    from .subject_vocabulary import ACTIONS, MATERIALS, METHODS
    from .land_use_codes import structured_land_use_codes
except ImportError:  # Direct invocation by the build tools.
    from subject_vocabulary import ACTIONS, MATERIALS, METHODS
    from land_use_codes import structured_land_use_codes


def validate_compact_facts(data):
    errors = []
    annotations = {a['id']: a for a in data.get('annotations', [])}
    requirements = {r['id']: r for r in data.get('requirements', [])}
    concepts = {'action': set(ACTIONS), 'material': set(MATERIALS), 'method': set(METHODS)}

    def ast_refs(node):
        if not isinstance(node, dict):
            return set()
        if node.get('op') == 'fact':
            return {node.get('fact_id')}
        result = ast_refs(node.get('arg'))
        for child in node.get('args', []):
            result.update(ast_refs(child))
        return result

    def reference_signature(value):
        return tuple(sorted(str(ref) for ref in value)) if isinstance(value, list) else ()

    def require(ok, message):
        if not ok:
            errors.append(message)

    def evidence(value, requirement, path):
        if not isinstance(value, dict):
            errors.append(path + ': evidence object required')
            return
        refs = value.get('source_refs')
        require(isinstance(refs, list) and bool(refs), path + ': cited PDF source required')
        for ref in refs if isinstance(refs, list) else []:
            require(ref in annotations and not annotations[ref].get('historical_only'), path + ': unknown or historical-only source ' + str(ref))
        span = value.get('source_span') or {}
        start, end = span.get('start'), span.get('end')
        source_requirement = requirements.get(value.get('requirement_id'), requirement)
        if 'requirement_id' in value:
            require(value['requirement_id'] in requirements, path + ': unknown evidence requirement')
            require(bool(set(refs or []) & set(source_requirement.get('source_refs', []))), path + ': cross-requirement evidence does not cite that requirement')
        text = source_requirement.get('text', '')
        valid = type(start) is int and type(end) is int and 0 <= start < end <= len(text)
        require(valid, path + ': exact source span required')
        if valid:
            require(value.get('quote') == text[start:end], path + ': quote differs from the unchanged source text')

    for requirement in data.get('requirements', []):
        structured = requirement.get('structured', {})
        local_facts = {f['id']: f for f in structured.get('facts', [])}
        local_rules = {r['id']: r for r in structured.get('rules', [])}
        for fact in structured.get('facts', []):
            path = requirement['id'] + '/' + fact['id']
            subject = fact.get('subject') or {}
            if not isinstance(subject, dict):
                continue  # Base schema reports malformed subjects.
            _, nc_errors = structured_land_use_codes(fact, requirement)
            errors.extend(path + ': ' + error for error in nc_errors)
            ids = {subject.get('id')}
            if 'items' in subject:
                items = subject['items']
                require(isinstance(items, list) and len(items) >= 2, path + ': grouped subjects require at least two items')
                require(fact.get('kind') == 'action', path + ': subject.items is for a shared action statement')
                require(fact.get('operator') in {'required', 'prohibited', 'permitted'}, path + ': grouped action must share a single action operator')
                expected = {'required': 'obligation', 'prohibited': 'prohibition', 'permitted': 'permission'}.get(fact.get('operator'))
                require(fact.get('modality') == expected, path + ': grouped modality and operator disagree')
                items = items if isinstance(items, list) else []
                ids = set()
                for index, item in enumerate(items):
                    item_path = path + '/subject/items/' + str(index)
                    if not isinstance(item, dict):
                        errors.append(item_path + ': item must be an object')
                        continue
                    require(not (set(item) - {'id', 'label', 'normalized'}), item_path + ': only id, label and normalized are allowed; modality belongs to the whole fact')
                    require(isinstance(item.get('id'), str) and bool(item['id']), item_path + ': identifier required')
                    require(isinstance(item.get('label'), str) and bool(item['label'].strip()), item_path + ': display label required')
                    require(item.get('id') not in ids, item_path + ': duplicate subject item')
                    ids.add(item.get('id'))
                require(subject.get('id') not in ids, path + ': group identifier must not impersonate one item')
            if 'conditional' in fact:
                require(type(fact['conditional']) is bool, path + ': conditional must be boolean')
            status = fact.get('exception_status')
            exceptions = fact.get('exceptions', [])
            if status is not None:
                require(status in {'documented', 'reviewed_none', 'unreviewed'}, path + ': unknown exception review status')
            if 'exceptions' in fact:
                require(isinstance(exceptions, list), path + ': exceptions must be a list')
            exceptions = exceptions if isinstance(exceptions, list) else []
            if exceptions:
                require(status == 'documented', path + ': exceptions require documented status')
            if status == 'documented':
                require(bool(exceptions), path + ': documented status needs an exception')
            if status == 'reviewed_none':
                require(not exceptions, path + ': reviewed_none cannot contain exceptions')
                evidence(fact.get('evidence'), requirement, path)
            seen, seen_concepts = set(), set()
            for index, item in enumerate(exceptions):
                ex_path = path + '/exceptions/' + str(index)
                if not isinstance(item, dict):
                    errors.append(ex_path + ': exception must be an object')
                    continue
                require(not (set(item) - {'id', 'label', 'qualifier', 'concept', 'applies_to', 'conditional', 'condition_fact_ids', 'rule_ids', 'evidence'}), ex_path + ': unsupported exception property; retain special conditions in the source text')
                require(isinstance(item.get('id'), str) and bool(item['id']), ex_path + ': identifier required')
                require(item.get('id') not in seen, ex_path + ': duplicate exception identifier')
                seen.add(item.get('id'))
                require(isinstance(item.get('label'), str) and bool(item['label'].strip()), ex_path + ': label required')
                concept = item.get('concept')
                valid_concept = (isinstance(concept, dict) and set(concept) == {'role', 'id'}
                                 and isinstance(concept.get('role'), str)
                                 and isinstance(concept.get('id'), str))
                require(valid_concept, ex_path + ': typed concept with exactly role and id required')
                if valid_concept:
                    require(concept['role'] in concepts and concept['id'] in concepts.get(concept['role'], set()),
                            ex_path + ': unknown or wrong-role exception concept')
                if 'qualifier' in item:
                    require(isinstance(item['qualifier'], str) and bool(item['qualifier'].strip()), ex_path + ': qualifier must be nonempty text')
                require(type(item.get('conditional')) is bool, ex_path + ': explicit conditional boolean required')
                targets = item.get('applies_to')
                valid_targets = isinstance(targets, list) and bool(targets) and all(isinstance(t, str) for t in targets)
                require(valid_targets, ex_path + ': local subject targets required')
                if valid_targets:
                    require(len(targets) == len(set(targets)) and set(targets) <= ids, ex_path + ': applies_to must reference unique IDs of this fact\'s subject items')
                if valid_concept and valid_targets:
                    signature = (concept['role'], concept['id'], tuple(sorted(targets)),
                                 str(item.get('qualifier', '')).strip().casefold(),
                                 str(item.get('conditional')),
                                 reference_signature(item.get('condition_fact_ids')),
                                 reference_signature(item.get('rule_ids')))
                    require(signature not in seen_concepts, ex_path + ': duplicate canonical exception concept and scope')
                    seen_concepts.add(signature)
                    if concept['role'] == 'action' and item.get('conditional') is False and not item.get('qualifier'):
                        subjects = subject.get('items') or [subject]
                        target_actions = {s.get('id'): (s.get('normalized') or {}).get('action')
                                          for s in subjects if isinstance(s, dict)}
                        require(not any(target_actions.get(target) == concept['id'] for target in targets),
                                ex_path + ': unqualified exception cancels its own main action')
                linked_conditions, linked_rules = [], []
                for key, collection in [('condition_fact_ids', local_facts), ('rule_ids', local_rules)]:
                    if key not in item:
                        continue
                    values = item[key]
                    valid_refs = (isinstance(values, list) and bool(values)
                                  and all(isinstance(value, str) for value in values))
                    require(valid_refs, ex_path + ': ' + key + ' must be nonempty local references')
                    if not valid_refs:
                        continue
                    require(len(values) == len(set(values)) and set(values) <= collection.keys(),
                            ex_path + ': ' + key + ' must reference unique local IDs')
                    require(item.get('conditional') is True,
                            ex_path + ': linked conditions or rules require conditional=true')
                    if key == 'condition_fact_ids':
                        linked_conditions = values
                    else:
                        linked_rules = values
                for identifier in linked_conditions:
                    condition = local_facts.get(identifier)
                    if condition is not None:
                        require(identifier != fact['id'] and condition.get('modality') in {'condition', 'exception'},
                                ex_path + ': condition_fact_ids must reference actual condition or exception facts')
                rule_conditions = set()
                for identifier in linked_rules:
                    rule = local_rules.get(identifier)
                    if rule is None:
                        continue
                    if rule.get('kind') == 'unless':
                        require(fact['id'] in ast_refs(rule.get('body')),
                                ex_path + ': unless rule must govern this main fact')
                        rule_conditions.update(ast_refs(rule.get('exception')))
                    elif rule.get('kind') == 'if':
                        permitted = [local_facts.get(ref) for ref in ast_refs(rule.get('then'))]
                        require(bool(permitted) and all(f and f.get('modality') == 'permission' for f in permitted),
                                ex_path + ': if rule must describe the permitted exception')
                        rule_conditions.update(ast_refs(rule.get('condition')))
                    else:
                        require(False, ex_path + ': exception rule must be an if or unless rule')
                if linked_rules and linked_conditions:
                    require(set(linked_conditions) <= rule_conditions,
                            ex_path + ': condition facts do not belong to the linked exception rules')
                evidence(item.get('evidence'), requirement, ex_path)
    return errors
