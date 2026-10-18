"""Validate catalogue versions, changelog entries and inactive fact history.

The catalogue version is a string, not a number or funding period. Older
catalogues without this additive version marker retain their original contract.
"""
import re


VERSION = re.compile(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\Z")


def validate_developer_data(data):
    problems = []

    def check(condition, message):
        if not condition:
            problems.append(message)

    def version(value):
        return isinstance(value, str) and bool(VERSION.fullmatch(value))

    current = data.get('catalog_version')
    changelog = data.get('changelog')
    if current is not None:
        check(version(current), 'catalog_version: expected a dotted version string, e.g. "0.10".')
        check(isinstance(changelog, dict), 'changelog: missing for versioned catalogue.')
    if isinstance(changelog, dict):
        entries = changelog.get('entries', [])
        check(isinstance(entries, list) and bool(entries), 'changelog: non-empty entries required.')
        entries = entries if isinstance(entries, list) else []
        values = [e.get('version') for e in entries if isinstance(e, dict)]
        check(len(values) == len(entries) and all(version(v) for v in values), 'changelog: malformed version entry.')
        check(len(values) == len(set(str(v) for v in values)), 'changelog: duplicate version.')
        check(changelog.get('version_scheme') == 'catalog', 'changelog: version_scheme must be catalog.')
        check(changelog.get('current_version') == current, 'changelog: current version differs from catalogue.')
        check(current in values, 'changelog: current version entry missing.')
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            label = 'changelog ' + str(entry.get('version'))
            check(all(isinstance(entry.get(k), str) and entry[k].strip() for k in ('title', 'summary')), label + ': title and summary required.')
            changes = entry.get('changes')
            check(isinstance(changes, list) and bool(changes) and all(isinstance(x, str) and x.strip() for x in changes), label + ': changes must be non-empty text entries.')
        for measure in data.get('measures', []):
            check(version(measure.get('version')), measure['id'] + ': version must be a string, e.g. "0.10".')
            check(measure.get('version') in values, measure['id'] + ': version has no changelog entry.')
    elif current is not None:
        for measure in data.get('measures', []):
            check(version(measure.get('version')), measure['id'] + ': version must be a string.')

    for req in data.get('requirements', []):
        structured = req.get('structured') or {}
        history = structured.get('fact_history', [])
        if not history:
            continue
        label = req['id'] + ' fact_history'
        check(isinstance(history, list), label + ': expected array.')
        if not isinstance(history, list):
            continue
        active = {f.get('id') for f in structured.get('facts', [])}
        retired = set()
        for entry in history:
            if not isinstance(entry, dict):
                check(False, label + ': invalid history entry.')
                continue
            original = entry.get('original_fact')
            old_id = original.get('id') if isinstance(original, dict) else None
            target = entry.get('replacement_fact_id')
            index = entry.get('original_index')
            check(isinstance(old_id, str) and bool(old_id) and old_id not in retired and old_id not in active, label + ': original ID missing, duplicated or still active.')
            retired.add(old_id)
            check(target in active and target != old_id, label + ': replacement must be an active fact in the same requirement.')
            check(isinstance(index, int) and not isinstance(index, bool) and index >= 0, label + ': original_index must be a non-negative integer.')
            check(isinstance(entry.get('reason'), str) and bool(entry['reason'].strip()), label + ': reason required.')
            check(version(entry.get('version')), label + ': catalogue version string required.')
            check(isinstance(entry.get('source_release'), str) and bool(re.fullmatch(r'\d+\.\d+\.\d+', entry['source_release'])), label + ': original application release required.')
    return problems
