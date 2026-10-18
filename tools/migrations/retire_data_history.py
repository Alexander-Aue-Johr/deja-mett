#!/usr/bin/env python3
"""One-off retirement of superseded source/data snapshots; Git keeps the archive.

Run --apply once, then --check --baseline PATH/TO/before.tar to verify the
complete transformation against a `git archive` captured before this migration.
This migration and its deletion-specific assertions can retire in the next commit.
"""
import argparse
import copy
import json
from pathlib import Path
import tarfile


ROOT = Path(__file__).resolve().parents[2]
REQUIREMENT_HISTORY = {
    'source_revisions', 'source_fragments', 'merged_requirement_ids',
    'derived_from_requirement_id', 'superseded_in',
}
ANNOTATION_HISTORY = {
    'historical_owners', 'historical_only', 'original_boxes',
    'geometry_refinement', 'superseded_in', 'retirement_reason',
}


def strip_keys(record, keys):
    for key in keys:
        record.pop(key, None)


def source_ancestry(record, removed):
    """Drop only ancestry edges to retired locators, never current PDF targets."""
    if isinstance(record, dict):
        for key, value in list(record.items()):
            if key == 'parent_source_refs' and isinstance(value, list):
                remaining = [aid for aid in value if aid not in removed]
                if remaining:
                    record[key] = remaining
                else:
                    del record[key]
            elif key == 'source_annotation_id' and value in removed:
                del record[key]
            else:
                source_ancestry(value, removed)
    elif isinstance(record, list):
        for value in record:
            source_ancestry(value, removed)


def retire_history(sources):
    """Return transformed JSON documents; preserve every active domain statement."""
    result = copy.deepcopy(sources)
    requirements = result['data/requirements.json']
    annotations = result['data/annotations.json']
    retired_requirements = {r['id'] for r in requirements
                            if r.get('lifecycle', {}).get('status') == 'superseded'}
    retired_annotations = {a['id'] for a in annotations if a.get('historical_only')}
    result['data/requirements.json'] = [r for r in requirements if r['id'] not in retired_requirements]
    result['data/annotations.json'] = [a for a in annotations if a['id'] not in retired_annotations]

    for requirement in result['data/requirements.json']:
        strip_keys(requirement, REQUIREMENT_HISTORY)
        strip_keys(requirement.get('structured', {}), {'fact_history', 'reconciled_prior_facts'})
        for segment in requirement.get('source_segments', []):
            segment.pop('original_requirement_id', None)
        for prefix in requirement.get('context_prefixes', []):
            prefix.pop('original_requirement_id', None)
        source_ancestry(requirement, retired_annotations)
    for annotation in result['data/annotations.json']:
        strip_keys(annotation, ANNOTATION_HISTORY)
        source_ancestry(annotation, retired_annotations)

    applicability = result['data/requirement_applicability.json']
    applicability['assignments'] = [a for a in applicability['assignments']
                                    if a.get('lifecycle', {}).get('status') != 'superseded']
    for record in applicability['assignments'] + applicability.get('groups', []):
        record.pop('source_revisions', None)
    for document in result['data/documents.json']:
        document.pop('audit_history', None)
    for name, document in result.items():
        if name.startswith('data/measures/'):
            document.pop('payment_revisions', None)

    metadata = result['data/metadata.json']
    strip_keys(metadata, {'requirement_reconciliation', 'fact_reconciliation'})
    metadata.get('subject_index', {}).pop('original_v6_core_sha256', None)
    metadata.get('classification_index', {}).pop('original_requirements_sha256', None)
    # These are hashes of old releases, not checksums of the current sources.
    for key in ('filter_reconciliation', 'classification_refinement'):
        metadata.get(key, {}).pop('baseline_archive_sha256', None)
    stats = metadata.get('stats', {})
    stats['unique_requirements'] = len(result['data/requirements.json'])
    stats['annotations'] = len(result['data/annotations.json'])
    stats['active_annotations'] = len(result['data/annotations.json'])
    stats['active_requirements'] = len(result['data/requirements.json'])
    stats['annotation_text_boxes'] = sum(len(a['boxes']) for a in result['data/annotations.json'])
    strip_keys(stats, {'historical_annotations', 'superseded_requirements',
                      'archived_applicability_assignments', 'v10_1_retired_duplicate_facts'})
    replacements = {
        'Version 2: 39 geprüfte Zusammenführungen halten fortgesetzte Auflagen einschließlich mehrteiliger Quellenstellen zusammen. Originalfragmente und Segmentzuordnungen bleiben erhalten.':
            'Zusammenhängende Auflagen behalten ihre mehrteiligen Quellenstellen und genauen Segmentzuordnungen. Frühere Textfragmente stehen im zugehörigen Git-Versionsstand.',
        'Version 4: Überholte Quellengeometrie bleibt als historical_only ohne aktive Besitzer nachvollziehbar und wird weder im PDF hervorgehoben noch als aktive Erfassungsabdeckung gezählt.':
            'Der aktuelle Datenbestand enthält die gültige Quellengeometrie. Überholte Rechtecke stehen im zugehörigen Git-Versionsstand.',
        'Version 6: Quellentreue Nachfolger ersetzen 65 geprüfte ältere Zusammenfassungen oder Sammelauflagen. Die Alteinträge bleiben mit stabiler ID und JSON-Position als lifecycle.status=superseded erhalten und nehmen nicht an aktiven Listen und Filtern teil.':
            'Quellentreue Nachfolger ersetzen ältere Zusammenfassungen oder Sammelauflagen. Abgelöste Datensätze stehen im zugehörigen Git-Versionsstand.',
    }
    metadata['notes'] = [replacements.get(note, note) for note in metadata.get('notes', [])]
    return result


