"""One source-bound context contract for every classification scheme.

Authored context describes a statement, never a whole measure.  Origin and
inheritance are projections of the existing applicability/measure references.
Neither taxonomy prefixes nor similar measure codes establish inheritance.
"""
from collections import defaultdict, deque
import re

try:
    from .classification_rules import fact_applies, fact_terms
    from .land_use_codes import structured_land_use_codes
except ImportError:
    from classification_rules import fact_applies, fact_terms
    from land_use_codes import structured_land_use_codes

MODEL_VERSION = '1.0.0'
INDEX_VERSION = '2.0.0'
PROJECTION_VERSION = '1.1.0'
SCHEMES = ('capri', 'jrc', 'jrc_csp', 'eurostat_animals')
ROLES = ('funding_object', 'management', 'stocking_requirement', 'eligible_land_use',
         'payment_variant', 'calculation', 'input_origin', 'conservation_target',
         'definition', 'incidental', 'other')
MEANINGS = ('obligation', 'permission', 'prohibition', 'condition', 'consequence',
            'definition', 'exception', 'eligibility', 'eligibility_exclusion',
            'description', 'example', 'not_excluded')
SCOPES = ('measure', 'branch', 'plot', 'variant', 'land_use', 'option', 'general', 'unknown')
ORIGINS = ('measure', 'direct_parent', 'ancestor', 'shared_rule', 'linked_source', 'unresolved')
APPLICABILITIES = ('applicable', 'conditional', 'not_applicable', 'unresolved')
POSITIONS = ('requirement', 'fact', 'alternative', 'condition', 'exception')
EVIDENCE_KINDS = ('explicit_mention', 'verified_synonym', 'justified_inference',
                  'linked_context', 'uncertain_mapping')
MAPPING_STATUSES = ('exact', 'qualified', 'unmapped', 'open')
SOURCE_REVIEWS = ('unreviewed', 'retained_excerpt', 'pdf_text', 'pdf_text_and_layout', 'missing', 'unreadable')
TAXONOMY_REVIEWS = ('unreviewed', 'machine_reviewed', 'human_reviewed', 'open')
HUMAN_REVIEWS = ('not_reviewed', 'approved', 'rejected')
DISPLAY_GROUPS = ('characteristic', 'land_use', 'optional', 'calculation',
                  'input_origin', 'conservation', 'other', 'unresolved')
CONTEXT_FIELDS = {'role', 'meaning', 'scope', 'evidence_kind', 'mapping_status',
                  'review', 'mention', 'qualification', 'conditional',
                  'applicability', 'source_kind', 'position', 'human_reviewer'}

# The pinned JRC133862 node descriptions explicitly cover these prohibitions or
# restrictions. Exact identifiers never stand in for a code-prefix hierarchy.
# This is a DISPLAY permission after source/mapping review, not a mapping rule:
# G2X concerns grassland management, G13X a grazing density on the parcel (A8
# concerns farm density), W144 a specified irrigation method, and Z16 seasonal
# wildlife restrictions not already covered by a more specific timing class.
# G12 expressly covers grazing interdictions; G223 covers machinery and unmown
# shares. W127 is the exclusion of animals along watercourses, W131 specified
# ploughing/grazing/mowing restrictions there, and W132 other watercourse
# restrictions. W132 must not replace any of those more specific definitions.
# P22/F12X quantity limits are deliberately absent: a generic total input ban
# belongs to its actual ban definition, not automatically to a quantity class.
# P24 expressly includes bans on part of a field outside watercourse buffers.
# F13 covers timing restrictions on the whole committed area; a timed ban on
# only a field feature must use that feature's actual definition instead.
# A1X covers reviewed dietary requirements (including a supplementary-feed ban);
# A11 explicitly covers silage limitations. Neither establishes animal species.
JRC_PROHIBITION_DEFINITIONS = frozenset({
    'jrc:P2X', 'jrc:P21X', 'jrc:P211', 'jrc:P212', 'jrc:P213', 'jrc:P214',
    'jrc:P215', 'jrc:P216', 'jrc:P23', 'jrc:P24', 'jrc:F1X', 'jrc:F11X', 'jrc:F111',
    'jrc:F112', 'jrc:F113', 'jrc:F114', 'jrc:F115', 'jrc:F116', 'jrc:F13', 'jrc:F14',
    'jrc:S12', 'jrc:S13', 'jrc:S14', 'jrc:S24', 'jrc:S31', 'jrc:R18',
    'jrc:G2X', 'jrc:G12', 'jrc:G13X', 'jrc:G221', 'jrc:G222', 'jrc:G223', 'jrc:G25', 'jrc:G26',
    'jrc:G28', 'jrc:Z16', 'jrc:A1X', 'jrc:A11', 'jrc:A42', 'jrc:A562', 'jrc:W11', 'jrc:W12X',
    'jrc:W121', 'jrc:W122', 'jrc:W123', 'jrc:W124', 'jrc:W125', 'jrc:W126',
    'jrc:W127', 'jrc:W13X', 'jrc:W131', 'jrc:W132', 'jrc:W141', 'jrc:W144', 'jrc:W171',
})


