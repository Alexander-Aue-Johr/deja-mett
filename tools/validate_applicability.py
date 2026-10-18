"""Validate explicit presentation/applicability links without inferring inheritance."""
from collections import Counter

SCOPES = {'direct', 'parent', 'common', 'unresolved'}
GROUP_KINDS = {'source_parent', 'measure_parent', 'program', 'cross_program', 'shared_source', 'measure', 'unresolved'}


def validate_applicability(data):
    model = data.get('requirement_applicability')
    release = str(data.get('release_version', '0.0.0'))
    explicit_scopes_required = release.split('.')[0].isdigit() and int(release.split('.')[0]) >= 5
    if model is None:
        return ['catalogue: requirement_applicability missing'] if explicit_scopes_required else []
    errors = []

    def check(condition, message):
        if not condition:
            errors.append('requirement_applicability: ' + message)

    check(model.get('schema_version') == '1.0', 'unsupported schema version')
    check(model.get('status') in {'draft', 'complete'}, 'status missing')
    if explicit_scopes_required:
        check(model.get('status') == 'complete', 'every linked requirement needs an explicit scope')
    measures = {m['id']: m for m in data['measures']}
    requirements = {r['id']: r for r in data['requirements']}
    annotations = {a['id']: a for a in data['annotations']}
    groups = {}

    def active(value):
        return value.get('lifecycle', {}).get('status') != 'superseded'

    active_group_ids = {a.get('group_id') for a in model.get('assignments', []) if active(a)}

    def refs(value, label, allow_historical=False):
        ids = value.get('source_refs', [])
        check(isinstance(ids, list) and bool(ids), label + ': source evidence missing')
        for aid in ids:
            check(aid in annotations, label + ': unknown annotation ' + str(aid))
            if aid in annotations and not allow_historical:
                check(not annotations[aid].get('historical_only'), label + ': historical-only evidence')

    for group in model.get('groups', []):
        gid = group.get('id')
        check(bool(gid) and gid not in groups, 'missing or duplicate group id')
        groups[gid] = group
        check(bool(group.get('label')), str(gid) + ': label missing')
        check(group.get('kind') in GROUP_KINDS, str(gid) + ': unknown group kind')
        refs(group, str(gid), allow_historical=gid not in active_group_ids)
        parent = group.get('parent_measure_id')
        if parent:
            check(parent in measures, str(gid) + ': unknown parent measure')

    assigned = Counter()
    for assignment in model.get('assignments', []):
        rid = assignment.get('requirement_id')
        label = str(rid)
        check(rid in requirements, label + ': unknown requirement')
        if not active(assignment):
            check(rid in requirements and not active(requirements[rid]), label + ': archived scope must refer to a superseded requirement')
            refs(assignment, label, allow_historical=True)
            check(bool(assignment.get('lifecycle', {}).get('reason')), label + ': archived scope reason missing')
            continue
        check(rid not in requirements or active(requirements[rid]), label + ': active scope for superseded requirement')
        check(assignment.get('scope') in SCOPES, label + ': invalid scope')
        check(bool(assignment.get('reason')), label + ': scope reason missing')
        check(bool(assignment.get('method')), label + ': method missing')
        refs(assignment, label)
        mids = assignment.get('measure_ids', [])
        check(isinstance(mids, list) and bool(mids), label + ': measure_ids missing')
        check(len(mids) == len(set(mids)), label + ': duplicate measure_ids')
        gid = assignment.get('group_id')
        if gid:
            check(gid in groups, label + ': unknown source group')
        if assignment.get('scope') == 'parent':
            check(gid in groups, label + ': parent must name its immediate source/base group')
            if gid in groups:
                check(groups[gid].get('kind') in {'source_parent', 'measure_parent'}, label + ': parent group has no parent type')
        parent = assignment.get('parent_measure_id') or groups.get(gid, {}).get('parent_measure_id')
        for mid in mids:
            assigned[(mid, rid)] += 1
            check(mid in measures, label + ': unknown measure ' + str(mid))
            if mid in measures:
                check(rid in measures[mid].get('requirement_ids', []), label + ': assignment without actual measure link ' + mid)
            if parent:
                check(parent in measures and parent != mid, label + ': invalid immediate parent measure')
                if parent in measures:
                    check(rid in measures[parent].get('requirement_ids', []), label + ': parent does not contain this requirement')
                    check(any(r.get('from') == mid and r.get('to') == parent and r.get('type') in {'requires', 'extends', 'modifies'} and r.get('status') == 'documented' for r in data['relations']), label + ': named parent lacks a documented directed base relation')
    check(all(n == 1 for n in assigned.values()), 'one measure/requirement link has multiple conflicting scopes')
    if model.get('status') == 'complete':
        expected = {(m['id'], rid) for m in measures.values() for rid in m.get('requirement_ids', [])}
        missing = sorted(expected - set(assigned))
        check(not missing, 'unassigned requirement links: ' + str(missing[:12]))
        check(set(assigned) <= expected, 'scope without linked requirement')
    return errors
