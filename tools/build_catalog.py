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
import re
from pathlib import Path
try:
    from .validate_applicability import validate_applicability
    from .validate_requirement_lifecycle import validate_requirement_lifecycle
    from .validate_subject_model import validate_subject_model
    from .fact_search import project_fact_search, validate_fact_search_index
    from .validate_classification_assertions import validate_classification_assertions
    from .validate_classification_review import validate_classification_review, project_classification_coverage
    from .source_supplements import validate_source_supplements
    from .taxonomy_models import project_taxonomy_models, validate_taxonomy_models, validate_legacy_model_metadata
    from .classification_context import project_classification_context, validate_classification_context_index
    from .validate_compact_facts import validate_compact_facts
    from .validate_classification_filter_policy import validate_classification_filter_policy
    from .validate_developer_data import validate_developer_data
    from .validate_source_references import validate_source_references, validate_annotation_reachability
    from .validate_current_data import validate_current_data
    from .catalog_projection import project_annotation_owners, validate_annotation_owners, project_catalog_stats, validate_measure_regions
    from .relation_contexts import expand_relations, validate_relation_contexts
except ImportError:
    from validate_applicability import validate_applicability
    from validate_requirement_lifecycle import validate_requirement_lifecycle
    from validate_subject_model import validate_subject_model
    from fact_search import project_fact_search, validate_fact_search_index
    from validate_classification_assertions import validate_classification_assertions
    from validate_classification_review import validate_classification_review, project_classification_coverage
    from source_supplements import validate_source_supplements
    from taxonomy_models import project_taxonomy_models, validate_taxonomy_models, validate_legacy_model_metadata
    from classification_context import project_classification_context, validate_classification_context_index
    from validate_compact_facts import validate_compact_facts
    from validate_classification_filter_policy import validate_classification_filter_policy
    from validate_developer_data import validate_developer_data
    from validate_source_references import validate_source_references, validate_annotation_reachability
    from validate_current_data import validate_current_data
    from catalog_projection import project_annotation_owners, validate_annotation_owners, project_catalog_stats, validate_measure_regions
    from relation_contexts import expand_relations, validate_relation_contexts

ROOT = Path(__file__).resolve().parents[1]
CANONICAL_TABLES = ['metadata','regions','periods','requirements','relations','annotations','documents','vocabularies']

def canonical_paths(root=ROOT):
    root=Path(root)
    extra=[root/'data'/(name+'.json') for name in ['requirement_applicability','classification_assertions','classification_filter_policy','changelog','taxonomies','relation_contexts','classification_review','source_supplements','taxonomy_model_assets','taxonomy_model_assignments'] if (root/'data'/(name+'.json')).exists()]
    return [root/'data'/(name+'.json') for name in CANONICAL_TABLES]+extra+sorted((root/'data/measures').glob('*.json'))

def publish_canonical_files(root, data):
    """Publish byte-for-byte source JSON for a static, read-only inspector.

    The manifest is an explicit allowlist. A browser projection is never passed
    off as the original measure/requirement file.
    """
    root=Path(root); manifest=[]; integrity={}
    for source in canonical_paths(root):
        relative=source.relative_to(root).as_posix()
        content=source.read_bytes()
        target=root/'web/data/canonical'/source.relative_to(root/'data')
        target.parent.mkdir(parents=True,exist_ok=True)
        temp=target.with_suffix('.tmp');temp.write_bytes(content);os.replace(temp,target)
        manifest.append(relative)
        integrity[relative]={'sha256':hashlib.sha256(content).hexdigest(),'bytes':len(content)}
    # This directory is a disposable mirror. A removed canonical table must
    # not linger there as a directly addressable historical JSON download.
    canonical_cache = root/'web/data/canonical'
    allowed = {canonical_cache/Path(relative).relative_to('data') for relative in manifest}
    for obsolete in canonical_cache.rglob('*.json'):
        if obsolete not in allowed:
            obsolete.unlink()
    data['canonicalFiles']=manifest
    data['canonicalFileIntegrity']=integrity

def read_json(path):
    with Path(path).open(encoding='utf-8') as stream:
        return json.load(stream)

