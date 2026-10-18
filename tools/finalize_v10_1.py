#!/usr/bin/env python3
"""Refresh current maintenance-release statistics after the finite fact review."""
from __future__ import annotations
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

try:
    from .enrich_classifications_v10_1 import verified_inputs, METHOD
    from .build_catalog import load_catalogue, validate
except ImportError:
    from enrich_classifications_v10_1 import verified_inputs, METHOD
    from build_catalog import load_catalogue, validate

ROOT = Path(__file__).resolve().parents[1]


def expected_metadata(root=ROOT, archive=None):
    root = Path(root)
    requirements, proposal, _, _, _ = verified_inputs(root, archive)
    data = load_catalogue(root)
    errors = validate(data, root, verify_pdf=True)
    if errors:
        raise ValueError('\n'.join(errors))
    metadata = json.loads((root/'data/metadata.json').read_text(encoding='utf-8'))
    active = [r for r in requirements if r.get('lifecycle', {}).get('status') != 'superseded']
    facts = [f for r in active for f in r.get('structured', {}).get('facts', [])]
    profiles = [f['subject']['normalized'] for f in facts]
    assertions = data['classification_assertions']['assertions']
    if data['classification_assertions'].get('method') != METHOD:
        raise ValueError('Regenerate the V10.1 classification index before finalizing metadata.')
    metadata['release_version'] = '10.1.0'
    metadata['catalog_version'] = '0.10'
    metadata['stats'].update({
        'structured_requirements': sum(bool(r.get('structured', {}).get('facts')) for r in active),
        'structured_facts': len(facts),
        'structured_rules': sum(len(r.get('structured', {}).get('rules', [])) for r in active),
        'requirements_with_filter_facets': sum(bool(r.get('constraints')) for r in active),
        'filter_facets': sum(len(r.get('constraints', [])) for r in active),
        'normalized_subject_facts': len(facts),
        'normalized_subject_facets': sum(len(r.get('constraints', [])) for r in active),
        'original_subject_labels': len({f['subject']['label'] for f in facts}),
        'subject_topic_groups': len({p['topic'] for p in profiles}),
        'subject_model_statuses': dict(sorted(Counter(p['status'] for p in profiles).items())),
        'classification_assertions': len(assertions),
        'classification_assertions_by_scheme': dict(sorted(Counter(a['scheme'] for a in assertions).items())),
        'fact_bound_classification_assertions': sum(bool(a.get('fact_id')) for a in assertions),
        'classification_source_facts': len({a['fact_id'] for a in assertions if a.get('fact_id')}),
        'classification_measure_links': sum(len(a['measure_ids']) for a in assertions),
        'measures_with_classification_evidence': len({m for a in assertions for m in a['measure_ids']}),
        'v10_1_retired_duplicate_facts': proposal['summary']['facts_retired'],
        'v10_1_duplicate_groups': proposal['summary']['duplicate_groups'],
        'v10_1_changed_requirements': len(proposal['changes']),
    })
    requirements_sha = hashlib.sha256((root/'data/requirements.json').read_bytes()).hexdigest()
    metadata['classification_index'].update({
        'release': '10.1.0', 'method': METHOD,
        'report': 'docs/audit_v10_1/duplicate_review.md',
        'audit': 'docs/audit_v10_1/classification_generation.json',
        'requirements_sha256': requirements_sha,
        'scope_note': 'Nach der dokumentierten Faktenbereinigung aus aktiven Fakten neu erzeugter Belegindex. Alte Fakt-IDs werden auf ihren erhaltenen Nachfolger aufgelöst; die primären Klassifikationscodes der Maßnahmen bleiben erhalten.',
    })
    metadata['fact_reconciliation'] = {
        'release': '10.1.0', 'catalog_version': '0.10',
        'method': 'source_reviewed_fact_reconciliation_v10_1',
        'report': 'docs/audit_v10_1/duplicate_review.md',
        'decisions': 'docs/audit_v10_1/duplicate_review_proposal.json',
        'ledger': 'docs/audit_v10_1/corrections.json',
        'requirements_sha256': requirements_sha,
        'summary': proposal['summary'],
        'scope_note': 'Prüfung der Mehrfach-Faktlisten mit getrenntem Inventar für aktuelle Daten, abgelöste Auflagen und historische Vorherstände. Zusammengeführte Originalfakten bleiben in structured.fact_history erhalten und werden nicht als aktuelle Fakten gefiltert.',
    }
    return metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--baseline-zip', type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--check', action='store_true')
    action.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    expected = expected_metadata(args.root, args.baseline_zip)
    target = args.root/'data/metadata.json'
    payload = (json.dumps(expected, ensure_ascii=False, indent=2)+'\n').encode('utf-8')
    changed = target.read_bytes() != payload
    if args.check and changed:
        raise ValueError('Current maintenance statistics do not match the active canonical data.')
    if args.apply and changed:
        temporary = target.with_suffix('.tmp')
        temporary.write_bytes(payload)
        temporary.replace(target)
    print(json.dumps({'status': 'passed', 'changed': changed,
                      'facts': expected['stats']['structured_facts'],
                      'assertions': expected['stats']['classification_assertions']}))


if __name__ == '__main__':
    main()
