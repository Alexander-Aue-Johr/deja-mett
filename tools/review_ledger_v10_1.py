#!/usr/bin/env python3
"""Exact V10.1 -> V10 maintenance replay before the existing V10 -> V9 -> V8 guards.

This finite receipt allows documented fact consolidation, version fields, a
derived assertion index, maintenance metadata and one additive changelog. It
does not rewrite old receipts or provide an in-place rollback command.
"""
import argparse
import json
from pathlib import Path
import sys
import zipfile

try:
    from . import review_ledger_v10 as previous
except ImportError:
    import review_ledger_v10 as previous

strict = previous.previous
ReviewLedgerError = previous.ReviewLedgerError
encoded, sha = previous.encoded, previous.sha
LEDGER_PATH = 'docs/audit_v10_1/corrections.json'
PROPOSAL_PATH = 'docs/audit_v10_1/duplicate_review_proposal.json'
BASELINE_ARCHIVE_SHA256 = '03524fae6b9a54de1db36fefccc507f495d1fde68e18d51433e85886b83a9763'
ADDITIVE_FILES = {'data/changelog.json'}
MUTABLE_FILES = {'data/requirements.json', 'data/metadata.json', 'data/classification_assertions.json'}
METADATA_FIELDS = {'release_version', 'catalog_version', 'stats', 'classification_index', 'fact_reconciliation'}


def protected_source(relative):
    return relative.startswith(('docs/', 'analysis/')) or previous.protected_source(relative)


def archive_snapshot(archive):
    """Read only the pinned uploaded V10 archive, checking paths, types and CRCs."""
    if sha(Path(archive).read_bytes()) != BASELINE_ARCHIVE_SHA256:
        raise ReviewLedgerError('The V10 archive differs from the supplied baseline SHA-256.')
    result, seen = {}, set()
    with zipfile.ZipFile(archive) as zipped:
        for item in zipped.infolist():
            name = item.filename
            parts = name.rstrip('/').split('/')
            if name in seen or '\\' in name or any(p in ('', '.', '..') for p in parts) or parts[0] != 'deja-mett':
                raise ReviewLedgerError('Duplicate, unsafe or unexpected archive member: ' + name)
            seen.add(name)
            if (item.external_attr >> 16) & 0o170000 == 0o120000:
                raise ReviewLedgerError('Archive symlinks are not accepted: ' + name)
            if item.is_dir():
                continue
            relative = '/'.join(parts[1:])
            if previous.canonical_path(relative) or protected_source(relative):
                result[relative] = zipped.read(item)
        broken = zipped.testzip()
        if broken:
            raise ReviewLedgerError('Archive CRC check failed: ' + broken)
    for required in ('data/requirements.json', 'data/metadata.json', 'data/annotations.json', previous.LEDGER_PATH, previous.PROPOSAL_PATH):
        if required not in result:
            raise ReviewLedgerError('The V10 archive is incomplete: ' + required)
    if json.loads(result['data/metadata.json']).get('release_version') != '10.0.0':
        raise ReviewLedgerError('The baseline archive is not release 10.0.0.')
    return result


def _proposal(root):
    path = strict._file(Path(root), PROPOSAL_PATH)
    proposal = json.loads(path.read_text(encoding='utf-8'))
    if (proposal.get('schema_version') != '1' or proposal.get('source_release') != '10.0.0'
            or proposal.get('catalogue_version') != '0.10' or not isinstance(proposal.get('changes'), list)):
        raise ReviewLedgerError('Unsupported or incomplete maintenance review proposal.')
    for key in ('baseline_requirements_sha256', 'after_requirements_sha256'):
        strict._hash_field(proposal.get(key), key)
    return proposal


def _without(value, keys):
    return {key: item for key, item in value.items() if key not in keys}


def _replace_ids(value, replacements):
    if isinstance(value, str):
        return replacements.get(value, value)
    if isinstance(value, list):
        return [_replace_ids(item, replacements) for item in value]
    if isinstance(value, dict):
        return {key: _replace_ids(item, replacements) for key, item in value.items()}
    return value


