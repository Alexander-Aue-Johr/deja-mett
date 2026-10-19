"""Validate source-bound classification references without evaluating grant rules."""
try:
    from .classification_rules import fact_applies, rule_context, related_facts
    from .animal_schema import SCHEME as ANIMAL_SCHEME, MODEL_VERSION as ANIMAL_MODEL_VERSION, validate_animal_context
except ImportError:
    from classification_rules import fact_applies, rule_context, related_facts
    from animal_schema import SCHEME as ANIMAL_SCHEME, MODEL_VERSION as ANIMAL_MODEL_VERSION, validate_animal_context

SCHEMES = {'capri', 'jrc', 'jrc_csp', ANIMAL_SCHEME}
TERM_FIELDS = {'action', 'method', 'species', 'object', 'exception'}
CSP_CODES = {'ARAB','GRAS','ORCH','VINE','OLIV','OPRM','HORT','DCOW','OCAT','OANI','SHGT','PIGS','HENS','OPOU'}
STATUSES = {'source', 'proposed', 'mapped-verified', 'mapped-uncertain', 'mapped-added'}
ASSERTION_FIELDS = {'id','scheme','class_id','relation','measure_ids','requirement_id','fact_id','facet_fact_ids','status','source_refs','facet_terms','rule_context','rationale','taxonomy_version','animal_context'}


