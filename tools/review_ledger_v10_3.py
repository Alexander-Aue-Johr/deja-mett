#!/usr/bin/env python3
"""Finite, hash-checked reverse replay of 10.3 changes to the supplied 10.2 archive.

No data is rolled back on disk. Historical test receipts are read through this
layer so an old claim is checked against its actual old data, not overwritten.
"""
import argparse
import hashlib
import json
from pathlib import Path
try:
    from . import review_ledger_v9 as strict
except ImportError:
    import review_ledger_v9 as strict
LEDGER_PATH='docs/audit_v10_3/corrections.json'
ReviewLedgerError=strict.ReviewLedgerError
sha=lambda data:hashlib.sha256(data).hexdigest()

def baseline_files(root, relatives):
    root=Path(root);relatives=list(relatives)
    p=root/LEDGER_PATH
    ledger=json.loads(p.read_text(encoding='utf-8')) if p.is_file() else None
    if ledger and (ledger.get('schema_version')!='1.0.0' or ledger.get('release')!='10.3.0'):
        raise ReviewLedgerError('Invalid 10.3 receipt')
    latest=None
    if (root/'docs/audit_v10_4/corrections.json').is_file():
        try:
            from .review_ledger_v10_4 import baseline_files as later_baseline
        except ImportError:
            from review_ledger_v10_4 import baseline_files as later_baseline
        latest=later_baseline(root,relatives)
    out={}
    for relative in relatives:
        current=latest[relative] if latest is not None else strict._file(root,relative).read_bytes()
        if ledger and relative in ledger['files']:
            current=strict._reconstruct(root,relative,current,ledger['files'][relative])
        elif ledger and relative in ledger['unchanged_files'] and sha(current)!=ledger['unchanged_files'][relative]:
            raise ReviewLedgerError(relative+': unlogged 10.3 edit')
        out[relative]=current
    return out

def baseline_bytes(root,relative):
    return baseline_files(root,[relative])[relative]

def validate_ledger(root):
    root=Path(root);ledger=json.loads((root/LEDGER_PATH).read_text(encoding='utf-8'))
    names=list(ledger['files'])+list(ledger['unchanged_files'])
    snapshots=baseline_files(root,names)
    assert len(snapshots)==len(names)
    for relative,expected in ledger.get('protected_receipts',{}).items():
        if sha(strict._file(root,relative).read_bytes())!=expected:raise ReviewLedgerError('Older receipt changed: '+relative)
    return {'valid':True,'changed_files':len(ledger['files']),'unchanged_files':len(ledger['unchanged_files']),
            'all_baseline_hashes_verified':True,'original_archive_sha256':ledger['baseline_archive_sha256']}

def record(root,baseline,archive):
    root=Path(root);baseline=Path(baseline);changed={};unchanged={}
    def patch(pointer,old,new,be=True,ae=True):
        p={'pointer':pointer,'before_exists':be,'after_exists':ae,'reason_ids':['approved-review-10.3:'+relative]}
        if be:p['before']=old
        if ae:p['after']=new
        return p
    for p in sorted((baseline/'data').rglob('*')):
        if not p.is_file():continue
        relative=p.relative_to(baseline).as_posix();a=p.read_bytes();b=(root/relative).read_bytes()
        if a==b:unchanged[relative]=sha(a);continue
        old,new=json.loads(a),json.loads(b)
        entries=[]
        if isinstance(old,list) and isinstance(new,list):
            assert len(old)==len(new),relative
            entries=[patch('/'+str(i),x,y) for i,(x,y) in enumerate(zip(old,new)) if x!=y]
        elif relative=='data/classification_assertions.json':
            assert set(old)==set(new)
            for key in old:
                if old[key]==new[key]:continue
                if key!='assertions':entries.append(patch('/'+key,old[key],new[key]));continue
                a1,b1=old[key],new[key];assert len(a1)<=len(b1)
                for i,(x,y) in enumerate(zip(a1,b1)):
                    if x!=y:entries.append(patch('/assertions/'+str(i),x,y))
                for i in range(len(a1),len(b1)):entries.append(patch('/assertions/'+str(i),None,b1[i],False,True))
        else:entries=[patch('',old,new)]
        changed[relative]={'before_sha256':sha(a),'after_sha256':sha(b),'changes':entries}
        assert strict._reconstruct(root,relative,b,changed[relative])==a,relative
    receipts={p.relative_to(baseline).as_posix():sha(p.read_bytes()) for p in baseline.glob('docs/audit_v*/corrections.json')}
    result={'schema_version':'1.0.0','release':'10.3.0','catalogue_version':'0.10','baseline_archive_sha256':sha(Path(archive).read_bytes()),
            'files':changed,'unchanged_files':unchanged,'protected_receipts':receipts,
            'decisions':'docs/audit_v10_3/approved_csp_decisions.json','report':'docs/audit_v10_3/applied_review.json'}
    target=root/LEDGER_PATH;target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    return validate_ledger(root)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--file');p.add_argument('--baseline');p.add_argument('--archive')
    a=p.parse_args()
    if a.baseline:
        if not a.archive:p.error('--archive required with --baseline')
        print(json.dumps(record(a.root,a.baseline,a.archive),indent=2))
    elif a.file:
        import sys
        sys.stdout.buffer.write(baseline_bytes(a.root,a.file))
    else:print(json.dumps(validate_ledger(a.root),indent=2))
