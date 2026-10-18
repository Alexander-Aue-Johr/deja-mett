#!/usr/bin/env python3
"""Strict, reversible V10 data review against the supplied, verified V9 archive.

Only canonical data are replayed. Original PDFs, source geometry, requirement
texts and existing IDs are protected. The old V9 ledger is itself immutable;
review_ledger_v9 uses this verified V10 -> V9 step before its V9 -> V8 replay.
This is a review receipt, not a schema migration or an in-place undo command.
"""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path, PurePosixPath
import sys
import zipfile

try:
    from . import review_ledger_v9 as previous
except ImportError:
    import review_ledger_v9 as previous

ReviewLedgerError = previous.ReviewLedgerError
LEDGER_PATH = 'docs/audit_v10/corrections.json'
PROPOSAL_PATH = 'docs/audit_v10/data_review_proposal.json'
BASELINE_ARCHIVE_SHA256 = '8e61e817a254538ac7e3bfe5589c79d0a405ee56b1fda2af3c142ee2309b004e'
ADDITIVE_FILES = {'data/classification_filter_policy.json'}
IMMUTABLE_DATA = {
    'data/annotations.json', 'data/documents.json', 'data/periods.json',
    'data/regions.json', 'data/relations.json', 'data/requirement_applicability.json',
    'data/review_v3_a.json', 'data/review_v3_b.json',
}
PROTECTED_SOURCE_FILES = {
    'docs/sources/jrc_csp.json', 'docs/audit_v9/corrections.json',
    'docs/audit_v9/review_plan.json', 'docs/audit_v9/correction_summary.json',
    'docs/audit_v8/classification_baseline_v7.json',
}


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical_path(relative):
    parts = PurePosixPath(relative).parts
    return (len(parts) == 2 and parts[0] == 'data' and parts[1].endswith('.json') or
            len(parts) == 3 and parts[:2] == ('data', 'measures') and parts[2].endswith('.json'))


def canonical_files(root):
    root = Path(root)
    return sorted(p.relative_to(root).as_posix() for pattern in ('data/*.json', 'data/measures/*.json')
                  for p in root.glob(pattern) if p.is_file())


def protected_source(relative):
    return relative in PROTECTED_SOURCE_FILES or relative.startswith('web/pdf/') and relative.endswith('.pdf')


def archive_snapshot(archive):
    """Read local input only, after checking its pinned archive bytes and CRCs."""
    archive = Path(archive)
    if sha(archive.read_bytes()) != BASELINE_ARCHIVE_SHA256:
        raise ReviewLedgerError('The V9 archive differs from the explicitly supplied baseline SHA-256.')
    snapshot = {}
    with zipfile.ZipFile(archive) as zipped:
        seen = set()
        for info in zipped.infolist():
            name = info.filename
            if name in seen:
                raise ReviewLedgerError(f'Duplicate archive member: {name}')
            seen.add(name)
            parts = name.rstrip('/').split('/')
            if '\\' in name or any(part in ('', '.', '..') for part in parts) or parts[0] != 'deja-mett':
                raise ReviewLedgerError(f'Unsafe or unexpected archive member: {name}')
            if (info.external_attr >> 16) & 0o170000 == 0o120000:
                raise ReviewLedgerError(f'Archive symlinks are not accepted: {name}')
            if info.is_dir():
                continue
            relative = '/'.join(parts[1:])
            if canonical_path(relative) or protected_source(relative):
                snapshot[relative] = zipped.read(info)
        broken = zipped.testzip()
        if broken:
            raise ReviewLedgerError(f'Archive CRC check failed: {broken}')
    for required in ('data/requirements.json', 'data/metadata.json', 'data/annotations.json', 'docs/audit_v9/corrections.json'):
        if required not in snapshot:
            raise ReviewLedgerError(f'The V9 archive is incomplete: {required}')
    if json.loads(snapshot['data/metadata.json']).get('release_version') != '9.0.0':
        raise ReviewLedgerError('The baseline archive does not contain release 9.0.0.')
    return snapshot


def _ids(rows, label):
    result = []
    for row in rows:
        identifier = row.get('id') if isinstance(row, dict) else None
        if not isinstance(identifier, str) or not identifier or identifier in result:
            raise ReviewLedgerError(f'{label}: missing or duplicate ID.')
        result.append(identifier)
    return result