def context_schema():
    """Strict canonical fragment; quantities and rule trees have no second home."""
    enums = {'role': ROLES, 'meaning': MEANINGS, 'scope': SCOPES,
             'evidence_kind': EVIDENCE_KINDS, 'mapping_status': MAPPING_STATUSES,
             'applicability': APPLICABILITIES, 'position': POSITIONS}
    properties = {key: {'enum': list(values)} for key, values in enums.items()}
    properties.update({
        'review': {'type': 'object', 'additionalProperties': False,
                   'required': ['source', 'taxonomy', 'human'], 'properties': {
                       'source': {'enum': list(SOURCE_REVIEWS)},
                       'taxonomy': {'enum': list(TAXONOMY_REVIEWS)},
                       'human': {'enum': list(HUMAN_REVIEWS)}}},
        'mention': {'type': 'string', 'minLength': 1},
        'qualification': {'type': 'string', 'minLength': 1},
        'conditional': {'type': 'boolean'},
        'source_kind': {'const': 'linked_source'},
        'human_reviewer': {'type': 'string', 'minLength': 1},
    })
    return {'type': 'object', 'additionalProperties': False,
            'required': ['role', 'scope', 'evidence_kind', 'mapping_status', 'review'],
            'properties': properties}


def projection_schema():
    """Runtime-only values generated from source references and the shared model."""
    refs = {'type': 'array', 'items': {'type': 'string'}, 'uniqueItems': True}
    properties = {
        'origin': {'enum': list(ORIGINS)}, 'applicability': {'enum': list(APPLICABILITIES)},
        'origin_measure_id': {'type': 'string'}, 'inheritance_path': refs,
        'applicability_group_id': {'type': 'string'},
        'meaning': {'enum': list(MEANINGS)}, 'position': {'enum': list(POSITIONS)},
        'positions': {'type': 'array', 'items': {'enum': list(POSITIONS)}, 'uniqueItems': True},
        'conditional': {'type': 'boolean'}, 'scope': {'enum': list(SCOPES)},
        'land_use_codes': refs, 'source_refs': refs,
        'characterizing': {'type': 'boolean'}, 'default_visible': {'type': 'boolean'},
        'display_group': {'enum': list(DISPLAY_GROUPS)},
        'default_reason': {'type': 'string'},
        'marker': {'enum': ['alternative', 'condition', 'exception', 'prohibition',
                            'eligibility_exclusion', 'permission', 'not_excluded',
                            'conservation_target', 'inherited', 'unresolved']},
    }
    entry = {'type': 'object', 'additionalProperties': False,
             'required': ['origin', 'applicability', 'meaning', 'position', 'positions',
                          'conditional', 'scope', 'land_use_codes', 'source_refs',
                          'characterizing', 'default_visible', 'display_group', 'default_reason'],
             'properties': properties}
    action_term = {'type': 'object', 'additionalProperties': False,
                   'required': ['id', 'label'], 'properties': {
                       'id': {'type': 'string', 'pattern': '^action:.+'},
                       'label': {'type': 'string', 'minLength': 1}}}
    return {'type': 'object', 'additionalProperties': False,
            'required': ['schema_version', 'by_measure', 'fact_terms'], 'properties': {
                'schema_version': {'const': PROJECTION_VERSION},
                'by_measure': {'type': 'object', 'additionalProperties': {
                    'type': 'object', 'additionalProperties': entry}},
                'fact_terms': {'type': 'object', 'additionalProperties': {
                    'type': 'object', 'additionalProperties': False, 'required': ['action'],
                    'properties': {'action': {'type': 'array', 'minItems': 1,
                        'uniqueItems': True, 'items': action_term}}}}}}


def _active(value):
    return value.get('lifecycle', {}).get('status') != 'superseded'


