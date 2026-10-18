#!/usr/bin/env python3
"""Restore three proven introductory-context links after the V5 source repair.

The complete paragraph remains in one multi-box source. Its introductory line
also keeps the existing V3 context identity, so dependent facts remain connected
to that original list context. Exact duplicate rectangles are aligned and are
drawn once by the PDF viewer.
"""
import copy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ITEMS = {
    'req-c5cc88d022b13925': 'Anteilige Umsatzsteuer',
    'req-7d9efc069f55a95d': 'Geldbeschaffungskosten und Zinsen',
    'req-6f24d34a6ad9017b': 'Umsatzsteuerbeträge',
}


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def apply(root=ROOT):
    root = Path(root)
    requirements = read(root / 'data/requirements.json')
    annotations = read(root / 'data/annotations.json')
    by_req = {r['id']: r for r in requirements}
    by_ann = {a['id']: a for a in annotations}
    patch = read(root / 'docs/audit_v5/by_current_patch.json')
    reviewed = {entry['id']: entry for entry in patch['requirements_update']}
    report = {'method': 'v5_integration_context_repair', 'reviewed_at': '2026-10-08', 'entries': []}
    for rid, cost in ITEMS.items():
        requirement = by_req[rid]
        prefixes = copy.deepcopy(reviewed[rid]['before']['context_prefixes'])
        assert len(prefixes) == 1
        prefix = prefixes[0]
        assert requirement['text'].startswith(prefix['text'] + ' '), rid
        assert prefix['relation'] == 'introductory_context'
        prefix_id, = prefix['source_refs']
        intro = by_ann[prefix_id]
        assert not intro.get('historical_only') and intro['quote'] == prefix['text']
        paragraph_id, = reviewed[rid]['after']['source_refs']
        paragraph = by_ann[paragraph_id]
        assert paragraph['doc'] == intro['doc'] and paragraph['page'] == intro['page']
        assert len(intro['boxes']) == 1 and paragraph['text_runs'][0]['text'] == prefix['text']
        label = cost + ' als zuwendungsfähige Ausgabe ansetzen'
        if requirement.get('context_prefixes') == prefixes and all(f['subject']['label'] == label for f in requirement['structured']['facts']):
            continue
        before = copy.deepcopy(requirement)
        source_before = {aid: copy.deepcopy(by_ann[aid]) for aid in [prefix_id, paragraph_id]}
        requirement['context_prefixes'] = prefixes
        requirement['source_refs'] = [prefix_id, paragraph_id]
        boundary = len(prefix['text'])
        requirement['source_segments'] = [
            {'start': 0, 'end': boundary, 'source_refs': [prefix_id]},
            {'start': boundary + 1, 'end': len(requirement['text']), 'source_refs': [paragraph_id]},
        ]
        # Same original text line: use the already ink-trimmed context bounds
        # consistently so two matching references cannot create a wider overlay.
        paragraph['boxes'][0] = copy.deepcopy(intro['boxes'][0])
        paragraph['text_runs'][0]['box'] = copy.deepcopy(intro['boxes'][0])
        paragraph['parent_source_refs'] = list(dict.fromkeys(paragraph.get('parent_source_refs', []) + [prefix_id]))
        for owner in paragraph['owners']:
            if owner['field_id'] != rid:
                continue
            if not any(o['measure_id'] == owner['measure_id'] and o['field_id'] == rid for o in intro['owners']):
                intro['owners'].append({**copy.deepcopy(owner), 'label': requirement['text']})
        for fact in requirement['structured']['facts']:
            assert fact['operator'] == 'prohibited' and fact['modality'] == 'prohibition'
            fact['subject']['label'] = label
        for item in requirement['structured'].get('facts', []) + requirement['structured'].get('rules', []):
            evidence = item.setdefault('evidence', {})
            evidence['context_source_refs'] = list(dict.fromkeys(evidence.get('context_source_refs', []) + [prefix_id]))
            evidence['source_refs'] = list(dict.fromkeys(evidence.get('source_refs', []) + [prefix_id]))
        requirement.setdefault('source_revisions', []).append({
            'version': '5.0.0', 'method': report['method'], 'reviewed_at': report['reviewed_at'],
            'original_text': before['text'],
            'original_sha256': hashlib.sha256(before['text'].encode()).hexdigest(),
            'source_refs': before['source_refs'],
            'source_segments': copy.deepcopy(before['source_segments']),
            'restored_context_prefixes': prefixes,
            'reason': 'V3-Einleitungskontext und seine ursprüngliche Identität bleiben auch nach der engeren V5-Mehrboxen-Geometrie ausdrücklich erhalten. Der strukturierte Fakt nennt die konkrete ausgeschlossene Kostenposition.',
        })
        report['entries'].append({'requirement_id': rid, 'before': before,
                                  'annotations_before': source_before,
                                  'restored_prefix': prefix, 'fact_subject_label': label,
                                  'source_text_changed': False, 'source_geometry_changed': 'identical introduction rectangles unified'})
    if report['entries']:
        # All source assertions above are checked before writing either table.
        write(root / 'data/requirements.json', requirements)
        write(root / 'data/annotations.json', annotations)
        write(root / 'docs/audit_v5/integration_context_fixes.json', report)
    return {'requirements_repaired': len(report['entries']), 'source_text_changes': 0}


if __name__ == '__main__':
    print(json.dumps(apply()))