def preservation_report(before, after):
    """Assert stable source texts/segments and stable positions of existing IDs."""
    old_rows = json.loads(before['data/requirements.json'])
    new_rows = json.loads(after['data/requirements.json'])
    if _ids(old_rows, 'V9 requirements') != _ids(new_rows, 'V10 requirements'):
        raise ReviewLedgerError('Existing requirement IDs and their array positions must remain unchanged.')
    old_fact_count = new_fact_count = old_rule_count = new_rule_count = 0
    for old, new in zip(old_rows, new_rows):
        for key in ('text', 'source_refs', 'source_segments'):
            if not previous._equal(old.get(key), new.get(key)):
                raise ReviewLedgerError(f"{old['id']}: original {key} must remain unchanged.")
        for key in ('facts', 'rules'):
            old_items = old.get('structured', {}).get(key, [])
            new_items = new.get('structured', {}).get(key, [])
            original_ids = _ids(old_items, old['id'] + '/' + key)
            current_ids = _ids(new_items, new['id'] + '/' + key)
            if current_ids[:len(original_ids)] != original_ids:
                raise ReviewLedgerError(f"{old['id']}: existing {key} IDs or positions were removed or changed.")
            if key == 'facts':
                old_fact_count += len(old_items); new_fact_count += len(new_items)
            else:
                old_rule_count += len(old_items); new_rule_count += len(new_items)
    old_measures = sorted(relative for relative in before if relative.startswith('data/measures/'))
    new_measures = sorted(relative for relative in after if relative.startswith('data/measures/'))
    if old_measures != new_measures:
        raise ReviewLedgerError('Measure editions must not be added, removed or renamed by this review.')
    for relative in old_measures:
        old, new = json.loads(before[relative]), json.loads(after[relative])
        if old.get('id') != new.get('id'):
            raise ReviewLedgerError(f'{relative}: measure ID changed.')
        if not previous._equal({k: v for k, v in old.items() if k != 'classifications'},
                               {k: v for k, v in new.items() if k != 'classifications'}):
            raise ReviewLedgerError(f'{relative}: non-classification measure data changed.')
    protected = [relative for relative in before if relative in IMMUTABLE_DATA or protected_source(relative)]
    for relative in protected:
        if relative not in after or before[relative] != after[relative]:
            raise ReviewLedgerError(f'{relative}: protected original source or historical receipt changed.')
    return {'requirements': len(old_rows), 'existing_fact_ids': old_fact_count,
            'added_fact_ids': new_fact_count - old_fact_count, 'existing_rule_ids': old_rule_count,
            'added_rule_ids': new_rule_count - old_rule_count, 'measure_editions': len(old_measures),
            'pdfs': sum(relative.startswith('web/pdf/') for relative in protected),
            'protected_files': len(protected), 'requirement_texts_and_sources': 'byte-value-identical',
            'existing_ids_and_positions': 'preserved'}


def _proposal(root):
    path = Path(root) / PROPOSAL_PATH
    if not path.exists():
        raise ReviewLedgerError(f'Missing documented review proposal: {PROPOSAL_PATH}')
    proposal = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(proposal.get('requirements'), list):
        raise ReviewLedgerError('The review proposal has no requirement records.')
    return proposal


def _patch(pointer, before, after, reason):
    return {'pointer': pointer, 'before_exists': True, 'before': before,
            'after_exists': True, 'after': after, 'reason_ids': [reason]}


