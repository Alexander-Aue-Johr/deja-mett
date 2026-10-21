"""Derived, statement-bound retrieval preparation for the canonical facts.

The index contains references and controlled terms, never copies of amounts,
dates or rule trees.  Its quality gate is shared with classification retrieval.
Neither a mapped concept nor an indexable fact denotes human approval.
"""
from collections import Counter

try:
    from .classification_rules import fact_indexable, related_facts
    from .subject_normalization import canonical_basis, canonical_event
except ImportError:
    from classification_rules import fact_indexable, related_facts
    from subject_normalization import canonical_basis, canonical_event


VERSION = '1'
EVENT_FIELDS = ('event', 'anchor', 'relative_to', 'start_event', 'end_event',
                'reference_event', 'deadline_event')
BASIS_FIELDS = ('area_basis', 'basis', 'denominator')
CONCEPT_ROLES = ('action', 'material', 'method')


def _unique(values):
    return list(dict.fromkeys(value for value in values if value is not None))


def _rule_occurrences(node, path, negated=False, alternative=False):
    if not isinstance(node, dict):
        return
    op = node.get('op')
    if op == 'fact':
        yield node.get('fact_id'), path, negated, alternative
    elif op == 'not':
        yield from _rule_occurrences(node.get('arg'), path + '/arg',
                                     not negated, alternative)
    elif op in ('all', 'any'):
        for i, child in enumerate(node.get('args', [])):
            yield from _rule_occurrences(child, path + '/args/' + str(i),
                                         negated, alternative or op == 'any')


def _positions(requirement):
    result = {}
    for i, rule in enumerate(requirement.get('structured', {}).get('rules', [])):
        for branch in ('condition', 'then', 'body', 'exception', 'args'):
            node = ({'op': rule.get('kind'), 'args': rule.get('args', [])}
                    if branch == 'args' else rule.get(branch))
            path = '/structured/rules/' + str(i) + ('' if branch == 'args' else '/' + branch)
            for fid, pointer, negated, alternative in _rule_occurrences(node, path):
                result.setdefault(fid, []).append({
                    'rule_id': rule['id'], 'branch': branch, 'path': pointer,
                    'negated': negated, 'alternative': alternative,
                })
    return result


def _mapped_values(record, fields, resolver):
    result = []
    for field in fields:
        value = record.get(field)
        for item in value if isinstance(value, list) else [value]:
            if isinstance(item, str):
                concept = resolver(item)
                if concept:
                    result.append(concept)
    return _unique(result)


def _concepts(fact):
    subject = fact.get('subject', {})
    subjects = subject.get('items') or [subject]
    result = []
    for item in subjects:
        model = item.get('normalized', {})
        for role in CONCEPT_ROLES:
            if model.get(role):
                concept = {'role': role, 'id': model[role]}
                if concept not in result:
                    result.append(concept)
    return result