def _unique(values):
    return list(dict.fromkeys(value for value in values if value))


def _statement_fact(assertion, requirements):
    requirement = requirements.get(assertion.get('requirement_id'), {})
    fact = next((f for f in requirement.get('structured', {}).get('facts', [])
                 if f.get('id') == assertion.get('fact_id')), {})
    return requirement, fact


def validate_context(assertion, known, annotations, data):
    """Cross-reference and semantic checks beyond JSON Schema, without mutation."""
    errors = []
    prefix = 'classification_assertions: ' + str(assertion.get('id')) + ': '

    def check(ok, message):
        if not ok:
            errors.append(prefix + message)

    context = assertion.get('context')
    if not isinstance(context, dict):
        return [prefix + 'context is required for every scheme']
    check(set(context) <= CONTEXT_FIELDS, 'unknown context fields; facts and rule trees must stay referenced')
    for key, values in [('role', ROLES), ('scope', SCOPES), ('evidence_kind', EVIDENCE_KINDS),
                        ('mapping_status', MAPPING_STATUSES)]:
        check(context.get(key) in values, 'invalid context ' + key)
    for key, values in [('meaning', MEANINGS), ('applicability', APPLICABILITIES), ('position', POSITIONS)]:
        if key in context:
            check(context[key] in values, 'invalid context ' + key)
    if 'meaning' not in context:
        check(bool(assertion.get('fact_id')), 'meaning needs a principal fact or an explicit context value')
    for key in ('mention', 'qualification', 'human_reviewer'):
        if key in context:
            check(isinstance(context[key], str) and bool(context[key].strip()), key + ' must be non-empty text')
    if 'conditional' in context:
        check(type(context['conditional']) is bool, 'conditional must be boolean')
    if 'source_kind' in context:
        check(context['source_kind'] == 'linked_source', 'unknown source_kind')
    review = context.get('review', {})
    check(isinstance(review, dict) and set(review) == {'source', 'taxonomy', 'human'},
          'source, taxonomy and human review must be separate')
    if isinstance(review, dict):
        for key, values in [('source', SOURCE_REVIEWS), ('taxonomy', TAXONOMY_REVIEWS), ('human', HUMAN_REVIEWS)]:
            check(review.get(key) in values, 'invalid ' + key + ' review')
        human_claim = review.get('human') in {'approved', 'rejected'} or review.get('taxonomy') == 'human_reviewed'
        check(not human_claim or bool(context.get('human_reviewer')), 'human review needs an identified human reviewer')
        check(not context.get('human_reviewer') or human_claim, 'human reviewer without an actual human review')
    if context.get('mapping_status') in {'qualified', 'unmapped', 'open'}:
        check(bool(context.get('qualification')), 'qualified/open/unmapped assertion needs an explanation')
    cid = assertion.get('class_id')
    check(cid is None or cid in known, 'class is not in its declared taxonomy')
    if context.get('mapping_status') == 'unmapped':
        check(cid is None, 'unmapped statement cannot assign a taxonomy class')
    elif context.get('mapping_status') != 'open':
        check(cid is not None, 'mapped assertion needs an official class')
    # An open candidate may retain the candidate code, while never being used as
    # an established category or a standard label. This is not a historic copy.
    refs = assertion.get('source_refs', [])
    check(bool(refs) and all(ref in annotations for ref in refs), 'context needs reachable source evidence')
    if isinstance(review, dict) and review.get('source') in {'pdf_text', 'pdf_text_and_layout'} and 'classification_review' in data:
        document_review = {row.get('document_id'): row for row in data['classification_review'].get('documents', [])}
        for ref in refs:
            source = annotations.get(ref, {})
            row = document_review.get(source.get('doc'), {})
            page = source.get('page')
            covered = any(isinstance(span, list) and len(span) == 2
                          and all(type(n) is int for n in span) and type(page) is int
                          and span[0] <= page <= span[1] for span in row.get('pdf_reviewed_ranges', []))
            check(row.get('source_status') == 'available_original' and covered,
                  'PDF source review is not supported by the current original-document review')
            if review['source'] == 'pdf_text_and_layout':
                check(row.get('review_status') == 'pdf_text_and_layout', 'layout review lacks a current document layout review')
    if assertion.get('scheme') == 'eurostat_animals':
        versions = {row.get('taxonomy_version') for row in data.get('vocabularies', {}).get('eurostat_animals', [])}
        check(assertion.get('taxonomy_version') in versions, 'animal taxonomy version differs from pinned source')
    return errors


