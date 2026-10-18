#!/usr/bin/env python3
"""Verify the frozen doc-01 delta on an isolated pre-integration catalogue."""
from __future__ import annotations
import collections
import json
import shutil
from pathlib import Path
from audit_v5_by_current import ROOT, PDF_SHA, apply_delta, read, write, sha
from build_catalog import load_catalogue, validate


def main():
    root=ROOT
    stage=root/'analysis/v5/by_current/validation'
    shutil.copytree(root/'data',stage/'data',dirs_exist_ok=True)
    (stage/'web').mkdir(parents=True,exist_ok=True)
    if not (stage/'web/pdf').exists():
        (stage/'web/pdf').symlink_to(root/'web/pdf',target_is_directory=True)
    patch=read(root/'docs/audit_v5/by_current_patch.json')
    apply_delta(stage,patch)
    data=load_catalogue(stage)
    errors=validate(data,stage,verify_pdf=True)
    scope=read(root/'docs/audit_v5/by_current_scope.json')
    groups={g['id']:g for g in scope['groups']}
    count=collections.Counter((mid,a['requirement_id']) for a in scope['assignments'] for mid in a['measure_ids'])
    rids={a['requirement_id'] for a in scope['assignments']}
    expected={(m['id'],rid) for m in data['measures'] for rid in m['requirement_ids'] if rid in rids}
    errors += [f'missing_scope_pair:{p}' for p in expected-set(count)]
    errors += [f'extra_scope_pair:{p}' for p in set(count)-expected]
    errors += [f'duplicate_scope_pair:{p}' for p,n in count.items() if n!=1]
    errors += [f'missing_group_member:{a["requirement_id"]}' for a in scope['assignments'] if not set(a['measure_ids'])<=set(groups[a['group_id']]['measure_ids'])]
    authored=patch['requirements_add']+[u['after'] for u in patch['requirements_update']]
    for r in authored:
        if any(c in r['text'] for c in ['\ufffd','Ã','Â']):errors.append(f'possible_mojibake:{r["id"]}')
        if r['text'].endswith('-'):errors.append(f'truncated_hyphenated_requirement:{r["id"]}')
        if r['review']['input_sha256']!=sha(r['text']):errors.append(f'review_hash_mismatch:{r["id"]}')
    ledger=read(root/'docs/audit_v5/by_current_pages.json')
    if [p['page'] for p in ledger['pages']]!=list(range(1,99)):
        errors.append('page_ledger_not_complete')
    extras=read(root/'docs/audit_v5/by_current_extra_sources.json')
    unresolved_payments=[x for x in extras if x['kind']=='unresolved_payment_line']
    summary={'document_id':'doc-01','pdf_sha256':PDF_SHA,'staged_patch_sha256':__import__('hashlib').sha256((root/'docs/audit_v5/by_current_patch.json').read_bytes()).hexdigest(),
             'isolated_application':True,'catalogue_validation_errors':errors,
             'pdf_checksums_verified':True,'scope_pairs':len(count),'scope_requirements':len(rids),
             'new_requirements':len(patch['requirements_add']),'updated_requirements':len(patch['requirements_update']),
             'new_annotations':len(patch['annotations_add']),'source_boxes_new':sum(len(a['boxes']) for a in patch['annotations_add']),
             'maximum_new_box_height':max(round(b[3]-b[1],3) for a in patch['annotations_add'] for b in a['boxes']),
             'page_count':len(ledger['pages']),'visual_pages':[p['page'] for p in ledger['pages'] if p['visual_review']],
             'open_rest_lines':[{'page':p['page'],**r} for p in ledger['pages'] for r in p['remaining_lines'] if r['category']=='open_unassigned'],
             'unresolved_payment_lines':unresolved_payments}
    write(root/'docs/audit_v5/by_current_validation.json',summary)
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    if errors or unresolved_payments:raise SystemExit(1)


if __name__=='__main__':main()
