#!/usr/bin/env python3
"""Render a self-contained German V9 filter audit without mutating catalogue data.

Run only after comparison_after.json, land_review.json and the correction ledger
are final. HTML embeds every comparison/decision/source, uses no external assets,
and pages its result cards so large catalogues remain responsive.
"""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

SIDE_LABELS = {'condition_only':'Nur Auflagenfilter','classification_only':'Nur Klassifikation','both':'Beide Filter','neither':'Keiner der Filter'}
SCHEME_LABELS = {'capri':'CAPRI – Modellkategorien','jrc_csp':'JRC-CSP – Flächen- und Tierkategorien'}
PERIOD_LABELS = {'p2007':'2007–2013','p2014':'2014–2022','p2023':'2023–2027'}


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def short(value, limit=2000):
    if isinstance(value, str):
        return value if len(value) <= limit else value[:limit] + ' … [vollständig im Änderungsprotokoll]'
    text = json.dumps(value, ensure_ascii=False, indent=2)
    return text if len(text) <= limit else text[:limit] + ' … [vollständig im Änderungsprotokoll]'


def compare_id(entry):
    if entry.get('scheme') and entry.get('category'):
        return entry['scheme'] + ':' + entry['category']
    return entry.get('comparison','')


def mode(row):
    return row.get('side','neither') if row else 'neither'


def distinct(items):
    return list(dict.fromkeys(x for x in items if x))

def requirement_field_changes(before, after, pointer):
    """Expose the changed parts of a complete requirement ledger object."""
    missing=object()
    found=[]
    def walk(old,new,path):
        if old == new:
            return
        if isinstance(old,dict) and isinstance(new,dict):
            for key in sorted(set(old)|set(new)):
                escaped=key.replace('~','~0').replace('/','~1')
                walk(old.get(key,missing),new.get(key,missing),path+'/'+escaped)
            return
        if isinstance(old,list) and isinstance(new,list) and len(old)==len(new):
            for i,(left,right) in enumerate(zip(old,new)):
                walk(left,right,path+'/'+str(i))
            return
        if isinstance(old,list) and isinstance(new,list) and len(new)>=len(old) and all(left==right or isinstance(left,dict) and isinstance(right,dict) and left.get('id') and left.get('id')==right.get('id') for left,right in zip(old,new)):
            for i,item in enumerate(old):
                walk(item,new[i],path+'/'+str(i))
            for i,item in enumerate(new[len(old):],len(old)):
                found.append({'pointer':path+'/'+str(i),'before':'Feld war nicht vorhanden','after':short(item,5000)})
            return
        found.append({'pointer':path,'before':'Feld war nicht vorhanden' if old is missing else short(old,5000),'after':'Feld entfernt' if new is missing else short(new,5000)})
    walk(before,after,pointer)
    return found


