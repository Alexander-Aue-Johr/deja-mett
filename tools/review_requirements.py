#!/usr/bin/env python3
"""Select suspicious requirement texts and assemble read-only review packets.

Run ``python -B -m tools.review_requirements --help`` from the project root.
The scan uses current canonical JSON and stored source anchors only. Optional
PDF extraction happens after selection and never changes the candidate count.
No catalogue build, network request, LLM call or data correction is performed.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

try:
    from .anchor_semantic_facts import source_refs_in
    from .catalog_projection import measure_region_ids
    from .classification_rules import fact_applies
    from .requirement_review_sources import SourceContextReader, source_boundary_signals
    from .requirement_text_review import analyse_text, build_profile, is_source_context
    from .validate_requirement_lifecycle import is_active
except ImportError:
    if __package__:
        raise
    from anchor_semantic_facts import source_refs_in
    from catalog_projection import measure_region_ids
    from classification_rules import fact_applies
    from requirement_review_sources import SourceContextReader, source_boundary_signals
    from requirement_text_review import analyse_text, build_profile, is_source_context
    from validate_requirement_lifecycle import is_active


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LIMIT = 10
MAX_LIMIT = 200  # Explicit paging keeps a broad shared-context scan reviewable.
SIGNAL_KINDS = (
    'length_outlier', 'multiple_list_items', 'internal_sections',
    'trailing_heading', 'dangling_ending', 'incomplete_reference',
    'unclosed_delimiter', 'multiple_fact_topics', 'source_segment_continues',
)
DECISIONS = [
    {'id': 'coherent_requirement', 'label': 'Eine zusammenhängende Auflage'},
    {'id': 'separable_requirements', 'label': 'Mehrere sinnvoll zu trennende Auflagen'},
    {'id': 'included_foreign_text', 'label': 'Mitgenommene Folgeüberschrift oder Fremdabsatz'},
    {'id': 'intentional_source_context', 'label': 'Bewusst umfangreicher Quellenkontext'},
    {'id': 'insufficient_evidence', 'label': 'Ohne weitere Quelle nicht entscheidbar'},
]
LIMITATIONS = [
    'Alle automatischen Treffer sind Verdachtsfälle, keine bestätigten Fachfehler.',
    'Zeichen, Wörter und heuristische Sätze bilden eine gemeinsame Signalfamilie.',
    'Gespeicherte Quellenläufe sind Erfassungsdaten; PDF-Kontext ist gesondert ausgewiesen.',
    'Keine automatische Aufteilung, Textentfernung, Klassifikation oder Förderentscheidung.',
    'Anwendbarkeit folgt gespeicherten Verweisen und fact_applies; keine Taxonomie-Vererbung.',
    'Vorhandene Regeln und Ausnahmen werden vollständig gezeigt, aber nicht als Förderfall ausgewertet.',
]


def load_snapshot(root):
    """Read canonical inputs in UTF-8 and fingerprint the bytes actually used.

    The browser catalogue and optional viewer assets are deliberately not inputs.
    Missing contextual tables remain visible; missing core tables are fatal.
    """
    root = Path(root)
    required = ('requirements', 'annotations', 'documents')
    optional = (
        'metadata', 'regions', 'requirement_applicability',
        'classification_assertions', 'vocabularies', 'taxonomies',
        'relations', 'relation_contexts',
    )
    data, fingerprints, missing = {}, {}, []

    def read(path):
        content = path.read_bytes()
        relative = path.relative_to(root).as_posix()
        fingerprints[relative] = {
            'sha256': hashlib.sha256(content).hexdigest(), 'bytes': len(content),
        }
        return json.loads(content.decode('utf-8'))

    for name in (*required, *optional):
        path = root / 'data' / (name + '.json')
        if name in required or path.is_file():
            data[name] = read(path)
        else:
            missing.append(path.relative_to(root).as_posix())
    measure_paths = sorted((root / 'data/measures').glob('*.json'))
    if not measure_paths:
        raise ValueError('data/measures: no canonical measure files found')
    data['measures'] = [read(path) for path in measure_paths]
    digest = hashlib.sha256()
    for path, item in sorted(fingerprints.items()):
        digest.update((path + '\0' + item['sha256'] + '\n').encode('utf-8'))
    snapshot = {
        'sha256': digest.hexdigest(),
        'method': 'SHA-256 of sorted UTF-8 path + NUL + file SHA-256 + LF',
        'file_count': len(fingerprints),
        'bytes': sum(item['bytes'] for item in fingerprints.values()),
        'requirements_sha256': fingerprints['data/requirements.json']['sha256'],
        'missing_context_files': missing,
    }
    return data, snapshot


def index_by_id(records, label):
    """Reject ambiguous identity rather than silently taking the last record."""
    result = {}
    if not isinstance(records, list):
        raise ValueError(label + ': expected a list')
    for record in records:
        identifier = record.get('id')
        if not isinstance(identifier, str) or not identifier or identifier in result:
            raise ValueError(label + ': missing or duplicate id ' + repr(identifier))
        result[identifier] = record
    return result


def review_index(data):
    """Index only authored links; sharing a taxonomy or document creates no link."""
    index = {
        key: index_by_id(data[key], key)
        for key in ('requirements', 'measures', 'annotations', 'documents')
    }
    index['positions'] = {row['id']: i for i, row in enumerate(data['requirements'])}
    owners, assignments, assertions = defaultdict(list), defaultdict(list), defaultdict(list)
    for measure in data['measures']:
        for identifier in measure.get('requirement_ids', []):
            owners[identifier].append(measure)
    applicability = data.get('requirement_applicability', {})
    for assignment in applicability.get('assignments', []):
        if is_active(assignment):
            assignments[assignment['requirement_id']].append(assignment)
    for assertion in data.get('classification_assertions', {}).get('assertions', []):
        if assertion.get('requirement_id'):
            assertions[assertion['requirement_id']].append(assertion)
    index.update(owners=owners, assignments=assignments, assertions=assertions)
    index['groups'] = index_by_id(applicability.get('groups', []), 'applicability groups')
    index['classes'] = {
        (scheme, entry['id']): entry
        for scheme, entries in data.get('vocabularies', {}).items()
        if isinstance(entries, list)
        for entry in entries if isinstance(entry, dict) and 'id' in entry
    }
    index['nodes'] = {
        (scheme, node['id']): node
        for scheme, model in data.get('taxonomies', {}).get('schemes', {}).items()
        for node in model.get('nodes', [])
    }
    index['relations'] = data.get('relations', [])
    contexts = data.get('relation_contexts', {})
    index['relation_contexts'] = index_by_id(contexts.get('contexts', []), 'relation contexts')
    return index


def prioritise(signals):
    """Return review urgency, not a probability or an error verdict.

    Correlated length measurements count once. A single weak list/topic signal
    does not make a candidate; explicit boundary clues or length outliers do.
    """
    families = sorted({signal['family'] for signal in signals})
    direct = any(signal.get('strength') == 'direct' for signal in signals)
    candidate = direct or 'length' in families or len(families) >= 2
    if not candidate:
        return None
    if 'source_boundary' in families or (direct and len(families) >= 2) or len(families) >= 3:
        band = 'P1'
        reason = 'Quelllauf-Fortsetzung oder mehrere unabhängige Hinweise; zuerst ansehen.'
    elif direct or len(families) >= 2:
        band = 'P2'
        reason = 'Konkreter Textgrenzenhinweis oder zwei unterstützende Signalfamilien.'
    else:
        band = 'P3'
        reason = 'Nur statistische Länge; zusammenhängende Auflage ausdrücklich möglich.'
    return {'band': band, 'reason': reason, 'independent_families': families}


def selected_requirements(index, *, requirement_ids=(), measure_ids=(), regions=()):
    """Intersect filter types and union repeated IDs within each filter."""
    for values, known, label in (
        (requirement_ids, index['requirements'], 'requirement'),
        (measure_ids, index['measures'], 'measure'),
    ):
        unknown = sorted(set(values) - set(known))
        if unknown:
            raise ValueError('Unknown ' + label + ' ID(s): ' + ', '.join(unknown))
    known_regions = {region for m in index['measures'].values() for region in measure_region_ids(m)}
    if set(regions) - known_regions:
        raise ValueError('Unknown region(s): ' + ', '.join(sorted(set(regions) - known_regions)))
    matching_measures = {
        mid for mid, measure in index['measures'].items()
        if (not measure_ids or mid in measure_ids)
        and (not regions or set(regions).intersection(measure_region_ids(measure)))
    }
    result = []
    for identifier, requirement in sorted(index['requirements'].items()):
        if not is_active(requirement) or (requirement_ids and identifier not in requirement_ids):
            continue
        if (measure_ids or regions) and not any(
            measure['id'] in matching_measures for measure in index['owners'][identifier]
        ):
            continue
        result.append(requirement)
    return result


def evidence_spans(value, requirements, default_requirement_id, path=''):
    """Resolve stored spans, including exceptions referring to another requirement.

    No quote search is substituted for a missing or invalid span. The unchanged
    evidence and its JSON pointer make inconsistencies inspectable by the LLM.
    """
    rows = []
    if isinstance(value, list):
        for i, item in enumerate(value):
            rows.extend(evidence_spans(item, requirements, default_requirement_id, path + '/' + str(i)))
    elif isinstance(value, dict):
        target_id = value.get('requirement_id') or default_requirement_id
        if 'source_span' in value:
            span = value['source_span']
            target = requirements.get(target_id)
            text = target.get('text', '') if target else ''
            start, end = (span.get('start'), span.get('end')) if isinstance(span, dict) else (None, None)
            valid = (type(start) is int and type(end) is int and 0 <= start < end <= len(text))
            rows.append({
                'evidence_pointer': path or '/', 'requirement_id': target_id,
                'source_span': span,
                'status': 'resolved' if target and valid else 'missing_requirement' if not target else 'invalid_span',
                'text': text[start:end] if valid else None,
                'stored_quote': value.get('quote'),
            })
        for key, item in value.items():
            escaped = key.replace('~', '~0').replace('/', '~1')
            rows.extend(evidence_spans(item, requirements, target_id, path + '/' + escaped))
    return rows


def assignment_context(identifier, index):
    """Keep direct/common/parent origins and their documentary basis distinct."""
    assignments = sorted(index['assignments'][identifier], key=lambda a: (
        a.get('group_id', ''), a.get('scope', ''), tuple(a.get('measure_ids', [])),
    ))
    group_ids = sorted({a['group_id'] for a in assignments if a.get('group_id')})
    groups = [index['groups'][gid] for gid in group_ids if gid in index['groups']]
    parents = {
        a.get('parent_measure_id') or index['groups'].get(a.get('group_id'), {}).get('parent_measure_id')
        for a in assignments
    } - {None}
    mids = {m['id'] for m in index['owners'][identifier]}
    relations = sorted([
        row for row in index['relations']
        if row.get('from') in mids and row.get('to') in parents
        and row.get('type') in {'requires', 'extends', 'modifies'}
    ], key=lambda row: row['id'])
    contexts = [
        index['relation_contexts'][ref]
        for ref in sorted({r['context_ref'] for r in relations if r.get('context_ref')})
        if ref in index['relation_contexts']
    ]
    return {
        'assignments': assignments, 'groups': groups,
        'explicit_base_relations': relations, 'relation_contexts': contexts,
        'missing_groups': [gid for gid in group_ids if gid not in index['groups']],
        'note': 'Gruppenquellen können weitere Auflagen umfassen; keine automatisch geerbte Pflicht.',
    }


def classification_context(identifier, index):
    """Pair existing assertions with their definitions, without judging modality."""
    result = []
    for assertion in sorted(index['assertions'][identifier], key=lambda a: a['id']):
        key = (assertion.get('scheme'), assertion.get('class_id'))
        node = index['nodes'].get(key)
        result.append({
            'assertion': assertion,
            'class_definition': index['classes'].get(key),
            'taxonomy_node': node,
            'parent_node': index['nodes'].get((key[0], node.get('parent_id'))) if node else None,
            'note': 'Positive Klassendefinitionen widerlegen keine modalitätsgebundene Detailreferenz.',
        })
    return result


def review_packet(finding, index, source_reader):
    """Assemble complete local facts/rules plus explicit external evidence context."""
    identifier = finding['requirement_id']
    requirement = index['requirements'][identifier]
    owners = sorted(index['owners'][identifier], key=lambda row: row['id'])
    scopes = assignment_context(identifier, index)
    classifications = classification_context(identifier, index)
    spans = evidence_spans(requirement, index['requirements'], identifier)
    external_ids = sorted({row['requirement_id'] for row in spans} - {identifier})
    external = [index['requirements'][rid] for rid in external_ids if rid in index['requirements']]
    # Group evidence may span an entire programme. Preserve its IDs above, but
    # expand only sources actually attached to this requirement/assignment.
    refs = source_refs_in(requirement) | source_refs_in(scopes['assignments'])
    refs |= source_refs_in(scopes['explicit_base_relations']) | source_refs_in(scopes['relation_contexts'])
    refs |= source_refs_in([item['assertion'] for item in classifications]) | source_refs_in(external)
    measure_fields = (
        'id', 'code', 'title', 'region', 'region_ids', 'geographic_scope', 'program',
        'family_id', 'edition', 'version', 'period_id', 'record_scope',
        'extraction_status', 'quality_notes', 'variant_codes',
    )
    facts = requirement.get('structured', {}).get('facts', [])
    fact_scope = [{
        'fact_id': fact['id'],
        'applies_to_linked_measure_ids': [m['id'] for m in owners if fact_applies(fact, m)],
        'excluded_linked_measure_ids': [m['id'] for m in owners if not fact_applies(fact, m)],
    } for fact in facts]
    return {
        **finding,
        'object_ref': {
            'id': identifier, 'file': 'data/requirements.json',
            'json_pointer': '/' + str(index['positions'][identifier]),
        },
        'object_type': 'source_context' if is_source_context(requirement) else 'requirement',
        'requirement': requirement,
        'measures': [{key: m[key] for key in measure_fields if key in m} for m in owners],
        'applicability': scopes,
        'fact_applicability': fact_scope,
        'resolved_evidence_spans': spans,
        'external_evidence_requirements': external,
        'classification_context': classifications,
        'sources': source_reader.context(requirement, source_refs=sorted(refs)),
        'review_question': (
            'Welche der fünf Einordnungen trifft zu? Begründe die Entscheidung anhand '
            'des vollständigen Texts, der Dokumentfassung und der Quellenanker. '
            'Gehören Voraussetzungen, Ausnahmen, Alternativen und Nachweise zusammen? '
            'Bei einem Abbruch: Was fehlt im selben Originalsatz? Bei einer Überschrift: '
            'Ist sie beabsichtigter Kontext oder Beginn eines fremden Abschnitts? '
            'Unsichere Lesereihenfolge und fehlende Belege ausdrücklich benennen.'
        ),
    }


def make_report(root, data, snapshot, *, requirement_ids=(), measure_ids=(), regions=(),
                kinds=(), limit=DEFAULT_LIMIT, offset=0, sort='priority', pdf=True):
    """Scan the selected population and bound only the expensive review packets."""
    index = review_index(data)
    active = [r for r in data['requirements'] if is_active(r)]
    profile = build_profile(active)
    selected = selected_requirements(
        index, requirement_ids=requirement_ids, measure_ids=measure_ids, regions=regions,
    )
    findings, candidates = [], []
    for requirement in selected:
        analysis = analyse_text(requirement, profile)
        signals = analysis['signals'] + source_boundary_signals(requirement, index['annotations'])
        priority = prioritise(signals)
        finding = {
            'requirement_id': requirement['id'], 'candidate': priority is not None,
            'status': 'suspected' if priority else 'requested_context',
            'priority': priority, 'metrics': analysis['metrics'], 'signals': signals,
        }
        if priority:
            candidates.append(finding)
        if kinds and not set(kinds).intersection(s['kind'] for s in signals):
            continue
        if priority or requirement['id'] in requirement_ids:
            findings.append(finding)
    if sort == 'id':
        key = lambda row: (row['requirement_id'],)
    elif sort == 'length':
        key = lambda row: (-row['metrics']['characters'], row['requirement_id'])
    else:
        def key(row):
            priority = row['priority'] or {'band': 'P4', 'independent_families': []}
            return (
                priority['band'],
                -int('source_boundary' in priority['independent_families']),
                -len(priority['independent_families']),
                -row['metrics']['characters'], row['requirement_id'],
            )
    findings.sort(key=key)
    page = findings[offset:offset + limit]
    source_reader = SourceContextReader(root, index['annotations'], index['documents'], pdf=pdf)
    packets = [review_packet(row, index, source_reader) for row in page]
    return {
        'schema_version': '1.0', 'tool': 'requirement-text-review',
        'snapshot': snapshot,
        'selection': {
            'requirement_ids': sorted(set(requirement_ids)),
            'measure_ids': sorted(set(measure_ids)), 'regions': sorted(set(regions)),
            'kinds': sorted(set(kinds)), 'limit': limit, 'offset': offset, 'sort': sort,
            'pdf_context': pdf,
        },
        'summary': {
            'active_requirements': len(active),
            'source_contexts': sum(is_source_context(r) for r in active),
            'selected_requirements': len(selected),
            'candidates_before_kind_filter': len(candidates),
            'candidates_after_kind_filter': sum(row['candidate'] for row in findings),
            'matching_review_packets': len(findings), 'returned_packets': len(page),
            'remaining_after_page': max(0, len(findings) - offset - len(page)),
            'candidate_kinds': dict(sorted(Counter(
                kind for row in candidates for kind in {signal['kind'] for signal in row['signals']}
            ).items())),
            'candidate_priorities': dict(sorted(Counter(row['priority']['band'] for row in candidates).items())),
            'source_issues_in_returned_packets': dict(sorted(Counter(
                issue['reason'] for packet in packets for issue in packet['sources']['missing']
            ).items())),
        },
        'calibration': profile,
        'decision_options': DECISIONS,
        'limitations': LIMITATIONS,
        'review_packets': packets,
    }


def overview(report, *, include_text=False):
    """Show full requirement text on request; keep JSON stderr summaries compact."""
    summary = report['summary']
    lines = [
        f"{summary['selected_requirements']} Auflagentexte gescannt; "
        f"{summary['candidates_before_kind_filter']} Verdachtsfälle, keine bestätigten Fehler.",
        f"{summary['returned_packets']} von {summary['matching_review_packets']} Prüfpaketen ausgegeben.",
    ]
    for packet in report['review_packets']:
        band = (packet['priority'] or {}).get('band', 'Kontext')
        kinds = ', '.join(signal['kind'] for signal in packet['signals']) or 'kein Verdachtssignal'
        lines.append(f"{band} {packet['requirement_id']} ({packet['metrics']['characters']} Zeichen): {kinds}")
        if include_text:
            lines.extend('  ' + line for line in packet['requirement']['text'].splitlines())
            lines.append('')
    if report['snapshot']['missing_context_files']:
        lines.append('Fehlende Kontextdateien: ' + ', '.join(report['snapshot']['missing_context_files']))
    if summary['source_issues_in_returned_packets']:
        lines.append('Fehlender/ungeprüfter Quellenkontext: ' + ', '.join(
            f'{reason} ({count})' for reason, count in summary['source_issues_in_returned_packets'].items()
        ))
    return '\n'.join(lines) + '\n'


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT, help='Projekt mit kanonischem data/-Verzeichnis')
    parser.add_argument('--requirement', action='append', default=[], metavar='ID',
                        help='Auflagen-ID; auch unauffälligen Kontext zeigen (wiederholbar)')
    parser.add_argument('--measure', action='append', default=[], metavar='ID',
                        help='Exakte Maßnahmen-ID (wiederholbar)')
    parser.add_argument('--region', action='append', type=str.upper, default=[], metavar='CODE',
                        help='Bundeslandcode, einschließlich region_ids (wiederholbar)')
    parser.add_argument('--kind', action='append', choices=SIGNAL_KINDS, default=[],
                        help='Verdachtsart (wiederholbar)')
    parser.add_argument('--limit', type=int, default=DEFAULT_LIMIT,
                        help='Prüfpakete pro Seite: 0–200, Standard 10; 0 = nur Verteilung/Anzahlen')
    parser.add_argument('--offset', type=int, default=0, help='Anzahl zu überspringender Prüfpakete')
    parser.add_argument('--sort', choices=('priority', 'length', 'id'), default='priority')
    parser.add_argument('--pdf-context', action=argparse.BooleanOptionalAction, default=True,
                        help='Lokale PDF-Nachbarzeilen nach Auswahl extrahieren (Standard an; optional PyMuPDF)')
    parser.add_argument('--format', choices=('json', 'text'), default='json')
    args = parser.parse_args(argv)
    if not 0 <= args.limit <= MAX_LIMIT or args.offset < 0:
        parser.error('--limit must be between 0 and 200; --offset must be non-negative')
    try:
        data, snapshot = load_snapshot(args.root)
        report = make_report(
            args.root, data, snapshot,
            requirement_ids=args.requirement, measure_ids=args.measure, regions=args.region,
            kinds=args.kind, limit=args.limit, offset=args.offset, sort=args.sort,
            pdf=args.pdf_context,
        )
    except (OSError, ValueError, UnicodeError) as error:
        parser.exit(2, 'Auflagenprüfung abgebrochen: ' + str(error) + '\n')
    if args.format == 'json':
        print(json.dumps(report, ensure_ascii=False, indent=2))
        print(overview(report), file=sys.stderr, end='')
    else:
        print(overview(report, include_text=True), end='')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