def _indexes(data):
    measures = {m['id']: m for m in data.get('measures', [])}
    requirements = {r['id']: r for r in data.get('requirements', []) if _active(r)}
    model = data.get('requirement_applicability', {})
    groups = {g['id']: g for g in model.get('groups', [])}
    assignments = {(mid, a['requirement_id']): a for a in model.get('assignments', []) if _active(a)
                   for mid in a.get('measure_ids', [])}
    inherited_assignments = defaultdict(list)
    for (mid, rid), assignment in assignments.items():
        if assignment.get('scope') == 'parent':
            inherited_assignments[rid].append((mid, assignment))
    parents = defaultdict(list)
    for relation in data.get('relations', []):
        if relation.get('status') == 'documented' and relation.get('type') in {'requires', 'extends', 'modifies'}:
            child, parent = relation.get('from'), relation.get('to')
            if child in measures and parent in measures and child != parent:
                # A historical or cross-period relationship never establishes
                # inheritance of the original wording into another edition.
                if (measures[child].get('period_id') == measures[parent].get('period_id')
                        and measures[child].get('edition') == measures[parent].get('edition')):
                    parents[child].append(parent)
    # Populated lazily for statements without a principal requirement. The
    # cache is local to this build, never a second canonical reference list.
    return measures, requirements, groups, assignments, parents, inherited_assignments, {}


def _path(parents, start, end):
    queue = deque([(start, [start])])
    seen = {start}
    while queue:
        current, path = queue.popleft()
        if current == end:
            return path
        for parent in parents.get(current, []):
            if parent not in seen:
                seen.add(parent)
                queue.append((parent, path + [parent]))
    return []


def _origin_from_assignment(mid, rid, measures, groups, assignments, parents, seen=None):
    seen = set() if seen is None else set(seen)
    if (mid, rid) in seen:
        return {'origin': 'unresolved', 'applicability': 'unresolved'}
    seen.add((mid, rid))
    assignment = assignments.get((mid, rid))
    if not assignment:
        return {'origin': 'unresolved', 'applicability': 'unresolved'}
    scope = assignment.get('scope')
    group = groups.get(assignment.get('group_id'), {})
    base = {'applicability': 'applicable'}
    if group.get('id'):
        base['applicability_group_id'] = group['id']
    if scope == 'direct':
        return {**base, 'origin': 'measure', 'origin_measure_id': mid}
    if scope == 'common':
        return {**base, 'origin': 'shared_rule'}
    if scope not in {'parent', 'ancestor'}:
        return {**base, 'origin': 'unresolved', 'applicability': 'unresolved'}
    parent = assignment.get('parent_measure_id') or group.get('parent_measure_id')
    if not parent:
        # Existing "source_parent" groups are source headings, not measures.
        return {**base, 'origin': 'shared_rule'}
    if parent not in measures or rid not in measures[parent].get('requirement_ids', []):
        return {**base, 'origin': 'unresolved', 'applicability': 'unresolved'}
    path = _path(parents, mid, parent)
    if len(path) < 2:
        return {**base, 'origin': 'unresolved', 'applicability': 'unresolved'}
    parent_origin = _origin_from_assignment(parent, rid, measures, groups, assignments, parents, seen)
    # A shared rule on a parent is still shared. An intermediate measure must
    # never launder its general obligations into the child's own statements.
    if parent_origin['origin'] in {'shared_rule', 'linked_source', 'unresolved'}:
        return {**base, 'origin': parent_origin['origin'],
                'applicability': parent_origin['applicability']}
    parent_path = parent_origin.get('inheritance_path') or [parent]
    path = path[:-1] + parent_path
    return {**base, 'origin': 'direct_parent' if len(path) == 2 else 'ancestor',
            'origin_measure_id': parent_origin.get('origin_measure_id', parent), 'inheritance_path': path}


def _consistent_origin(candidates):
    """Merge only unanimous provenance; a general source cannot become own."""
    keys = {(c['origin'], c['applicability'], c.get('origin_measure_id'),
             tuple(c.get('inheritance_path', []))) for c in candidates}
    if len(keys) != 1:
        return {'origin': 'unresolved', 'applicability': 'unresolved'}
    first = candidates[0]
    # Different direct requirements can share the same measure provenance.
    # Their individual applicability group must not be picked arbitrarily.
    return {key: value for key, value in first.items()
            if all(candidate.get(key) == value for candidate in candidates)}