def preservation_report(before, after, proposal):
    """Check the bounded maintenance scope, not just a self-consistent JSON patch."""
    for relative, content in before.items():
        mutable = relative in MUTABLE_FILES or relative.startswith('data/measures/')
        if not mutable and after.get(relative) != content:
            raise ReviewLedgerError('Protected canonical/source/historical file changed: ' + relative)
    old_meta, new_meta = (json.loads(rows['data/metadata.json']) for rows in (before, after))
    if old_meta.get('release_version') != '10.0.0' or new_meta.get('release_version') != '10.1.0' or new_meta.get('catalog_version') != '0.10':
        raise ReviewLedgerError('The maintenance release must be 10.1.0 with catalogue version string 0.10.')
    if not strict._equal(_without(old_meta, METADATA_FIELDS), _without(new_meta, METADATA_FIELDS)):
        raise ReviewLedgerError('Historical or unrelated metadata changed.')
    measures = sorted(name for name in before if name.startswith('data/measures/'))
    if measures != sorted(name for name in after if name.startswith('data/measures/')):
        raise ReviewLedgerError('The measure file set changed.')
    for relative in measures:
        old, new = json.loads(before[relative]), json.loads(after[relative])
        if new.get('version') != '0.10' or not strict._equal(_without(new, {'version'}), old):
            raise ReviewLedgerError(relative + ': only the new version string 0.10 may change.')
    if proposal['baseline_requirements_sha256'] != sha(before['data/requirements.json']) or proposal['after_requirements_sha256'] != sha(after['data/requirements.json']):
        raise ReviewLedgerError('Requirement bytes differ from the finite reviewed before/after proposal.')
    old_rows, new_rows = (json.loads(rows['data/requirements.json']) for rows in (before, after))
    if previous._ids(old_rows, 'V10 requirements') != previous._ids(new_rows, 'V10.1 requirements'):
        raise ReviewLedgerError('Requirement IDs and array positions must remain unchanged.')
    recorded = {}
    for row in proposal['changes']:
        identifier = row.get('requirement_id')
        if not identifier or identifier in recorded or type(row.get('requirement_index')) is not int:
            raise ReviewLedgerError('Duplicate or invalid requirement in maintenance proposal.')
        recorded[identifier] = row
    changed_ids, retired_count, prior_fact_count, rule_count = set(), 0, 0, 0
    for index, (old, new) in enumerate(zip(old_rows, new_rows)):
        old_s, new_s = old.get('structured', {}), new.get('structured', {})
        old_facts, new_facts = old_s.get('facts', []), new_s.get('facts', [])
        old_ids = previous._ids(old_facts, old['id'] + '/old facts')
        new_ids = previous._ids(new_facts, old['id'] + '/current facts')
        prior_fact_count += len(old_ids)
        rule_count += len(old_s.get('rules', []))
        if strict._equal(old, new):
            continue
        changed_ids.add(old['id'])
        record = recorded.get(old['id'])
        if (record is None or record['requirement_index'] != index or
                not strict._equal(record.get('before'), old) or not strict._equal(record.get('after'), new)):
            raise ReviewLedgerError(old['id'] + ': not exactly covered by its documented maintenance review.')
        if not strict._equal(_without(old, {'structured', 'constraints'}), _without(new, {'structured', 'constraints'})):
            raise ReviewLedgerError(old['id'] + ': original requirement text, IDs, sources or other fields changed.')
        if not strict._equal(_without(old_s, {'facts', 'fact_history', 'rules'}), _without(new_s, {'facts', 'fact_history', 'rules'})):
            raise ReviewLedgerError(old['id'] + ': unrelated structured metadata changed.')
        replacements = {}
        for group in record.get('groups', []):
            survivor = group.get('survivor_fact_id')
            removed = group.get('retired_fact_ids')
            if survivor not in old_ids or survivor not in new_ids or not isinstance(removed, list) or not removed or not group.get('reason'):
                raise ReviewLedgerError(old['id'] + ': invalid consolidation group.')
            for identifier in removed:
                if identifier not in old_ids or identifier in new_ids or identifier in replacements:
                    raise ReviewLedgerError(old['id'] + ': invalid or duplicate retired fact ID.')
                replacements[identifier] = survivor
        if new_ids != [identifier for identifier in old_ids if identifier not in replacements]:
            raise ReviewLedgerError(old['id'] + ': active fact IDs/order differ beyond reviewed consolidation.')
        old_history, new_history = old_s.get('fact_history', []), new_s.get('fact_history', [])
        if not strict._equal(new_history[:len(old_history)], old_history):
            raise ReviewLedgerError(old['id'] + ': prior fact history changed.')
        appended = new_history[len(old_history):]
        archived = set()
        for item in appended:
            position = item.get('original_index')
            if type(position) is not int or not 0 <= position < len(old_facts):
                raise ReviewLedgerError(old['id'] + ': invalid historical fact position.')
            identifier = old_facts[position]['id']
            if (identifier not in replacements or identifier in archived or
                    not strict._equal(item.get('original_fact'), old_facts[position]) or
                    item.get('replacement_fact_id') != replacements[identifier] or
                    item.get('version') != '0.10' or item.get('source_release') != '10.0.0' or
                    not isinstance(item.get('reason'), str) or not item['reason'].strip()):
                raise ReviewLedgerError(old['id'] + ': retired fact is not preserved exactly in its history.')
            archived.add(identifier)
        if archived != set(replacements):
            raise ReviewLedgerError(old['id'] + ': retired fact history is incomplete.')
        if not strict._equal(_replace_ids(old_s.get('rules', []), replacements), new_s.get('rules', [])):
            raise ReviewLedgerError(old['id'] + ': rules changed beyond reviewed fact-ID substitution.')
        retired_count += len(replacements)
    if set(recorded) != changed_ids:
        raise ReviewLedgerError('The proposal does not name exactly the changed requirements.')
    return {'requirements': len(old_rows), 'changed_requirements': len(changed_ids),
            'existing_fact_ids': prior_fact_count, 'retired_fact_ids': retired_count,
            'remaining_structured_fact_ids': prior_fact_count - retired_count, 'existing_rule_ids': rule_count,
            'fact_count_scope': 'structured.facts in all requirement records, including historical requirement records',
            'measure_editions': len(measures), 'measure_changes': 'only version string 0.10',
            'original_requirement_texts_and_sources': 'identical', 'retired_fact_objects': 'exactly archived',
            'remaining_ids_and_order': 'preserved',
            'pdfs': sum(name.startswith('web/pdf/') for name in before),
            'protected_files': sum(name not in MUTABLE_FILES and not name.startswith('data/measures/') for name in before)}