def load_catalogue(root=ROOT):
    root = Path(root)
    base = root / 'data'
    data = read_json(base / 'metadata.json')
    if 'fact_search_index' in data:
        raise ValueError('fact_search_index is generated from canonical facts, not authored in metadata.json.')
    for key in ['regions','periods','requirements','relations','annotations','documents','vocabularies']:
        data[key] = read_json(base / (key + '.json'))
    if any('owners' in annotation for annotation in data['annotations']):
        raise ValueError('data/annotations.json: owners are a generated reverse index; edit source_refs instead.')
    if (base / 'requirement_applicability.json').exists():
        data['requirement_applicability'] = read_json(base / 'requirement_applicability.json')
    if (base / 'classification_assertions.json').exists():
        data['classification_assertions'] = read_json(base / 'classification_assertions.json')
    if (base / 'classification_filter_policy.json').exists():
        data['classification_filter_policy'] = read_json(base / 'classification_filter_policy.json')
    if (base / 'changelog.json').exists():
        data['changelog'] = read_json(base / 'changelog.json')
    if (base / 'taxonomies.json').exists():
        data['taxonomies'] = read_json(base / 'taxonomies.json')
    project_taxonomy_models(data, root)
    if (base / 'classification_review.json').exists():
        data['classification_review'] = read_json(base / 'classification_review.json')
    if (base / 'source_supplements.json').exists():
        data['source_supplements'] = read_json(base / 'source_supplements.json')
    data['measures'] = [read_json(p) for p in sorted((base / 'measures').glob('*.json'))]
    contexts = base / 'relation_contexts.json'
    if contexts.exists():
        data['relation_contexts'] = read_json(contexts)
    data['relations'] = expand_relations(data['relations'], data.get('relation_contexts'))
    project_fact_search(data)
    project_classification_context(data)
    project_annotation_owners(data)
    project_classification_coverage(data)
    return project_catalog_stats(data)

