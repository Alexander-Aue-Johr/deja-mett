"""Deterministic browser indexes derived from authored catalogue references.

Annotation owners are reverse links, never a second editable source of truth.
Only a field's displayed evidence owns a rectangle: provenance parents and
retired snapshots do not create additional dashboard or measure assignments.
"""
try:
    from .classification_rules import ast_occurrences, fact_applies
except ImportError:
    from classification_rules import ast_occurrences, fact_applies


def _active(value):
    return value.get('lifecycle', {}).get('status') != 'superseded'


def _unique(values):
    return list(dict.fromkeys(value for value in (values or ()) if value))


def _label(value):
    return str(value or '')[:160]


def _fact_refs(fact, requirement):
    """The same evidence bundle used by requirementStructuredView in the UI."""
    evidence = fact.get('evidence') or {}
    source_refs = evidence.get('source_refs')
    refs = list((requirement.get('source_refs') or []) if source_refs is None else source_refs)
    refs.extend(evidence.get('context_source_refs') or [])
    for exception in fact.get('exceptions', []):
        refs.extend((exception.get('evidence') or {}).get('source_refs') or [])
    return _unique(refs) or requirement.get('source_refs', [])


def _rule_fact_ids(rule):
    result = [item[0] for field in ('condition', 'then', 'body', 'exception')
              for item in ast_occurrences(rule.get(field))]
    for node in rule.get('args', []):
        result.extend(item[0] for item in ast_occurrences(node))
    return _unique(result)