def _load(root):
    target = strict._file(Path(root), LEDGER_PATH)
    if not target.exists():
        return None
    ledger = json.loads(target.read_text(encoding='utf-8'))
    if (ledger.get('schema_version') != '1.0.0' or ledger.get('baseline_archive_sha256') != BASELINE_ARCHIVE_SHA256 or
            ledger.get('baseline_release') != '10.0.0' or ledger.get('reviewed_release') != '10.1.0' or
            ledger.get('catalog_version') != '0.10'):
        raise ReviewLedgerError('Unsupported maintenance receipt or V10 baseline.')
    for key in ('files', 'added_files', 'unchanged_files'):
        if not isinstance(ledger.get(key), dict):
            raise ReviewLedgerError('Invalid maintenance manifest: ' + key)
    if not isinstance(ledger.get('baseline_canonical_files'), list):
        raise ReviewLedgerError('Missing V10 canonical baseline manifest.')
    for path_key, hash_key, expected in (('previous_ledger', 'previous_ledger_sha256', previous.LEDGER_PATH),
                                         ('review_proposal', 'review_proposal_sha256', PROPOSAL_PATH)):
        if ledger.get(path_key) != expected:
            raise ReviewLedgerError('Historical receipt/proposal link changed: ' + path_key)
        strict._hash_field(ledger.get(hash_key), hash_key)
        if sha(strict._file(Path(root), expected).read_bytes()) != ledger[hash_key]:
            raise ReviewLedgerError('Historical receipt or maintenance proposal changed: ' + expected)
    return ledger


def _current_files(root, relatives):
    # Later explicitly reviewed edits must be reversed before the 10.1 receipt.
    # Never change the old receipt or accept an unlogged later after-state.
    if (Path(root) / 'docs/audit_v10_3/corrections.json').is_file():
        try:
            from .review_ledger_v10_3 import baseline_files as latest_baseline
        except ImportError:
            from review_ledger_v10_3 import baseline_files as latest_baseline
        return latest_baseline(root, relatives)
    return {relative:strict._file(root, relative).read_bytes() for relative in relatives}