def _measure_reference_origins(measure, indexes):
    measures, requirements, groups, assignments, parents = indexes[:5]
    cache, mid = indexes[6], measure['id']
    if mid in cache:
        return cache[mid]
    candidates = defaultdict(list)
    own = {ref for field in ('title_source_refs', 'code_source_refs', 'summary_source_refs')
           for ref in measure.get(field, [])}
    own.update(ref for payment in measure.get('payments', []) for ref in payment.get('source_refs', []))
    for ref in own:
        candidates[ref].append({'origin': 'measure', 'applicability': 'applicable', 'origin_measure_id': mid})
    for rid in measure.get('requirement_ids', []):
        requirement = requirements.get(rid, {})
        evidence = set(requirement.get('source_refs', []))
        evidence.update(ref for fact in requirement.get('structured', {}).get('facts', [])
                        for ref in fact.get('evidence', {}).get('source_refs', []))
        origin = _origin_from_assignment(mid, rid, measures, groups, assignments, parents)
        for ref in evidence:
            candidates[ref].append(origin)
    cache[mid] = {ref: _consistent_origin(found) for ref, found in candidates.items()}
    return cache[mid]


def _source_origin(assertion, measure, indexes):
    measures, requirements, groups, assignments, parents = indexes[:5]
    mid, rid = measure['id'], assertion.get('requirement_id')
    context = assertion.get('context', {})
    if rid:
        origin = _origin_from_assignment(mid, rid, measures, groups, assignments, parents)
    else:
        reference_origins = _measure_reference_origins(measure, indexes)
        unknown = {'origin': 'unresolved', 'applicability': 'unresolved'}
        # A title and several actual own facts may jointly support a statement.
        # Every reference must independently agree on its origin. A mixed own
        # title/shared-rule bundle or an ambiguous reference stays unresolved.
        origin = _consistent_origin([reference_origins.get(ref, unknown)
                                     for ref in assertion.get('source_refs', [])])
    if context.get('source_kind') == 'linked_source':
        origin = {**origin, 'origin': 'linked_source'}
    return origin


def _assertion_targets(assertion, indexes):
    """Reuse explicit parent applicability instead of storing child ID copies.

    General/source-heading groups are never expanded here. A documented base
    relation alone also has no effect: the identical requirement must already
    have an explicit parent assignment to the child in the same edition.
    """
    authored = _unique(assertion.get('measure_ids', []))
    rid = assertion.get('requirement_id')
    if not rid or assertion.get('context', {}).get('applicability') in {'not_applicable', 'unresolved'}:
        return authored
    measures, requirements, groups, assignments, parents = indexes[:5]
    requirement, fact = _statement_fact(assertion, requirements)
    fids = {assertion.get('fact_id'), *assertion.get('facet_fact_ids', [])} - {None}
    facts = [f for f in requirement.get('structured', {}).get('facts', []) if f.get('id') in fids]
    result = list(authored)
    owners = set(authored)
    for mid, assignment in indexes[5].get(rid, []):
        if mid in owners:
            continue
        if mid not in measures or rid not in measures[mid].get('requirement_ids', []):
            continue
        origin = _origin_from_assignment(mid, rid, measures, groups, assignments, parents)
        if origin['origin'] not in {'direct_parent', 'ancestor'} or origin['applicability'] != 'applicable':
            continue
        if not (set(origin.get('inheritance_path', [])[1:]) & owners):
            continue
        if any(not fact_applies(f, measures[owner])
               for owner in origin.get('inheritance_path', [mid]) for f in facts):
            continue
        result.append(mid)
    return result


def _positions(assertion):
    context = assertion.get('context', {})
    found = []
    for rule in assertion.get('rule_context', []):
        if rule.get('branch') == 'exception':
            found.append('exception')
        elif rule.get('branch') == 'condition':
            found.append('condition')
        elif rule.get('alternative') and context.get('position', 'alternative') == 'alternative':
            # A logical ANY can express payment or exception conditions. An
            # explicit source-reviewed position describes this statement's
            # semantic role; the complete AST occurrences remain in rule_context.
            found.append('alternative')
    if context.get('position'):
        found.append(context['position'])
    if context.get('meaning') == 'exception':
        found.append('exception')
    found = _unique(found)
    if not found:
        found = ['fact' if assertion.get('fact_id') else 'requirement']
    return sorted(found, key=lambda value: ('exception', 'condition', 'alternative', 'fact', 'requirement').index(value))