def validate_classification_assertions(data):
    model = data.get('classification_assertions')
    version = str(data.get('release_version', '0')).split('.')[0]
    mandatory = version.isdigit() and int(version) >= 8
    if model is None:
        return ['classification_assertions: missing V8 classification index'] if mandatory else []
    errors=[]
    def check(test, label):
        if not test:
            errors.append('classification_assertions: ' + label)
    if not isinstance(model, dict):
        return ['classification_assertions: model must be an object']
    check(set(model) <= {'schema_version','method','scope_note','assertions','reviewed_fact_bundles','animal_model_version'}, 'unknown index properties')
    if any(a.get('scheme') == ANIMAL_SCHEME for a in model.get('assertions', []) if isinstance(a, dict)):
        check(model.get('animal_model_version') == ANIMAL_MODEL_VERSION, 'animal assertion model version missing')
    check(model.get('schema_version') == '1.0.0', 'unsupported schema version')
    check(isinstance(model.get('method'),str) and bool(model['method']), 'method missing')
    assertions=model.get('assertions')
    if not isinstance(assertions,list):
        return errors + ['classification_assertions: assertions must be an array']
    vocab=data.get('vocabularies',{})
    known={scheme:{x.get('id') for x in vocab.get(scheme,[]) if isinstance(x,dict)} for scheme in SCHEMES}
    for scheme in SCHEMES:
        entries=vocab.get(scheme,[])
        check(isinstance(entries,list),scheme+' vocabulary must be an array')
        if isinstance(entries,list):
            check(len(known[scheme])==len(entries) and None not in known[scheme],scheme+' vocabulary has missing/duplicate IDs')
    csp=vocab.get('jrc_csp',[])
    check({v.get('code') for v in csp if isinstance(v,dict)}==CSP_CODES and len(csp)==14,'JRC-CSP must contain the 14 original codes')
    for entry in csp:
        if not isinstance(entry,dict):
            continue
        check(entry.get('id')=='jrc-csp:'+str(entry.get('code')),'JRC-CSP ID must use its own namespace')
        check(entry.get('group') in {'landuse','animals'},'JRC-CSP category group missing')
        check(bool(entry.get('label')) and bool(entry.get('original_label')),'JRC-CSP labels missing')
    meta=vocab.get('jrc_csp_metadata',{})
    check(bool(meta.get('sources',{}).get('code_list')) and bool(meta.get('sources',{}).get('methodology')),'JRC-CSP source metadata missing')
    check(meta.get('source_file')=='docs/sources/jrc_csp.json','original code-list source path missing')
    check(isinstance(meta.get('source_sha256'),str) and len(meta.get('source_sha256',''))==64,'original code-list checksum missing')
    measures={m['id']:m for m in data.get('measures',[])}
    requirements={r['id']:r for r in data.get('requirements',[])}
    annotations={a['id']:a for a in data.get('annotations',[])}
    bundle_companions = {}
    bundles = model.get('reviewed_fact_bundles', [])
    check(isinstance(bundles, list), 'reviewed_fact_bundles must be an array')
    for bundle in bundles if isinstance(bundles, list) else []:
        if not isinstance(bundle, dict):
            check(False, 'reviewed fact bundle must be an object');continue
        check(set(bundle) <= {'requirement_id','fact_ids','relation','scope','source_refs'}, 'unknown reviewed bundle property')
        rid = bundle.get('requirement_id');req = requirements.get(rid)
        fids = bundle.get('fact_ids', [])
        valid = req is not None and isinstance(fids,list) and len(fids)>=2 and all(isinstance(fid,str) for fid in fids)
        check(valid, 'reviewed bundle needs a known requirement and at least two facts')
        if not valid:continue
        check(len(fids)==len(set(fids)), 'duplicate reviewed bundle fact')
        check(bundle.get('relation')=='joint_prohibition' and bool(bundle.get('scope')), 'reviewed bundle must document a joint prohibition')
        bundle_sources=bundle.get('source_refs',[])
        check(bool(bundle_sources) and all(ref in annotations for ref in bundle_sources), 'reviewed bundle source missing')
        facts={f['id']:f for f in req.get('structured',{}).get('facts',[])}
        for fid in fids:
            fact=facts.get(fid,{})
            check(fact.get('kind')=='action' and fact.get('modality')=='prohibition' and fact.get('operator')=='prohibited', 'reviewed bundle contains a different action modality')
            check(fact.get('subject',{}).get('normalized',{}).get('topic')=='fertilisation', 'reviewed joint bundle must concern fertilisation')
            check(fact.get('extraction',{}).get('method')=='source_review_v10', 'reviewed bundle fact lacks source review')
            fact_evidence=fact.get('evidence',{})
            check(bool(set(bundle_sources)&set(fact_evidence.get('source_refs',[])+fact_evidence.get('parent_source_refs',[]))), 'reviewed bundle source is not shared by its facts')
            bundle_companions.setdefault((rid,fid),set()).update(set(fids)-{fid})
        signatures=[{k:facts.get(fid,{}).get(k) for k in ['temporal','scope','applies_to']} for fid in fids]
        check(all(signature==signatures[0] for signature in signatures), 'reviewed bundle changes time or applicability between facts')
    scopes={(mid,a['requirement_id']):a.get('scope') for a in data.get('requirement_applicability',{}).get('assignments',[]) if a.get('lifecycle',{}).get('status')!='superseded' for mid in a.get('measure_ids',[])}
    seen=set(); terms_seen={}; identities=set()
    def refs(value, label, nonempty=True):
        ok=isinstance(value,list) and (bool(value) or not nonempty) and all(isinstance(x,str) and bool(x) for x in value)
        check(ok,label+' must be a string array'+(' with evidence' if nonempty else ''))
        if not ok:
            return []
        check(len(value)==len(set(value)),label+' contains duplicate IDs')
        return value
    for a in assertions:
        if not isinstance(a,dict):
            check(False,'assertion must be an object');continue
        aid=a.get('id');label=str(aid)
        check(isinstance(aid,str) and bool(aid) and aid not in seen,label+': missing/duplicate ID');seen.add(aid)
        check(set(a)<=ASSERTION_FIELDS,label+': unknown properties')
        required={'id','scheme','class_id','relation','measure_ids','facet_fact_ids','status','source_refs','rule_context'}
        check(required<=set(a),label+': mandatory properties missing')
        scheme=a.get('scheme');cid=a.get('class_id')
        check(scheme in SCHEMES,label+': unknown scheme')
        check(cid in known.get(scheme,set()) or (scheme==ANIMAL_SCHEME and cid is None),label+': class ID not in declared scheme')
        expected_relation='animal_reference' if scheme==ANIMAL_SCHEME else 'practice_reference' if scheme=='jrc' else 'category_assignment'
        check(a.get('relation')==expected_relation,label+': relation does not match scheme')
        if scheme == ANIMAL_SCHEME:
            errors.extend(validate_animal_context(a, known.get(scheme, set()), annotations, data))
        else:
            check(not {'animal_context','taxonomy_version'} & set(a),label+': animal extension fields on another scheme')
        check(a.get('status') in STATUSES,label+': unsupported status')
        mids=refs(a.get('measure_ids'),label+' measure_ids')
        aids=refs(a.get('source_refs'),label+' source_refs')
        for source in aids:
            check(source in annotations and not annotations[source].get('historical_only'),label+': unknown or archived source '+source)
        fid=a.get('fact_id');rid=a.get('requirement_id');facets=refs(a.get('facet_fact_ids'),label+' facet_fact_ids',False)
        req=requirements.get(rid);fact=None;fact_map={}
        if rid is not None:
            check(req is not None and req.get('lifecycle',{}).get('status')!='superseded',label+': unknown or archived requirement')
            if req:
                fact_map={f['id']:f for f in req.get('structured',{}).get('facts',[])}
        if fid is not None:
            check(req is not None,label+': fact requires a known requirement')
            check(fid in fact_map,label+': unknown fact in requirement');fact=fact_map.get(fid)
        elif facets:
            check(False,label+': facets require a principal fact')
        for facet in facets:
            check(facet in fact_map and facet!=fid,label+': invalid facet fact '+str(facet))
        if fact:
            principal_sources=fact.get('evidence',{}).get('source_refs',[]) or req.get('source_refs',[])
            check(bool(set(principal_sources)&set(aids)),label+': principal fact evidence not included')
            check(a.get('rule_context')==rule_context(req,fid),label+': rule context omits or changes an AST occurrence')
            check(set(facets)<=(set(related_facts(req,fid))|bundle_companions.get((rid,fid),set())),label+': unrelated sibling fact used as a facet')
        else:
            check(a.get('rule_context')==[],label+': rule context without principal fact')
        for mid in mids:
            measure=measures.get(mid)
            check(measure is not None,label+': unknown measure '+mid)
            if measure is None:
                continue
            if rid is not None:
                check(rid in measure.get('requirement_ids',[]),label+': requirement not linked to '+mid)
                allowed_scopes={'direct','parent','common'} if scheme==ANIMAL_SCHEME else {'direct','parent'}
                check(scopes.get((mid,rid)) in allowed_scopes,label+': unsupported broad/unresolved applicability for '+mid)
            for source_fact in ([fact] if fact else [])+[fact_map[x] for x in facets if x in fact_map]:
                check(fact_applies(source_fact,measure),label+': fact does not apply to '+mid)
            if scheme in {'capri','jrc_csp'}:
                check(any(c.get('scheme')==scheme and cid in c.get('class_ids',[]) for c in measure.get('classifications',[])),label+': category not assigned to '+mid)
        facet_terms=a.get('facet_terms',{})
        check(isinstance(facet_terms,dict) and set(facet_terms)<=TERM_FIELDS,label+': unsupported facet term fields')
        if isinstance(facet_terms,dict):
            for kind,values in facet_terms.items():
                check(isinstance(values,list) and bool(values),label+': term values must be non-empty arrays')
                if not isinstance(values,list):continue
                term_ids=set()
                for value in values:
                    check(isinstance(value,dict),label+': term must be an object')
                    if not isinstance(value,dict):continue
                    id_=value.get('id');text=value.get('label')
                    check(set(value)=={'id','label'},label+': term must contain only id and label')
                    check(isinstance(id_,str) and id_.startswith(kind+':') and len(id_)>len(kind)+1,label+': term namespace differs from role')
                    check(isinstance(text,str) and bool(text.strip()),label+': empty term label')
                    check(id_ not in term_ids,label+': duplicate facet term');term_ids.add(id_)
                    check(id_ not in terms_seen or terms_seen[id_]==text,label+': same term ID has inconsistent labels');terms_seen[id_]=text
        identity=(scheme,cid,rid,fid,tuple(mids),str(facet_terms),tuple(facets),
                  str(a.get('animal_context')) if scheme==ANIMAL_SCHEME else None,
                  tuple(aids) if scheme==ANIMAL_SCHEME else None)
        check(identity not in identities,label+': duplicate assertion');identities.add(identity)
    for measure in measures.values():
        csp_classes=[c for c in measure.get('classifications',[]) if c.get('scheme')=='jrc_csp']
        check(len(csp_classes)==1,measure['id']+': exactly one JRC-CSP classification required')
        if not csp_classes:continue
        c=csp_classes[0]
        check((bool(c.get('class_ids')) and c.get('status')!='unresolved') or (not c.get('class_ids') and c.get('status')=='unresolved'),measure['id']+': unresolved category status inconsistent')
    return errors