def _reverse(root, relative, ledger, current=None):
    if current is None:current = _current_files(root, [relative])[relative]
    if relative in ledger['added_files']:
        previous._added_bytes(relative, current, ledger['added_files'][relative])
        raise ReviewLedgerError(relative + ': added in V10.1; no V10 baseline exists.')
    if relative in ledger['files']:
        return strict._reconstruct(root, relative, current, ledger['files'][relative])
    if relative in ledger['unchanged_files']:
        expected = ledger['unchanged_files'][relative]
        strict._hash_field(expected, relative)
        if sha(current) != expected:
            raise ReviewLedgerError(relative + ': protected/unchanged bytes differ (unlogged edit).')
    elif previous.canonical_path(relative):
        raise ReviewLedgerError(relative + ': absent from the maintenance manifest.')
    return current


def baseline_files(root, relatives):
    """Exact V10 bytes; no fabricated historical changelog and no in-place changes."""
    root = Path(root)
    ledger = _load(root)
    relatives=list(relatives)
    current=_current_files(root,relatives)
    return {name: _reverse(root, name, ledger, current[name]) if ledger else current[name] for name in relatives}


def baseline_bytes(root, relative):
    return baseline_files(root, [relative])[relative]


def baseline_canonical_paths(root):
    root = Path(root)
    ledger = _load(root)
    if ledger is None:
        return previous.canonical_files(root)
    original = ledger['baseline_canonical_files']
    if (len(original) != len(set(original)) or set(previous.canonical_files(root)) != set(original) | set(ledger['added_files'])):
        raise ReviewLedgerError('Current canonical file set differs from the maintenance receipt.')
    return list(original)


def _validate(root, ledger):
    root = Path(root)
    changed, added, unchanged = ledger['files'], ledger['added_files'], ledger['unchanged_files']
    if set(changed) & set(added) or set(changed) & set(unchanged) or set(added) & set(unchanged):
        raise ReviewLedgerError('Maintenance file manifests overlap.')
    original = ledger['baseline_canonical_files']
    if len(original) != len(set(original)) or set(previous.canonical_files(root)) != set(original) | set(added):
        raise ReviewLedgerError('Current canonical file set differs from the maintenance receipt.')
    if not set(added) <= ADDITIVE_FILES or {name for name in set(changed) | set(unchanged) if previous.canonical_path(name)} != set(original):
        raise ReviewLedgerError('Unexpected added or missing canonical maintenance file.')
    before, after, results = {}, {}, []
    current_files = _current_files(root, sorted(set(changed) | set(unchanged) | set(added)))
    for relative in sorted(set(changed) | set(unchanged)):
        current = current_files[relative]
        original_bytes = _reverse(root, relative, ledger, current)
        if relative in changed:
            if previous._forward_bytes(root, relative, original_bytes, changed[relative]) != current:
                raise ReviewLedgerError('Maintenance forward replay differs: ' + relative)
            results.append({'file': relative, 'changes': len(changed[relative]['changes']),
                            'before_sha256': sha(original_bytes), 'after_sha256': sha(current), 'roundtrip': 'identical'})
        before[relative], after[relative] = original_bytes, current
    for relative, entry in added.items():
        after[relative] = previous._added_bytes(relative, current_files[relative], entry)
    invariants = preservation_report(before, after, _proposal(root))
    if not strict._equal(invariants, ledger['preservation']):
        raise ReviewLedgerError('Recorded maintenance preservation counts differ from the replay.')
    return {'valid': True, 'baseline_release': '10.0.0', 'reviewed_release': '10.1.0',
            'changed_files': len(changed), 'added_files': len(added), 'unchanged_files': len(unchanged),
            'preservation': invariants, 'files': results}