def _land_use_codes(assertion, requirement, annotations):
    """Extract NC tokens bound to this statement, without expanding ranges.

    A fact's exact excerpt takes precedence over its PDF annotation: the
    annotation may include a whole paragraph, a neighbouring option or the
    continuation of another sentence. Only explicitly bound principal/facet
    facts contribute codes. Assertions without fact excerpts use their own
    evidence; a source-only assertion therefore needs a suitably narrow anchor.
    """
    texts, codes = [], []
    token = r'\d{3,4}[A-Za-z]?(?:\s*[–—-]\s*\d{3,4}[A-Za-z]?)?'
    pattern = r'\b(?:NC|Nutzcodes?|Nutzungscodes?)\s*[:.]?\s*(' + token + r'(?:(?:\s*[,;/]\s*|\s+und\s+)' + token + r')*)'
    source_text = requirement.get('text', '')
    ids = {assertion.get('fact_id'), *assertion.get('facet_fact_ids', [])}
    for fact in requirement.get('structured', {}).get('facts', []):
        if fact.get('id') in ids:
            # In source tables NC and its value can occupy separate columns.
            # Reuse only the explicitly typed, exactly source-bound category.
            structured_codes, _ = structured_land_use_codes(fact, requirement)
            codes.extend(structured_codes)
            evidence = fact.get('evidence', {})
            quote = evidence.get('quote')
            span = evidence.get('source_span', {})
            start, end = span.get('start'), span.get('end')
            exact_span = (type(start) is int and type(end) is int
                          and 0 <= start < end <= len(source_text)
                          and (not quote or quote == source_text[start:end]))
            if exact_span:
                quote = source_text[start:end]
                # A reviewed part fact may start after the shared "NC" prefix
                # of a list. Reuse that original prefix, but include only full
                # tokens inside this exact span. Neighbouring code branches,
                # arbitrary numbers and partial ranges cannot enter the facet.
                for match in re.finditer(pattern, source_text, re.I):
                    for item in re.finditer(token, match.group(1)):
                        left, right = (match.start(1) + item.start(),
                                       match.start(1) + item.end())
                        if start <= left and right <= end:
                            codes.append(item.group())
            if quote:
                texts.append(quote)
    if not texts:
        texts = [annotations.get(ref, {}).get('quote', annotations.get(ref, {}).get('text', ''))
                 for ref in assertion.get('source_refs', [])]
    for text in texts:
        for match in re.finditer(pattern, str(text), re.I):
            codes.extend(re.findall(token, match.group(1)))
    return _unique(re.sub(r'\s*[–—-]\s*', '–', x) for x in codes)


def _semantic_policy(assertion, record):
    context = assertion.get('context', {})
    role, meaning, position = context.get('role', 'other'), record['meaning'], record['position']
    review = context.get('review', {})
    uncertain = (assertion.get('class_id') is None or context.get('mapping_status') not in {'exact', 'qualified'}
                 or context.get('evidence_kind') == 'uncertain_mapping'
                 or review.get('taxonomy') not in {'machine_reviewed', 'human_reviewed'}
                 or review.get('source') not in {'retained_excerpt', 'pdf_text', 'pdf_text_and_layout'}
                 or review.get('human') == 'rejected')
    group = {'eligible_land_use': 'land_use', 'payment_variant': 'optional',
             'calculation': 'calculation', 'input_origin': 'input_origin',
             'conservation_target': 'conservation'}.get(role, 'other')
    characterizing = False
    marker = None
    if position == 'exception' or meaning == 'exception':
        marker = 'exception'
    elif meaning in {'prohibition', 'eligibility_exclusion', 'permission', 'not_excluded'}:
        marker = meaning
    elif position == 'alternative':
        marker = 'alternative'
    elif position == 'condition':
        marker = 'condition'
    elif role == 'conservation_target':
        marker = 'conservation_target'
    if role in {'funding_object', 'management', 'stocking_requirement'}:
        characterizing = meaning in {'obligation', 'eligibility'} or (role == 'funding_object' and meaning == 'description')
        if role == 'stocking_requirement' and meaning == 'condition':
            characterizing = True
        if position == 'alternative' and meaning in {'obligation', 'permission', 'condition', 'eligibility'}:
            characterizing = True
            marker = 'alternative'
        if meaning == 'prohibition':
            characterizing = assertion.get('scheme') == 'jrc' and assertion.get('class_id') in JRC_PROHIBITION_DEFINITIONS
        if position == 'condition' and role != 'stocking_requirement':
            characterizing = False
        if position == 'exception' or meaning in {'exception', 'eligibility_exclusion', 'not_excluded', 'example'}:
            characterizing = False
        if record['scope'] in {'option', 'variant', 'unknown'}:
            characterizing = False
        if characterizing:
            group = 'characteristic'
    if uncertain:
        characterizing = False
        group = 'unresolved'
    if record['applicability'] in {'not_applicable', 'unresolved'}:
        characterizing = False
    default = characterizing and record['origin'] in {'measure', 'direct_parent'}
    if default:
        reason = 'Prägende belegte Aussage aus der Maßnahme selbst oder dem anwendbaren direkten Maßnahmen-Parent.'
    elif uncertain:
        reason = 'Quellen- oder Taxonomieprüfung ist offen; kein Standardlabel.'
    elif record['applicability'] in {'not_applicable', 'unresolved'}:
        reason = 'Die Anwendbarkeit dieser Aussage ist nicht belegt.'
    elif record['origin'] not in {'measure', 'direct_parent'}:
        reason = 'Diese Herkunft gehört nicht zur Standardansicht prägender Maßnahmenlabels.'
    else:
        reason = 'Dieser fachliche Bezug ist ein Detail, eine Option oder eine ausdrücklich markierte Einschränkung.'
    result = {'characterizing': characterizing, 'default_visible': default,
              'display_group': group, 'default_reason': reason}
    if marker:
        result['marker'] = marker
    elif record['origin'] in {'direct_parent', 'ancestor'}:
        result['marker'] = 'inherited'
    elif uncertain:
        result['marker'] = 'unresolved'
    return result


