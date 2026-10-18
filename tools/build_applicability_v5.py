#!/usr/bin/env python3
"""Merge reviewed scope proposals; never infer scope from sharing or kind.

Run after the three V5 source patches. Each existing measure/requirement link
must occur exactly once. The validator rejects missing and unsupported links.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

try:
    from .build_catalog import load_catalogue
    from .validate_applicability import validate_applicability
except ImportError:
    from build_catalog import load_catalogue
    from validate_applicability import validate_applicability

ROOT = Path(__file__).resolve().parents[1]
INPUTS = (
    'docs/audit_v5/by_current_scope.json',
    'docs/audit_v5/by_historical_applicability.json',
    'docs/audit_v5/nw_scope_proposals.json',
)


def build(root=ROOT, apply=False):
    root = Path(root)
    groups, assignments, inputs = [], [], []
    for relative in INPUTS:
        content = (root / relative).read_bytes()
        data = json.loads(content)
        inputs.append({'path': relative, 'sha256': hashlib.sha256(content).hexdigest()})
        for group in data['groups']:
            group = dict(group)
            # Same vocabulary, one spelling: early review files used "type".
            if 'type' in group:
                if 'kind' in group and group['kind'] != group['type']:
                    raise ValueError('Conflicting group type: ' + group['id'])
                group['kind'] = group.pop('type')
            group['source_refs'] = sorted(set(group['source_refs']))
            if 'measure_ids' in group:
                group['measure_ids'] = sorted(set(group['measure_ids']))
            groups.append(group)
        for assignment in data['assignments']:
            assignment = dict(assignment)
            if len(assignment['measure_ids']) != len(set(assignment['measure_ids'])):
                raise ValueError('Duplicate owners: ' + assignment['requirement_id'])
            assignment['measure_ids'] = sorted(assignment['measure_ids'])
            assignment['source_refs'] = sorted(set(assignment['source_refs']))
            assignment.setdefault('reviewed_at', '2026-10-08')
            assignments.append(assignment)
    groups.sort(key=lambda g: g['id'])
    assignments.sort(key=lambda a: (a['requirement_id'], a['scope'], a['measure_ids']))
    model = {
        'schema_version': '1.0',
        'status': 'complete',
        'reviewed_at': '2026-10-08',
        'method': 'pdf_assignment_audit_v5',
        'scope_note': ('Complete means that every existing measure/requirement link has an explicit '
                       'presentation scope. It does not assert complete source extraction or legal validation.'),
        'review_inputs': inputs,
        'groups': groups,
        'assignments': assignments,
    }
    canonical = load_catalogue(root)
    canonical['release_version'] = '5.0.0'
    canonical['requirement_applicability'] = model
    errors = validate_applicability(canonical)
    if errors:
        raise ValueError('\n'.join(errors[:80]))
    counts = Counter()
    for assignment in assignments:
        counts[assignment['scope']] += len(assignment['measure_ids'])
    report = {'groups': len(groups), 'assignments': len(assignments),
              'measure_requirement_links': sum(counts.values()),
              'links_by_scope': dict(sorted(counts.items())), 'validation_errors': 0}
    if apply:
        target = root / 'data/requirement_applicability.json'
        target.write_text(json.dumps(model, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        (root / 'docs/audit_v5/applicability_summary.json').write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    print(json.dumps(build(args.root, args.apply), ensure_ascii=False, indent=2))