def build_fact_search_index(data):
    """Build one lookup per requirement/fact, regardless of measure reuse."""
    reviewed = {}
    assertion_model = data.get('classification_assertions', {})
    if isinstance(assertion_model, dict):
        for bundle in assertion_model.get('reviewed_fact_bundles', []):
            reviewed.setdefault(bundle.get('requirement_id'), set()).update(bundle.get('fact_ids', []))
    requirements = [r for r in data.get('requirements', [])
                    if r.get('lifecycle', {}).get('status') != 'superseded']
    topic_labels = {v['id']: v['label'] for v in data.get('vocabularies', {}).get('subject_model', {}).get('topics', [])}
    facts, exceptions, links = [], [], []
    topics = {}
    totals = Counter()
    no_fact_review = Counter()
    exception_review = Counter()
    for requirement in requirements:
        rid = requirement['id']
        authored = requirement.get('structured', {}).get('facts', [])
        by_id = {f['id']: f for f in authored}
        positions = _positions(requirement)
        if authored:
            totals['requirements_with_facts'] += 1
        else:
            totals['requirements_without_facts'] += 1
            no_fact_review[requirement.get('review', {}).get('status', 'unreviewed')] += 1
        for fact in authored:
            fid = fact['id']
            profile = fact.get('subject', {}).get('normalized', {})
            indexable, reason = fact_indexable(fact, requirement, reviewed_fact_ids=reviewed.get(rid, set()))
            status = profile.get('mapping_status', 'partial' if profile.get('topic') != 'other' else 'unresolved')
            reason_code = ('indexable' if indexable else
                           'unreviewed_pattern' if fact.get('extraction', {}).get('method') == 'pattern' and 'Pattern' in reason else
                           'excluded_interpretation')
            facts.append({
                'requirement_id': rid, 'fact_id': fid, 'indexable': indexable,
                'reason_code': reason_code, 'reason': reason, 'mapping_status': status,
                'rule_positions': positions.get(fid, []),
                'related_fact_ids': related_facts(requirement, fid),
                'events': _mapped_values(fact.get('temporal', {}), EVENT_FIELDS, canonical_event),
                'bases': _mapped_values(fact.get('scope', {}), BASIS_FIELDS, canonical_basis),
            })
            topic = profile.get('topic', 'other')
            counts = topics.setdefault(topic, Counter())
            for counter in (totals, counts):
                counter['facts'] += 1
                counter['indexable' if indexable else 'excluded'] += 1
                counter[status] += 1
            exception_review[fact.get('exception_status', 'unreviewed')] += 1
            for target in fact.get('temporal', {}).get('related_action_ids', []):
                links.append({'requirement_id': rid, 'source_fact_id': fid,
                              'target_fact_id': target,
                              'relation': ('time_constrains_action' if by_id.get(target, {}).get('kind') == 'action'
                                           else 'time_constrains_fact')})
            for target in fact.get('affects_fact_ids', []):
                links.append({'requirement_id': rid, 'source_fact_id': fid,
                              'target_fact_id': target, 'relation': 'affects_fact'})
            for exception in fact.get('exceptions', []):
                row = {
                    'requirement_id': rid, 'fact_id': fid, 'id': exception['id'],
                    'label': exception['label'], 'origin': 'inline',
                    'conditional': exception.get('conditional', False),
                    'applies_to': exception.get('applies_to', []),
                    'source_refs': exception.get('evidence', {}).get('source_refs', []),
                    'condition_fact_ids': exception.get('condition_fact_ids', []),
                    'rule_ids': exception.get('rule_ids', []),
                }
                if exception.get('concept'):
                    row['concept'] = dict(exception['concept'])
                exceptions.append(row)
        # A rule's exception is attached only to its explicit conclusion/body.
        # A concept elsewhere in the requirement is not an exception to all facts.
        for rule in requirement.get('structured', {}).get('rules', []):
            targets = _unique(fid for branch in ('then', 'body')
                              for fid, _, negated, _ in _rule_occurrences(rule.get(branch), '') if not negated)
            exception_ids = _unique(fid for fid, _, negated, _ in _rule_occurrences(rule.get('exception'), '') if not negated)
            for target in targets:
                if target not in by_id:
                    continue
                target_subject = by_id[target].get('subject', {})
                targets_local = [s['id'] for s in target_subject.get('items') or [target_subject] if s.get('id')]
                for exception_id in exception_ids:
                    exception = by_id.get(exception_id)
                    if not exception:
                        continue
                    for concept in _concepts(exception) or [None]:
                        # An author-linked inline exception and its AST are one
                        # assertion. Retain its canonical inline identity.
                        matching = [e for e in exceptions if e['requirement_id'] == rid and
                                    e['fact_id'] == target and e.get('concept') == concept and
                                    e['origin'] == 'inline' and rule['id'] in e['rule_ids']]
                        if matching:
                            for row in matching:
                                row['condition_fact_ids'] = _unique(row['condition_fact_ids'] + [exception_id])
                            continue
                        suffix = ':' + concept['role'] + ':' + concept['id'] if concept else ''
                        row = {
                            'requirement_id': rid, 'fact_id': target,
                            'id': 'rule:' + rule['id'] + ':' + exception_id + suffix,
                            'label': exception.get('subject', {}).get('label', exception_id),
                            'origin': 'rule', 'exception_fact_id': exception_id,
                            'conditional': True, 'applies_to': targets_local,
                            'source_refs': _unique(exception.get('evidence', {}).get('source_refs', []) + rule.get('evidence', {}).get('source_refs', [])),
                            'condition_fact_ids': [exception_id], 'rule_ids': [rule['id']],
                        }
                        if concept:
                            row['concept'] = concept
                        exceptions.append(row)
    keys = ('facts', 'indexable', 'excluded', 'mapped', 'partial', 'unresolved')
    coverage = {key: totals[key] for key in keys}
    coverage.update({key: totals[key] for key in ('requirements_with_facts', 'requirements_without_facts')})
    coverage['by_topic'] = [{'id': key, 'label': topic_labels.get(key, key),
                             **{name: values[name] for name in keys}}
                            for key, values in sorted(topics.items())]
    coverage['requirements_without_facts_review'] = dict(sorted(no_fact_review.items()))
    coverage['exception_review'] = {key: exception_review[key] for key in ('documented', 'reviewed_none', 'unreviewed')}
    return {'version': VERSION, 'facts': facts, 'exceptions': exceptions,
            'links': links, 'coverage': coverage}


