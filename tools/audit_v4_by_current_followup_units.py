#!/usr/bin/env python3
"""Remove inferred common payment units from only the V4 ÖR follow-up relations.

The supplied matrices permit or prohibit combinations but do not consistently
specify a common payment basis. In particular, tree and area rates must not be
silently assigned the same unit. Default is preview; --apply writes changes.
"""
import argparse
import copy
import json
from pathlib import Path

from audit_v4_by_current import ROOT, DAY, METHOD, read, write

SOURCE_STAGE = 'by_current_available_sources_followup'
NOTES = {
    'sum': 'ÖR-Prämiensatz und gemeinsame Prämienbasis nicht in der Quelle beziffert; daher derzeit keine berechenbare Gesamtprämie. Unterschiedliche Bezugsgrößen, etwa Baum und Fläche, dürfen nicht addiert werden.',
    'deduction': 'Quellzeichen # bedeutet Prämienabschlag, dessen Höhe die Quelle nicht nennt. Eine gemeinsame Prämienbasis wird aus diesem Zeichen nicht abgeleitet.',
}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root', type=Path, default=ROOT)
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()
    root = args.root.resolve()
    path = root / 'data/relations.json'
    applied_path = root / 'docs/audit_v4/by_current_followup_units_patch.json'
    relations = read(path)
    selected = [r for r in relations if r.get('audit',{}).get('stage') == SOURCE_STAGE
                and r.get('combination',{}).get('mode') in NOTES]
    assert selected, 'Apply the main ÖR follow-up before this unit correction.'
    if applied_path.exists() and read(applied_path).get('applied'):
        old = read(applied_path)
        byid = {r['id']:r for r in selected}
        assert all(c['id'] in byid and byid[c['id']]['combination'] == c['after'] for c in old['changes'])
        print(json.dumps({'already_applied':True, 'preserved_report':str(applied_path),
                          'changed_relations':len(old['changes'])}, ensure_ascii=False, indent=2))
        return
    changes = []
    for r in selected:
        old = copy.deepcopy(r['combination'])
        r['combination'].pop('unit', None)
        r['combination'].pop('period', None)
        r['combination']['note'] = NOTES[r['combination']['mode']]
        if old != r['combination']:
            changes.append({'id':r['id'], 'before':old, 'after':copy.deepcopy(r['combination']),
                            'source_refs':r['source_refs']})
    report = {'stage':'by_current_followup_uninferred_payment_basis', 'method':METHOD,
              'reviewed_at':DAY, 'applied':args.apply,
              'reason':'The supplied ÖR matrices do not consistently print a common payment unit or period. Keep those unspecified; no hectare/year assumption for tree- or area-related pairs.',
              'selected_relations':len(selected), 'changes':changes}
    if args.apply:
        write(path, relations)
    write(applied_path if args.apply else root/'docs/audit_v4/by_current_followup_units_patch_preview.json', report)
    print(json.dumps({'selected_relations':len(selected), 'changed_relations':len(changes),
                      'applied':args.apply},ensure_ascii=False,indent=2))


if __name__ == '__main__':
    main()