def build_ledger(root, archive):
    """Build a review receipt in memory. No source or ledger is written here."""
    root = Path(root)
    before = archive_snapshot(archive)
    original_canonical = {relative for relative in before if canonical_path(relative)}
    current_canonical = set(canonical_files(root))
    if original_canonical - current_canonical:
        raise ReviewLedgerError('A canonical file present in V9 is missing.')
    additive = current_canonical - original_canonical
    if not additive <= ADDITIVE_FILES:
        raise ReviewLedgerError('Unexpected new canonical data file: ' + ', '.join(sorted(additive - ADDITIVE_FILES)))
    after = {relative: previous._file(root, relative).read_bytes() for relative in sorted(set(before) | additive)}
    if not str(json.loads(after['data/metadata.json']).get('release_version', '')).startswith('10.'):
        raise ReviewLedgerError('The reviewed working data must declare release 10.x before a V10 ledger is finalized.')
    invariants = preservation_report(before, after)
    proposal = _proposal(root)
    if proposal.get('baseline_requirements_sha256') != sha(before['data/requirements.json']):
        raise ReviewLedgerError('The documented review starts from another requirement baseline.')
    if proposal.get('after_requirements_sha256') != sha(after['data/requirements.json']):
        raise ReviewLedgerError('Current requirement data differ from the documented review after-state.')
    proposal_rows = {row['requirement_id']: row for row in proposal['requirements']}
    decisions = []
    files, unchanged, added = {}, {}, {}
    for relative in sorted(before):
        old_bytes, new_bytes = before[relative], after[relative]
        if old_bytes == new_bytes:
            unchanged[relative] = sha(old_bytes)
            continue
        if not canonical_path(relative):
            raise ReviewLedgerError(f'{relative}: source changes cannot be represented by this review.')
        old, new = json.loads(old_bytes), json.loads(new_bytes)
        if encoded(old) != old_bytes or encoded(new) != new_bytes:
            raise ReviewLedgerError(f'{relative}: canonical JSON formatting changed; exact replay would be ambiguous.')
        if relative == 'data/requirements.json':
            changes = []
            for index, (old_row, new_row) in enumerate(zip(old, new)):
                if previous._equal(old_row, new_row):
                    continue
                recorded = proposal_rows.get(old_row['id'])
                if (recorded is None or recorded.get('index') != index or
                        not previous._equal(recorded.get('before'), old_row) or
                        not previous._equal(recorded.get('after'), new_row)):
                    raise ReviewLedgerError(f"{old_row['id']}: changed requirement is not exactly covered by its reviewed proposal.")
                reason = 'v10:requirement:' + old_row['id']
                changes.append(_patch('/' + str(index), old_row, new_row, reason))
                decisions.append({'id': reason, 'requirement_id': old_row['id'],
                                  'reason': '\n'.join(recorded.get('reasons', [])),
                                  'measure_ids': recorded.get('measure_ids', [])})
        else:
            if relative.startswith('data/measures/'):
                record = next((item for item in proposal.get('measures', []) if item.get('path') == relative), None)
                reason = 'v10:classification:' + new['id']
                decisions.append({'id': reason, 'measure_id': new['id'],
                                  'reason': record.get('reason') if record else 'Aus den dokumentiert korrigierten Fakten neu abgeleitete Klassifikationsangaben.',
                                  'source_refs': record.get('source_refs', []) if record else []})
            else:
                reason = 'v10:generated:' + relative.rsplit('/', 1)[-1]
                decisions.append({'id': reason, 'file': relative,
                                  'reason': 'Abgeleitete Klassifikations-/Versionsdaten zum dokumentierten V10-Datenstand.'})
            changes = [_patch('', old, new, reason)]
        files[relative] = {'before_sha256': sha(old_bytes), 'after_sha256': sha(new_bytes), 'changes': changes}
    for relative in sorted(additive):
        value = json.loads(after[relative])
        if encoded(value) != after[relative]:
            raise ReviewLedgerError(f'{relative}: additive JSON must retain the canonical formatting.')
        reason = 'v10:added:' + relative.rsplit('/', 1)[-1]
        added[relative] = {'after_sha256': sha(after[relative]), 'after': value, 'reason_ids': [reason]}
        decisions.append({'id': reason, 'file': relative,
                          'reason': 'Neue explizite Policy für fachlich passende Facetten und die JRC-Hierarchie; in V9 nicht vorhanden.'})
    ledger = {'schema_version': '1.0.0', 'baseline_release': '9.0.0', 'reviewed_release': '10.0.0',
              'baseline_archive_sha256': BASELINE_ARCHIVE_SHA256,
              'method': 'source_review_and_exact_v10_to_v9_replay',
              'previous_ledger': 'docs/audit_v9/corrections.json',
              'previous_ledger_sha256': sha(before['docs/audit_v9/corrections.json']),
              'review_proposal': PROPOSAL_PATH, 'review_proposal_sha256': sha((root / PROPOSAL_PATH).read_bytes()),
              'baseline_canonical_files': sorted(original_canonical),
              'files': files, 'added_files': added, 'unchanged_files': unchanged,
              'preservation': invariants, 'decisions': decisions}
    _validate(root, ledger)
    return ledger


def _load(root):
    path = Path(root) / LEDGER_PATH
    if not path.exists():
        return None
    try:
        ledger = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as error:
        raise ReviewLedgerError(f'Cannot read {LEDGER_PATH}: {error}') from error
    if not isinstance(ledger, dict) or ledger.get('schema_version') != '1.0.0':
        raise ReviewLedgerError('Unsupported V10 review ledger schema.')
    if ledger.get('baseline_archive_sha256') != BASELINE_ARCHIVE_SHA256:
        raise ReviewLedgerError('The V10 ledger references another V9 archive.')
    for key in ('files', 'added_files', 'unchanged_files'):
        if not isinstance(ledger.get(key), dict):
            raise ReviewLedgerError(f'V10 ledger {key} must be an object.')
    if not isinstance(ledger.get('baseline_canonical_files'), list):
        raise ReviewLedgerError('The V10 ledger has no canonical baseline manifest.')
    if ledger.get('previous_ledger') != 'docs/audit_v9/corrections.json':
        raise ReviewLedgerError('The V9 historical ledger link changed.')
    previous._hash_field(ledger.get('previous_ledger_sha256'), 'previous_ledger_sha256')
    if sha(previous._file(Path(root), ledger['previous_ledger']).read_bytes()) != ledger['previous_ledger_sha256']:
        raise ReviewLedgerError('The historical V9 ledger changed after the V10 review.')
    return ledger


