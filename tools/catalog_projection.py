"""Deterministic browser indexes derived from authored catalogue references.

Annotation owners are reverse links, never a second editable source of truth.
Only a field's displayed evidence owns a rectangle: provenance parents and
retired snapshots do not create additional dashboard or measure assignments.
"""
from collections import Counter

try:
    from .classification_rules import ast_occurrences, fact_applies
except ImportError:
    from classification_rules import ast_occurrences, fact_applies


def measure_region_ids(measure):
    """Country membership of one measure; legacy records retain their primary region."""
    values = measure.get('region_ids')
    if not isinstance(values, list):
        values = [measure.get('region')]
    return list(dict.fromkeys(value for value in values if isinstance(value, str) and value))


def validate_measure_regions(data):
    """Reject an explicit scope that is empty, duplicated, unknown or loses region."""
    known = {row['id'] for row in data.get('regions', [])}
    errors = []
    for measure in data.get('measures', []):
        if 'region_ids' not in measure:
            continue
        label = measure.get('id', '<measure>') + ': region_ids'
        values = measure['region_ids']
        if not isinstance(values, list) or not values:
            errors.append(label + ' must be a non-empty array')
            continue
        if any(not isinstance(value, str) or value not in known for value in values):
            errors.append(label + ' contains an unknown region')
        strings = [value for value in values if isinstance(value, str)]
        if len(strings) != len(set(strings)):
            errors.append(label + ' contains duplicate regions')
        if measure.get('region') not in values:
            errors.append(label + ' must contain the primary region')
    return errors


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
    projected_targets = {}
    if 'classification_context_index' in data:
        for mid, entries in data['classification_context_index'].get('by_measure', {}).items():
            for aid in entries:
                projected_targets.setdefault(aid, []).append(mid)
    for assertion in assertions:
        rid = assertion.get('requirement_id')
        requirement = requirements.get(rid)
        if rid is not None and requirement is None:
            continue
        facts = {f['id']: f for f in (requirement or {}).get('structured', {}).get('facts', [])}
        fids = _unique([assertion.get('fact_id'), *assertion.get('facet_fact_ids', [])])
        if any(fid not in facts for fid in fids):
            continue
        for mid in _unique(projected_targets.get(assertion['id'], assertion.get('measure_ids', []))):
            if mid not in measures or (rid is not None and rid not in active_links[mid]):
                continue
            if any(not fact_applies(facts[fid], measures[mid]) for fid in fids):
                continue
            add(assertion.get('source_refs', []), mid,
                'classification-assertion:' + assertion['id'], 'classification_assertion',
                (assertion.get('class_id') or assertion.get('context', {}).get('mention', 'Offene Zuordnung')) + ' · ' + assertion.get('rationale', ''))
    for issue in data.get('classification_review', {}).get('open_contexts', []):
        for mid in issue.get('measure_ids', []):
            if mid in measures:
                add(issue.get('source_refs', []), mid, 'classification-review-open:' + issue['id'],
                    'classification_review', 'Offene Klassifikationsfrage: ' + issue.get('reason', ''))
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


