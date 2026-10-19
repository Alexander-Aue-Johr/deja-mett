"""Validate the compact review ledger against canonical sources, not hit counts."""
from collections import Counter

CONTEXT_STATUSES = ('reviewed_context', 'reviewed_available_context_only', 'not_reviewed')


def animal_review_schema():
    strings = {'type': 'array', 'uniqueItems': True, 'items': {'type': 'string', 'minLength': 1}}
    pages = {'type': 'array', 'uniqueItems': True, 'items': {'type': 'integer', 'minimum': 1}}
    document_pages = {'type': 'array', 'items': {'type': 'object', 'additionalProperties': False,
        'required': ['doc_id', 'pages'], 'properties': {'doc_id': {'type': 'string'}, 'pages': pages}}}
    note = {'type': 'object', 'additionalProperties': False, 'required': ['id', 'status', 'note'],
        'properties': {'id': {'type': 'string'}, 'status': {'type': 'string'}, 'note': {'type': 'string'},
            'measure_context_status': {'enum': list(CONTEXT_STATUSES)}, 'document_pages': document_pages,
            'terms': strings}}
    return {'type': 'object', 'additionalProperties': False,
        'required': ['review_version', 'animal_model_version', 'taxonomy_version', 'reviewed_at',
            'review_status', 'reviewer', 'scope_note', 'method', 'documents', 'measure_contexts',
            'derived_state_note', 'open_contexts', 'coverage_limits', 'candidate_dispositions'],
        'properties': {
            **{key: {'type': 'string', 'minLength': 1} for key in ['taxonomy_version', 'reviewer', 'scope_note', 'derived_state_note']},
            'review_version': {'const': '1.0.0'}, 'animal_model_version': {'const': '1.0.0'},
            'reviewed_at': {'type': 'string', 'format': 'date'},
            'review_status': {'enum': ['unreviewed', 'machine_reviewed', 'human_reviewed']},
            'method': strings,
            'documents': {'type': 'array', 'items': {'type': 'object', 'additionalProperties': False,
                'required': ['doc_id', 'pages', 'source_sha256', 'text_reviewed_ranges', 'layout_reviewed_pages'],
                'properties': {'doc_id': {'type': 'string'}, 'pages': {'type': 'integer', 'minimum': 1},
                    'source_sha256': {'type': 'string', 'pattern': '^[a-f0-9]{64}$'},
                    'text_reviewed_ranges': {'type': 'array', 'items': {'type': 'array', 'minItems': 2, 'maxItems': 2,
                        'items': {'type': 'integer', 'minimum': 1}}}, 'layout_reviewed_pages': pages}}},
            'measure_contexts': {'type': 'array', 'items': {'type': 'object', 'additionalProperties': False,
                'required': ['status', 'measure_ids', 'note'], 'properties': {
                    'status': {'enum': list(CONTEXT_STATUSES)}, 'measure_ids': strings, 'note': {'type': 'string'}}}},
            'open_contexts': {'type': 'array', 'items': {'type': 'object', 'additionalProperties': False,
                'required': ['id', 'status', 'measure_ids', 'requirement_ids', 'source_refs', 'reason'],
                'properties': {**{key: {'type': 'string', 'minLength': 1} for key in ['id', 'status', 'reason']},
                    'measure_ids': {**strings, 'minItems': 1}, 'requirement_ids': strings,
                    'source_refs': {**strings, 'minItems': 1}}}},
            'coverage_limits': {'type': 'array', 'items': note},
            'candidate_dispositions': {'type': 'array', 'items': note}}}


def validate_animal_review(data):
    review = data.get('animal_review')
    has_animals = any(a.get('scheme') == 'eurostat_animals'
                      for a in data.get('classification_assertions', {}).get('assertions', []))
    if review is None:
        return ['animal_review: missing compact review ledger'] if has_animals else []
    if not isinstance(review, dict):
        return ['animal_review: expected object']
    errors = []
    def check(value, message):
        if not value:
            errors.append('animal_review: ' + message)
    documents = {d['id']: d for d in data.get('documents', [])}
    measures = {m['id']: m for m in data.get('measures', [])}
    requirements = {r['id'] for r in data.get('requirements', [])}
    annotations = {a['id'] for a in data.get('annotations', [])}
    check(review.get('review_version') == '1.0.0', 'unsupported review version')
    check(review.get('animal_model_version') == data.get('classification_assertions', {}).get('animal_model_version'), 'assertion model version mismatch')
    versions = {v.get('taxonomy_version') for v in data.get('vocabularies', {}).get('eurostat_animals', [])}
    check(review.get('taxonomy_version') in versions, 'pinned taxonomy version mismatch')
    seen_docs = []
    for row in review.get('documents', []):
        doc_id = row.get('doc_id');seen_docs.append(doc_id);source = documents.get(doc_id)
        check(source is not None, 'unknown document ' + str(doc_id))
        if source is None:
            continue
        pages = source['page_count']
        check(row.get('pages') == pages, 'page count differs for ' + doc_id)
        check(row.get('source_sha256') == source['sha256'], 'source checksum differs for ' + doc_id)
        seen_pages = set()
        for pair in row.get('text_reviewed_ranges', []):
            valid = isinstance(pair, list) and len(pair) == 2 and all(type(n) is int for n in pair) and 1 <= pair[0] <= pair[1] <= pages
            check(valid, 'invalid reviewed range in ' + doc_id)
            if valid:
                batch = set(range(pair[0], pair[1] + 1));check(not batch & seen_pages, 'overlapping reviewed ranges in ' + doc_id);seen_pages |= batch
        visual = row.get('layout_reviewed_pages', [])
        check(all(type(n) is int and n in seen_pages for n in visual), 'layout review outside text-reviewed pages in ' + doc_id)
        check(len(visual) == len(set(visual)), 'duplicate visual page in ' + doc_id)
    check(Counter(seen_docs) == Counter(documents.keys()), 'each source document needs exactly one review entry')
    seen_measures = []
    for group in review.get('measure_contexts', []):
        check(group.get('status') in CONTEXT_STATUSES, 'unknown context review status')
        seen_measures.extend(group.get('measure_ids', []))
    check(Counter(seen_measures) == Counter(measures.keys()), 'each measure context must occur exactly once')
    seen_open = set()
    for row in review.get('open_contexts', []):
        identifier = row.get('id');check(identifier and identifier not in seen_open, 'missing or duplicate open context');seen_open.add(identifier)
        check(bool(row.get('reason')), 'open context needs a reason')
        check(bool(row.get('measure_ids')) and all(mid in measures for mid in row.get('measure_ids', [])), 'unknown open-context measure')
        check(all(rid in requirements for rid in row.get('requirement_ids', [])), 'unknown open-context requirement')
        check(bool(row.get('source_refs')) and all(aid in annotations for aid in row.get('source_refs', [])), 'unknown open-context evidence')
    for row in review.get('candidate_dispositions', []):
        for entry in row.get('document_pages', []):
            doc = documents.get(entry.get('doc_id'))
            check(doc is not None and all(type(n) is int and 1 <= n <= doc['page_count'] for n in entry.get('pages', [])), 'candidate disposition references an unknown page')
    return errors