def _reviewed_v10_files(root, relatives):
    """Unwind a later maintenance receipt before applying the unchanged V10 guard."""
    if (root / 'docs/audit_v10_1/corrections.json').exists():
        try:
            from .review_ledger_v10_1 import baseline_files as v10_baseline_files
        except ImportError:
            from review_ledger_v10_1 import baseline_files as v10_baseline_files
        return v10_baseline_files(root, relatives)
    return {relative: previous._file(root, relative).read_bytes() for relative in relatives}


def _reviewed_v10_canonical_paths(root):
    if (root / 'docs/audit_v10_1/corrections.json').exists():
        try:
            from .review_ledger_v10_1 import baseline_canonical_paths
        except ImportError:
            from review_ledger_v10_1 import baseline_canonical_paths
        return baseline_canonical_paths(root)
    return canonical_files(root)


def _reverse_one(root, relative, ledger, current=None):
    if current is None:
        current = _reviewed_v10_files(root, [relative])[relative]
    if relative in ledger['added_files']:
        _added_bytes(relative, current, ledger['added_files'][relative])
        raise ReviewLedgerError(f'{relative}: this file was added in V10 and has no V9 baseline bytes.')
    if relative in ledger['files']:
        return previous._reconstruct(root, relative, current, ledger['files'][relative])
    if relative in ledger['unchanged_files']:
        expected = ledger['unchanged_files'][relative]
        previous._hash_field(expected, relative)
        if sha(current) != expected:
            raise ReviewLedgerError(f'{relative}: protected/unchanged bytes differ from the V10 review (unlogged edit).')
    elif canonical_path(relative):
        raise ReviewLedgerError(f'{relative}: canonical file is absent from the V10 review manifest.')
    return current


def baseline_bytes(root, relative):
    """Return exact V9 bytes, rejecting any unrecorded current edit to that file."""
    return baseline_files(root, [relative])[relative]


def baseline_files(root, relatives):
    root = Path(root)
    ledger = _load(root)
    relatives = list(relatives)
    current = _reviewed_v10_files(root, relatives)
    if ledger is None:
        return current
    return {relative: _reverse_one(root, relative, ledger, current[relative]) for relative in relatives}


def _added_bytes(relative, current, entry):
    if not isinstance(entry, dict) or 'after' not in entry:
        raise ReviewLedgerError(f'{relative}: invalid additive file receipt.')
    previous._hash_field(entry.get('after_sha256'), relative + '.after_sha256')
    result = encoded(entry['after'])
    if sha(current) != entry['after_sha256'] or result != current:
        raise ReviewLedgerError(f'{relative}: additive file differs from its reviewed content (unlogged edit).')
    return result


def _forward_bytes(root, relative, baseline, entry):
    reverse = {'before_sha256': entry['after_sha256'], 'after_sha256': entry['before_sha256'], 'changes': []}
    for patch in entry['changes']:
        reverse['changes'].append({'pointer': patch['pointer'], 'before_exists': patch['after_exists'],
                                   'before': patch.get('after'), 'after_exists': patch['before_exists'],
                                   'after': patch.get('before'), 'reason_ids': patch['reason_ids']})
    return previous._reconstruct(root, relative, baseline, reverse)


