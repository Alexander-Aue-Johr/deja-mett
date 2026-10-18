#!/usr/bin/env python3
"""Refresh V6 active/history counts and the browser projection; no re-extraction."""
import json
from collections import Counter
from pathlib import Path
from build_catalog import load_catalogue, build, validate

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    temp.replace(path)


def finalize(root=ROOT):
    data = load_catalogue(root)
    errors = validate(data, root, verify_pdf=True)
    if errors:
        raise ValueError('\n'.join(errors))
    metadata = read(root / 'data/metadata.json')
    audit = root / 'docs/audit_v6'
    baseline = audit / 'baseline_v5_metadata.json'
    if not baseline.exists():
        if metadata.get('release_version') != '5.0.0':
            raise ValueError('The preserved V5 metadata snapshot is missing.')
        write(baseline, metadata)
    manifest = read(audit / 'data_reconciliation_manifest.json')
    all_requirements = data['requirements']
    active = [r for r in all_requirements if r.get('lifecycle', {}).get('status') != 'superseded']
    archived = [r for r in all_requirements if r.get('lifecycle', {}).get('status') == 'superseded']
    annotations, measures = data['annotations'], data['measures']
    scopes = data['requirement_applicability']
    assignments = [a for a in scopes['assignments'] if a.get('lifecycle', {}).get('status') != 'superseded']
    scope_counts = Counter()
    for row in assignments:
        scope_counts[row['scope']] += len(row['measure_ids'])
    stats = dict(metadata.get('stats', {}))
    stats.update({
        'measure_records': len(measures),
        'live_records': sum(m.get('status') not in {'placeholder', 'external'} for m in measures),
        'unique_requirements': len(all_requirements),
        'active_requirements': len(active),
        'superseded_requirements': len(archived),
        'measure_requirement_links': sum(len(m.get('requirement_ids', [])) for m in measures),
        'annotations': len(annotations),
        'active_annotations': sum(not a.get('historical_only') for a in annotations),
        'historical_annotations': sum(bool(a.get('historical_only')) for a in annotations),
        'relations': len(data['relations']),
        'unlocated_citations': sum(not a.get('boxes') for a in annotations),
        'annotation_text_boxes': sum(len(a.get('boxes', [])) for a in annotations),
        'active_annotation_text_boxes': sum(len(a.get('boxes', [])) for a in annotations if not a.get('historical_only')),
        'structured_requirements': sum(bool(r.get('structured', {}).get('facts')) for r in active),
        'structured_facts': sum(len(r.get('structured', {}).get('facts', [])) for r in active),
        'structured_rules': sum(len(r.get('structured', {}).get('rules', [])) for r in active),
        'requirements_with_filter_facets': sum(bool(r.get('constraints')) for r in active),
        'filter_facets': sum(len(r.get('constraints', [])) for r in active),
        'source_context_records': sum(r.get('role') == 'source_context' for r in active),
        'substantive_requirement_records': sum(r.get('role') != 'source_context' for r in active),
        'review_statuses': dict(sorted(Counter(r.get('review', {}).get('status', 'unreviewed') for r in active).items())),
        'v6_source_fidelity_records': sum(bool(r.get('source_fidelity')) for r in active),
        'applicability_groups': len(scopes['groups']),
        'applicability_assignments': len(assignments),
        'archived_applicability_assignments': len(scopes['assignments']) - len(assignments),
        'requirement_links_by_scope': dict(sorted(scope_counts.items())),
    })
    metadata.update(release_version='6.0.0', built_at='2026-10-08', stats=stats)
    metadata['requirement_reconciliation'] = {
        'version': '6.0.0', 'method': 'source_reconciliation_v6',
        'reviewed_at': '2026-10-08', 'status': 'reviewed_with_documented_limits',
        'report': 'docs/DATENBEREINIGUNG_V6.md',
        'decisions': 'docs/audit_v6/data_decisions.json',
        'manifest': 'docs/audit_v6/data_reconciliation_manifest.json',
        'summary': manifest['summary'],
        'scope_note': 'Gezielte Prüfung älterer Zusammenfassungen, Dopplungskandidaten und ihrer Nachfolger; keine neue vollständige fachliche Freigabe aller unveränderten Auflagen. Der vollständige PDF-Seitenabgleich bleibt unter source_audit als V5 erhalten.',
    }
    notes = [n for n in metadata.get('notes', []) if not n.startswith('Version 6:')]
    notes.extend([
        'Version 6: Quellentreue Nachfolger ersetzen 65 geprüfte ältere Zusammenfassungen oder Sammelauflagen. Die Alteinträge bleiben mit stabiler ID und JSON-Position als lifecycle.status=superseded erhalten und nehmen nicht an aktiven Listen und Filtern teil.',
        'Version 6: Überlappende Quellenrechtecke allein begründen keine Zusammenführung. Maßnahme, Fassung, Geltungsbereich, Varianten und Ausnahmen werden gesondert geprüft; Sammeltexte werden nur auf die tatsächlich passenden Nachfolger einer Maßnahme aufgelöst.',
        'Version 6: Der PDF-Viewer behält beim erneuten Öffnen derselben Quelle die Seiten und Markierungen. Mehrteilige ausgewählte Quellen pulsieren gemeinsam. Das unveränderte Original-PDF wird nicht neu geschrieben.',
    ])
    metadata['notes'] = notes
    write(root / 'data/metadata.json', metadata)
    package = read(root / 'package.json');package['version'] = '6.0.0';write(root / 'package.json', package)
    comparison = {'version': '6.0.0', 'baseline': read(baseline)['stats'], 'current': stats,
                  'counting_note': 'unique_requirements retains canonical archive rows; active_requirements and all current fact/rule/facet counts exclude superseded rows.'}
    write(audit / 'release_summary.json', comparison)
    _, target = build(root, verify_pdf=True)
    return {'catalogue': str(target), 'stats': stats}


if __name__ == '__main__':
    print(json.dumps(finalize(), ensure_ascii=False, indent=2))
