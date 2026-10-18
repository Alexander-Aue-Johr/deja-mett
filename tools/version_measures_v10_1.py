#!/usr/bin/env python3
"""Initialize the supplied catalogue's measure version as the string 0.10."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = '0.10'


def run(root=ROOT, *, apply=False):
    files = sorted((Path(root) / 'data/measures').glob('*.json'))
    updates = []
    for path in files:
        measure = json.loads(path.read_text(encoding='utf-8'))
        previous = measure.get('version')
        if previous not in (None, VERSION):
            raise ValueError(f'{path.name}: unexpected existing version {previous!r}; refuse to overwrite it.')
        if previous != VERSION:
            updated = {'id': measure['id'], 'version': VERSION, **{k: v for k, v in measure.items() if k != 'id'}}
            updates.append((path, updated))
    if apply:
        for path, value in updates:
            path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return {'version': VERSION, 'measures': len(files), 'missing_versions': len(updates), 'applied': apply}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--check', action='store_true')
    action.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    result = run(args.root, apply=args.apply)
    print(json.dumps(result, ensure_ascii=False))
    if args.check and result['missing_versions']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
