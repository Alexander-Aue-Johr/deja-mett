#!/usr/bin/env python3
"""Keep authority context unnumbered while explicitly reviewing its stored facts."""
import copy,json
from pathlib import Path
from build_catalog import load_catalogue, validate
ROOT=Path(__file__).resolve().parents[1]

def apply(root=ROOT):
    target=root/'docs/audit_v4/context_fact_reviews_applied.json'
    if target.exists() and json.loads(target.read_text(encoding='utf-8')).get('applied'):return {'already_applied':True}
    data=load_catalogue(root);rows={r['id']:r for r in data['requirements']};changes=[]
    for rid in ['req-v4-byh-2022-pond-publication','req-v4-byh-2022-pond-authority-records']:
        r=rows[rid]
        assert r.get('role')=='source_context' and r.get('structured',{}).get('facts'),rid
        assert r['review']['status']=='reviewed_context',rid
        before=copy.deepcopy(r)
        r['review']['status']='reviewed_structured'
        r['review']['reason']+=' V4-Integrationsprüfung: Die ausdrücklich zugeordneten Behördenfakten sind strukturiert geprüft. Der Absatz bleibt als unnummerierter Quellenkontext gekennzeichnet; er ist keine zusätzliche Bewirtschaftungspflicht des Antragstellers.'
        changes.append({'requirement_id':rid,'before':before,'new_review':copy.deepcopy(r['review'])})
    problems=validate(data,root,verify_pdf=True)
    if problems:raise ValueError('\n'.join(problems[:30]))
    (root/'data/requirements.json').write_text(json.dumps(data['requirements'],ensure_ascii=False,indent=2)+'\n')
    report={'release':'4.0.0','applied':True,'method':'pdf_source_audit_v4','reviewed_at':'2026-10-07','reviewer':'ChatGPT','changes':changes,'validation_errors':problems}
    target.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    return {'applied':True,'context_records_with_reviewed_facts':len(changes),'validation_errors':problems}

if __name__=='__main__':print(json.dumps(apply(),ensure_ascii=False,indent=2))
