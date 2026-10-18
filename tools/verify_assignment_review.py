"""Validate the self-contained comparison snapshot and its PDF evidence."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def verify(root=ROOT):
    root=Path(root)
    review=json.loads((root/'web/data/canonical/review/assignment-review.json').read_text(encoding='utf-8'))
    annotations={a['id']:a for a in json.loads((root/'data/annotations.json').read_text(encoding='utf-8'))}
    measures={p.stem:json.loads(p.read_text(encoding='utf-8')) for p in (root/'data/measures').glob('*.json')}
    errors=[]
    for case in review['cases']:
        measure=measures.get(case['measure_id'])
        if not measure:errors.append('Unknown measure: '+case['measure_id']);continue
        for evidence in case['evidence']:
            anchor=annotations.get(evidence['id'])
            if not anchor or any(evidence[k]!=anchor.get(k) for k in ['doc','page','quote']):errors.append('Invalid PDF evidence: '+evidence['id'])
        if case['assessment']=='Handzuordnung':
            expected=set(case['approval']['recommended_codes'])
            current={code.split(':')[-1] for c in measure.get('classifications',[]) if c['scheme']=='jrc_csp' for code in c['class_ids']}
            if expected!=current:errors.append('Adoption differs: '+case['measure_id'])
            change=case['approval'].get('recorded_change')
            if not change or set(change['after_codes'])!=expected:errors.append('Adoption evidence missing: '+case['measure_id'])
    groups=review.get('preference_groups')
    clusters=[c for p in groups for g in p['groups'] for code in g['codes'] for c in code['clusters']] if groups else [c for g in review['groups'] for code in g['codes'] for c in code['clusters']]
    if len({c['id'] for c in clusters})!=len(clusters):errors.append('Duplicate cluster')
    if {i for c in clusters for i in c['case_indices']}!=set(range(len(review['cases']))):errors.append('Incomplete grouping')
    return {'passed':not errors,'errors':errors,'cases':len(review['cases']),'clusters':len(clusters)}

if __name__=='__main__':
    result=verify();print(json.dumps(result,ensure_ascii=False,indent=2))
    raise SystemExit(0 if result['passed'] else 1)
