#!/usr/bin/env python3
"""Apply the nine explicitly reviewed field/constraint integration corrections.

The source-audit proposal contains the precise IDs and expected pre-state.
No text, amount, comparator, unit or PDF coordinates are changed by this step.
"""
import copy
import json
from pathlib import Path
from build_catalog import load_catalogue, validate

ROOT = Path(__file__).resolve().parents[1]

def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def apply(root=ROOT):
    proposal = json.loads((root/'docs/audit_v4/by_historical_integration_findings.json').read_text(encoding='utf-8'))
    target = root/'docs/audit_v4/integration_dimensions_applied.json'
    if target.exists() and json.loads(target.read_text(encoding='utf-8')).get('applied'):
        return {'already_applied': True}
    data = load_catalogue(root)
    rs = {r['id']:r for r in data['requirements']}
    before = {}; changes=[]
    for item in proposal['dimension_corrections']:
        rid, fid = item['requirement_id'], item['fact_id']; r=rs[rid]
        before.setdefault(rid, copy.deepcopy(r))
        f = next(f for f in r['structured']['facts'] if f['id']==fid)
        cs = [c for c in r['constraints'] if c.get('fact_id')==fid]
        assert len(cs)==1, (rid, fid, 'Expected one existing derived facet')
        expected=item['before']
        assert f.get('dimension')==expected['fact_dimension'] and cs[0].get('dimension')==expected['constraint_dimension'], (rid, fid, 'Unexpected dimension')
        for key in ['kind','operator','value','unit','modality']:
            assert f.get(key)==expected[key], (rid, fid, key)
        for key in ['operator','value','unit']:
            assert cs[0].get(key)==expected[key], (rid,fid,'facet '+key)
        for obj, patch in [(f,item['set_fact']),(cs[0],item['set_constraint'])]:
            for key,value in patch.items():
                if isinstance(value,dict):obj.setdefault(key,{}).update(copy.deepcopy(value))
                else:obj[key]=value
        changes.append({'requirement_id':rid,'fact_id':fid,'set_fact':item['set_fact'],'set_constraint':item['set_constraint'],'reason':item['reason']})
    for rid,r_before in before.items():
        reasons=list(dict.fromkeys(item['reason'] for item in changes if item['requirement_id']==rid))
        rs[rid]['review']['reason']+=' V4-Integrationsprüfung: '+' '.join(reasons)
    mids=[m['id'] for m in data['measures'] if 'req-aac889f0148c9ed6' in m.get('requirement_ids',[])]
    assert sorted(mids)==['by-2007-a11-2012','by-2007-a31-2012'], mids
    errors=validate(data,root,verify_pdf=True)
    if errors:raise ValueError('\n'.join(errors[:30]))
    report={'release':'4.0.0','applied':True,'reviewed_at':'2026-10-07','reviewer':'ChatGPT',
            'method':'pdf_source_audit_v4','proposal':'by_historical_integration_findings.json',
            'facts_and_derived_facets_corrected':len(changes),'requirements_affected':len(before),
            'changes':changes,'requirements_before':list(before.values()),'validation_errors':errors}
    write(root/'data/requirements.json',data['requirements']);write(target,report)
    return {k:v for k,v in report.items() if k not in ['changes','requirements_before']}

if __name__=='__main__':print(json.dumps(apply(),ensure_ascii=False,indent=2))