def build_ledger(root, archive):
    """Verify the pinned archive and finite proposal, returning an unwritten receipt."""
    root = Path(root)
    before = archive_snapshot(archive)
    baseline = {name for name in before if previous.canonical_path(name)}
    current = set(previous.canonical_files(root))
    if baseline - current or not current - baseline <= ADDITIVE_FILES:
        raise ReviewLedgerError('Canonical files were removed or added outside the maintenance scope.')
    after = {name: strict._file(root, name).read_bytes() for name in sorted(set(before) | (current - baseline))}
    proposal = _proposal(root)
    invariants = preservation_report(before, after, proposal)
    changed, added, unchanged = {}, {}, {}
    for relative, old_bytes in before.items():
        new_bytes = after[relative]
        if old_bytes == new_bytes:
            unchanged[relative] = sha(old_bytes)
            continue
        old, new = json.loads(old_bytes), json.loads(new_bytes)
        if encoded(old) != old_bytes or encoded(new) != new_bytes:
            raise ReviewLedgerError(relative + ': canonical JSON formatting changed.')
        if relative == 'data/requirements.json':
            changes = [previous._patch('/'+str(row['requirement_index']), row['before'], row['after'],
                                       'v10.1:requirement:'+row['requirement_id']) for row in proposal['changes']]
        else:
            changes = [previous._patch('', old, new, 'v10.1:maintenance:'+relative)]
        changed[relative] = {'before_sha256': sha(old_bytes), 'after_sha256': sha(new_bytes), 'changes': changes}
    for relative in sorted(current - baseline):
        value = json.loads(after[relative])
        if encoded(value) != after[relative]:
            raise ReviewLedgerError(relative + ': additive JSON formatting changed.')
        added[relative] = {'after_sha256': sha(after[relative]), 'after': value,
                           'reason_ids': ['v10.1:catalogue-history']}
    ledger = {'schema_version': '1.0.0', 'baseline_release': '10.0.0', 'reviewed_release': '10.1.0',
              'catalog_version': '0.10', 'baseline_archive_sha256': BASELINE_ARCHIVE_SHA256,
              'method': 'finite_fact_consolidation_and_exact_v10_1_to_v10_replay',
              'previous_ledger': previous.LEDGER_PATH, 'previous_ledger_sha256': sha(before[previous.LEDGER_PATH]),
              'review_proposal': PROPOSAL_PATH, 'review_proposal_sha256': sha((root / PROPOSAL_PATH).read_bytes()),
              'baseline_canonical_files': sorted(baseline), 'files': changed, 'added_files': added,
              'unchanged_files': unchanged, 'preservation': invariants}
    _validate(root, ledger)
    return ledger


def validate_ledger(root):
    ledger = _load(Path(root))
    if ledger is None:
        raise ReviewLedgerError('Missing ' + LEDGER_PATH)
    return _validate(root, ledger)


def compare_to_archive(root, archive):
    report = validate_ledger(root)
    originals = archive_snapshot(archive)
    replay = baseline_files(root, originals)
    differences = [name for name, content in originals.items() if replay[name] != content]
    if differences:
        raise ReviewLedgerError('Replay differs from the supplied V10 archive: ' + ', '.join(differences))
    report['archive_comparison'] = {'files': len(originals), 'differences': [], 'baseline_archive_sha256': BASELINE_ARCHIVE_SHA256}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument('--create', action='store_true')
    actions.add_argument('--check', action='store_true')
    actions.add_argument('--file', help='Write exact verified V10 baseline bytes to stdout.')
    parser.add_argument('--baseline-zip', type=Path)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    try:
        if args.dry_run and not args.create:
            parser.error('--dry-run requires --create.')
        if args.create:
            if not args.baseline_zip:
                parser.error('--create requires --baseline-zip.')
            target = args.root / LEDGER_PATH
            if target.exists() and not args.dry_run:
                raise ReviewLedgerError('A maintenance receipt already exists; it is never silently replaced.')
            ledger = build_ledger(args.root, args.baseline_zip)
            report = _validate(args.root, ledger)
            if not args.dry_run:
                target.parent.mkdir(parents=True, exist_ok=True)
                temporary = target.with_suffix('.json.tmp')
                temporary.write_bytes(encoded(ledger)); temporary.replace(target)
            report['written'] = not args.dry_run
        elif args.file:
            sys.stdout.buffer.write(baseline_bytes(args.root, args.file)); return 0
        else:
            report = compare_to_archive(args.root, args.baseline_zip) if args.baseline_zip else validate_ledger(args.root)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        print(str(error), file=sys.stderr); return 1


if __name__ == '__main__':
    sys.exit(main())