def read_sources(root):
    return {path.relative_to(root).as_posix(): json.loads(path.read_text(encoding='utf-8'))
            for path in sorted((root / 'data').rglob('*.json'))}


def read_archive(path):
    with tarfile.open(path) as archive:
        return {member.name: json.load(archive.extractfile(member))
                for member in archive.getmembers()
                if member.isfile() and member.name.startswith('data/') and member.name.endswith('.json')}


def assert_retired(sources):
    """Deletion-specific assertions, intentionally outside long-lived validators."""
    problems = []
    for requirement in sources['data/requirements.json']:
        if requirement.get('lifecycle', {}).get('status') == 'superseded':
            problems.append(requirement['id'] + ': superseded requirement remains')
        for key in REQUIREMENT_HISTORY | {'fact_history', 'reconciled_prior_facts'}:
            if key in requirement or key in requirement.get('structured', {}):
                problems.append(requirement['id'] + ': history field ' + key)
    for annotation in sources['data/annotations.json']:
        for key in ANNOTATION_HISTORY:
            if key in annotation:
                problems.append(annotation['id'] + ': history field ' + key)
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--apply', action='store_true')
    modes.add_argument('--check', action='store_true')
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--baseline', type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    sources = read_sources(root)
    before_bytes = sum((root / name).stat().st_size for name in sources)
    transformed = retire_history(sources)
    changed = [name for name in sources if sources[name] != transformed[name]]
    if args.apply:
        for name in changed:
            path = root / name
            content = json.dumps(transformed[name], ensure_ascii=False, indent=2) + '\n'
            path.write_text(content, encoding='utf-8', newline='\n')
        sources = transformed
    errors = assert_retired(sources)
    if args.baseline:
        baseline = read_archive(args.baseline)
        expected = retire_history(baseline)
        # Other independent cleanup commits may touch unrelated tables. This
        # check covers every document actually changed by this migration.
        for name, value in expected.items():
            if baseline[name] == value:
                continue
            if sources.get(name) != value:
                errors.append(name + ': differs from the exact allowed baseline transformation')
    if errors:
        raise SystemExit('\n'.join(errors))
    after_bytes = sum((root / name).stat().st_size for name in sources)
    print(json.dumps({'changed_files': changed, 'bytes_before': before_bytes,
                      'bytes_after': after_bytes, 'bytes_saved': before_bytes-after_bytes,
                      'requirements': len(sources['data/requirements.json']),
                      'annotations': len(sources['data/annotations.json']),
                      'baseline_verified': bool(args.baseline)}, indent=2))


if __name__ == '__main__':
    main()
