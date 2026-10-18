#!/usr/bin/env python3
"""Hash-checked additive taxonomy release replay; does not modify disk data.

Historical tests read actual 10.3 bytes through this layer. All measure,
requirement, annotation and assignment JSON is protected against any changes.
"""
from pathlib import Path
import json, hashlib, zipfile, argparse
try:
    from . import review_ledger_v9 as strict
except ImportError:
    import review_ledger_v9 as strict
LEDGER_PATH='docs/audit_v10_4/corrections.json'
MUTABLE={'data/vocabularies.json','data/classification_filter_policy.json','data/metadata.json','data/changelog.json'}
ADDITIVE={'data/taxonomies.json'}
sha=lambda b:hashlib.sha256(b).hexdigest()
ReviewLedgerError=strict.ReviewLedgerError

def baseline_files(root,relatives):
    root=Path(root);path=root/LEDGER_PATH;ledger=json.loads(path.read_text(encoding='utf-8')) if path.is_file() else None
    if ledger and (ledger.get('release')!='10.4.0' or set(ledger['files'])-MUTABLE or set(ledger['added_files'])-ADDITIVE):raise ReviewLedgerError('Invalid 10.4 taxonomy receipt')
    result={}
    for name in relatives:
        current=strict._file(root,name).read_bytes()
        if ledger and name in ledger['files']:
            current=strict._reconstruct(root,name,current,ledger['files'][name])
        elif ledger and name in ledger['unchanged_files'] and sha(current)!=ledger['unchanged_files'][name]:
            raise ReviewLedgerError(name+': unlogged change after 10.4')
        result[name]=current
    return result

def validate_ledger(root):
    root=Path(root);ledger=json.loads((root/LEDGER_PATH).read_text(encoding='utf-8'))
    files=list(ledger['files'])+list(ledger['unchanged_files']);baseline_files(root,files)
    for name,digest in {**ledger['added_files'],**ledger['protected_receipts']}.items():
        if sha(strict._file(root,name).read_bytes())!=digest:raise ReviewLedgerError(name+': changed source/receipt')
    return {'valid':True,'changed_files':len(ledger['files']),'unchanged_files':len(ledger['unchanged_files']),'added_files':len(ledger['added_files']),'baseline_archive_sha256':ledger['baseline_archive_sha256']}

def record(root,archive):
    root=Path(root);changed={};unchanged={};protected={}
    with zipfile.ZipFile(archive) as z:
        baseline={n[len('deja-mett/'):]:z.read(n) for n in z.namelist() if n.startswith('deja-mett/data/') and not n.endswith('/')}
        for name,old in baseline.items():
            current=strict._file(root,name).read_bytes()
            if old==current:unchanged[name]=sha(old);continue
            if name not in MUTABLE:raise ReviewLedgerError('Unexpected data modification: '+name)
            entry={'before_sha256':sha(old),'after_sha256':sha(current),'changes':[{'pointer':'','before_exists':True,'after_exists':True,'before':json.loads(old),'after':json.loads(current),'reason_ids':['source-registry-and-search-v10.4']} ]}
            assert strict._reconstruct(root,name,current,entry)==old,name
            changed[name]=entry
        for name in z.namelist():
            if name.startswith('deja-mett/docs/audit_v') and name.endswith('/corrections.json'):
                rel=name[len('deja-mett/'):];protected[rel]=sha(z.read(name))
    added={}
    for p in (root/'data').rglob('*'):
        if p.is_file():
            rel=p.relative_to(root).as_posix()
            if rel not in baseline:
                if rel not in ADDITIVE:raise ReviewLedgerError('Unexpected additional canonical file: '+rel)
                added[rel]=sha(p.read_bytes())
    ledger={'schema_version':'1.0.0','release':'10.4.0','catalogue_version':'0.10','baseline_archive_sha256':sha(Path(archive).read_bytes()),'files':changed,'unchanged_files':unchanged,'added_files':added,'protected_receipts':protected,'reason':'Add published taxonomy definitions, display metadata and unchanged-measure search/navigation features; no measure/fact/classification assignment changes.'}
    target=root/LEDGER_PATH;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
    return validate_ledger(root)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--archive',type=Path);a=p.parse_args()
    print(json.dumps(record(a.root,a.archive) if a.archive else validate_ledger(a.root),indent=2))
