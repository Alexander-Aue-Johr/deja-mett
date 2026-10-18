#!/usr/bin/env python3
"""Guarded sequential application of the reviewed NW V5 staged patch."""
from __future__ import annotations
import copy,json
from pathlib import Path
from audit_v5_nw import read,write,sha

def apply(root):
    root=Path(root);patch=read(root/'docs/audit_v5/nw_patch.json')
    operations=[]
    for name,key in [('requirements','requirements'),('annotations','annotations'),('relations','relations')]:
        path=root/f'data/{name}.json';items=read(path);by={x['id']:x for x in items};new=copy.deepcopy(items);pos={x['id']:i for i,x in enumerate(items)}
        for delta in patch[key]:
            rid=delta['id'];before=by.get(rid);after=delta['after']
            if before==after:continue
            expected=delta.get('before_sha256')
            if expected is None:
                if before is not None:raise ValueError(f'{name}/{rid}: expected absent')
                new.append(after)
            else:
                if before is None or sha(before)!=expected:raise ValueError(f'{name}/{rid}: reviewed base changed')
                new[pos[rid]]=after
        if new!=items:operations.append((path,new))
    for delta in patch['measures']:
        path=root/f"data/measures/{delta['id']}.json";m=read(path);new=copy.deepcopy(m)
        for field,value in delta['set_fields'].items():
            if m.get(field)==value:continue
            if sha(m.get(field))!=delta['before_field_sha256'][field]:raise ValueError(f'{delta["id"]}/{field}: reviewed base changed')
            new[field]=value
        new['requirement_ids']=[rid for rid in new['requirement_ids'] if rid not in delta['remove_requirement_ids']]
        for rid in delta['append_requirement_ids']:
            if rid not in new['requirement_ids']:new['requirement_ids'].append(rid)
        if m!=new:operations.append((path,new))
    # Validate every guard before the first write; preserve other regional edits.
    for path,value in operations:write(path,value)
    result={'version':'5.0.0','method':patch['method'],'patch_sha256':sha(patch),'files_written':len(operations),'requirements_added':sum(x['before_sha256'] is None for x in patch['requirements']),
        'requirements_updated':sum(x['before_sha256'] is not None for x in patch['requirements']),'annotations_added':sum(x['before_sha256'] is None for x in patch['annotations']),
        'annotations_updated':sum(x['before_sha256'] is not None for x in patch['annotations']),'scope_integration':'Root merges docs/audit_v5/nw_scope_proposals.json into data/requirement_applicability.json; this applier intentionally does not replace the shared scope model.'}
    write(root/'docs/audit_v5/nw_applied.json',result);return result
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);args=p.parse_args();print(json.dumps(apply(args.root),ensure_ascii=False))
