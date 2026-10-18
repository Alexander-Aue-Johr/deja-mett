#!/usr/bin/env python3
"""Validate canonical JSON data and write the disposable browser catalogue.

Python standard library only. Each measure and shared requirement has one
canonical home; web/data/catalog.json is a generated projection.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read_json(path):
    with Path(path).open(encoding='utf-8') as stream:
        return json.load(stream)

def load_catalogue(root=ROOT):
    root = Path(root)
    base = root / 'data'
    data = read_json(base / 'metadata.json')
    for key in ['regions','periods','requirements','relations','annotations','documents','vocabularies']:
        data[key] = read_json(base / (key + '.json'))
    data['measures'] = [read_json(p) for p in sorted((base / 'measures').glob('*.json'))]
    return data

def validate(data, root=ROOT, verify_pdf=False):
    problems = []
    def require(condition, message):
        if not condition: problems.append(message)
    def ids(items, label):
        keys = [i.get('id') for i in items]
        require(None not in keys, f'{label}: missing id')
        require(len(keys)==len(set(keys)), f'{label}: duplicate id')
        return set(keys)
    mids = ids(data['measures'],'measures')
    rids = ids(data['requirements'],'requirements')
    aids = ids(data['annotations'],'annotations')
    relids = ids(data['relations'],'relations')
    regions = ids(data['regions'],'regions'); periods=ids(data['periods'],'periods')
    docs={d['id']:d for d in data['documents']}
    ids(data['documents'],'documents')
    payments=set()
    def refs(item, label):
        require(all(r in aids for r in item.get('source_refs',[])),label+': unknown source reference')
    for m in data['measures']:
        label=m['id']
        require(m.get('region') in regions,label+': unknown region')
        require(m.get('period_id') in periods,label+': unknown period')
        require(bool(m.get('title')),label+': title missing')
        require(all(r in rids for r in m.get('requirement_ids',[])),label+': unknown requirement')
        require(all(d in docs for d in m.get('source_documents',[])),label+': unknown source document')
        for field in ['title','code','summary']:
            require(all(a in aids for a in m.get(field+'_source_refs',[])),label+': unknown '+field+' source')
        for p in m.get('payments',[]):
            require(p['id'] not in payments,label+': duplicate payment id');payments.add(p['id']);refs(p,p['id'])
            require(p.get('amount') is None or isinstance(p['amount'],(int,float)),p['id']+': amount must be numeric or null')
            require(bool(p.get('unit')),p['id']+': no payment unit')
        for c in m.get('classifications',[]):
            refs(c,label+' classification');known={v['id'] for v in data['vocabularies'].get(c['scheme'],[])}
            require(all(code in known for code in c.get('class_ids',[])),label+': classification ID not in vocabulary')
            for evidence in c.get('evidence_by_class',[]):
                refs(evidence,label+' classification evidence')
                require(evidence.get('class_id') in c.get('class_ids',[]),label+': evidence for unassigned classification')
    for req in data['requirements']:
        refs(req,req['id'])
        for c in req.get('constraints',[]):
            require(c.get('operator') in ['gte','gt','lte','lt','eq','between'],req['id']+': unsupported operator')
            require(bool(c.get('unit')),req['id']+': constraint unit missing')
            require(c.get('value') is not None,req['id']+': constraint value missing')
            if c.get('operator')=='between': require(c.get('max_value') is not None,req['id']+': interval upper bound missing')
    for a in data['annotations']:
        label=a['id'];d=docs.get(a.get('doc'))
        require(d is not None,label+': unknown PDF')
        if not d:continue
        require(isinstance(a.get('page'),int) and 1<=a['page']<=d['page_count'],label+': invalid physical page')
        if not isinstance(a.get('page'),int) or not 1<=a['page']<=d['page_count']:continue
        p=d['pages'][a['page']-1]
        require(bool(a.get('boxes')),label+': no bounding box')
        for b in a.get('boxes',[]):
            require(len(b)==4 and all(isinstance(v,(int,float)) and math.isfinite(v) for v in b),label+': invalid rectangle')
            if len(b)==4:require(0<=b[0]<b[2]<=p['width']+.01 and 0<=b[1]<b[3]<=p['height']+.01,label+': rectangle outside page')
        require(all(o.get('measure_id') in mids for o in a.get('owners',[])),label+': unknown annotation owner')
    for r in data['relations']:
        require(r.get('from') in mids,r['id']+': unknown origin')
        require(r.get('to') in mids or (r.get('to') is None and r.get('target_external')),r['id']+': unknown destination')
        require(r.get('from')!=r.get('to'),r['id']+': self-relation')
        refs(r,r['id'])
        require(all(p in payments for p in r.get('combination',{}).get('payment_ids',[])),r['id']+': unknown permitted payment')
        if r.get('combination',{}).get('mode')=='deduction':
            a=r['combination'].get('adjustment')
            require(a is None or a>=0,r['id']+': deduction must be a positive amount to subtract')
    for d in data['documents']:
        path=Path(root)/'web'/d['url']
        require(path.is_file(),d['id']+': original PDF missing')
        require(len(d['pages'])==d['page_count'],d['id']+': page metadata count mismatch')
        if verify_pdf and path.is_file():require(hashlib.sha256(path.read_bytes()).hexdigest()==d['sha256'],d['id']+': original PDF checksum mismatch')
    return problems

def build(root=ROOT, verify_pdf=False):
    data=load_catalogue(root)
    problems=validate(data,root,verify_pdf)
    if problems: raise ValueError('Catalogue validation failed:\n'+'\n'.join(problems[:40]))
    target=Path(root)/'web/data/catalog.json';target.parent.mkdir(parents=True,exist_ok=True)
    temp=target.with_suffix('.tmp')
    temp.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    os.replace(temp,target)
    return data,target

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='Validate without changing the browser cache')
    parser.add_argument('--verify-pdfs',action='store_true',help='Verify original PDF SHA-256 checksums')
    args=parser.parse_args()
    if args.check:
        data=load_catalogue();errors=validate(data,verify_pdf=args.verify_pdfs)
        if errors:
            for error in errors:print(error)
            raise SystemExit(1)
        print('Catalogue valid.')
    else:
        data,path=build(verify_pdf=args.verify_pdfs);print('Written:',path)
    print(len(data['measures']),'measure records;',len(data['requirements']),'unique requirements;',len(data['annotations']),'source annotations.')
if __name__=='__main__':main()