def _validate(root, ledger):
    root = Path(root)
    files, added, unchanged = ledger['files'], ledger['added_files'], ledger['unchanged_files']
    if set(files) & set(added) or set(files) & set(unchanged) or set(added) & set(unchanged):
        raise ReviewLedgerError('V10 file manifests overlap.')
    baseline_set = set(ledger['baseline_canonical_files'])
    if len(baseline_set) != len(ledger['baseline_canonical_files']):
        raise ReviewLedgerError('Duplicate baseline canonical paths.')
    if set(_reviewed_v10_canonical_paths(root)) != baseline_set | set(added):
        raise ReviewLedgerError('The current canonical file set differs from the V10 review (unlogged file).')
    if not set(added) <= ADDITIVE_FILES:
        raise ReviewLedgerError('Unexpected additive file in V10 review.')
    tracked_before = set(files) | set(unchanged)
    if {relative for relative in tracked_before if canonical_path(relative)} != baseline_set:
        raise ReviewLedgerError('The V10 review does not cover every baseline canonical file exactly once.')
    before, after, results = {}, {}, []
    reviewed_files = _reviewed_v10_files(root, sorted(tracked_before | set(added)))
    for relative in sorted(tracked_before):
        current = reviewed_files[relative]
        old = _reverse_one(root, relative, ledger, current)
        if relative in files:
            reconstructed = _forward_bytes(root, relative, old, files[relative])
            if reconstructed != current:
                raise ReviewLedgerError(f'{relative}: V9 -> V10 forward replay differs from the current bytes.')
            results.append({'file': relative, 'changes': len(files[relative]['changes']),
                            'before_sha256': sha(old), 'after_sha256': sha(current), 'roundtrip': 'identical'})
        before[relative], after[relative] = old, current
    for relative, entry in added.items():
        after[relative] = _added_bytes(relative, reviewed_files[relative], entry)
    invariants = preservation_report(before, after)
    if not previous._equal(invariants, ledger['preservation']):
        raise ReviewLedgerError('The recorded source/ID preservation counts do not match the replayed data.')
    if ledger.get('review_proposal') != PROPOSAL_PATH:
        raise ReviewLedgerError('The documented proposal link changed.')
    previous._hash_field(ledger.get('review_proposal_sha256'), 'review_proposal_sha256')
    if sha((root / PROPOSAL_PATH).read_bytes()) != ledger['review_proposal_sha256']:
        raise ReviewLedgerError('The documented data review proposal changed after the receipt was written.')
    return {'valid': True, 'baseline_release': '9.0.0', 'reviewed_release': '10.0.0',
            'changed_files': len(files), 'added_files': len(added), 'unchanged_files': len(unchanged),
            'baseline_canonical_files': len(baseline_set), 'current_canonical_files': len(baseline_set | set(added)),
            'files': results, 'preservation': invariants}


def validate_ledger(root):
    ledger = _load(Path(root))
    if ledger is None:
        raise ReviewLedgerError(f'Missing {LEDGER_PATH}.')
    return _validate(Path(root), ledger)


def compare_to_archive(root, archive):
    """Independently compare every reverse-replayed original to the pinned ZIP."""
    root = Path(root)
    ledger = _load(root)
    if ledger is None:
        raise ReviewLedgerError(f'Missing {LEDGER_PATH}.')
    report = _validate(root, ledger)
    snapshot = archive_snapshot(archive)
    reconstructed = baseline_files(root, snapshot)
    differences = [relative for relative, original in snapshot.items() if reconstructed[relative] != original]
    if differences:
        raise ReviewLedgerError('Reverse replay differs from the provided archive: ' + ', '.join(differences))
    report['archive_comparison'] = {'files': len(snapshot), 'differences': [], 'baseline_archive_sha256': BASELINE_ARCHIVE_SHA256}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--create', action='store_true', help='Create the receipt from the exact supplied V9 ZIP and documented after-state.')
    action.add_argument('--check', action='store_true', help='Check every recorded change, source invariant and forward/reverse replay.')
    action.add_argument('--file', help='Write one strictly verified V9 baseline file to stdout.')
    parser.add_argument('--baseline-zip', type=Path, help='Required with --create; with --check additionally verify against original archive bytes.')
    parser.add_argument('--dry-run', action='store_true', help='With --create: build and verify the receipt in memory without writing it.')
    args = parser.parse_args()
    try:
        if args.dry_run and not args.create:
            parser.error('--dry-run requires --create.')
        if args.create:
            if not args.baseline_zip:
                parser.error('--create requires --baseline-zip.')
            target = args.root / LEDGER_PATH
            if target.exists() and not args.dry_run:
                raise ReviewLedgerError('A V10 receipt already exists; it is never silently replaced.')
            ledger = build_ledger(args.root, args.baseline_zip)
            report = _validate(args.root, ledger)
            if not args.dry_run:
                target.parent.mkdir(parents=True, exist_ok=True)
                temporary = target.with_suffix('.json.tmp')
                temporary.write_bytes(encoded(ledger)); temporary.replace(target)
            report['written'] = not args.dry_run
        elif args.file:
            sys.stdout.buffer.write(baseline_bytes(args.root, args.file))
            return 0
        else:
            report = compare_to_archive(args.root, args.baseline_zip) if args.baseline_zip else validate_ledger(args.root)
        print(json.dumps(report, ensure_ascii=False, indent=2))
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        print(str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
