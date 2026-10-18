"""One-time transition from persisted owner caches to authored evidence links.

Run with --check to inspect the plan, then --apply to write it. This migration
is retired in the immediately following cleanup commit; the projection and its
general invariants remain in tools.catalog_projection and the regular tests.
"""
import argparse
import copy
import io
import json
import subprocess
import tarfile
from collections import Counter
from pathlib import Path

from tools.catalog_projection import annotation_owner_index
from tools.classification_rules import fact_applies
from tools.validate_source_references import reachable_annotations


def read_catalogue(root):
    data = {}
    for name in ('metadata', 'annotations', 'requirements', 'relations', 'requirement_applicability',
                 'classification_assertions'):
        path = root / 'data' / (name + '.json')
        if path.exists():
            data[name] = json.loads(path.read_text(encoding='utf-8'))
    data['measures'] = [json.loads(path.read_text(encoding='utf-8'))
                        for path in sorted((root / 'data/measures').glob('*.json'))]
    return data


def read_catalogue_revision(root, revision):
    """Read an immutable Git baseline without checking it out or changing refs."""
    commit = subprocess.run(['git', 'rev-parse', '--verify', '--end-of-options', revision + '^{commit}'],
                            cwd=root, check=True, capture_output=True, text=True).stdout.strip()
    packed = subprocess.run(['git', 'archive', '--format=tar', commit, 'data'],
                            cwd=root, check=True, capture_output=True).stdout
    data = {'measures': []}
    with tarfile.open(fileobj=io.BytesIO(packed)) as archive:
        for member in archive.getmembers():
            path = member.name
            if not member.isfile() or not path.endswith('.json'):
                continue
            value = json.load(archive.extractfile(member))
            if path.startswith('data/measures/'):
                data['measures'].append(value)
            elif len(Path(path).parts) == 2:
                data[Path(path).stem] = value
    return data


def owner_pairs(annotations):
    return {(annotation['id'], owner['measure_id'])
            for annotation in annotations if not annotation.get('historical_only')
            for owner in annotation.get('owners', [])}


def migration_plan(data):
    result = copy.deepcopy(data)
    requirements = {r['id']: r for r in result['requirements']}
    measures = {m['id']: m for m in result['measures']}
    by_fact = {fact['id']: (req, fact) for req in result['requirements']
               for fact in req.get('structured', {}).get('facts', [])}
    normalized = []
    # These are existing editorial links, not annotations guessed by text or
    # geometric overlap. Store them once at the requirement they describe.
    for annotation in result['annotations']:
        if annotation.get('historical_only'):
            continue
        for owner in annotation.get('owners', []):
            if owner.get('kind') not in {'requirement', 'source_context'}:
                continue
            req = requirements.get(owner.get('field_id'))
            measure = measures.get(owner.get('measure_id'))
            if req is None or measure is None or req.get('lifecycle', {}).get('status') == 'superseded':
                raise ValueError('Cannot normalize owner of missing/retired requirement: ' + annotation['id'])
            if req['id'] not in measure.get('requirement_ids', []):
                raise ValueError('Owner does not have an explicit measure/requirement link: ' + annotation['id'])
            refs = req.setdefault('source_refs', [])
            if annotation['id'] not in refs:
                refs.append(annotation['id'])
                normalized.append({'requirement_id': req['id'], 'annotation_id': annotation['id'],
                                   'reason': 'Existing requirement owner preserves an introductory or group source.'})

    projection = annotation_owner_index(result)
    before = owner_pairs(data['annotations'])
    after = {(aid, owner['measure_id']) for aid, owners in projection.items() for owner in owners}
    annotations = {a['id']: a for a in data['annotations']}
    removed = []
    for aid, mid in sorted(before - after):
        causes = []
        for owner in annotations[aid].get('owners', []):
            if owner.get('measure_id') != mid:
                continue
            if owner.get('kind') != 'structured_fact' or owner.get('field_id') not in by_fact:
                raise ValueError('Unclassified lost owner: ' + aid + ' / ' + mid)
            req, fact = by_fact[owner['field_id']]
            if req['id'] not in measures[mid].get('requirement_ids', []):
                raise ValueError('Fact owner has no linked current requirement: ' + aid + ' / ' + mid)
            if not fact_applies(fact, measures[mid]):
                reason = 'fact_scope_excludes_measure'
            else:
                reason = 'fact_evidence_replaced'
                # The current fact still has valid authored evidence. The old
                # cache may not keep a previous fine-grained anchor active.
                current_refs = fact.get('evidence', {}).get('source_refs', [])
                if not current_refs or aid in current_refs:
                    raise ValueError('Unexplained current fact ownership loss: ' + aid + ' / ' + mid)
            causes.append({'field_id': fact['id'], 'requirement_id': req['id'], 'reason': reason})
        if not causes:
            raise ValueError('Lost owner has no explanation: ' + aid + ' / ' + mid)
        removed.append({'annotation_id': aid, 'measure_id': mid, 'causes': causes})
    for annotation in result['annotations']:
        annotation.pop('owners', None)
    # Stale fine-grained anchors can survive only in the withdrawn owner cache.
    # Preserve every current reference and its parent chain, even without owners.
    reachable = reachable_annotations(result)
    orphaned = [a['id'] for a in result['annotations'] if a['id'] not in reachable]
    result['annotations'] = [a for a in result['annotations'] if a['id'] in reachable]
    stats = result.get('metadata', {}).get('stats', {})
    stats['annotations'] = stats['active_annotations'] = len(result['annotations'])
    stats['annotation_text_boxes'] = stats['active_annotation_text_boxes'] = sum(
        len(a['boxes']) for a in result['annotations'])
    counts = Counter(cause['reason'] for record in removed for cause in record['causes'])
    report = {'normalized_requirement_sources': normalized,
              'unreferenced_anchors_removed': orphaned,
              'removed_stale_measure_links': removed,
              'removed_causes': dict(counts),
              'added_current_measure_links': [{'annotation_id': aid, 'measure_id': mid}
                                              for aid, mid in sorted(after - before)],
              'old_owner_records': sum(len(a.get('owners', [])) for a in data['annotations']),
              'generated_owner_records': sum(map(len, projection.values()))}
    return result, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--baseline', help='Git commit whose persisted owners define the migration input.')
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    current = read_catalogue(args.root)
    source = read_catalogue_revision(args.root, args.baseline) if args.baseline else current
    result, report = migration_plan(source)
    mismatches = []
    if args.baseline and args.check:
        mismatches = [name for name in ('annotations', 'requirements', 'metadata') if current[name] != result[name]]
        report['baseline'] = args.baseline
        report['current_matches_exact_migration'] = not mismatches
        report['mismatched_tables'] = mismatches
    if args.report:
        args.report.parent.mkdir(exist_ok=True, parents=True)
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    if args.apply:
        for name in ('annotations', 'requirements', 'metadata'):
            path = args.root / 'data' / (name + '.json')
            path.write_bytes((json.dumps(result[name], ensure_ascii=False, indent=2) + '\n').encode('utf-8'))
    print(json.dumps({key: len(value) if isinstance(value, list) else value
                      for key, value in report.items()}, ensure_ascii=True))
    if mismatches:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
