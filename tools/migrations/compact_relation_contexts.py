"""One-off exact migration proof; remove after committing compacted relations.

Run --apply once, then --verify --baseline <pre-migration Git commit>. The proof
compares every expanded edge, in order, with the committed original JSON and
also checks a second compact/expand cycle for deterministic normalization.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.relation_contexts import compact_relations, expand_relations


def serialize(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def plain(relations):
    return [{key: value for key, value in relation.items() if key != 'context_ref'} for relation in relations]


def verify(original, compact, model):
    expanded = expand_relations(compact, model)
    assert plain(expanded) == original, 'Expanded relations differ from the original source'
    again, again_model = compact_relations(plain(expanded))
    assert again == compact and again_model == model, 'Normalization is not deterministic'
    assert [r['id'] for r in expanded] == [r['id'] for r in original], 'Edge order or IDs changed'
    for old, new in zip(original, expanded):
        assert old.get('source_refs') == new.get('source_refs'), old['id'] + ': PDF references changed'
    return expanded


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--verify', action='store_true')
    parser.add_argument('--baseline', default='HEAD', help='Git commit containing expanded relations')
    args = parser.parse_args()
    original = json.loads(subprocess.check_output(['git', 'show', args.baseline + ':data/relations.json'], cwd=ROOT))
    compact, model = compact_relations(original)
    if args.apply:
        (ROOT / 'data/relations.json').write_bytes(serialize(compact))
        (ROOT / 'data/relation_contexts.json').write_bytes(serialize(model))
    if args.verify or args.apply:
        compact = read(ROOT / 'data/relations.json')
        model = read(ROOT / 'data/relation_contexts.json')
    verify(original, compact, model)
    before, after = len(serialize(original)), len(serialize(compact)) + len(serialize(model))
    print(json.dumps({'relations': len(original), 'contexts': len(model['contexts']),
                      'contextual_relations': sum('context_ref' in r for r in compact),
                      'bytes_before': before, 'bytes_after': after, 'bytes_saved': before - after,
                      'all_edges_and_evidence_equal': True, 'deterministic': True}))


if __name__ == '__main__':
    main()