def classification_context_index(data):
    """Build once, in linear input/output cost except short explicit parent paths."""
    indexes = _indexes(data)
    measures, requirements = indexes[:2]
    annotations = {a['id']: a for a in data.get('annotations', [])}
    by_measure = {mid: {} for mid in measures}
    derived_terms, action_cache = {}, {}
    for assertion in data.get('classification_assertions', {}).get('assertions', []):
        context = assertion.get('context', {})
        requirement, fact = _statement_fact(assertion, requirements)
        # Only a missing action facet of this assertion's action MAIN fact is
        # derived. The existing typed-term helper owns the vocabulary. Do not
        # reconstruct species/exception facets, scan sibling facts or replace
        # explicitly reviewed canonical terms. Store once per assertion rather
        # than repeating the same terms in every inherited measure context.
        if fact.get('kind') == 'action' and not assertion.get('facet_terms', {}).get('action'):
            key = (assertion.get('requirement_id'), assertion.get('fact_id'))
            if key not in action_cache:
                action_cache[key] = fact_terms(fact, requirement, data.get('vocabularies', {})).get('action', [])
            if action_cache[key]:
                derived_terms[assertion['id']] = {'action': action_cache[key]}
        evidence_documents = {annotations.get(ref, {}).get('doc')
                              for ref in assertion.get('source_refs', [])} - {None}
        positions = _positions(assertion)
        meaning = context.get('meaning') or fact.get('modality') or 'description'
        conditional = context.get('conditional', bool(any(
            c.get('branch') in {'condition', 'exception', 'then'} or c.get('alternative')
            for c in assertion.get('rule_context', []))))
        for mid in _assertion_targets(assertion, indexes):
            measure = measures.get(mid)
            if measure is None:
                continue
            record = _source_origin(assertion, measure, indexes)
            # Even an authored "direct" assignment or a documented parent
            # relation cannot authenticate an assertion from another edition.
            # Each measure in an inherited path must actually name its sources.
            # Keep the evidence reachable, but do not infer applicability from
            # a similar code, period, or a pooled cross-document evidence list.
            source_path = record.get('inheritance_path') or [mid]
            foreign_documents = evidence_documents - set.intersection(*(
                set(measures[owner].get('source_documents', [])) for owner in source_path))
            if foreign_documents:
                record = {key: value for key, value in record.items()
                          if key not in {'origin_measure_id', 'inheritance_path'}}
                record.update(origin='unresolved', applicability='unresolved')
            if assertion.get('requirement_id') and assertion['requirement_id'] not in measure.get('requirement_ids', []):
                record['applicability'] = 'not_applicable'
            if fact and not fact_applies(fact, measure):
                record['applicability'] = 'not_applicable'
            requested = context.get('applicability')
            if requested in {'not_applicable', 'unresolved'}:
                record['applicability'] = requested
            elif record['applicability'] == 'applicable' and (conditional or requested == 'conditional'):
                record['applicability'] = 'conditional'
            # Authored 'applicable' can never override an absent source link.
            record.update({'meaning': meaning, 'position': positions[0], 'positions': positions,
                           'conditional': conditional, 'scope': context.get('scope', 'unknown'),
                           'land_use_codes': _land_use_codes(assertion, requirement, annotations),
                           'source_refs': list(assertion.get('source_refs', []))})
            record.update(_semantic_policy(assertion, record))
            if foreign_documents:
                record['default_reason'] = ('Der Beleg enthält Dokumente außerhalb der ausdrücklich '
                                            'zugeordneten Quellenfassung; Anwendbarkeit ungeklärt.')
            by_measure[mid][assertion['id']] = record
    return {'schema_version': PROJECTION_VERSION, 'by_measure': by_measure, 'fact_terms': derived_terms}


