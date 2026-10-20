"""Current source-review limits and coverage, without assignment history copies.

The authored document status records what was actually accessible in this
review. Measure/document coverage is rebuilt from current source links; it is
not an editable list that can silently forget new measures or source files.
"""
import re

SOURCE_STATUSES = ('available_original', 'missing_original', 'unreadable_original')
REVIEW_STATUSES = ('unreviewed', 'retained_excerpts', 'pdf_text', 'pdf_text_and_layout')


def classification_review_schema():
    refs = {'type': 'array', 'items': {'type': 'string', 'minLength': 1}, 'uniqueItems': True}
    document = {'type': 'object', 'additionalProperties': False,
                'required': ['document_id', 'source_status', 'review_status'], 'properties': {
                    'document_id': {'type': 'string'}, 'source_status': {'enum': list(SOURCE_STATUSES)},
                    'review_status': {'enum': list(REVIEW_STATUSES)},
                    'pdf_reviewed_ranges': {'type': 'array', 'items': {'type': 'array', 'minItems': 2, 'maxItems': 2,
                                            'items': {'type': 'integer', 'minimum': 1}}},
                    'note': {'type': 'string'},
                }}
    issue = {'type': 'object', 'additionalProperties': False,
             'required': ['id', 'status', 'reason'], 'properties': {
                 'id': {'type': 'string', 'minLength': 1},
                 'status': {'enum': ['edition_scope_open', 'case_dependent', 'mapping_open',
                                     'source_missing', 'applicability_open', 'open']},
                 'measure_ids': refs, 'requirement_ids': refs, 'source_refs': refs,
                 'scheme': {'enum': ['capri', 'jrc', 'jrc_csp', 'eurostat_animals']},
                 'reason': {'type': 'string', 'minLength': 1},
                 'secured': {'type': 'string', 'minLength': 1},
                 'dependency': {'type': 'string', 'minLength': 1},
                 'resolution': {'type': 'string', 'minLength': 1},
             }}
    changes = {'type': 'object', 'additionalProperties': False, 'properties': {
        scheme: {'type': 'object', 'additionalProperties': False, 'properties': {
            key: {'type': 'integer', 'minimum': 0} for key in ('added', 'corrected', 'removed', 'open')}}
        for scheme in ('capri', 'jrc', 'jrc_csp', 'eurostat_animals')}}
    return {'type': 'object', 'additionalProperties': False,
            'required': ['schema_version', 'reviewed_at', 'method', 'scope_note', 'documents', 'open_contexts', 'coverage_limits'],
            'properties': {
                'schema_version': {'enum': ['1.0.0', '1.1.0']},
                'reviewed_at': {'type': 'string', 'pattern': r'^\d{4}-\d{2}-\d{2}$'},
                'method': {'type': 'string', 'minLength': 1},
                'scope_note': {'type': 'string', 'minLength': 1},
                'documents': {'type': 'array', 'items': document},
                'open_contexts': {'type': 'array', 'items': issue},
                'coverage_limits': {'type': 'array', 'items': {'type': 'string', 'minLength': 1}},
                'changes': changes,
            }, 'allOf': [{
                'if': {'properties': {'schema_version': {'const': '1.1.0'}}},
                'then': {'properties': {'open_contexts': {'items': {
                    'required': ['scheme', 'measure_ids', 'source_refs', 'secured', 'dependency', 'resolution'],
                    'properties': {'measure_ids': {'minItems': 1}, 'source_refs': {'minItems': 1}},
                }}}},
            }]}


def coverage_schema():
    return {'type': 'object', 'additionalProperties': False,
            'required': ['schema_version', 'documents', 'measures', 'summary'], 'properties': {
                'schema_version': {'const': '1.0.0'},
                'documents': {'type': 'array', 'items': {'type': 'object', 'required': [
                    'document_id', 'expected_pages', 'pdf_reviewed_pages', 'source_status',
                    'review_status', 'measure_ids', 'referenced_pages', 'assertion_count']}},
                'measures': {'type': 'array', 'items': {'type': 'object', 'required': [
                    'measure_id', 'document_ids', 'assertion_count', 'requirement_count',
                    'original_pdf_review_complete', 'open_assertion_count']}},
                'summary': {'type': 'object', 'required': ['document_count', 'measure_count',
                    'expected_pages', 'pdf_reviewed_pages', 'original_pdf_review_complete']},
            }}


