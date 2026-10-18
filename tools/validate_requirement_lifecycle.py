"""Guard editorial retirements without confusing them with older funding periods."""
import re


def is_active(record):
    return record.get('lifecycle', {}).get('status') != 'superseded'


def validate_requirement_lifecycle(data):
    errors = []
    requirements = {r['id']: r for r in data.get('requirements', [])}
    measures = {m['id']: m for m in data.get('measures', [])}
    annotations = {a['id']: a for a in data.get('annotations', [])}
    retired = {rid: r for rid, r in requirements.items() if not is_active(r)}

    def check(condition, message):
        if not condition:
            errors.append('requirement lifecycle: ' + message)

    def active_targets(rid, seen=None):
        seen = set() if seen is None else set(seen)
        if rid in seen:
            check(False, rid + ': replacement cycle')
            return set()
        if rid not in requirements:
            return set()
        if rid not in retired:
            return {rid}
        seen.add(rid)
        found = set()
        for target in retired[rid]['lifecycle'].get('replaced_by', []):
            found.update(active_targets(target, seen))
        return found

    retired_fields = set()
    for rid, requirement in requirements.items():
        lifecycle = requirement.get('lifecycle')
        if lifecycle:
            check(lifecycle.get('status') in {'active', 'superseded'}, rid + ': unknown lifecycle status')
        fidelity = requirement.get('source_fidelity')
        if fidelity:
            check(fidelity.get('status') in {'source_transcription', 'contextual_transcription', 'table_transcription'}, rid + ': unsupported source fidelity status')
            check(bool(fidelity.get('method')) and bool(fidelity.get('reason')), rid + ': source fidelity needs method and reason')
            check(bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(fidelity.get('reviewed_at', '')))), rid + ': source fidelity date missing')
        if rid not in retired:
            for aid in requirement.get('source_refs', []):
                check(aid not in annotations or not annotations[aid].get('historical_only'), rid + ': active requirement uses a historical-only annotation')
            continue
        check(bool(lifecycle.get('reason')) and bool(lifecycle.get('method')), rid + ': retirement needs reason and method')
        check(bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(lifecycle.get('reviewed_at', '')))), rid + ': retirement date missing')
        targets = lifecycle.get('replaced_by', [])
        check(isinstance(targets, list) and bool(targets) and len(targets) == len(set(targets)), rid + ': replacements missing or duplicated')
        for target in targets:
            check(target in requirements and target != rid, rid + ': invalid replacement ' + str(target))
        evidence = lifecycle.get('evidence_source_refs', [])
        check(isinstance(evidence, list) and bool(evidence), rid + ': retirement source evidence missing')
        check(all(aid in annotations for aid in evidence), rid + ': unknown retirement evidence')
        mids = lifecycle.get('affected_measure_ids', [])
        check(isinstance(mids, list) and len(mids) == len(set(mids)), rid + ': affected measures duplicated or malformed')
        active = active_targets(rid)
        check(bool(active), rid + ': retirement has no active successor')
        for mid in mids:
            check(mid in measures, rid + ': unknown previously linked measure ' + str(mid))
            if mid in measures:
                check(bool(active & set(measures[mid].get('requirement_ids', []))), rid + ': no scoped replacement for previous owner ' + mid)
        retired_fields.update({rid, 'scope:' + rid, 'review:' + rid})
        retired_fields.update(f['id'] for f in requirement.get('structured', {}).get('facts', []))
        retired_fields.update(r['id'] for r in requirement.get('structured', {}).get('rules', []))
        retired_fields.update('constraint:' + rid + ':' + str(i) for i, _ in enumerate(requirement.get('constraints', [])))

    for mid, measure in measures.items():
        ids = measure.get('requirement_ids', [])
        check(len(ids) == len(set(ids)), mid + ': duplicate active requirement links')
        check(not set(ids) & set(retired), mid + ': active measure links superseded requirement')
    for aid, annotation in annotations.items():
        for owner in annotation.get('owners', []):
            check(owner.get('field_id') not in retired_fields, aid + ': retired field remains an active PDF owner')
    return errors
