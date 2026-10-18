#!/usr/bin/env python3
"""Apply the explicitly approved CSV review and five source-specific fact fixes.

The plan fixes IDs/editions and target sets. It is deliberately NOT a heuristic
classifier and never changes unselected measures, JRC or CAPRI. --check is a dry
run. Repeated execution is idempotent and rejects an unexpected input state.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import json
from pathlib import Path
try:
    from .enrich_classifications_v8 import rule_context, fact_terms, typed_fact_species
except ImportError:
    from enrich_classifications_v8 import rule_context, fact_terms, typed_fact_species

ROOT = Path(__file__).resolve().parents[1]
RELEASE = '10.3.0'
DATE = '2026-10-13'
FACT_REQS = ['req-3cdefbf2c0079855', 'req-76faadfbe284245e', 'req-7c4890de95aa7346', 'req-1db006e0bc072b43', 'req-096719a670b79a0b']

def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')

def write(path, value):
    content = encoded(value)
    if path.exists() and path.read_bytes() == content:
        return
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_bytes(content)
    temporary.replace(path)

def unique(values):
    return list(dict.fromkeys(values))

def evidence(req, start, end, refs=None):
    return {'source_refs': refs or req['source_refs'],
            'parent_source_refs': req['source_refs'],
            'source_span': {'start': start, 'end': end},
            'quote': req['text'][start:end], 'locator_status': 'source_paragraph_reviewed'}

def refined_facts(req):
    """Source-specific corrections; stable fact IDs and original text remain."""
    text = req['text']; facts = req['structured']['facts']; reason = ''
    if req['id'] == 'req-3cdefbf2c0079855':
        f1, f2, f3, f4 = facts
        assert [f['id'] for f in facts] == ['fact-ffbbb898d329c286', 'fact-fc3c8223a4491358', 'fact-7b9c20e48da32842', 'fact-002dd977f5923adf']
        f1.update(kind='date', subject={'id':'greening_period_end','label':'Ende der Begrünungszeit','normalized':{'version':'1','status':'decomposed','topic':'management_timing','property':'date'}},
                  modality='definition',operator='eq',value='02-15',unit='date',dimension='date',context='Ende der Begrünungszeit, nicht Aussaatfrist',temporal={'start_event':'sowing','year_offset':1})
        f1['evidence'] = evidence(req, text.index('Zeitpunkt der Ansaat'), text.index(')'))
        # Neither during the greening period NOR afterwards may this biomass be used.
        for key in ['value','max_value','unit','dimension']:
            f2.pop(key, None)
        f2.update(kind='action',subject={'id':'biomass_use','label':'Aufwuchs nutzen (z. B. Futter oder Biogas)','normalized':{'version':'1','status':'grouped','topic':'harvest_management'}},
                  operator='prohibited',modality='prohibition',context='Nutzungsverbot für den während der Begrünungszeit entstandenen Aufwuchs',
                  temporal={'within':'während der Begrünungszeit und auch nach dem 15.02.'})
        end_use = text.index(' Er muss')
        f2['evidence'] = evidence(req, 0, end_use)
        start_graze = text.index('Eine Beweidung')
        # Preserve the explicit permitted use, without treating it as compulsory.
        f2['exception_status'] = 'documented'
        f2['exceptions'] = [{'id':'traditional_shepherded_grazing','label':'traditionelle Hüteschafhaltung','applies_to':['biomass_use'],'conditional':False,
                              'evidence':evidence(req,start_graze,len(text))}]
        for key in ['value','max_value','unit','dimension','temporal']:
            f3.pop(key, None)
        f3.update(kind='action',subject={'id':'biomass_retention','label':'Aufwuchs auf der Fläche belassen','normalized':{'version':'1','status':'grouped','topic':'harvest_management'}},
                  operator='required',modality='obligation',context='Aufwuchs muss verbleiben; Mulchen ist ein Beispiel, keine eigenständige Pflicht',method='Mulchen (nur als Beispiel)')
        f3['evidence'] = evidence(req, text.index('Er muss'), start_graze)
        f4['subject']['label'] = 'Beweiden durch traditionelle Hüteschafhaltung'
        f4['context'] = 'Traditionelle Hüteschafhaltung ist möglich; keine allgemeine Weideerlaubnis'
        f4['method'] = 'Traditionelle Hüteschafhaltung'
        f4['evidence'] = evidence(req,start_graze,len(text),f4['evidence']['source_refs'])
        # One numeric projection of the corrected definition; no fictitious usage date.
        req['constraints'] = [{'dimension':'date','subject':f1['subject']['label'],'operator':'eq','value':'02-15','unit':'date',
          'context':f1['context'],'origin':'structured_v2','fact_id':f1['id'],'modality':'definition','source_refs':f1['evidence']['source_refs'],
          'temporal':f1['temporal'],'subject_model':f1['subject']['normalized']}]
        reason = ('Originalabsatz geprüft: 15.02. bezeichnet das Ende der Begrünungszeit und keine Aussaatfrist. Der in dieser Zeit entstandene Aufwuchs darf weder währenddessen noch danach genutzt werden; es gibt keine Nutzungspflicht nach dem 15.02. Verbleib auf der Fläche ist Pflicht, Mulchen nur ein Beispiel. Traditionelle Hüteschafhaltung ist ausdrücklich erlaubt und bleibt als Ausnahme sichtbar.')
    else:
        for fact in facts:
            if fact.get('subject',{}).get('id') == 'grazing' and 'sheep' in fact.get('animal_types',[]) and 'Hüteschafhaltung' in text and fact.get('operator') != 'prohibited':
                fact['subject']['label'] = 'Beweiden durch Hüteschafhaltung'
                fact['context'] = 'Beweiden durch Hüteschafhaltung'
                fact['method'] = 'Hüteschafhaltung'
            if fact.get('subject',{}).get('id') == 'grazing' and fact.get('operator') == 'prohibited' and 'Sonstige Beweidung' in text:
                fact['subject']['label'] = 'Sonstige Beweidung (z. B. mit Rindern oder Pferchung)' if 'Pferchung' in text else 'Sonstige Beweidung (z. B. mit Rindern)'
                fact['context'] = fact['subject']['label']
        reason = ('Die belegte Einschränkung auf Hüteschafhaltung ist jetzt bereits im Tätigkeitsfakt sichtbar. Tierart, jährliche Häufigkeit, Frist und vorhandene ODER-Regel bleiben erhalten. Ein Verbot sonstiger Beweidung ist nicht als Verbot sämtlicher Beweidung beschriftet. Keine Umdeutung der alternativen jährlichen Pflicht in eine unbedingte Erlaubnis.')
    for fact in facts:
        fact.setdefault('extraction',{}).update(method='source_review_v10_3',confidence='high')
    req['review'] = {'status':'reviewed_structured','method':'targeted_source_review_v10_3','reviewer':'ChatGPT','reviewed_at':DATE,
                    'reason':reason, 'scope':'Gezielte Prüfung des eigenen Originalabsatzes; keine allgemeine Freigabe der Maßnahme.'}
    req['structured']['coverage_note'] = 'Gezielt geprüfter Absatz: ' + reason + ' Weitere Kontextvoraussetzungen bleiben im Original; keine automatische Förderfähigkeitsprüfung.'
    return reason

def run(root=ROOT, check=False):
    audit = root/'docs/audit_v10_3'
    manifest = load(audit/'approved_csp_decisions.json')
    csv = audit/manifest['csv_file']
    assert hashlib.sha256(csv.read_bytes()).hexdigest() == manifest['csv_sha256'], 'CSV changed'
    evidence_before = audit/'fact_requirements_before.json'
    assert evidence_before.is_file(), 'Immutable fact baseline missing'
    before_reqs = load(evidence_before)
    reqs = load(root/'data/requirements.json'); rm = {r['id']:r for r in reqs}
    annotations = load(root/'data/annotations.json'); am = {a['id']:a for a in annotations}
    model = load(root/'data/classification_assertions.json'); assertions = model['assertions']
    vocab = load(root/'data/vocabularies.json')
    changes = []; changed_fids=set(); req_report=[]; pending={}
    # Validate ALL original requirements before altering the output snapshot.
    for old in before_reqs:
        target=copy.deepcopy(old); reason=refined_facts(target)
        assert rm[old['id']] in [old,target], 'Unexpected requirement state: '+old['id']
        for a,b in zip(old['structured']['facts'],target['structured']['facts']):
            if a!=b: changed_fids.add(b['id'])
        rm[old['id']].clear();rm[old['id']].update(target)
        req_report.append({'requirement_id':old['id'],'reason':reason,'source_refs':old['source_refs'],'before':old,'after':target})
    # Update existing fact-bound lookup entries (never their class IDs or measures).
    for entry in assertions:
        if entry.get('fact_id') not in changed_fids:continue
        req=rm[entry['requirement_id']];fact=next(f for f in req['structured']['facts'] if f['id']==entry['fact_id'])
        entry['source_refs']=unique(fact['evidence']['source_refs'] + fact['evidence'].get('context_source_refs',[]))
        entry['rule_context']=rule_context(req,fact['id'])
        # Recompute only these local terms so old "Aussaat"/"Mulchen" do not survive.
        entry['facet_terms']=fact_terms(fact,req,vocab,species_resolver=typed_fact_species)
    scopes={(mid,a['requirement_id']):a.get('scope') for a in load(root/'data/requirement_applicability.json')['assignments']
            if a.get('lifecycle',{}).get('status')!='superseded' for mid in a.get('measure_ids',[])}
    mpaths={load(p)['id']:p for p in (root/'data/measures').glob('*.json')}
    existing_ids={a['id'] for a in assertions}
    for d in manifest['decisions']:
        mid=d['measure_id'];path=mpaths[mid];m=load(path)
        current=next(c for c in m['classifications'] if c['scheme']=='jrc_csp')
        prior=d['previous_classification'];target=copy.deepcopy(prior)
        target['class_ids']=['jrc-csp:'+c for c in d['recommended_codes']]
        target.update(status='mapped-verified',rationale=d['rationale'],method='user_approved_pdf_review_v10_3',
                      scope='Belegter Gegenstands- bzw. möglicher Anwendungsbereich einschließlich benannter Alternativen und Verbote. Keine Behauptung tatsächlich gehaltener Tierbestände oder einer gleichzeitigen Nutzung aller Kategorien.',
                      source_refs=unique(prior.get('source_refs',[])+d['source_refs']))
        target.pop('unresolved_details',None)
        target['approval']={'decision':d['review_decision'],'source_file':'docs/audit_v10_3/'+manifest['csv_file'],
                            'original_record_numbers':d['csv_rows'],'release':RELEASE,'approved_by_user':True}
        target['evidence_by_class']=[]
        for cid in target['class_ids']:
            old_ev=next((x for x in prior.get('evidence_by_class',[]) if x['class_id']==cid),{})
            ev={'class_id':cid,'source_refs':unique(old_ev.get('source_refs',[])+d['source_refs']),
                'evidence_selection':'approved_edition_specific_pdf_review', 'rationale':d['rationale']}
            if cid.split(':')[-1] in d['conditional_codes']:
                ev.update(conditional=True,condition_note='Grünland nur bei dafür geeigneter Ausbringungstechnik; ungeeignete Flächen nicht als tatsächlich begüllt behandeln.')
            target['evidence_by_class'].append(ev)
        assert current in [prior,target], 'Unexpected classification state: '+mid
        current.clear();current.update(target)
        assert all(ref in am and not am[ref].get('historical_only') for ref in d['source_refs'])
        added=sorted(set(target['class_ids'])-set(prior.get('class_ids',[])))
        removed=sorted(set(prior.get('class_ids',[]))-set(target['class_ids']))
        assert not removed, 'This approved manifest contains additions only'
        for cid in added:
            aid='cla-v10-3-'+hashlib.sha256((mid+'|'+cid).encode()).hexdigest()[:16]
            if aid not in existing_ids:
                entry={'id':aid,'scheme':'jrc_csp','class_id':cid,'relation':'category_assignment','measure_ids':[mid],
                       'facet_fact_ids':[],'status':'mapped-verified','source_refs':d['source_refs'],'rule_context':[], 'facet_terms':{},'rationale':d['rationale']}
                # A fish prohibition remains a prohibition in the fact-bound index.
                if cid=='jrc-csp:OANI':
                    candidates=[]
                    for rid in m.get('requirement_ids',[]):
                        req=rm.get(rid,{})
                        if scopes.get((mid,rid)) not in {'direct','parent'}:continue
                        for f in req.get('structured',{}).get('facts',[]):
                            if 'fish' in f.get('animal_types',[]) and not f.get('applies_to'):
                                candidates.append((f.get('modality')!='prohibition',req,f))
                    if candidates:
                        _,req,f=sorted(candidates,key=lambda x:(x[0],x[2]['id']))[0]
                        entry.update(requirement_id=req['id'],fact_id=f['id'],source_refs=unique(f['evidence']['source_refs']+d['source_refs']),
                                     rule_context=rule_context(req,f['id']),facet_terms=fact_terms(f,req,vocab,species_resolver=typed_fact_species))
                assertions.append(entry);existing_ids.add(aid)
            for ref in d['source_refs']:
                owner={'measure_id':mid,'field_id':'classification-'+cid,'kind':'classification','label':cid.split(':')[-1]}
                if owner not in am[ref]['owners']:am[ref]['owners'].append(owner)
        for ref in d['source_refs']:
            owner={'measure_id':mid,'field_id':'classification-jrc_csp','kind':'classification','label':'JRC-CSP – Flächen- und Tierkategorien'}
            if owner not in am[ref]['owners']:am[ref]['owners'].append(owner)
        pending[path]=m
        changes.append({k:d[k] for k in ['measure_id','measure_title','review_decision','csv_rows','recommended_codes','source_refs','rationale','conditional_codes']} |
                       {'before_codes':prior['class_ids'],'after_codes':target['class_ids'],'added_codes':added,'removed_codes':removed})
    # Keep source locator owner labels in sync with each changed stable fact ID.
    facts={f['id']:f for r in reqs for f in r.get('structured',{}).get('facts',[])}
    for a in annotations:
        for owner in a.get('owners',[]):
            fid=owner.get('field_id')
            if fid in changed_fids:owner['label']=facts[fid]['subject']['label']
    summary={'release':RELEASE,'csv_sha256':manifest['csv_sha256'],'csv_rows_applied':manifest['row_count'], 'unique_measures':len(changes),
             'added_csp_codes':sum(len(c['added_codes']) for c in changes),'removed_csp_codes':sum(len(c['removed_codes']) for c in changes),
             'fact_requirements':len(req_report),'decisions':changes,'fact_changes':req_report}
    pending.update({root/'data/requirements.json':reqs,root/'data/annotations.json':annotations,root/'data/classification_assertions.json':model,audit/'applied_review.json':summary})
    if not check:
        for path,value in pending.items():write(path,value)
    print(json.dumps({k:v for k,v in summary.items() if k not in ['decisions','fact_changes']},ensure_ascii=False,indent=2))
    return summary

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');p.add_argument('--root',type=Path,default=ROOT)
    a=p.parse_args();run(a.root,a.check)
