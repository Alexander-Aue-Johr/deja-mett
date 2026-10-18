#!/usr/bin/env python3
"""Verify documented V9 JSON edits and reconstruct the exact V8 baseline bytes.

Historical guards use baseline_bytes(); semantic tests continue to use current
data. Reconstruction accepts only the reviewed after-state and verifies both
SHA-256 values. The ledger is evidence of a declared review, not a way to bless
arbitrary edits made after that review.
"""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys

LEDGER_PATH = 'docs/audit_v9/corrections.json'


class ReviewLedgerError(ValueError):
    """The current data or declared review differs from the recorded change."""


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _file(root, relative):
    if not isinstance(relative, str) or '\\' in relative:
        raise ReviewLedgerError('Expected a relative POSIX project path.')
    pure = PurePosixPath(relative)
    if pure.is_absolute() or any(part in ('', '.', '..') for part in relative.split('/')):
        raise ReviewLedgerError(f'Invalid project path: {relative}')
    resolved = (root / relative).resolve()
    if not resolved.is_relative_to(root.resolve()):
        raise ReviewLedgerError(f'Project path escapes its root: {relative}')
    return resolved


def _hash_field(value, label):
    if not isinstance(value, str) or not re.fullmatch(r'[a-f0-9]{64}', value):
        raise ReviewLedgerError(f'{label}: invalid SHA-256 value.')


def _ledger(root):
    target = root / LEDGER_PATH
    if not target.exists():
        return None
    try:
        ledger = json.loads(target.read_text(encoding='utf-8'))
    except (OSError, ValueError) as error:
        raise ReviewLedgerError(f'Cannot read {LEDGER_PATH}: {error}') from error
    if not isinstance(ledger, dict) or ledger.get('schema_version') != '1.0.0':
        raise ReviewLedgerError('Unsupported V9 review ledger schema.')
    if not isinstance(ledger.get('files'), dict):
        raise ReviewLedgerError('Review ledger files must be an object.')
    _hash_field(ledger.get('baseline_archive_sha256'), 'baseline_archive_sha256')
    return ledger


def _parts(pointer):
    if not isinstance(pointer, str) or (pointer and not pointer.startswith('/')):
        raise ReviewLedgerError('Expected an RFC 6901 JSON pointer.')
    if re.search(r'~(?![01])', pointer):
        raise ReviewLedgerError(f'Invalid JSON pointer escape: {pointer}')
    return [] if not pointer else [part.replace('~1', '/').replace('~0', '~') for part in pointer[1:].split('/')]


def _array_index(token, length, *, insertion=False):
    if not re.fullmatch(r'0|[1-9][0-9]*', token):
        raise ReviewLedgerError(f'Invalid array index: {token}')
    index = int(token)
    if index > length or (not insertion and index >= length):
        raise ReviewLedgerError(f'Array index outside its recorded bounds: {token}')
    return index


def _lookup(document, parts):
    current = document
    for position, token in enumerate(parts):
        if isinstance(current, dict):
            if token not in current:
                if position == len(parts) - 1:
                    return False, None
                raise ReviewLedgerError('A JSON pointer parent is missing.')
            current = current[token]
        elif isinstance(current, list):
            if token == str(len(current)) and position == len(parts) - 1:
                return False, None
            current = current[_array_index(token, len(current))]
        else:
            raise ReviewLedgerError('A JSON pointer parent is not an object or array.')
    return True, current


def _equal(actual, expected):
    # bool/int equality and int/float coercion must not conceal a changed JSON value.
    if type(actual) is not type(expected):
        return False
    if isinstance(actual, dict):
        return actual.keys() == expected.keys() and all(_equal(actual[key], expected[key]) for key in actual)
    if isinstance(actual, list):
        return len(actual) == len(expected) and all(_equal(a, b) for a, b in zip(actual, expected))
    return actual == expected


def _replace(document, parts, before_exists, before, after_exists):
    if not parts:
        if not before_exists or not after_exists:
            raise ReviewLedgerError('A root-object replay must retain a complete JSON file.')
        return deepcopy(before)
    _, parent = _lookup(document, parts[:-1])
    key = parts[-1]
    if isinstance(parent, dict):
        if before_exists:
            parent[key] = deepcopy(before)
        else:
            del parent[key]
    elif isinstance(parent, list):
        index = _array_index(key, len(parent), insertion=not after_exists)
        if before_exists and after_exists:
            parent[index] = deepcopy(before)
        elif before_exists:
            parent.insert(index, deepcopy(before))
        else:
            del parent[index]
    else:
        raise ReviewLedgerError('Replay target is not an object or array.')
    return document