def project_classification_context(data):
    """Disposable context and compatibility labels; assertions stay authoritative."""
    if data.get('classification_assertions', {}).get('context_model_version') != MODEL_VERSION:
        return data
    data['classification_context_index'] = classification_context_index(data)
    classifications = measure_classification_projection(data, data['classification_context_index'])
    for measure in data.get('measures', []):
        measure['classifications'] = classifications[measure['id']]
    return data


def validate_classification_context_index(data):
    if data.get('classification_assertions', {}).get('context_model_version') != MODEL_VERSION:
        return []
    expected = classification_context_index(data)
    actual = data.get('classification_context_index')
    if actual != expected:
        return ['classification_context_index: projection differs from current assertion/applicability references']
    summaries = measure_classification_projection(data, expected)
    return ['classifications: ' + measure['id'] + ': compatibility summary differs from source-bound assertions'
            for measure in data.get('measures', [])
            if measure.get('classifications') != summaries[measure['id']]]


def measure_classification_projection(data, index):
    """Derived compatibility categories used by CSV, matrix and old consumers.

    Membership reflects every sufficiently supported applicable statement,
    independently of label visibility. Open candidates remain available in the
    assertion detail but never masquerade as an established class assignment.
    """
    assertions = {a['id']: a for a in data.get('classification_assertions', {}).get('assertions', [])}
    vocabulary = {scheme: {row['id']: row for row in data.get('vocabularies', {}).get(scheme, [])}
                  for scheme in SCHEMES}
    result = {}
    for mid, contexts in index['by_measure'].items():
        schemes = {scheme: defaultdict(list) for scheme in SCHEMES}
        for aid, projected in contexts.items():
            assertion = assertions[aid]
            context = assertion.get('context', {})
            review = context.get('review', {})
            cid, scheme = assertion.get('class_id'), assertion.get('scheme')
            eligible = (cid is not None and cid in vocabulary.get(scheme, {})
                        and context.get('mapping_status') in {'exact', 'qualified'}
                        and context.get('evidence_kind') != 'uncertain_mapping'
                        and review.get('taxonomy') in {'machine_reviewed', 'human_reviewed'}
                        and review.get('source') in {'retained_excerpt', 'pdf_text', 'pdf_text_and_layout'}
                        and review.get('human') != 'rejected'
                        and projected['applicability'] in {'applicable', 'conditional'})
            if eligible:
                schemes[scheme][cid].append((assertion, projected))
        summaries = []
        for scheme in SCHEMES:
            evidence = []
            for cid, candidates in schemes[scheme].items():
                def priority(pair):
                    assertion, projected = pair
                    return (ORIGINS.index(projected['origin']), not projected['characterizing'],
                            assertion.get('context', {}).get('mapping_status') != 'exact', assertion['id'])
                candidates.sort(key=priority)
                selected, projected = candidates[0]
                evidence.append({'class_id': cid, 'source_refs': list(selected.get('source_refs', [])),
                                 'assertion_id': selected['id'], 'evidence_selection': 'source_bound_assertion',
                                 'rationale': selected.get('rationale') or selected.get('context', {}).get('qualification', '')})
            summaries.append({'scheme': scheme, 'class_ids': list(schemes[scheme]),
                              'status': 'proposed' if evidence else 'unresolved',
                              'rationale': 'Abgeleitete belegte Klassen aus einzelnen Aussagen; Herkunft, Bedeutung und Prüfstand stehen jeweils am Beleg.',
                              'source_refs': _unique(ref for item in evidence for ref in item['source_refs']),
                              'evidence_by_class': evidence})
        result[mid] = summaries
    return result