def _reviewed_pages(row, maximum):
    pages = set()
    for item in row.get('pdf_reviewed_ranges', []):
        if isinstance(item, list) and len(item) == 2 and all(type(n) is int for n in item):
            start, end = item
            if 1 <= start <= end <= maximum:
                pages.update(range(start, end + 1))
    return pages


def classification_coverage(data):
    """Enumerate every current measure and every original document metadata row."""
    documents = {d['id']: d for d in data.get('documents', [])}
    statuses = {d['document_id']: d for d in data.get('classification_review', {}).get('documents', [])}
    annotations = {a['id']: a for a in data.get('annotations', []) if not a.get('historical_only')}
    measures = {m['id']: m for m in data.get('measures', [])}
    mdocs = {mid: set(m.get('source_documents', [])) for mid, m in measures.items()}
    dmeasures = {did: set() for did in documents}
    referenced_pages = {did: set() for did in documents}
    for annotation in annotations.values():
        doc = annotation.get('doc')
        if doc not in documents:
            continue
        for owner in annotation.get('owners', []):
            mid = owner.get('measure_id')
            if mid in measures:
                mdocs[mid].add(doc)
                dmeasures[doc].add(mid)
        if annotation.get('owners'):
            referenced_pages[doc].add(annotation.get('page'))
    acount = {mid: 0 for mid in measures}
    open_count = {mid: 0 for mid in measures}
    by_scheme = {mid: {} for mid in measures}
    dassertions = {did: set() for did in documents}
    projected_targets = {}
    for mid, entries in data.get('classification_context_index', {}).get('by_measure', {}).items():
        for aid in entries:
            projected_targets.setdefault(aid, []).append(mid)
    for assertion in data.get('classification_assertions', {}).get('assertions', []):
        docs = {annotations[ref]['doc'] for ref in assertion.get('source_refs', []) if ref in annotations}
        for did in docs & documents.keys():
            dassertions[did].add(assertion['id'])
        context = assertion.get('context', {})
        for mid in projected_targets.get(assertion['id'], assertion.get('measure_ids', [])):
            if mid not in measures:
                continue
            acount[mid] += 1
            scheme = assertion.get('scheme')
            by_scheme[mid][scheme] = by_scheme[mid].get(scheme, 0) + 1
            if context.get('mapping_status') in {'open', 'unmapped'} or context.get('review', {}).get('taxonomy') in {'open', 'unreviewed'}:
                open_count[mid] += 1
            mdocs[mid].update(docs)
    for mid, docs in mdocs.items():
        for did in docs & documents.keys():
            dmeasures[did].add(mid)
    document_rows = []
    complete = {}
    for did, document in documents.items():
        row = statuses.get(did, {})
        page_count = document.get('page_count', 0)
        reviewed = _reviewed_pages(row, page_count)
        complete[did] = (row.get('source_status') == 'available_original'
                         and row.get('review_status') in {'pdf_text', 'pdf_text_and_layout'}
                         and len(reviewed) == page_count and page_count > 0)
        document_rows.append({'document_id': did, 'expected_pages': page_count,
                              'pdf_reviewed_pages': len(reviewed),
                              'source_status': row.get('source_status', 'missing_original'),
                              'review_status': row.get('review_status', 'unreviewed'),
                              'measure_ids': sorted(dmeasures[did]),
                              'referenced_pages': sorted(p for p in referenced_pages[did] if isinstance(p, int)),
                              'assertion_count': len(dassertions[did])})
    measure_rows = [{'measure_id': mid, 'document_ids': sorted(mdocs[mid]),
                     'assertion_count': acount[mid], 'by_scheme': by_scheme[mid],
                     'requirement_count': len(measure.get('requirement_ids', [])),
                     'open_assertion_count': open_count[mid],
                     'original_pdf_review_complete': bool(mdocs[mid]) and all(complete.get(did, False) for did in mdocs[mid])}
                    for mid, measure in measures.items()]
    return {'schema_version': '1.0.0', 'documents': document_rows, 'measures': measure_rows,
            'summary': {'document_count': len(documents), 'measure_count': len(measures),
                        'expected_pages': sum(d.get('page_count', 0) for d in documents.values()),
                        'pdf_reviewed_pages': sum(row['pdf_reviewed_pages'] for row in document_rows),
                        'original_pdf_review_complete': bool(complete) and all(complete.values())}}