def _reconstruct(root, relative, current, entry):
    if not isinstance(entry, dict) or not isinstance(entry.get('changes'), list):
        raise ReviewLedgerError(f'{relative}: invalid file review entry.')
    for key in ('before_sha256', 'after_sha256'):
        _hash_field(entry.get(key), f'{relative}.{key}')
    if _sha(current) != entry['after_sha256']:
        raise ReviewLedgerError(f'{relative}: current bytes differ from the reviewed after_sha256 (unlogged edit).')
    try:
        document = json.loads(current)
    except ValueError as error:
        raise ReviewLedgerError(f'{relative}: cannot parse current JSON.') from error
    patches = []
    for patch in entry['changes']:
        if not isinstance(patch, dict):
            raise ReviewLedgerError(f'{relative}: change must be an object.')
        parts = _parts(patch.get('pointer'))
        for field in ('before_exists', 'after_exists'):
            if type(patch.get(field)) is not bool:
                raise ReviewLedgerError(f'{relative}: {field} must be boolean.')
        if patch['before_exists'] and 'before' not in patch:
            raise ReviewLedgerError(f'{relative}: missing before value.')
        if patch['after_exists'] and 'after' not in patch:
            raise ReviewLedgerError(f'{relative}: missing after value.')
        reasons = patch.get('reason_ids')
        if not isinstance(reasons, list) or any(not isinstance(reason, str) or not reason for reason in reasons):
            raise ReviewLedgerError(f'{relative}: reason_ids must be a list of review identifiers.')
        for previous, _ in patches:
            if parts[:len(previous)] == previous or previous[:len(parts)] == parts:
                raise ReviewLedgerError(f'{relative}: duplicate or overlapping change pointers.')
        exists, value = _lookup(document, parts)
        if exists != patch['after_exists'] or (exists and not _equal(value, patch.get('after'))):
            raise ReviewLedgerError(f"{relative} #{patch['pointer']}: current value differs from the declared after patch.")
        patches.append((parts, patch))
    for parts, patch in reversed(patches):
        document = _replace(document, parts, patch['before_exists'], patch.get('before'), patch['after_exists'])
    reconstructed = (json.dumps(document, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    if _sha(reconstructed) != entry['before_sha256']:
        raise ReviewLedgerError(f'{relative}: reconstructed bytes differ from before_sha256.')
    return reconstructed


def baseline_bytes(root, relative):
    """Return unchanged bytes or an exactly verified reverse replay of reviewed edits."""
    return baseline_files(root, [relative])[relative]


def _reviewed_v9_files(root, relatives):
    """A later review is unwound first; never accept V10 bytes as a V9 after-state."""
    if (root / 'docs/audit_v10/corrections.json').exists():
        try:
            try:
                from .review_ledger_v10 import baseline_files as v9_baseline_files
            except ImportError:
                from review_ledger_v10 import baseline_files as v9_baseline_files
            return v9_baseline_files(root, relatives)
        except ValueError as error:
            # Also normalize the error class when this historical helper is run
            # as __main__ and the V10 helper imports it by its module name.
            raise ReviewLedgerError(str(error)) from error
    return {relative: _file(root, relative).read_bytes() for relative in relatives}


def baseline_files(root, relatives):
    """Batch exact replay using one ledger snapshot, without caching stale files."""
    root = Path(root)
    ledger = _ledger(root)
    relatives = list(relatives)
    current_files = _reviewed_v9_files(root, relatives)
    result = {}
    for relative in relatives:
        current = current_files[relative]
        result[relative] = (_reconstruct(root, relative, current, ledger['files'][relative])
                            if ledger is not None and relative in ledger['files'] else current)
    return result


def validate_ledger(root):
    """Validate every recorded file; raise ReviewLedgerError for any mismatch."""
    root = Path(root)
    ledger = _ledger(root)
    if ledger is None:
        raise ReviewLedgerError(f'Missing {LEDGER_PATH}.')
    result = []
    current_files = _reviewed_v9_files(root, ledger['files'])
    for relative, entry in ledger['files'].items():
        current = current_files[relative]
        baseline = _reconstruct(root, relative, current, entry)
        result.append({'file': relative, 'before_sha256': _sha(baseline),
                       'after_sha256': _sha(current), 'changes': len(entry['changes'])})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--file', help='Write verified baseline file bytes to stdout.')
    args = parser.parse_args()
    try:
        if args.file:
            sys.stdout.buffer.write(baseline_bytes(args.root, args.file))
        else:
            print(json.dumps({'valid': True, 'files': validate_ledger(args.root)}, ensure_ascii=False, indent=2))
    except (OSError, ReviewLedgerError) as error:
        print(str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