def annotation_owner_index(data):
    """Return reverse evidence links in input order, without mutating data.

    Cost is linear in the authored links plus the resulting owner records.
    Every target belongs to an explicit measure/requirement or assertion link;
    merely sharing a document, parent annotation or text never grants ownership.
    """
    annotations = {a['id']: a for a in data.get('annotations', [])}
    owners = {aid: {} for aid in annotations}
    measures = {m['id']: m for m in data.get('measures', [])}
    requirements = {r['id']: r for r in data.get('requirements', []) if _active(r)}
    active_links = {mid: set(m.get('requirement_ids', [])) & requirements.keys()
                    for mid, m in measures.items()}

    def add(refs, mid, field_id, kind, label):
        owner = {'measure_id': mid, 'field_id': field_id,
                 'kind': kind, 'label': _label(label)}
        for aid in _unique(refs):
            if aid in annotations and not annotations[aid].get('historical_only'):
                owners[aid].setdefault((mid, field_id, kind), owner)

    assignments = {}
    for assignment in data.get('requirement_applicability', {}).get('assignments', []):
        if not _active(assignment):
            continue
        rid = assignment.get('requirement_id')
        for mid in assignment.get('measure_ids', []):
            assignments[(mid, rid)] = assignment

    for mid, measure in measures.items():
        for field in ('title', 'code', 'summary'):
            add(measure.get(field + '_source_refs', []), mid, field, field, measure.get(field))
        for payment in measure.get('payments', []):
            add(payment.get('source_refs', []), mid, payment['id'], 'payment', payment.get('label'))
        for classification in measure.get('classifications', []):
            scheme = classification['scheme']
            add(classification.get('source_refs', []), mid, 'classification-' + scheme,
                'classification', classification.get('rationale') or scheme)
            by_class = {item['class_id']: item for item in classification.get('evidence_by_class', [])}
            for class_id in classification.get('class_ids', []):
                evidence = by_class.get(class_id, classification)
                add(evidence.get('source_refs', classification.get('source_refs', [])),
                    mid, 'classification-' + class_id, 'classification', class_id)
        for animal in measure.get('animal_types', []):
            add(measure.get('animal_source_refs', {}).get(animal, []), mid,
                'animal-' + animal, 'animal', 'Tierbezug: ' + animal)
        for rid in measure.get('requirement_ids', []):
            requirement = requirements.get(rid)
            if requirement is None:
                continue
            refs = requirement.get('source_refs', [])
            kind = 'source_context' if requirement.get('role') == 'source_context' else 'requirement'
            add(refs, mid, rid, kind, requirement.get('text'))
            assignment = assignments.get((mid, rid))
            if assignment is not None:
                add(assignment.get('source_refs') or refs, mid, 'scope:' + rid,
                    'requirement_scope', 'Geltungsbereich: ' + assignment.get('scope', 'unresolved'))
            structured = requirement.get('structured', {})
            facts = {fact['id']: fact for fact in structured.get('facts', [])}
            for fid, fact in facts.items():
                if fact_applies(fact, measure):
                    add(_fact_refs(fact, requirement), mid, fid, 'structured_fact',
                        fact.get('subject', {}).get('label') or fid)
            for rule in structured.get('rules', []):
                referenced = _rule_fact_ids(rule)
                if any(not fact_applies(facts[fid], measure) for fid in referenced if fid in facts):
                    continue
                rule_refs = rule.get('evidence', {}).get('source_refs', [])
                if not rule_refs:
                    rule_refs = _unique(aid for fid in referenced if fid in facts
                                        for aid in facts[fid].get('evidence', {}).get('source_refs', []))
                add(rule_refs or refs, mid, rule['id'], 'structured_rule',
                    rule.get('label') or 'Regel: ' + rule.get('kind', rule['id']))
            for i, constraint in enumerate(requirement.get('constraints', [])):
                if not constraint.get('fact_id') and fact_applies(constraint, measure):
                    add(constraint.get('source_refs', refs), mid, 'constraint:' + rid + ':' + str(i),
                        'constraint', constraint.get('context') or constraint.get('subject'))

    for relation in data.get('relations', []):
        for mid in _unique([relation.get('from'), relation.get('to')]):
            if mid in measures:
                add(relation.get('source_refs', []), mid, relation['id'],
                    'relation', relation.get('description'))

    model = data.get('classification_assertions', {})
    assertions = model if isinstance(model, list) else model.get('assertions', [])
    for assertion in assertions:
        rid = assertion.get('requirement_id')
        requirement = requirements.get(rid)
        if rid is not None and requirement is None:
            continue
        facts = {f['id']: f for f in (requirement or {}).get('structured', {}).get('facts', [])}
        fids = _unique([assertion.get('fact_id'), *assertion.get('facet_fact_ids', [])])
        if any(fid not in facts for fid in fids):
            continue
        for mid in _unique(assertion.get('measure_ids', [])):
            if mid not in measures or (rid is not None and rid not in active_links[mid]):
                continue
            if any(not fact_applies(facts[fid], measures[mid]) for fid in fids):
                continue
            add(assertion.get('source_refs', []), mid,
                'classification-assertion:' + assertion['id'], 'classification_assertion',
                (assertion.get('class_id') or assertion.get('animal_context', {}).get('mention', 'Tiernennung')) + ' · ' + assertion.get('rationale', ''))
    for issue in data.get('animal_review', {}).get('open_contexts', []):
        for mid in issue.get('measure_ids', []):
            if mid in measures:
                add(issue.get('source_refs', []), mid, 'animal-review-open:' + issue['id'],
                    'animal_review', 'Offene Tierfrage: ' + issue.get('reason', ''))
    return {aid: list(items.values()) for aid, items in owners.items()}


def project_annotation_owners(data):
    """Attach disposable owners to loaded runtime records, replacing stale caches."""
    index = annotation_owner_index(data)
    for annotation in data.get('annotations', []):
        annotation['owners'] = index[annotation['id']]
    return data


def validate_annotation_owners(data):
    """Detect stale, invented, missing or widened reverse links in a projection."""
    expected = annotation_owner_index(data)
    return ['annotations: ' + annotation['id'] + ': owners differ from current source references'
            for annotation in data.get('annotations', [])
            if annotation.get('owners') != expected[annotation['id']]]
