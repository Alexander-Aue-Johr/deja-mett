"""Current supplementary sources and a bounded inventory of unimported editions.

The inventory is deliberately separate from measures. It never creates search,
CSV or matrix entries. Document metadata remains the only download manifest.
"""
import re
from urllib.parse import urlparse


def document_provenance_schema():
    text = {'type': 'string', 'minLength': 1}
    return {'type': 'object', 'additionalProperties': False,
            'required': ['publisher', 'original_title', 'edition', 'original_url',
                         'download_url', 'retrieved_at'],
            'properties': {
                **{name: text for name in ('publisher', 'original_title', 'edition')},
                'original_url': {'type': 'string', 'pattern': r'^https?://'},
                'download_url': {'type': 'string', 'pattern': r'^https://'},
                'retrieved_at': {'type': 'string', 'pattern': r'^\d{4}-\d{2}-\d{2}$'},
                'alternative_urls': {'type': 'array', 'uniqueItems': True,
                                     'items': {'type': 'string', 'pattern': r'^https://'}},
            }}


def source_supplements_schema():
    text = {'type': 'string', 'minLength': 1}
    refs = {'type': 'array', 'uniqueItems': True, 'items': text}
    item = {'type': 'object', 'additionalProperties': False,
            'required': ['code', 'title', 'edition', 'pages', 'status'],
            'properties': {
                **{name: text for name in ('code', 'title', 'edition')},
                'pages': {'type': 'array', 'minItems': 1, 'uniqueItems': True,
                          'items': {'type': 'integer', 'minimum': 1}},
                'status': {'enum': ['not_imported', 'already_present', 'uncertain']},
                'existing_measure_ids': refs, 'note': text,
            }}
    source = {'type': 'object', 'additionalProperties': False,
              'required': ['document_id', 'purpose', 'measure_ids', 'inventory'],
              'properties': {'document_id': text, 'purpose': text, 'measure_ids': refs,
                             'inventory': {'type': 'array', 'items': item}}}
    return {'type': 'object', 'additionalProperties': False,
            'required': ['schema_version', 'sources'],
            'properties': {'schema_version': {'const': '1.0.0'},
                           'sources': {'type': 'array', 'items': source}}}


def validate_source_supplements(data):
    table = data.get('source_supplements')
    if table is None:
        return []
    errors = []

    def check(ok, message):
        if not ok:
            errors.append('source_supplements: ' + message)

    if not isinstance(table, dict):
        return ['source_supplements: must be an object']
    check(set(table) == {'schema_version', 'sources'}, 'unknown or missing property')
    check(table.get('schema_version') == '1.0.0', 'unsupported version')
    sources = table.get('sources')
    if not isinstance(sources, list):
        return errors + ['source_supplements: sources must be an array']
    documents = {d['id']: d for d in data.get('documents', [])}
    measures = {m['id']: m for m in data.get('measures', [])}
    seen = set()
    for row in sources:
        if not isinstance(row, dict):
            check(False, 'invalid source'); continue
        did = row.get('document_id')
        check(did in documents and did not in seen, f'unknown or duplicate document {did}')
        seen.add(did)
        check(set(row) == {'document_id', 'purpose', 'measure_ids', 'inventory'}, f'{did}: unknown or missing property')
        check(bool(row.get('purpose')), f'{did}: source purpose required')
        mids = row.get('measure_ids', [])
        check(isinstance(mids, list) and len(mids) == len(set(mids)) and set(mids) <= measures.keys(),
              f'{did}: invalid target measures')
        document = documents.get(did, {})
        digest = document.get('sha256', '')
        check(bool(re.fullmatch(r'[a-f0-9]{64}', digest)), f'{did}: original PDF SHA-256 required')
        check(not any(other_id != did and other.get('sha256') == digest
                      for other_id, other in documents.items()),
              f'{did}: duplicate PDF bytes must reuse the existing document')
        check(not any(other_id != did and other.get('url') == document.get('url')
                      for other_id, other in documents.items()),
              f'{did}: supplementary PDF path collides with another document')
        provenance = document.get('provenance', {})
        check(set(provenance) <= set(document_provenance_schema()['properties']), f'{did}: unknown provenance property')
        for name in document_provenance_schema()['required']:
            check(isinstance(provenance.get(name), str) and bool(provenance[name].strip()), f'{did}: missing {name}')
        for field, urls in (('original_url', [provenance.get('original_url', '')]),
                            ('download_url', [provenance.get('download_url', '')]),
                            ('alternative_urls', provenance.get('alternative_urls', []))):
            for url in urls:
                parsed = urlparse(str(url))
                check(parsed.scheme in (('http', 'https') if field == 'original_url' else ('https',))
                      and bool(parsed.hostname) and not parsed.username and not parsed.password,
                      f'{did}: invalid public {field}')
        check(bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}', provenance.get('retrieved_at', ''))), f'{did}: invalid retrieval date')
        check(bool(re.fullmatch(r'pdf/doc-supp-[a-z0-9-]+\.pdf', document.get('url', ''))), f'{did}: supplementary PDF path required')
        inventory = row.get('inventory', [])
        check(isinstance(inventory, list), f'{did}: inventory must be an array')
        item_keys = set()
        for item in inventory if isinstance(inventory, list) else []:
            if not isinstance(item, dict):
                check(False, f'{did}: invalid inventory item'); continue
            check(set(item) <= {'code', 'title', 'edition', 'pages', 'status', 'existing_measure_ids', 'note'},
                  f'{did}: unknown inventory property')
            check(all(isinstance(item.get(key), str) and item[key].strip() for key in ('code', 'title', 'edition')),
                  f'{did}: inventory code, title and edition required')
            pages = item.get('pages', [])
            check(isinstance(pages, list) and bool(pages) and len(pages) == len(set(pages))
                  and all(type(p) is int and 1 <= p <= document.get('page_count', 0) for p in pages),
                  f'{did}: invalid inventory page')
            identity = (item.get('code'), item.get('edition'), tuple(pages))
            check(identity not in item_keys, f'{did}: duplicate inventory edition')
            item_keys.add(identity)
            status = item.get('status')
            check(status in {'not_imported', 'already_present', 'uncertain'}, f'{did}: invalid inventory status')
            existing = item.get('existing_measure_ids', [])
            check(set(existing) <= measures.keys() and len(existing) == len(set(existing)), f'{did}: unknown existing edition')
            check(status != 'already_present' or bool(existing), f'{did}: existing edition needs measure reference')
            check(status != 'not_imported' or not existing, f'{did}: unimported edition cannot claim an existing measure')
    return errors
