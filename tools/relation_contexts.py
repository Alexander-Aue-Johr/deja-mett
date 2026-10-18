"""Normalize repeated, source-bound relation descriptions without inferring rules.

Only complete, identical descriptor objects may share a context. Edge identity,
origin and destination stay on each relation. The browser receives an expanded
copy; JSON inspection continues to address the authored edge and shared context.
"""
import copy
import hashlib
import json
from collections import Counter


EDGE_FIELDS = frozenset({'id', 'from', 'to', 'context_ref'})
DESCRIPTOR_FIELDS = frozenset({'type', 'status', 'scope', 'description', 'source_refs'})


def _fingerprint(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def _context_index(model):
    if model is None:
        return {}
    if not isinstance(model, dict) or set(model) != {'schema_version', 'contexts'}:
        raise ValueError('relation_contexts: schema_version and contexts required')
    if model['schema_version'] != '1.0' or not isinstance(model['contexts'], list):
        raise ValueError('relation_contexts: unsupported version or malformed contexts')
    result = {}
    signatures = set()
    for context in model['contexts']:
        if not isinstance(context, dict) or set(context) != {'id', 'values'}:
            raise ValueError('relation_contexts: context needs exactly id and values')
        identifier = context['id']
        values = context['values']
        if not isinstance(identifier, str) or not identifier or identifier in result:
            raise ValueError('relation_contexts: missing or duplicate context ID')
        if not isinstance(values, dict) or not values or EDGE_FIELDS & set(values):
            raise ValueError(identifier + ': context must not redefine edge identity or another context')
        if not DESCRIPTOR_FIELDS <= set(values):
            raise ValueError(identifier + ': context is missing relation descriptors or evidence')
        if any(not isinstance(values[field], str) or not values[field]
               for field in ('type', 'status', 'scope', 'description')):
            raise ValueError(identifier + ': relation descriptors must be nonempty strings')
        refs = values['source_refs']
        if not isinstance(refs, list) or not refs or any(not isinstance(ref, str) or not ref for ref in refs):
            raise ValueError(identifier + ': context needs explicit PDF source references')
        if len(refs) != len(set(refs)):
            raise ValueError(identifier + ': duplicate context source reference')
        signature = _fingerprint(values)
        if signature in signatures:
            raise ValueError(identifier + ': duplicate descriptor context')
        signatures.add(signature)
        result[identifier] = values
    return result


def expand_relations(relations, model=None):
    """Return independent expanded copies, rejecting unknown refs and overrides.

    Expansion is idempotent so validators can also inspect browser projections.
    A field on an expanded edge must exactly equal its context; there is no
    precedence rule that could silently replace a condition or PDF citation.
    """
    contexts = _context_index(model)
    if not isinstance(relations, list):
        raise ValueError('relations: expected an array')
    result = []
    used = set()
    for relation in relations:
        if not isinstance(relation, dict):
            raise ValueError('relations: each relation must be an object')
        if 'context_ref' not in relation:
            result.append(copy.deepcopy(relation))
            continue
        identifier = relation.get('id', '<relation>')
        ref = relation['context_ref']
        if not isinstance(ref, str) or ref not in contexts:
            raise ValueError(str(identifier) + ': unknown relation context ' + str(ref))
        if not {'id', 'from', 'to'} <= set(relation):
            raise ValueError(str(identifier) + ': contextual edge needs id, from and to')
        values = contexts[ref]
        for key in set(relation) - EDGE_FIELDS:
            if key not in values or _fingerprint(relation[key]) != _fingerprint(values[key]):
                raise ValueError(str(identifier) + ': relation context override is not allowed: ' + key)
        result.append({**copy.deepcopy(values), **copy.deepcopy(relation)})
        used.add(ref)
    if used != set(contexts):
        raise ValueError('relation_contexts: unreferenced contexts: ' + ', '.join(sorted(set(contexts) - used)))
    return result


def validate_relation_contexts(data):
    """Validate normalized data or its expanded build projection."""
    try:
        expand_relations(data.get('relations', []), data.get('relation_contexts'))
    except (TypeError, ValueError) as error:
        return [str(error)]
    return []


def compact_relations(relations):
    """Share exact descriptor bundles occurring at least twice, in stable order.

    This is normalization, not content matching: equal text with different
    evidence, status, edition, calculation or conditions stays separate.
    """
    if any('context_ref' in relation for relation in relations):
        raise ValueError('Expand relation contexts before compacting them again')
    descriptors = [{key: value for key, value in relation.items() if key not in EDGE_FIELDS}
                   for relation in relations]
    signatures = [_fingerprint(value) for value in descriptors]
    counts = Counter(signatures)
    context_by_signature = {}
    contexts = []
    compact = []
    identifiers = set()
    for relation, values, signature in zip(relations, descriptors, signatures):
        if counts[signature] < 2 or not values:
            compact.append(copy.deepcopy(relation))
            continue
        if not {'id', 'from', 'to'} <= set(relation):
            raise ValueError('Contextual edge needs id, from and to')
        if signature not in context_by_signature:
            identifier = 'relctx-' + hashlib.sha256(signature.encode('utf-8')).hexdigest()[:12]
            if identifier in identifiers:
                raise ValueError('Relation context identifier collision')
            identifiers.add(identifier)
            context_by_signature[signature] = identifier
            contexts.append({'id': identifier, 'values': copy.deepcopy(values)})
        edge = {key: copy.deepcopy(relation[key]) for key in ('id', 'from', 'to')}
        edge['context_ref'] = context_by_signature[signature]
        compact.append(edge)
    return compact, {'schema_version': '1.0', 'contexts': contexts}