def current_catalog_stats(data):
    """Current counts after classification and relation projection.

    Classification measure links count authored assertion.measure_ids entries,
    including open or explicitly non-applicable statements. They never count
    additional inherited index entries. Source facts are distinct PRIMARY
    (requirement_id, fact_id) references, without companion facet facts.

    CSP assignment counts use the existing supported/applicable compatibility
    projection, independently of label preferences. "Unresolved" here is its
    complement: measures without any established CSP code, not the number of
    individual open candidates. Source rectangles count stored boxes, without
    geometrically merging different annotations or requiring a visible owner.
    """
    annotations = data.get('annotations', [])
    active_annotations = [a for a in annotations if _active(a) and not a.get('historical_only')]
    measures = data.get('measures', [])
    all_requirements = data.get('requirements', [])
    active_requirements = [r for r in all_requirements if _active(r)]
    requirements = {r['id'] for r in active_requirements}
    facts = [f for r in active_requirements for f in r.get('structured', {}).get('facts', [])]
    facets = [c for r in active_requirements for c in r.get('constraints', [])]
    subjects = [f.get('subject', {}).get('normalized') for f in facts]
    subjects = [s for s in subjects if isinstance(s, dict)]
    links = {(m['id'], rid) for m in measures for rid in m.get('requirement_ids', [])
             if rid in requirements}
    applicability = data.get('requirement_applicability', {})
    assignments = [a for a in applicability.get('assignments', []) if _active(a)]
    scopes = {(mid, a['requirement_id']): a.get('scope', 'unresolved')
              for a in assignments for mid in a.get('measure_ids', [])}
    index = data.get('classification_assertions', {})
    assertions = index if isinstance(index, list) else index.get('assertions', [])
    assertions = [a for a in assertions if _active(a)]
    csp_assigned = sum(any(c.get('scheme') == 'jrc_csp' and c.get('class_ids')
                           for c in m.get('classifications', [])) for m in measures)
    return {
        'measure_records': len(measures),
        'live_records': sum(_active(m) and m.get('status') != 'placeholder' for m in measures),
        'unique_requirements': len(all_requirements),
        'active_requirements': len(active_requirements),
        'structured_requirements': sum(bool(r.get('structured', {}).get('facts')) for r in active_requirements),
        'structured_facts': len(facts),
        'structured_rules': sum(len(r.get('structured', {}).get('rules', [])) for r in active_requirements),
        'requirements_with_filter_facets': sum(bool(r.get('constraints')) for r in active_requirements),
        'filter_facets': len(facets),
        'source_context_records': sum(r.get('role') == 'source_context' for r in active_requirements),
        'substantive_requirement_records': sum(r.get('role') != 'source_context' for r in active_requirements),
        'review_statuses': dict(sorted(Counter(r.get('review', {}).get('status', 'unreviewed') for r in active_requirements).items())),
        'record_scopes': dict(sorted(Counter(m.get('record_scope', 'measure') for m in measures).items())),
        'normalized_subject_facts': len(subjects),
        'normalized_subject_facets': sum(isinstance(c.get('subject_model'), dict) for c in facets),
        'original_subject_labels': len({f.get('subject', {}).get('label') for f in facts if f.get('subject', {}).get('label')}),
        'subject_topic_groups': len({s['topic'] for s in subjects if s.get('topic')}),
        'subject_model_statuses': dict(sorted(Counter(s.get('status', 'unresolved') for s in subjects).items())),
        'annotations': len(annotations),
        'active_annotations': len(active_annotations),
        'annotation_text_boxes': sum(len(a.get('boxes', [])) for a in annotations),
        'active_annotation_text_boxes': sum(len(a.get('boxes', [])) for a in active_annotations),
        'relations': len(data.get('relations', [])),
        'measure_requirement_links': len(links),
        'applicability_groups': sum(_active(g) for g in applicability.get('groups', [])),
        'applicability_assignments': len(assignments),
        'requirement_links_by_scope': dict(sorted(Counter(scopes.get(link, 'unresolved') for link in links).items())),
        'classification_assertions': len(assertions),
        'classification_assertions_by_scheme': dict(sorted(Counter(a['scheme'] for a in assertions).items())),
        'fact_bound_classification_assertions': sum(bool(a.get('fact_id')) for a in assertions),
        'classification_source_facts': len({(a.get('requirement_id'), a['fact_id'])
                                            for a in assertions if a.get('fact_id')}),
        'classification_measure_links': sum(len(a.get('measure_ids', [])) for a in assertions),
        'measures_with_classification_evidence': len({mid for a in assertions for mid in a.get('measure_ids', [])}),
        'jrc_csp_assigned_measures': csp_assigned,
        'jrc_csp_unresolved_measures': len(measures) - csp_assigned,
    }


def project_catalog_stats(data):
    """Refresh only current derived metrics; unrelated metadata stays intact."""
    data['stats'] = {**data.get('stats', {}), **current_catalog_stats(data)}
    return data