def project_classification_coverage(data):
    if 'classification_review' in data:
        data['classification_coverage'] = classification_coverage(data)
    return data


def validate_classification_review(data):
    review = data.get('classification_review')
    if review is None:
        return ['classification_review: current source review is required'] if data.get('classification_assertions', {}).get('context_model_version') else []
    if not isinstance(review, dict):
        return ['classification_review: must be an object']
    errors = []

    def check(ok, message):
        if not ok:
            errors.append('classification_review: ' + message)

    check(set(review) <= set(classification_review_schema()['properties']), 'unknown review property')
    check(review.get('schema_version') in {'1.0.0', '1.1.0'}, 'unsupported version')
    check(bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(review.get('reviewed_at', '')))), 'review date missing')
    check(bool(review.get('method')) and bool(review.get('scope_note')), 'review method and scope required')
    documents = {d['id']: d for d in data.get('documents', [])}
    rows = review.get('documents', [])
    check(isinstance(rows, list), 'documents must be an array')
    keys = [row.get('document_id') for row in rows if isinstance(row, dict)] if isinstance(rows, list) else []
    check(len(keys) == len(set(keys)) and set(keys) == set(documents), 'every original document needs exactly one current review status')
    for row in rows if isinstance(rows, list) else []:
        if not isinstance(row, dict):
            check(False, 'invalid document review'); continue
        doc = documents.get(row.get('document_id'))
        check(row.get('source_status') in SOURCE_STATUSES, 'invalid source status')
        check(row.get('review_status') in REVIEW_STATUSES, 'invalid document review status')
        if doc:
            for value in row.get('pdf_reviewed_ranges', []):
                check(isinstance(value, list) and len(value) == 2 and all(type(x) is int for x in value)
                      and 1 <= value[0] <= value[1] <= doc.get('page_count', 0), 'invalid PDF review page range')
        if row.get('source_status') != 'available_original':
            check(not row.get('pdf_reviewed_ranges'), 'missing/unreadable original cannot have newly reviewed PDF pages')
            check(row.get('review_status') not in {'pdf_text', 'pdf_text_and_layout'}, 'missing PDF cannot be reported as PDF reviewed')
    annotations = {a['id'] for a in data.get('annotations', [])}
    measures = {m['id'] for m in data.get('measures', [])}
    requirements = {r['id'] for r in data.get('requirements', [])}
    issues = review.get('open_contexts', [])
    check(isinstance(issues, list), 'open_contexts must be an array')
    seen = set()
    for issue in issues if isinstance(issues, list) else []:
        if not isinstance(issue, dict):
            check(False, 'invalid open context'); continue
        check(bool(issue.get('id')) and issue.get('id') not in seen and bool(issue.get('reason')), 'open issue needs a distinct ID and reason')
        check(set(issue) <= set(classification_review_schema()['properties']['open_contexts']['items']['properties']), 'unknown open context property')
        check(issue.get('status') in {'edition_scope_open', 'case_dependent', 'mapping_open', 'source_missing', 'applicability_open', 'open'}, 'invalid open context status')
        if review.get('schema_version') == '1.1.0':
            check(issue.get('scheme') in {'capri', 'jrc', 'jrc_csp', 'eurostat_animals'}, 'open issue needs a classification system')
            check(bool(issue.get('measure_ids')) and bool(issue.get('source_refs')), 'open issue needs measure and source references')
            check(all(isinstance(issue.get(field), str) and issue[field].strip()
                      for field in ('secured', 'dependency', 'resolution')), 'open issue needs secured part, dependency and resolution')
        seen.add(issue.get('id'))
        check(set(issue.get('measure_ids', [])) <= measures, 'open issue references unknown measure')
        check(set(issue.get('requirement_ids', [])) <= requirements, 'open issue references unknown requirement')
        check(set(issue.get('source_refs', [])) <= annotations, 'open issue references unknown evidence')
    if 'classification_coverage' in data:
        check(data['classification_coverage'] == classification_coverage(data), 'coverage differs from current source/measure links')
    else:
        check(False, 'derived coverage is missing')
    return errors