def validate(data, root=ROOT, verify_pdf=False):
    try:
        from .pdf_files import validate_pdf_files
    except ImportError:
        from pdf_files import validate_pdf_files
    try:
        from .document_representations import validate_document_representation
    except ImportError:
        from document_representations import validate_document_representation
    try:
        from .build_taxonomies import validate_taxonomies
    except ImportError:
        from build_taxonomies import validate_taxonomies
    validators = (validate_measure_regions, validate_taxonomies, validate_taxonomy_models, validate_applicability,
                  validate_requirement_lifecycle, validate_subject_model, validate_fact_search_index,
                  validate_classification_assertions, validate_classification_context_index,
                  validate_classification_review, validate_source_supplements, validate_compact_facts,
                  validate_classification_filter_policy, validate_developer_data,
                  validate_source_references, validate_annotation_reachability,
                  validate_current_data, validate_relation_contexts,
                  validate_annotation_owners)
    problems = [error for validator in validators for error in validator(data)]
    problems.extend(validate_legacy_model_metadata(data, root))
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
        if req.get('review'):
            review=req['review']
            require(review.get('status') in ['unreviewed','reviewed_structured','reviewed_no_fact','reviewed_ambiguous','reviewed_context'],req['id']+': invalid review status')
            require(bool(review.get('reason')),req['id']+': review reason missing')
            require(bool(review.get('method')),req['id']+': review method missing')
            if review.get('status') != 'unreviewed':
                require(bool(review.get('reviewer')),req['id']+': reviewer missing')
                require(bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}',str(review.get('reviewed_at','')))),req['id']+': review date missing or malformed')
        for revision in req.get('source_revisions',[]):
            label=req['id']+' source revision'
            require(bool(re.fullmatch(r'\d+\.\d+\.\d+',str(revision.get('version','')))),label+': version missing or malformed')
            original=revision.get('original_text')
            require(isinstance(original,str) and bool(original),label+': original text missing')
            if isinstance(original,str):
                require(hashlib.sha256(original.encode('utf-8')).hexdigest()==revision.get('original_sha256'),label+': original text checksum mismatch')
            require(bool(revision.get('reason')),label+': reason missing')
            require(isinstance(revision.get('source_refs'),list),label+': original source_refs missing')
            refs(revision,label)
            require(isinstance(revision.get('source_segments'),list),label+': original source_segments missing')
            for segment in revision.get('source_segments',[]):
                refs(segment,label+' segment')
                start,end=segment.get('start'),segment.get('end')
                require(isinstance(original,str) and isinstance(start,int) and isinstance(end,int) and 0<=start<end<=len(original),label+': invalid original text span')
        for prefix in req.get('context_prefixes',[]):
            refs(prefix,req['id']+' context prefix')
            require(bool(prefix.get('text')),req['id']+': empty context prefix')
        structured=req.get('structured',{})
        facts=structured.get('facts',[])
        fact_ids=ids(facts,req['id']+' facts')
        if structured:
            require(structured.get('schema_version')=='2.0',req['id']+': unsupported structured version')
            require(structured.get('status') in ['partial','curated'],req['id']+': invalid semantic coverage status')
        def evidence(item,label):
            e=item.get('evidence',{})
            refs(e,label)
            require(all(r in aids for r in e.get('parent_source_refs',[])),label+': unknown parent source reference')
            require(all(r in aids for r in e.get('context_source_refs',[])),label+': unknown contextual source reference')
            span=e.get('source_span')
            if span:
                start,end=span.get('start'),span.get('end')
                require(isinstance(start,int) and isinstance(end,int) and 0<=start<end<=len(req['text']),label+': invalid source text span')
                if isinstance(start,int) and isinstance(end,int) and 0<=start<end<=len(req['text']):
                    require(not e.get('quote') or e['quote']==req['text'][start:end],label+': evidence quote differs from text span')
        def ast(node,label):
            if not isinstance(node,dict):require(False,label+': missing AST node');return
            op=node.get('op')
            require(op in ['fact','all','any','not'],label+': unsupported AST operator')
            if op=='fact':require(node.get('fact_id') in fact_ids,label+': unknown AST fact')
            elif op=='not':ast(node.get('arg'),label)
            elif op in ['all','any']:
                require(bool(node.get('args')),label+': empty logical group')
                for child in node.get('args',[]):ast(child,label)
        rule_ids=ids(structured.get('rules',[]),req['id']+' rules')
        for fact in facts:
            label=req['id']+' '+fact['id'];evidence(fact,label)
            require(fact.get('kind') in ['quantity','date','duration','frequency','action','category'],label+': unsupported fact kind')
            require(isinstance(fact.get('subject'),dict) and bool(fact['subject'].get('label')),label+': subject label missing')
            require(fact.get('modality') in ['obligation','prohibition','permission','condition','consequence','definition','exception'],label+': unknown modality')
            require(fact.get('operator') in ['gte','gt','lte','lt','eq','neq','between','in','not_in','required','prohibited','permitted'],label+': unknown fact operator')
            if fact.get('operator') in ['gte','gt','lte','lt','between']:
                require(fact.get('value') is not None,label+': comparison without value')
                require(bool(fact.get('unit')),label+': comparison without unit')
            if fact.get('operator')=='between':require(fact.get('max_value') is not None,label+': range without upper bound')
            require(all(i in fact_ids for i in fact.get('affects_fact_ids',[])),label+': unknown affected fact')
            require(all(i in fact_ids for i in fact.get('temporal',{}).get('related_action_ids',[])),label+': unknown temporal action reference')
        for rule in structured.get('rules',[]):
            label=req['id']+' '+rule['id'];evidence(rule,label)
            require(rule.get('kind') in ['if','unless','all','any','require'],label+': unknown rule kind')
            fields=[k for k in ['condition','then','body','exception'] if rule.get(k)]
            require(bool(fields) or bool(rule.get('args')),label+': rule has no AST')
            for field in fields:ast(rule[field],label)
            for node in rule.get('args',[]):ast(node,label)
            if rule.get('kind')=='if':require(bool(rule.get('condition')) and bool(rule.get('then') or rule.get('body')),label+': implication missing condition or consequence')
            if rule.get('kind')=='unless':require(bool(rule.get('body') or rule.get('then')) and bool(rule.get('exception') or rule.get('condition')),label+': exception missing body or exception')
        for c in req.get('constraints',[]):
            require(c.get('operator') in ['gte','gt','lte','lt','eq','between'],req['id']+': unsupported operator')
            require(bool(c.get('unit')),req['id']+': constraint unit missing')
            require(c.get('value') is not None,req['id']+': constraint value missing')
            if c.get('operator')=='between': require(c.get('max_value') is not None,req['id']+': interval upper bound missing')
            if c.get('fact_id'):require(c['fact_id'] in fact_ids,req['id']+': constraint references unknown fact')
            require(all(r in rule_ids for r in c.get('condition_rule_ids',[])),req['id']+': constraint references unknown semantic rule')
            refs(c,req['id']+' constraint')
        for segment in req.get('source_segments',[]):
            refs(segment,req['id']+' source segment')
            require(isinstance(segment.get('start'),int) and isinstance(segment.get('end'),int) and 0<=segment['start']<segment['end']<=len(req['text']),req['id']+': invalid source segment')
        for span in structured.get('residual_spans',[]):
            require(isinstance(span.get('start'),int) and isinstance(span.get('end'),int) and 0<=span['start']<span['end']<=len(req['text']),req['id']+': invalid residual text span')
            require(bool(span.get('reason')),req['id']+': residual text span has no reason')
    for a in data['annotations']:
        label=a['id'];d=docs.get(a.get('doc'))
        require(isinstance(a.get('owners'),list),label+': generated annotation owners must be an array')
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
        require(all(r in aids for r in a.get('parent_source_refs',[])),label+': unknown parent annotation')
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
        problems.extend(validate_document_representation(d, root, verify_pdf))
        problems.extend(validate_pdf_files(d, root, verify_pdf))
        require(len(d['pages'])==d['page_count'],d['id']+': page metadata count mismatch')
    return problems

def build(root=ROOT, verify_pdf=False):
    data=load_catalogue(root)
    problems=validate(data,root,verify_pdf)
    if problems: raise ValueError('Catalogue validation failed:\n'+'\n'.join(problems[:40]))
    try:
        from .pdf_files import publish_pdfs
    except ImportError:
        from pdf_files import publish_pdfs
    publish_pdfs(root, data['documents'])
    publish_canonical_files(root,data)
    target=Path(root)/'web/data/catalog.json';target.parent.mkdir(parents=True,exist_ok=True)
    temp=target.with_suffix('.tmp')
    temp.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    os.replace(temp,target)
    try:
        from .relational_projection import write_relational_projection
    except ImportError:
        from relational_projection import write_relational_projection
    write_relational_projection(root, data)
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
