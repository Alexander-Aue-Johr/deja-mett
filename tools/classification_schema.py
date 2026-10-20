"""Strict schema for source-bound classification statements and their context."""
import copy


def add_classification_schema(schema):
    result=copy.deepcopy(schema)
    # A later additive extension belongs to its own version. Refreshing the V8
    # fragment must not erase the explicitly reviewed V10 statement bundles.
    bundle_extension=copy.deepcopy(result.get('$defs',{}).get('classification_assertions',{}).get('properties',{}).get('reviewed_fact_bundles'))
    refs={'type':'array','items':{'type':'string','minLength':1},'uniqueItems':True}
    nonempty_refs={**refs,'minItems':1}
    term={'type':'object','additionalProperties':False,'required':['id','label'],
          'properties':{'id':{'type':'string','minLength':3},'label':{'type':'string','minLength':1}}}
    terms={'type':'object','additionalProperties':False,'properties':{}}
    for kind in ('action','method','species','object','exception'):
        specific=copy.deepcopy(term);specific['properties']['id']['pattern']='^'+kind+':.+'
        terms['properties'][kind]={'type':'array','minItems':1,'uniqueItems':True,'items':specific}
    context={'type':'object','additionalProperties':False,'required':['rule_id','branch','negated','alternative'],
             'properties':{'rule_id':{'type':'string','minLength':1},'branch':{'enum':['condition','then','body','exception','args']},
                           'negated':{'type':'boolean'},'alternative':{'type':'boolean'}}}
    assertion={'type':'object','additionalProperties':False,
        'required':['id','scheme','class_id','relation','measure_ids','facet_fact_ids','status','source_refs','rule_context'],
        'properties':{
            'id':{'type':'string','minLength':1},'scheme':{'enum':['capri','jrc','jrc_csp']},
            'class_id':{'type':['string','null'],'minLength':1},'relation':{'enum':['practice_reference','category_assignment']},
            'measure_ids':nonempty_refs,'requirement_id':{'type':'string','minLength':1},'fact_id':{'type':'string','minLength':1},
            'facet_fact_ids':refs,'status':{'enum':['source','proposed','mapped-verified','mapped-uncertain','mapped-added']},
            'source_refs':nonempty_refs,'facet_terms':terms,'rule_context':{'type':'array','uniqueItems':True,'items':context},
            'rationale':{'type':'string','minLength':1},
        },
        'dependentRequired':{'fact_id':['requirement_id']},
        'allOf':[
            {'if':{'properties':{'scheme':{'const':'jrc'}}},'then':{'properties':{'relation':{'const':'practice_reference'}}},'else':{'properties':{'relation':{'const':'category_assignment'}}}},
            {'if':{'properties':{'facet_fact_ids':{'minItems':1}}},'then':{'required':['fact_id','requirement_id']}},
        ]}
    result['$defs']['classification_assertion']=assertion
    result['$defs']['classification_assertions']={'type':'object','additionalProperties':False,
        'required':['schema_version','context_model_version','method','assertions'],
        'properties':{'schema_version':{'const':'2.0.0'},'context_model_version':{'const':'1.0.0'},'method':{'type':'string','minLength':1},'scope_note':{'type':'string'},
                      'assertions':{'type':'array','items':{'$ref':'#/$defs/classification_assertion'}}}}
    if bundle_extension is not None:
        result['$defs']['classification_assertions']['properties']['reviewed_fact_bundles']=bundle_extension
    result['properties']['classification_assertions']={'$ref':'#/$defs/classification_assertions'}
    result['$defs']['classification']['properties']['scheme']['enum']=['capri','jrc','jrc_csp','eurostat_animals']
    vocabulary=result['properties']['vocabularies']['properties']
    vocabulary['jrc_csp']={'type':'array','minItems':14,'maxItems':14,'items':{'type':'object',
        'required':['id','code','label','original_label','group','url','taxonomy_version','source_key','aliases','source_actions'],
        'properties':{'id':{'type':'string','pattern':'^jrc-csp:(?:ARAB|GRAS|ORCH|VINE|OLIV|OPRM|HORT|DCOW|OCAT|OANI|SHGT|PIGS|HENS|OPOU)$'},
                      'code':{'enum':['ARAB','GRAS','ORCH','VINE','OLIV','OPRM','HORT','DCOW','OCAT','OANI','SHGT','PIGS','HENS','OPOU']},
                      'label':{'type':'string','minLength':1},'original_label':{'type':'string','minLength':1},
                      'group':{'enum':['landuse','animals']},'url':{'type':'string'},'taxonomy_version':{'type':'string'},
                      'source_key':{'type':'string'},'aliases':refs,'source_actions':refs}}}
    vocabulary['jrc_csp_metadata']={'type':'object','required':['scheme_id','sources','source_file','source_sha256'],
        'properties':{'scheme_id':{'type':'string'},'sources':{'type':'object','required':['code_list','methodology']},
                      'source_file':{'const':'docs/sources/jrc_csp.json'},'source_sha256':{'type':'string','pattern':'^[a-f0-9]{64}$'}}}
    requirement={'$comment':'V8 requires the source-bound classification index.',
        'if':{'required':['release_version'],'properties':{'release_version':{'pattern':r'^(?:[8-9]|[1-9][0-9]+)\.'}}},
        'then':{'required':['classification_assertions'],'properties':{'vocabularies':{'required':['jrc_csp','jrc_csp_metadata']}}}}
    conditions=result.setdefault('allOf',[])
    position=next((i for i,c in enumerate(conditions) if c.get('$comment')==requirement['$comment']),None)
    if position is None:conditions.append(requirement)
    else:conditions[position]=requirement
    try:
        from .animal_schema import add_animal_schema
    except ImportError:
        from animal_schema import add_animal_schema
    result = add_animal_schema(result)
    try:
        from .classification_context import context_schema, projection_schema
        from .validate_classification_review import classification_review_schema, coverage_schema
        from .source_supplements import source_supplements_schema, document_provenance_schema
        from .taxonomy_models import taxonomy_models_schema
    except ImportError:
        from classification_context import context_schema, projection_schema
        from validate_classification_review import classification_review_schema, coverage_schema
        from source_supplements import source_supplements_schema, document_provenance_schema
        from taxonomy_models import taxonomy_models_schema
    result['$defs']['classification_context'] = context_schema()
    result['$defs']['classification_assertion']['required'].append('context')
    result['$defs']['classification_assertion']['properties']['context'] = {'$ref': '#/$defs/classification_context'}
    result['properties']['classification_context_index'] = projection_schema()
    result['properties']['classification_review'] = classification_review_schema()
    result['properties']['classification_coverage'] = coverage_schema()
    result['properties']['source_supplements'] = source_supplements_schema()
    # The illustration contract is additive; original taxonomy nodes and source
    # definitions keep their existing independent validation.
    result['properties'].setdefault('taxonomies', {'type': 'object', 'properties': {}})['properties']['model_illustrations'] = taxonomy_models_schema()
    result['$defs']['document']['properties']['provenance'] = document_provenance_schema()
    result['properties'].pop('animal_review', None)
    canonical = result['$defs']['canonical_path']
    canonical['pattern'] = canonical['pattern'].replace('animal_review|', '')
    for name in ('classification_review', 'source_supplements', 'taxonomies', 'relation_contexts', 'taxonomy_model_assets', 'taxonomy_model_assignments'):
        if name + '|' not in canonical['pattern']:
                canonical['pattern'] = canonical['pattern'].replace('^data/(?:', '^data/(?:' + name + '|', 1)
    return result

if __name__=='__main__':
    import json
    from pathlib import Path
    path=Path(__file__).resolve().parents[1]/'schema/catalog.schema.json'
    path.write_text(json.dumps(add_classification_schema(json.loads(path.read_text(encoding='utf-8'))),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