def build(root):
    audit = root/'docs/audit_v9'
    needed=['comparison_before.json','comparison_after.json','animal_review.json','land_review.json','corrections.json','correction_summary.json','comparison_definitions.json']
    absent=[name for name in needed if not (audit/name).exists()]
    if absent:
        raise ValueError('Noch kein Abschlussbericht: fehlende finale Eingaben: '+', '.join(absent))
    before, after, animal, land, ledger, correction_summary, definitions = [read(audit/name) for name in needed]
    if not land.get('final_actual_after_run'):
        raise ValueError('Noch kein Abschlussbericht: land_review.json enthält noch keinen tatsächlichen Nachher-Lauf.')
    if after.get('stage') not in ['after','final']:
        raise ValueError('comparison_after.json muss die bestätigte Nachher-Stufe enthalten.')
    current_req_hash=hashlib.sha256((root/'data/requirements.json').read_bytes()).hexdigest()
    if after.get('requirements_sha256') != current_req_hash:
        raise ValueError('Nachher-Vergleich und aktuelle Auflagenbytes stimmen nicht überein.')
    for field,relative in [('model_sha256','web/js/model.js'),('filter_model_sha256','web/js/filter-model.js'),('definitions_sha256','docs/audit_v9/comparison_definitions.json')]:
        if after.get(field) != hashlib.sha256((root/relative).read_bytes()).hexdigest():
            raise ValueError('Nachher-Vergleich und geprüfte Ausführung stimmen nicht überein: '+relative)
    for relative, item in ledger.get('files',{}).items():
        if hashlib.sha256((root/relative).read_bytes()).hexdigest() != item['after_sha256']:
            raise ValueError('Änderungsprotokoll ist nicht aktuell: '+relative)
    before_map={r['id']:r for r in before['results']}
    after_map={r['id']:r for r in after['results']}
    if set(before_map)!=set(after_map) or len(after_map)!=28:
        raise ValueError('Erwartet werden dieselben 28 Kategorien vor und nach den Änderungen.')
    defs={d['id']:d for d in definitions['definitions']}
    annotations={a['id']:a for a in read(root/'data/annotations.json')}
    requirements={r['id']:r for r in read(root/'data/requirements.json')}
    documents={d['id']:d for d in read(root/'data/documents.json')}
    vocab=read(root/'data/vocabularies.json')
    labels={(scheme,row['code']):row.get('label',row['code']) for scheme in SCHEME_LABELS for row in vocab.get(scheme,[])}
    animal_labels={row['id']:row['label'] for row in vocab.get('filter_vocabulary',{}).get('animals',[])}
    measures={m['id']:m for m in (read(p) for p in (root/'data/measures').glob('*.json'))}
    review={}
    for e in animal.get('per_measure_disagreements',[]):
        review[(e['comparison'],e['measure_id'])]=e
    for e in land.get('entries',[]):
        review[(compare_id(e),e['measure_id'])]=e
    agreements={e['measure_id']:e for e in animal.get('verified_agreements',[])}
    raw_decisions=correction_summary.get('decisions',[])
    reason_details={d.get('id',''):d for d in raw_decisions}
    for d in animal.get('corrections',[]):
        reason_details.setdefault(d['id'],d)
    for d in read(audit/'land_patch_proposals.json').get('proposals',[]):
        reason_details.setdefault(d['id'],d)
    applied_ids={reason for f in ledger.get('files',{}).values() for c in f.get('changes',[]) for reason in c.get('reason_ids',[])}
    source_bank={}

    def resolve_source(sid):
        if sid in source_bank:
            return
        ann=annotations.get(sid)
        if not ann:
            return
        doc=documents.get(ann['doc'],{})
        source_bank[sid]={'id':sid,'doc':ann['doc'],'page':ann['page'],'title':doc.get('short_title',doc.get('title',ann['doc'])),'filename':doc.get('original_filename',ann['doc']+'.pdf'),'quote':ann.get('quote','')}

    def proposal_ids(mid, comp):
        found=[]
        for pid,d in reason_details.items():
            mids=d.get('measure_ids',[]) or ([d['measure_id']] if d.get('measure_id') else [])
            if mid not in mids:
                continue
            code=comp.split(':')[-1]
            target_codes=[c.rsplit(':',1)[-1] for c in d.get('add_class_ids',[])]
            target_codes += [c.rsplit(':',1)[-1] for change in d.get('operations',d.get('changes',[])) if change.get('scheme',comp.split(':')[0])==comp.split(':')[0] for c in change.get('added',[])]
            if code in target_codes or (not target_codes and d.get('decision')=='change_fact'):
                found.append(pid)
        return found

    entries=[];missing=[];matrix=[]
    for cid,b in before_map.items():
        a=after_map[cid];bm={r['id']:r for r in b['rows']};am={r['id']:r for r in a['rows']}
        matrix.append({'id':cid,'scheme':a['scheme'],'code':a['code'],'label':labels.get((a['scheme'],a['code']),a['code']),'description':a['description'],'before':b['counts'],'after':a['counts'],'batches':defs.get(cid,{}).get('batches',[]),'empty':a.get('empty_data_probe',False)})
        for mid in sorted(set(bm)|set(am)):
            old=bm.get(mid);new=am.get(mid);row=new or old
            bside,aside=mode(old),mode(new)
            disagreement=(bside not in ['both','neither'] or aside not in ['both','neither'])
            evaluation=review.get((cid,mid))
            reasons=[];decision='keep';pids=[]
            if evaluation:
                reasons.append(evaluation.get('reason') or evaluation.get('rationale') or '')
                decision=evaluation.get('decision','keep')
                pids=evaluation.get('correction_ids',evaluation.get('change_ids',[]))
            if not any(reasons):
                pids=proposal_ids(mid,cid)
                reasons=[reason_details[p].get('reason') or reason_details[p].get('rationale') or '' for p in pids]
                if reasons:
                    decision='change_classification'
            if not any(reasons) and not disagreement:
                ag=agreements.get(mid,{})
                reasons=[ag.get('reason') or 'Beide Filter treffen diese Maßnahmenfassung. Ein konkreter Quellenbezug und die jeweilige Kategorie sind vorhanden; aus dieser Vergleichsprobe ergibt sich keine Korrektur.']
            if not any(reasons):
                missing.append({'comparison':cid,'measure_id':mid,'before':bside,'after':aside})
                reasons=['Die Einzelfallbegründung fehlt im abgeschlossenen Review.']
                decision='unresolved'
            actual_changed_file='data/measures/'+mid+'.json' in ledger.get('files',{})
            applied=bool(set(pids)&applied_ids) or (decision.startswith('change_') and actual_changed_file)
            relevant_refs=[]
            for current in [old,new]:
                if current:
                    relevant_refs.extend(current.get('classification_source_refs',[]))
                    for rq in current.get('matching_requirements',[]):
                        relevant_refs.extend(rq.get('source_refs',[]))
                    relevant_refs.extend(current.get('title_source_refs',[]))
            if evaluation:
                relevant_refs.extend(evaluation.get('source_refs',[]))
            for pid in pids:
                relevant_refs.extend(reason_details.get(pid,{}).get('source_refs',[]))
            refs=distinct(relevant_refs)
            for sid in refs:resolve_source(sid)
            # Keep the actual matched source requirements, both before and after.
            req_rows={}
            for stage,current in [('before',old),('after',new)]:
                if current:
                    for r in current.get('matching_requirements',[]):
                        rid=r['id'];req=requirements.get(rid,{})
                        is_attribute=bool(r.get('measure_search_attribute'))
                        if not req and not is_attribute:
                            raise ValueError('Unbekannte Auflage ohne Kennzeichnung als Maßnahmen-Suchattribut: '+rid)
                        value=req_rows.setdefault(rid,{'id':rid,'kind':'measure_search_attribute' if is_attribute else 'requirement','text':req.get('text',''),'before':False,'after':False,'source_refs':r.get('source_refs',[]),'rules':[]})
                        value[stage]=True
                        value['rules'].extend(r.get('rule_matches',[]))
            for value in req_rows.values():
                if value['kind']=='measure_search_attribute':
                    animals=distinct(animal_labels.get(rule['animal'],rule['animal']) for rule in value['rules'] if rule.get('animal'))
                    value['text']='Quellenverknüpftes Suchattribut der Maßnahmenfassung: '+', '.join(animals)+'. Dies ist kein eigenständiger Auflagensatz. Die Zuordnung im jeweiligen Vorher-/Nachher-Stand und ihre Quellenbewertung sind oben begründet.'
            entries.append({'key':cid+'|'+mid,'comparison':cid,'scheme':a['scheme'],'code':a['code'],'measure_id':mid,'measure_code':row.get('code') or 'ohne Code','title':row['title'],'region':row['region'],'period':PERIOD_LABELS.get(row['period_id'],row['period_id']),'edition':row.get('edition',''),'before':bside,'after':aside,'decision':decision,'applied':applied,'reason':' '.join(distinct(reasons)),'correction_ids':pids,'sources':[s for s in refs if s in source_bank],'requirements':list(req_rows.values()),'different':disagreement,'changed_result':bside!=aside})
    if missing:
        (audit/'report_missing_reasons.json').write_text(json.dumps(missing,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        raise ValueError(f'Noch kein Abschlussbericht: {len(missing)} ursprüngliche/finale Differenzen benötigen eine konkrete Review-Begründung (report_missing_reasons.json).')
    correction_rows=[]
    for relative,info in ledger.get('files',{}).items():
        for change in info.get('changes',[]):
            rids=change.get('reason_ids',[])
            why=distinct(reason_details.get(rid,{}).get('reason') or reason_details.get(rid,{}).get('rationale') or '' for rid in rids)
            detail_changes=requirement_field_changes(change.get('before'),change.get('after'),change['pointer']) if relative=='data/requirements.json' else []
            correction_rows.append({'file':relative,'pointer':change['pointer'],'before':short(change.get('before')) if change.get('before_exists',True) else 'Feld war nicht vorhanden','after':short(change.get('after')) if change.get('after_exists',True) else 'Feld entfernt','reason_ids':rids,'reasons':why,'field_changes':detail_changes})
    ui_files=sorted(audit.glob('filter_execution_review*.json'))
    ui_candidates=[(p,read(p)) for p in ui_files if not p.name.endswith('_initial.json')]
    ui_selected=next(((p,v) for p,v in reversed(ui_candidates) if v.get('stage') in ['after','final']),None)
    if not ui_selected:
        raise ValueError('Noch kein Abschlussbericht: ein finaler Boot/Event/HTTP-Prüfbericht fehlt.')
    ui_path,ui=ui_selected
    if len(ui.get('comparisons',[])) != 28:
        raise ValueError('Der finale Boot/Event/HTTP-Prüfbericht muss alle 28 Kategorien enthalten.')
    if not ui.get('no_persisting_reset_filter_state'):
        raise ValueError('Der finale Ereignistest bestätigt das vollständige Zurücksetzen noch nicht.')
    delivered=ui.get('delivered_files',[])
    if not delivered:
        raise ValueError('Der finale Ereignistest enthält keine Prüfsummen der ausgelieferten Anwendung.')
    for record in delivered:
        local=root/'web'/urlsplit(record['url']).path.lstrip('/')
        if record.get('status') != 200 or not local.is_file() or record.get('sha256') != hashlib.sha256(local.read_bytes()).hexdigest():
            raise ValueError('Der finale Ereignistest stammt nicht vom aktuellen ausgelieferten Stand: '+record['url'])
    primary=next(x for x in matrix if x['id']=='jrc_csp:SHGT')
    changed_measure_ids={p.split('/')[-1][:-5] for p in ledger.get('files',{}) if p.startswith('data/measures/') and p.endswith('.json')}
    return {'version':'9','primary':primary,'matrix':matrix,'entries':entries,'sources':source_bank,'corrections':correction_rows,'correction_summary':correction_summary.get('summary',{}),'statistics':{'catalogue':after['live_records'],'comparisons':len(matrix),'entries':len(entries),'differences':sum(e['different'] for e in entries),'changed_measures':len(changed_measure_ids),'changed_files':len(ledger.get('files',{})),'json_changes':len(correction_rows),'changed_requirements':correction_summary.get('summary',{}).get('changed_requirement_records',0),'added_codes':correction_summary.get('summary',{}).get('added_classification_assignments',0),'classified_measures':correction_summary.get('summary',{}).get('measures_with_added_codes',0),'applied_reason_ids':len(applied_ids)},'ui':{'report_file':ui_path.name,'sha256':hashlib.sha256(ui_path.read_bytes()).hexdigest(),'method':ui.get('method'),'description':ui.get('description'),'native_browser_used':ui.get('native_browser_used',False),'stage':ui.get('stage'),'run_utc':ui.get('run_utc'),'comparisons':len(ui.get('comparisons',[]))},'sources_inputs':{name:hashlib.sha256((audit/name).read_bytes()).hexdigest() for name in needed}}


CSS=r'''
:root{--ink:#172a43;--muted:#53677d;--blue:#235eaf;--blue2:#103a73;--pale:#eaf2ff;--line:#d8e3f0;--slate:#202a36;--paper:#fff;--bg:#f3f6fa;--red:#f47879;--amber:#8a570a;--good:#16645c}*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:82px}body{margin:0;color:var(--ink);background:var(--bg);font:15px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}button,input,select{font:inherit}button,a,input,select{touch-action:manipulation}a{color:var(--blue);text-underline-offset:3px}a:hover{color:var(--blue2)}button{cursor:pointer}button:disabled{opacity:.45;cursor:default}button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible,summary:focus-visible{outline:3px solid #599afa;outline-offset:3px}.wrap{max-width:1240px;margin:auto;padding:0 30px}.masthead{background:var(--slate);color:#f7faff;border-bottom:4px solid #4b8edb}.masthead .wrap{padding-top:38px;padding-bottom:43px}.brand{font-size:22px;letter-spacing:.02em;display:flex;align-items:baseline;gap:9px;margin-bottom:27px}.brand i{font:italic 31px Georgia,serif}.brand b{color:var(--red);letter-spacing:.12em}.brand span{font-size:12px;color:#bacbdd;margin-left:15px;text-transform:uppercase;letter-spacing:.14em}.eyebrow{font-size:12px;text-transform:uppercase;letter-spacing:.12em;font-weight:750;color:#bed9ff;margin:0 0 9px}h1{font-size:clamp(29px,4.2vw,47px);line-height:1.12;letter-spacing:-.035em;margin:0 0 15px;max-width:900px}.intro{font-size:17px;line-height:1.7;max-width:820px;color:#d9e5f3;margin:0}.topchips{display:flex;gap:9px;flex-wrap:wrap;margin-top:22px}.topchips span{font-size:12px;padding:5px 10px;border:1px solid #54667b;border-radius:99px;color:#e2ecf8}.nav{position:sticky;top:0;z-index:8;background:#ffffffef;backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}.nav .wrap{display:flex;gap:22px;overflow-x:auto;white-space:nowrap;padding-top:13px;padding-bottom:13px}.nav a{text-decoration:none;font-size:13px;font-weight:650;color:var(--muted)}main{padding-bottom:65px}.section{margin-top:37px}h2{font-size:25px;line-height:1.25;margin:0 0 9px;letter-spacing:-.018em}h3{font-size:18px;line-height:1.4;margin:0 0 8px}p{margin:0 0 14px}.sub{color:var(--muted);max-width:850px;font-size:14px}.panel{background:var(--paper);border:1px solid var(--line);border-radius:13px;padding:25px;box-shadow:0 3px 11px #263e5811}.section-head{display:flex;gap:20px;align-items:flex-start;justify-content:space-between;margin-bottom:16px}.section-head .num{color:#90a3b9;font-size:13px;letter-spacing:.1em;font-weight:750;margin-bottom:6px}.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:13px;margin:20px 0}.stat{padding:18px 19px;background:var(--pale);border:1px solid #d8e7ff;border-radius:10px}.stat small{display:block;font-size:12px;font-weight:650;color:var(--muted);margin-bottom:9px}.stat .numbers{display:flex;align-items:baseline;gap:12px}.stat .old{font-size:21px;color:#6b7e94}.stat .arrow{color:#94abc5;font-size:18px}.stat strong{font-size:32px;line-height:1;font-weight:780;color:var(--blue2)}.stat .note{font-size:11px;color:var(--muted);margin-top:9px}.legend{display:flex;gap:18px;flex-wrap:wrap;font-size:12px;color:var(--muted)}.legend span:before{content:"";width:7px;height:7px;display:inline-block;border-radius:50%;margin-right:6px;background:#8094a9}.legend .new:before{background:var(--blue)}.notice{border-left:3px solid #82afe8;background:#f5f9ff;padding:13px 16px;font-size:13px;color:#385271;border-radius:0 6px 6px 0}.primary-list{display:grid;grid-template-columns:1fr 1fr;gap:13px;margin-top:21px}.primary-card{background:#f8fafd;border:1px solid var(--line);padding:17px;border-radius:8px}.primary-card h3{font-size:15px;margin:9px 0}.primary-card p{font-size:13px;color:var(--muted);margin:0}.pill{display:inline-flex;gap:4px;align-items:center;padding:3px 8px;border-radius:5px;font-size:11px;line-height:1.5;font-weight:700;letter-spacing:.02em;background:#edf2f8;color:#415978}.pill.blue{background:#e3edff;color:#215caa}.pill.changed{background:#dff2ee;color:#185c54}.pill.open{background:#fff0d9;color:#845109}.pill.current{background:#e8effa;color:#3e5473}.code{font:650 12px/1.5 ui-monospace,"Cascadia Code",monospace;color:#244771}.table-box{overflow:auto;border:1px solid var(--line);border-radius:10px;background:#fff}.matrix{width:100%;border-collapse:collapse;font-size:13px}.matrix th{padding:13px 15px;background:#f0f5fb;text-align:left;color:#52667d;border-bottom:1px solid var(--line);font-weight:650;white-space:nowrap}.matrix td{padding:11px 15px;border-bottom:1px solid #e6edf5;vertical-align:middle}.matrix tr:last-child td{border-bottom:0}.matrix tr:hover td{background:#f8fbff}.matrix .right{text-align:right;font-variant-numeric:tabular-nums}.matrix .system{font-size:10px;letter-spacing:.06em;text-transform:uppercase;color:#657b92;display:block}.matrix .desc{font-size:11px;color:var(--muted);display:block;max-width:260px}.matrix button{background:none;border:0;padding:0;text-align:left;color:var(--blue);font-weight:750}.matrix .pair{white-space:nowrap}.matrix .pair span{color:#8797aa;font-weight:450}.matrix .pair b{color:#1c416e;margin-left:7px}.matrix .same{color:#7990a8}.method-grid{display:grid;grid-template-columns:1fr 1fr;gap:20px}.method-grid h3{font-size:15px}.method-grid p{font-size:13px;color:var(--muted)}.method-grid code{background:#ecf2f9;padding:1px 4px;border-radius:3px;font-size:11px}.controls{display:grid;grid-template-columns:minmax(230px,2fr) minmax(160px,1fr) minmax(180px,1fr);gap:13px;margin:20px 0 12px}.controls label,.address label{display:block;font-size:12px;font-weight:650;color:#4b6077}.controls input,.controls select,.address input{display:block;width:100%;margin-top:5px;padding:10px 12px;background:#fff;border:1px solid #bfcede;border-radius:7px;color:var(--ink);min-height:42px}.search-meta{display:flex;align-items:center;justify-content:space-between;gap:15px;font-size:12px;color:var(--muted);margin:12px 0 17px}.btn{border:1px solid #bfd0e5;background:#fff;padding:8px 12px;border-radius:7px;font-size:12px;font-weight:650;color:var(--blue2);text-decoration:none;display:inline-flex;gap:6px;align-items:center}.btn:hover{background:#edf4ff}.btn.primary{background:var(--blue);border-color:var(--blue);color:#fff}.btn.primary:hover{background:#164c95}.records{display:flex;flex-direction:column;gap:12px}.record{background:#fff;border:1px solid var(--line);border-radius:10px;padding:20px 22px}.record-head{display:flex;align-items:flex-start;justify-content:space-between;gap:15px}.record h3{font-size:16px;margin:9px 0 8px}.meta{font-size:12px;color:var(--muted)}.meta code{font-size:11px;color:#74849a}.record .reason{font-size:14px;line-height:1.7;margin:13px 0;color:#344d69}.before-after{display:flex;gap:10px;align-items:center;font-size:12px;flex-wrap:wrap;color:var(--muted);margin-top:11px}.before-after .from{color:#6f7f91}.before-after .to{font-weight:650;color:#294e7e}.row-links{display:flex;gap:9px;flex-wrap:wrap;margin-top:13px}.row-links a{font-size:12px}.record details{margin-top:13px;border-top:1px solid #e5ecf5;padding-top:11px}.record summary,.method summary{cursor:pointer;font-size:12px;font-weight:650;color:#3c5c83}.source-item{margin:13px 0 0;padding:13px 15px;background:#f6f9fd;border-radius:6px;border:1px solid #e5edf6}.source-item .source-label{font-size:12px;font-weight:650;display:flex;gap:12px;align-items:flex-start;justify-content:space-between}.source-item blockquote{font-size:12px;margin:8px 0 4px;white-space:pre-wrap;color:#4a617c;line-height:1.65}.source-item small{font:10px/1.5 ui-monospace,monospace;color:#798b9f;overflow-wrap:anywhere}.reqtext{white-space:pre-wrap;font-size:12px;line-height:1.65;color:#455e7a;max-height:230px;overflow:auto;margin:10px 0;padding:11px 13px;background:#f7f9fc;border-left:2px solid #bed3ed}.pagination{display:flex;align-items:center;justify-content:center;gap:12px;margin:22px 0}.pagination span{font-size:12px;color:var(--muted)}.empty{padding:38px;background:#fff;text-align:center;border:1px dashed #bfcee0;border-radius:9px;color:var(--muted)}.audit-summary{display:flex;gap:30px;flex-wrap:wrap;margin:19px 0}.audit-summary div{min-width:135px}.audit-summary strong{font-size:26px;display:block;color:var(--blue2);line-height:1.2}.audit-summary span{font-size:12px;color:var(--muted)}.audit-controls{display:flex;gap:10px;flex-wrap:wrap;margin:18px 0 10px}.audit-controls input{border:1px solid #bdccdf;border-radius:6px;padding:9px 12px;flex:1;min-width:180px}.change{margin:10px 0;border:1px solid var(--line);border-radius:7px;padding:12px 14px;background:#fff}.change summary{cursor:pointer;font-size:12px;overflow-wrap:anywhere;color:#39577c}.change .values{display:grid;grid-template-columns:1fr 1fr;gap:13px;margin-top:13px}.change pre{white-space:pre-wrap;overflow-wrap:anywhere;word-break:break-word;max-height:270px;overflow:auto;font:11px/1.5 ui-monospace,monospace;padding:12px;background:#f4f7fb;border:1px solid #e0e8f2;border-radius:6px}.change .label{font-size:11px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted)}.address{background:#edf3fb;border:1px solid #d3e0f1;border-radius:10px;padding:17px;margin-top:20px}.address-row{display:flex;gap:10px;align-items:end}.address-row label{flex:1}.address p{font-size:12px;color:var(--muted);margin:9px 0 0}.caption{font-size:11px;color:#6b8199;margin-top:11px}.footer{font-size:11px;color:#74869c;border-top:1px solid var(--line);padding-top:21px;margin-top:32px}.footer p{margin:4px 0}.query pre{font:11px/1.5 ui-monospace,monospace;background:#eef3fa;white-space:pre-wrap;word-break:break-word;max-height:250px;overflow:auto;padding:12px;border-radius:6px}.query{padding:12px 0;border-bottom:1px solid var(--line)}.nowrap{white-space:nowrap}.sr-only{position:absolute;width:1px;height:1px;padding:0;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}@media(max-width:800px){.wrap{padding-left:18px;padding-right:18px}.stats{grid-template-columns:1fr 1fr}.primary-list,.method-grid{grid-template-columns:1fr}.controls{grid-template-columns:1fr 1fr}.controls label:first-child{grid-column:1/-1}.panel{padding:19px}.record{padding:17px}.change .values{grid-template-columns:1fr}.section-head{display:block}.nav .wrap{gap:18px}.matrix th,.matrix td{padding:10px 11px}}@media(max-width:480px){.controls{grid-template-columns:1fr}.address-row{display:block}.address-row .btn{margin-top:10px}.brand span{display:none}.record-head{display:block}.record-head .btn{margin-top:9px}.stat{padding:14px}.stat strong{font-size:28px}.search-meta{align-items:flex-start;flex-direction:column}.masthead .wrap{padding-top:27px;padding-bottom:30px}}@media print{.nav,.controls,.search-meta,.pagination,.address,.row-links,.audit-controls,button{display:none!important}.masthead{background:#fff;color:#172a43;border-bottom:2px solid #235eaf}.intro,.eyebrow,.topchips span{color:#53677d}.wrap{max-width:none;padding:0}.panel,.record,.stat{box-shadow:none;break-inside:avoid}.section{margin-top:25px}body{background:#fff;font-size:12px}.record details{display:block}.record summary{font-size:11px}.footer:before{content:"Gedruckt wird die aktuell sichtbare Berichtsseite. Das eigenständige HTML enthält das vollständige durchsuchbare Einzelfallverzeichnis.";display:block;margin-bottom:8px;color:#4d637c}}
'''


JS=r'''
const D=JSON.parse(document.querySelector('#report-data').textContent);
const E=(v)=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const side={condition_only:'Nur Auflagenfilter',classification_only:'Nur Klassifikation',both:'Beide Filter',neither:'Keiner der Filter'};
const system={capri:'CAPRI',jrc_csp:'JRC-CSP'};
const n=v=>new Intl.NumberFormat('de-DE').format(v);
const fold=s=>String(s??'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/ß/g,'ss');
let base='',page=1,changePage=1; const pageSize=40,changeSize=20;
try{base=localStorage.getItem('deja-mett-report-app-base')||''}catch{}
const baseField=document.querySelector('#app-base');baseField.value=base;
function rootURL(){if(!base)return null;try{const u=new URL(base);if(!['http:','https:'].includes(u.protocol))return null;u.hash='';u.search='';if(u.pathname.endsWith('/index.html'))u.pathname=u.pathname.slice(0,-10);if(!u.pathname.endsWith('/'))u.pathname+='/';return u.href}catch{return null}}
function appURL(mid,field){const prefix=rootURL();const qs=new URLSearchParams({id:mid});if(field)qs.set('field',field);return (prefix||'../web/index.html')+'#measure?'+qs}
function pdfURL(doc,page){const path='pdf/'+encodeURIComponent(doc)+'.pdf';return (rootURL()?new URL(path,rootURL()).href:'../web/'+path)+'#page='+page}
function sourceHTML(id){const s=D.sources[id];if(!s)return '';return `<div class="source-item"><div class="source-label"><span>${E(s.title)} · PDF-Seite ${s.page}</span><a href="${E(pdfURL(s.doc,s.page))}" target="_blank" rel="noopener">PDF öffnen ↗</a></div>${s.quote?`<blockquote>${E(s.quote)}</blockquote>`:''}<small>${E(s.id)}</small></div>`}
function sources(ids){return ids.map(sourceHTML).join('')}
function badge(e){if(e.decision==='unresolved')return '<span class="pill open">Einordnung offen</span>';if(e.applied||e.decision.startsWith('change_'))return '<span class="pill changed">Korrektur dokumentiert</span>';if(e.different)return '<span class="pill current">Unterschied begründet</span>';return '<span class="pill">Übereinstimmend</span>'}
function card(e){return `<article class="record" data-entry="${E(e.key)}"><div class="record-head"><div><span class="pill blue">${system[e.scheme]} · ${E(e.code)}</span> ${badge(e)}<h3><span class="code">${E(e.measure_code)}</span> · ${E(e.title)}</h3><div class="meta">${E(e.region)} · ${E(e.period)} · ${E(e.edition)}<br><code>${E(e.measure_id)}</code></div></div><a class="btn" href="${E(appURL(e.measure_id))}" target="_blank" rel="noopener">Maßnahme öffnen ↗</a></div><div class="before-after"><span class="from">V8: ${side[e.before]}</span><span aria-hidden="true">→</span><span class="to">V9: ${side[e.after]}</span></div><p class="reason">${E(e.reason)}</p>${e.correction_ids.length?`<p class="caption">Entscheidungen: ${e.correction_ids.map(E).join(', ')}</p>`:''}<div class="row-links">${e.sources.slice(0,3).map(id=>{const s=D.sources[id];return `<a href="${E(pdfURL(s.doc,s.page))}" target="_blank" rel="noopener">${E(s.doc)} · S. ${s.page} ↗</a>`}).join('')}</div><details><summary>Quellenbelege und Fundstellen (${e.sources.length})</summary>${sources(e.sources)}</details>${e.requirements.length?`<details><summary>Treffergrundlagen: Auflagen und Suchattribute (${e.requirements.length})</summary>${e.requirements.map(r=>`<div class="source-item"><div class="source-label"><span>${E(r.id)}</span><a href="${E(appURL(e.measure_id,r.kind==='measure_search_attribute'?undefined:r.id))}" target="_blank" rel="noopener">${r.kind==='measure_search_attribute'?'Maßnahme in der Anwendung ↗':'Detail in der Anwendung ↗'}</a></div><div class="caption">${r.kind==='measure_search_attribute'?'Maßnahmen-Suchattribut · ':''}${r.before?'Treffer in V8':''}${r.before&&r.after?' · ':''}${r.after?'Treffer in V9':''}</div><div class="reqtext">${E(r.text)}</div></div>`).join('')}</details>`:''}</article>`}
const rows=D.entries.map(e=>({...e,_search:fold([e.comparison,e.measure_id,e.measure_code,e.title,e.region,e.period,e.edition,e.reason,...e.requirements.map(r=>r.text),...e.sources.map(id=>D.sources[id]?.quote||'')].join(' '))}));
function selected(){const q=fold(document.querySelector('#search').value),cid=document.querySelector('#comparison').value,kind=document.querySelector('#kind').value;return rows.filter(e=>(!q||e._search.includes(q))&&(!cid||e.comparison===cid)&&(kind==='all'||kind==='difference'&&e.different||kind==='correction'&&(e.applied||e.decision.startsWith('change_'))||kind==='kept'&&e.different&&!e.applied&&!e.decision.startsWith('change_')||kind==='agreement'&&!e.different||kind==='open'&&e.decision==='unresolved'))}
function render(){const found=selected(),pages=Math.max(1,Math.ceil(found.length/pageSize));page=Math.min(page,pages);document.querySelector('#result-count').textContent=n(found.length)+' Einträge in der aktuellen Auswahl';document.querySelector('#records').innerHTML=found.length?found.slice((page-1)*pageSize,page*pageSize).map(card).join(''):'<div class="empty">Keine Einträge für diese Auswahl. Suche oder Filter anpassen.</div>';document.querySelector('#page-label').textContent='Seite '+page+' von '+pages;document.querySelector('#prev').disabled=page===1;document.querySelector('#next').disabled=page===pages;document.querySelector('#visible-range').textContent=found.length?`${n((page-1)*pageSize+1)}–${n(Math.min(page*pageSize,found.length))} von ${n(found.length)}`:'0 Einträge'}
for(const id of ['search','comparison','kind'])document.querySelector('#'+id).addEventListener(id==='search'?'input':'change',()=>{page=1;render()});
document.querySelector('#prev').addEventListener('click',()=>{page--;render();document.querySelector('#directory').scrollIntoView({block:'start'})});document.querySelector('#next').addEventListener('click',()=>{page++;render();document.querySelector('#directory').scrollIntoView({block:'start'})});
document.querySelector('#reset').addEventListener('click',()=>{document.querySelector('#search').value='';document.querySelector('#comparison').value='';document.querySelector('#kind').value='difference';page=1;render()});
for(const button of document.querySelectorAll('[data-comparison]'))button.addEventListener('click',()=>{document.querySelector('#comparison').value=button.dataset.comparison;document.querySelector('#search').value='';document.querySelector('#kind').value='difference';page=1;render();document.querySelector('#directory').scrollIntoView({block:'start'})});
function changeFields(c){const parts=c.field_changes?.length?c.field_changes:[c];return parts.map(v=>`${c.field_changes?.length?`<p class="caption code">${E(v.pointer)}</p>`:''}<div class="values"><div><span class="label">V8 · vorher</span><pre>${E(v.before)}</pre></div><div><span class="label">V9 · danach</span><pre>${E(v.after)}</pre></div></div>`).join('')}
function changes(){const query=fold(document.querySelector('#change-search').value),items=D.corrections.filter(c=>fold([c.file,c.pointer,...c.reason_ids,...c.reasons,c.before,c.after,...(c.field_changes||[]).flatMap(v=>[v.pointer,v.before,v.after])].join(' ')).includes(query)),pages=Math.max(1,Math.ceil(items.length/changeSize));changePage=Math.min(changePage,pages);document.querySelector('#change-count').textContent=n(items.length)+' protokollierte Datenänderungen';document.querySelector('#changes').innerHTML=items.slice((changePage-1)*changeSize,changePage*changeSize).map(c=>`<details class="change"><summary><span class="code">${E(c.file)}</span><br>${E(c.pointer||'/')}</summary>${c.reasons.map(reason=>`<p class="caption">${E(reason)}</p>`).join('')}<p class="caption">Entscheidungen: ${c.reason_ids.map(E).join(', ')}</p>${changeFields(c)}</details>`).join('');document.querySelector('#change-page').textContent='Seite '+changePage+' von '+pages;document.querySelector('#change-prev').disabled=changePage===1;document.querySelector('#change-next').disabled=changePage===pages}
document.querySelector('#change-search').addEventListener('input',()=>{changePage=1;changes()});document.querySelector('#change-prev').addEventListener('click',()=>{changePage--;changes()});document.querySelector('#change-next').addEventListener('click',()=>{changePage++;changes()});
document.querySelector('#save-base').addEventListener('click',()=>{const input=baseField.value.trim();const old=base;base=input;if(input&&!rootURL()){base=old;document.querySelector('#base-status').textContent='Bitte eine gültige http://- oder https://-Adresse der laufenden Anwendung eingeben.';return}try{localStorage.setItem('deja-mett-report-app-base',base)}catch{}document.querySelector('#base-status').textContent=base?'Quellen- und Maßnahmenlinks verwenden jetzt '+rootURL():'Relative Links zu den mitgelieferten Projektdateien sind aktiv.';render();renderPrimary()});
function renderPrimary(){document.querySelector('#primary-cases').innerHTML=rows.filter(e=>e.comparison==='jrc_csp:SHGT'&&e.different).map(e=>`<div class="primary-card">${badge(e)}<h3>${E(e.measure_code)} · ${E(e.title)}</h3><p>${E(e.reason)}</p><div class="before-after"><span>${side[e.before]}</span><span aria-hidden="true">→</span><span class="to">${side[e.after]}</span></div><div class="row-links"><a href="${E(appURL(e.measure_id))}" target="_blank" rel="noopener">${E(e.region)} · ${E(e.period)} · Maßnahme öffnen ↗</a></div></div>`).join('')}
document.querySelector('#queries').innerHTML=D.matrix.map(m=>`<details class="query"><summary>${system[m.scheme]} · ${E(m.code)} — ${m.batches.length} Teilabfrage${m.batches.length===1?'':'n'}${m.empty?' · keine vorhandene Dropdownbelegung':''}</summary><p class="caption">${E(m.description)}</p>${m.batches.map((b,i)=>`<p class="caption">Teilabfrage ${i+1} · ${E(b.id||'')}</p><pre>${E(JSON.stringify(b.filters||b,null,2))}</pre>`).join('')}</details>`).join('');
renderPrimary();render();changes();
'''


def html_report(data):
    h=html.escape;stats=data['statistics'];primary=data['primary']
    def number(v):return f'{v:,}'.replace(',','.')
    def diff(c):return c.get('condition_only',0)+c.get('classification_only',0)
    metric=[]
    for label,key in [('Auflagenfilter: Ziege ODER Schaf','condition'),('Klassifikation: SHGT','classification'),('Gemeinsame Treffer','intersection'),('Nur auf einer Seite','difference')]:
        old=diff(primary['before'])if key=='difference'else primary['before'][key]
        new=diff(primary['after'])if key=='difference'else primary['after'][key]
        metric.append(f'<div class="stat"><small>{h(label)}</small><div class="numbers"><span class="old">{number(old)}</span><span class="arrow" aria-hidden="true">→</span><strong>{number(new)}</strong></div><div class="note">Maßnahmenfassungen · V8 → V9</div></div>')
    table=[]
    for row in data['matrix']:
        old,new=row['before'],row['after']
        cells=''.join(f'<td class="right pair"><span>{number(a)}</span><b>{number(b)}</b></td>'for a,b in [(old['condition'],new['condition']),(old['classification'],new['classification']),(old['intersection'],new['intersection']),(diff(old),diff(new))])
        table.append(f'<tr><td><span class="system">{h("CAPRI"if row["scheme"]=="capri"else"JRC-CSP")}</span><button data-comparison="{h(row["id"])}">{h(row["code"])} · {h(row["label"])}</button><span class="desc">{h(row["description"])}</span></td>{cells}<td class="right">{len(row["batches"])}</td></tr>')
    options=''.join(f'<option value="{h(m["id"])}">{h(("CAPRI"if m["scheme"]=="capri"else"JRC-CSP")+" · "+m["code"]+" · "+m["label"])}</option>'for m in data['matrix'])
    encoded=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('&','\\u0026').replace('<','\\u003c').replace('>','\\u003e').replace('\u2028','\\u2028').replace('\u2029','\\u2029')
    return f'''<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><meta name="description" content="Quellengebundener Abgleich von Auflagenfiltern und CAPRI/JRC-CSP-Kategorien in Deja METT V9."><title>Deja METT · Filterabgleich V9</title><style>{CSS}</style></head>
<body><header class="masthead"><div class="wrap"><div class="brand"><i>Deja</i><b>METT</b><span>Prüfbericht · Version 9</span></div><p class="eyebrow">Maßnahmenkatalog · Abgeschlossener Filterabgleich</p><h1>Welche Maßnahmen finden<br>unsere Filter – und warum?</h1><p class="intro">Auflagenfilter und Klassifikationen wurden mit der laufenden Anwendung verglichen. Dieser Bericht zeigt die tatsächlichen Treffer vor und nach den Korrekturen, jede geprüfte Abweichung und die zugehörigen Originalquellen.</p><div class="topchips"><span>{number(stats['catalogue'])} sichtbare Maßnahmenfassungen</span><span>14 JRC-CSP + 14 CAPRI Kategorien</span><span>{number(stats['changed_measures'])} Maßnahmen-Dateien geändert</span><span>Quellen &amp; Entscheidungen nachvollziehbar</span></div></div></header>
<nav class="nav" aria-label="Berichtskapitel"><div class="wrap"><a href="#primary">Ziege / Schaf</a><a href="#matrix">Alle Kategorien</a><a href="#corrections">Korrekturen</a><a href="#directory">Einzelfälle durchsuchen</a><a href="#method">Methodik &amp; Grenzen</a></div></nav>
<main class="wrap"><section class="section" id="primary"><div class="section-head"><div><p class="num">01 / DEINE AUSGANGSPROBE</p><h2>Ziege ODER Schaf ↔ JRC-CSP SHGT</h2><p class="sub">Zuerst Tierart „Ziege“ oder „Schaf“ auswählen, danach alle Filter zurücksetzen und allein SHGT wählen. Gezählt werden eigenständige Maßnahmenfassungen über alle erfassten Bundesländer und Förderperioden.</p></div><button class="btn primary" data-comparison="jrc_csp:SHGT">Einzelfälle zu SHGT ansehen</button></div><div class="legend"><span>V8 · hochgeladener Ausgangsstand</span><span class="new">V9 · nach den dokumentierten Korrekturen</span></div><div class="stats">{''.join(metric)}</div><div class="notice">Der Tierartfilter findet auch Erlaubnisse, Verbote, Ausnahmen oder Begünstigte einer Naturschutzregel. Eine Tierkategorie benötigt einen passenden belegten Kategorienbezug. Diese Bedeutungsunterschiede wurden bei jeder Abweichung berücksichtigt. Vorhandene, quellenverknüpfte Suchattribute einer Maßnahme werden ebenfalls vom Tierartfilter ausgewertet; der Bericht unterscheidet sie ausdrücklich von eigenständigen Auflagensätzen.</div><div class="primary-list" id="primary-cases"></div></section>
<section class="section" id="matrix"><div class="section-head"><div><p class="num">02 / VERGLEICH ÜBER ALLE KATEGORIEN</p><h2>28 Kategorien, dieselbe nachvollziehbare Prüfung</h2><p class="sub">Je Zahlenpaar: <span style="color:#8797aa">V8 vorher</span> / <strong>V9 danach</strong>. Die Kultur- und Flächenproben verwenden belegte strukturierte Einzelbezüge. Größere Inventuren sind Vereinigungen mehrerer gültiger UI-Teilabfragen.</p></div></div><div class="table-box"><table class="matrix"><thead><tr><th>Kategorie / Auflagenprobe</th><th class="right">Auflagenfilter<br>V8 / V9</th><th class="right">Klassifikation<br>V8 / V9</th><th class="right">Beide<br>V8 / V9</th><th class="right">Nur eine Seite<br>V8 / V9</th><th class="right">UI-Teilläufe</th></tr></thead><tbody>{''.join(table)}</tbody></table></div><p class="caption">„Nur eine Seite“ ist die symmetrische Differenz, keine Fehlerzahl. Eine gemeinsame Ausnahme kann bei vielen Maßnahmen wiederkehren. Leere Kategorien bleiben als leere Bestandsprobe erkennbar.</p></section>
<section class="section" id="corrections"><div class="section-head"><div><p class="num">03 / TATSÄCHLICHE DATENÄNDERUNGEN</p><h2>Korrekturen mit Vorher- und Nachherwerten</h2><p class="sub">Die Änderungen wurden quellengebunden vorgenommen. Der Vergleich der Ergebnislisten allein entscheidet nicht darüber, ob eine Klassifikation oder ein Auflagenfakt geändert werden muss.</p></div></div><div class="panel"><div class="audit-summary"><div><strong>{number(stats['added_codes'])}</strong><span>zusätzliche Code-Zuordnungen</span></div><div><strong>{number(stats['classified_measures'])}</strong><span>Maßnahmenfassungen ergänzt</span></div><div><strong>{number(stats['changed_requirements'])}</strong><span>Auflagensätze korrigiert</span></div><div><strong>{number(stats['json_changes'])}</strong><span>protokollierte Datenänderungen</span></div></div><p class="sub">Zu den konkreten Befunden gehören fehlende Kategorien trotz ausdrücklich erlaubter Beweidung, falsche oder unvollständige Tierattribute, eine zu weit geltende Streuobst-Sanktionsdefinition sowie unklassifizierte historische Tabellenfassungen. Erlaubnisse, Alternativen und Verbote behalten ihre jeweilige Bedeutung.</p><div class="audit-controls"><input id="change-search" type="search" aria-label="Änderungsprotokoll durchsuchen" placeholder="Datei, Datenfeld, Wert oder Begründung suchen …"><a class="btn" href="audit_v9/corrections.json" target="_blank" rel="noopener">JSON-Protokoll im Projektordner ↗</a></div><p class="caption">Die zusätzlichen JSON- und Funktionsprotokolle liegen im entpackten Projekt unter <code>docs/audit_v9</code>. Beim einzeln gespeicherten HTML-Bericht sind sie nicht mit enthalten; das vollständige Einzelfallverzeichnis und seine Quellenzitate bleiben hier eingebettet verfügbar.</p><p class="caption" id="change-count"></p><div id="changes"></div><div class="pagination"><button class="btn" id="change-prev">← Zurück</button><span id="change-page"></span><button class="btn" id="change-next">Weiter →</button></div></div></section>
<section class="section" id="directory"><div class="section-head"><div><p class="num">04 / VOLLSTÄNDIGES EINZELFALLVERZEICHNIS</p><h2>Jede Abweichung hat einen begründeten Eintrag</h2><p class="sub">Enthalten sind alle ursprünglichen oder abschließenden Abweichungen und zusätzlich die übereinstimmenden Treffer. Ein Eintrag verbindet eine Maßnahmenfassung mit einer geprüften Kategorie; dieselbe Maßnahme kann in mehreren Kategorien vorkommen. Die Suche erfasst Titel, Codes, Fassungen, Begründungen, Auflagentexte und Quellenzitate.</p></div></div><div class="controls"><label>Suche im gesamten Bericht<input id="search" type="search" placeholder="Zum Beispiel H33, Nachsaat, Nährstoffvergleich oder 2018 …"></label><label>Kategorie<select id="comparison"><option value="">Alle geprüften Kategorien</option>{options}</select></label><label>Einträge<select id="kind"><option value="difference">Alle ursprünglichen / finalen Abweichungen</option><option value="correction">Mit dokumentierter Korrektur</option><option value="kept">Begründet beibehaltene Unterschiede</option><option value="agreement">Unverändert übereinstimmende Treffer</option><option value="all">Alle Einträge</option><option value="open">Einordnung offen</option></select></label></div><div class="search-meta"><span id="result-count" role="status" aria-live="polite"></span><button class="btn" id="reset">Suche und Auswahl zurücksetzen</button></div><div id="records" class="records"></div><div class="pagination"><button class="btn" id="prev">← Zurück</button><span id="page-label"></span><button class="btn" id="next">Weiter →</button></div><p class="caption" style="text-align:center" id="visible-range"></p></section>
<section class="section" id="method"><div class="section-head"><div><p class="num">05 / METHODIK &amp; REPRODUKTION</p><h2>Was geprüft wurde – und welche Aussagen daraus folgen</h2></div></div><div class="panel method"><div class="method-grid"><div><h3>Anwendung tatsächlich gestartet</h3><p>Ein lokaler HTTP-Server lieferte die Anwendung und ihren Katalog aus. Der Original-Bootcode sowie Auswahl-, Hinzufügen-, ODER-, Zurücksetzen- und Seitenwechsel-Handler wurden ausgeführt. Die Ergebnis-IDs wurden auch aus den vom Anwendungscode erzeugten Ergebnisseiten gelesen.</p><p>Der Test verwendet eine ausdrücklich dokumentierte DOM-Testumgebung und ersetzt den PDF-Arbeitsbereich während der Filterprüfung. Er belegt die Anwendungs- und Filterlogik, einschließlich der tatsächlich angebotenen Dropdownwerte.</p></div><div><h3>Browserprüfung begrenzt</h3><p>Die separate Cloud-Browserprüfung war blockiert. Eine native visuelle Browserbedienung wird deshalb nicht als durchgeführt ausgewiesen. Maßgeblich sind der echte HTTP-Start, die originalen Anwendungs-Handler, die gerenderten Ergebnislisten und die unabhängig verglichenen Modellfunktionen.</p><p class="caption">Letzter protokollierter UI-Funktionslauf: {h(str(data['ui'].get('run_utc')or'Zeitpunkt siehe Prüfprotokoll'))}. Methode: {h(str(data['ui'].get('method')or''))}. <a href="audit_v9/{h(data['ui'].get('report_file',''))}" target="_blank" rel="noopener">Funktionsprotokoll im Projektordner ↗</a></p></div><div><h3>Quellen entscheiden über Korrekturen</h3><p>Die Original-PDFs wurden an den betroffenen Stellen gelesen. Die getrennten historischen Übersichtstabellen wurden editionsgenau geprüft. Eine Zuordnung aus einer anderen Förderperiode wurde nicht allein wegen desselben Maßnahmencodes übernommen.</p><p>Die Prüfung ist ein gezielter Filter- und Quellenabgleich. Sie stellt keine neue Vollprüfung aller PDF-Inhalte dar. Allgemeine Antragsberechtigungen, Nährstoff-Ausnahmen, Verbote und Vornutzungen können berechtigte Detailtreffer erzeugen, ohne dieselbe positive Flächen- oder Tierkategorie zu belegen.</p></div><div><h3>Breite Flächenproben transparent</h3><p>Die Oberfläche erlaubt höchstens 20 Bedingungen pro Lauf. Die umfangreicheren Proben wurden deshalb in zulässige Teilabfragen aufgeteilt und ihre Ergebnis-IDs vereinigt. Gegenstand und genauer Originalbezug wurden jeweils mit einer tatsächlich verfügbaren Themenauswahl gewählt.</p><p>Unbesetzte Dropdownwerte werden als leere Teilmenge behandelt. Es wurde kein leeres Regelset als angeblich eingeschränkter Filter ausgeführt. Die vollständigen Filterzustände sind unten enthalten.</p></div></div><details style="margin-top:17px"><summary>Alle geprüften Filterzustände und UI-Teilabfragen</summary><div id="queries"></div></details><details style="margin-top:17px"><summary>Abgrenzung der Zählweise</summary><p class="caption">Eine Maßnahmenfassung wird innerhalb einer Ergebnismenge nur einmal gezählt. Derselbe fachliche Maßnahmentyp in mehreren Förderperioden oder Dokumentfassungen bleibt getrennt. Die {number(stats['catalogue'])} sichtbaren Datensätze schließen Platzhalter und externe Datensätze aus. Übereinstimmende Treffer bestätigen für diese Probe die Koexistenz beider Belege; sie bedeuten keine allgemeine rechtliche oder inhaltliche Vollvalidierung.</p></details><div class="address"><div class="address-row"><label for="app-base">Optional: Adresse deiner laufenden Anwendung<input id="app-base" type="url" placeholder="http://localhost:8000/"></label><button class="btn primary" id="save-base">Für Quellenlinks verwenden</button></div><p id="base-status">Die relativen PDF-Links führen zu den mitgelieferten Originaldateien. Für die Navigation in eine gestartete Anwendung und bei einem einzeln gespeicherten Bericht hier deren Adresse angeben.</p></div></div></section>
<footer class="footer"><p>Deja METT · Filterabgleich V9 · Vollständiger Bericht ohne externe Schriften, Bibliotheken oder Analyse-Dienste.</p><p>Alle Daten dieses Berichts sind eingebettet. Original-PDFs und laufende Anwendung werden erst über einen bewusst geöffneten Quellenlink aufgerufen.</p></footer><noscript><div class="notice">Die Übersicht ist ohne JavaScript lesbar. Für das vollständige durchsuchbare Einzelfallverzeichnis bitte JavaScript aktivieren; die Einträge sind vollständig in dieser Datei enthalten.</div></noscript></main><script id="report-data" type="application/json">{encoded}</script><script>{JS}</script></body></html>'''


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output',type=Path,help='Defaults to <root>/docs/FILTERABGLEICH_V9.html')
    args=parser.parse_args()
    root=args.root.resolve();target=args.output or root/'docs/FILTERABGLEICH_V9.html'
    try:
        data=build(root);document=html_report(data)
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(document,encoding='utf-8')
        result={'output':str(target),'bytes':target.stat().st_size,'statistics':data['statistics'],'sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
        (root/'docs/audit_v9/report_render.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except (OSError,ValueError,KeyError,TypeError) as exc:
        print(str(exc),file=sys.stderr);return 1


if __name__=='__main__':
    sys.exit(main())