def project_fact_search(data):
    data['fact_search_index'] = build_fact_search_index(data)
    return data


def validate_fact_search_index(data):
    """Reject stale/widened projections and dangling authored semantic edges."""
    errors = []
    requirements = {r['id']: r for r in data.get('requirements', [])}
    for requirement in requirements.values():
        facts = {f['id']: f for f in requirement.get('structured', {}).get('facts', [])}
        for fact in facts.values():
            for fid in fact.get('temporal', {}).get('related_action_ids', []):
                if fid not in facts:
                    errors.append(requirement['id'] + '/' + fact['id'] + ': temporal link must target a fact in the same requirement')
    expected = build_fact_search_index(data)
    if data.get('fact_search_index') != expected:
        errors.append('fact_search_index: generated retrieval terms, coverage or quality decisions differ from current canonical facts')
    return errors


def fact_search_definitions():
    """Schema for the disposable projection; authored fields live elsewhere."""
    identifier = {'type': 'string', 'minLength': 1}
    identifiers = {'type': 'array', 'uniqueItems': True, 'items': identifier}
    count = {'type': 'integer', 'minimum': 0}
    status = {'enum': ['mapped', 'partial', 'unresolved']}

    def closed(properties, required=None):
        return {'type': 'object', 'additionalProperties': False,
                'required': list(properties) if required is None else required,
                'properties': properties}

    position = closed({
        'rule_id': identifier, 'branch': {'enum': ['condition', 'then', 'body', 'exception', 'args']},
        'path': {'type': 'string', 'pattern': '^/structured/rules/[0-9]+/'},
        'negated': {'type': 'boolean'}, 'alternative': {'type': 'boolean'},
    })
    fact = closed({
        'requirement_id': identifier, 'fact_id': identifier, 'indexable': {'type': 'boolean'},
        'reason_code': {'enum': ['indexable', 'unreviewed_pattern', 'excluded_interpretation']},
        'reason': {'type': 'string'}, 'mapping_status': status,
        'rule_positions': {'type': 'array', 'items': position},
        'related_fact_ids': identifiers, 'events': identifiers, 'bases': identifiers,
    })
    exception_properties = {
        'requirement_id': identifier, 'fact_id': identifier, 'id': identifier,
        'label': identifier, 'origin': {'enum': ['inline', 'rule']},
        'exception_fact_id': identifier, 'conditional': {'type': 'boolean'},
        'concept': closed({'role': {'enum': list(CONCEPT_ROLES)}, 'id': identifier}),
        'applies_to': identifiers, 'source_refs': identifiers,
        'condition_fact_ids': identifiers, 'rule_ids': identifiers,
    }
    exception = closed(exception_properties,
                       [key for key in exception_properties if key not in ('exception_fact_id', 'concept')])
    link = closed({
        'requirement_id': identifier, 'source_fact_id': identifier, 'target_fact_id': identifier,
        'relation': {'enum': ['time_constrains_action', 'time_constrains_fact', 'affects_fact']},
    })
    counts = {key: count for key in ('facts', 'indexable', 'excluded', 'mapped', 'partial', 'unresolved')}
    topic = closed({'id': identifier, 'label': identifier, **counts})
    coverage = closed({
        **counts, 'requirements_with_facts': count, 'requirements_without_facts': count,
        'by_topic': {'type': 'array', 'items': topic},
        'requirements_without_facts_review': {'type': 'object', 'additionalProperties': count},
        'exception_review': closed({key: count for key in ('documented', 'reviewed_none', 'unreviewed')}),
    })
    return {'fact_search_index': closed({
        'version': {'const': VERSION}, 'facts': {'type': 'array', 'items': fact},
        'exceptions': {'type': 'array', 'items': exception},
        'links': {'type': 'array', 'items': link}, 'coverage': coverage,
    })}
