"""Validate V10's small additive model for grouped actions and exceptions.

The statement's operator/modality is shared by every subject.items entry. Items
are conjunctive, never alternatives. Exception targets are local subject IDs;
their free-text conditions are deliberately not parsed into another rule AST.
"""


def validate_compact_facts(data):
    errors = []
    annotations = {a['id']: a for a in data.get('annotations', [])}
    requirements = {r['id']: r for r in data.get('requirements', [])}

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
        for fact in requirement.get('structured', {}).get('facts', []):
            path = requirement['id'] + '/' + fact['id']
            subject = fact.get('subject') or {}
            if not isinstance(subject, dict):
                continue  # Base schema reports malformed subjects.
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
            seen = set()
            for index, item in enumerate(exceptions):
                ex_path = path + '/exceptions/' + str(index)
                if not isinstance(item, dict):
                    errors.append(ex_path + ': exception must be an object')
                    continue
                require(not (set(item) - {'id', 'label', 'qualifier', 'applies_to', 'conditional', 'evidence'}), ex_path + ': unsupported exception property; retain special conditions in the source text')
                require(isinstance(item.get('id'), str) and bool(item['id']), ex_path + ': identifier required')
                require(item.get('id') not in seen, ex_path + ': duplicate exception identifier')
                seen.add(item.get('id'))
                require(isinstance(item.get('label'), str) and bool(item['label'].strip()), ex_path + ': label required')
                if 'qualifier' in item:
                    require(isinstance(item['qualifier'], str) and bool(item['qualifier'].strip()), ex_path + ': qualifier must be nonempty text')
                require(type(item.get('conditional')) is bool, ex_path + ': explicit conditional boolean required')
                targets = item.get('applies_to')
                valid_targets = isinstance(targets, list) and bool(targets) and all(isinstance(t, str) for t in targets)
                require(valid_targets, ex_path + ': local subject targets required')
                if valid_targets:
                    require(len(targets) == len(set(targets)) and set(targets) <= ids, ex_path + ': applies_to must reference unique IDs of this fact\'s subject items')
                evidence(item.get('evidence'), requirement, ex_path)
    return errors
