#!/usr/bin/env python3
"""Apply the individually source-reviewed V9 corrections and record exact deltas.

--apply requires the V8 inputs on its first run. On later runs it verifies the
existing reversible ledger and deterministic current generation without
reapplying patches. --check never writes. Historical V8 guards remain intact.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import copy
import hashlib
import json
from pathlib import Path
import shutil
import tempfile

if __package__:
    from .enrich_classifications_v8 import build_extensions, typed_fact_species, write, REQUIREMENTS_V7_SHA256
    from .enrich_subjects_v7 import enrich, report_for
    from .review_ledger_v9 import validate_ledger, baseline_files
    from .build_catalog import validate
else:
    from enrich_classifications_v8 import build_extensions, typed_fact_species, write, REQUIREMENTS_V7_SHA256
    from enrich_subjects_v7 import enrich, report_for
    from review_ledger_v9 import validate_ledger, baseline_files
    from build_catalog import validate

ROOT = Path(__file__).resolve().parents[1]
METHOD = 'source_reviewed_filter_reconciliation_v9'
ARCHIVE_SHA = '0ef419d12c3abfefe5f06468be4fda67eb3bb742fdaf19f670a5f420c0de448f'
DATE = '2026-10-08'


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(value):
    return hashlib.sha256(value).hexdigest()


def canonical(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def pointer_tokens(pointer):
    if not pointer.startswith('/'):
        raise ValueError('An explicit non-root JSON pointer is required: '+pointer)
    return [v.replace('~1', '/').replace('~0', '~') for v in pointer[1:].split('/')]


def get_pointer(value, pointer):
    for token in pointer_tokens(pointer):
        if isinstance(value, list):
            if not token.isdigit() or int(token) >= len(value):
                return False, None
            value = value[int(token)]
        else:
            if token not in value:
                return False, None
            value = value[token]
    return True, value


def set_pointer(value, pointer, new):
    tokens = pointer_tokens(pointer)
    for token in tokens[:-1]:
        value = value[int(token)] if isinstance(value, list) else value[token]
    final = int(tokens[-1]) if isinstance(value, list) else tokens[-1]
    value[final] = copy.deepcopy(new)


def exact(left, right):
    # bool must not compare equal to 1 and floats retain their JSON type.
    return canonical(left) == canonical(right)


def review_plan(root):
    animal = load(root/'docs/audit_v9/animal_review.json')
    land = load(root/'docs/audit_v9/land_patch_proposals.json')
    decisions = []
    for item in animal['corrections']:
        decisions.append({
            'id': item['id'], 'decision': item['decision'],
            'measure_ids': item['measure_ids'], 'reason': item['reason'],
            'source_refs': item.get('source_refs', []), 'sources': item.get('sources', []),
            'operations': copy.deepcopy(item['changes']),
        })
    for item in land['proposals']:
        if item['decision'] == 'change_classification':
            operations = [{
                'file': 'data/measures/'+item['measure_id']+'.json',
                'operation': 'add_class_ids', 'scheme': item['scheme'],
                'old': item['previous_class_ids'], 'added': item['add_class_ids'],
            }]
            mids = [item['measure_id']]
        else:
            operations = [{
                'file': 'data/requirements.json', 'operation': 'set_fact_fields',
                'requirement_id': item['requirement_id'], 'fact_id': item['fact_id'],
                'fields': item['set'],
            }]
            mids = item['affected_measure_ids']
        decisions.append({
            'id': item['id'], 'decision': item['decision'], 'measure_ids': mids,
            'reason': item['rationale'], 'source_refs': item['source_refs'],
            'sources': item.get('evidence', []), 'operations': operations,
        })
    return {'schema_version': '1.0.0', 'reviewed_at': DATE, 'method': METHOD,
            'baseline_archive_sha256': ARCHIVE_SHA, 'decisions': decisions}


def generate_from_objects(root, objects, generation_options):
    """No source writes until every proposed change has been validated."""
    with tempfile.TemporaryDirectory(prefix='deja-mett-v9-generation-') as directory:
        stage = Path(directory)
        for relative in ('data/annotations.json','data/requirement_applicability.json','docs/sources/jrc_csp.json'):
            target = stage/relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root/relative, target)
        for relative, value in objects.items():
            if relative in ('data/requirements.json','data/vocabularies.json') or relative.startswith('data/measures/'):
                write(stage/relative, value)
        return build_extensions(stage, species_resolver=typed_fact_species, **generation_options)


def apply(root=ROOT):
    root = Path(root)
    ledger_path = root/'docs/audit_v9/corrections.json'
    if ledger_path.exists():
        return check(root)
    metadata = load(root/'data/metadata.json')
    if metadata.get('release_version') != '8.0.0':
        raise ValueError('First application requires the reviewed V8 baseline.')
    if sha((root/'data/requirements.json').read_bytes()) != REQUIREMENTS_V7_SHA256:
        raise ValueError('Unexpected V8 requirements. No changes were made.')
    if sha((root/'data/classification_assertions.json').read_bytes()) != '65bc44c0094ce07850425a4d8bb163fbfe3e7b267461a2abf6f7a91040c8e800':
        raise ValueError('Unexpected V8 classification index. No changes were made.')
    if not (root/'docs/audit_v9/comparison_before.json').exists():
        raise ValueError('Capture the actual before comparisons before editing source data.')
    paths = sorted((root/'data').glob('*.json')) + sorted((root/'data/measures').glob('*.json'))
    before = {p.relative_to(root).as_posix(): p.read_bytes() for p in paths}
    objects = {p: json.loads(b) for p, b in before.items() if p != 'data/annotations.json'}
    annotations = {a['id']: a for a in load(root/'data/annotations.json')}
    original = copy.deepcopy(objects)
    requirements = objects['data/requirements.json']
    by_req = {r['id']: r for r in requirements}
    old_req = {r['id']: r for r in original['data/requirements.json']}
    plan = review_plan(root)
    file_reasons = defaultdict(set)
    req_reasons = defaultdict(set)
    fact_ids = set()
    csp_additions = defaultdict(list)
    new_codes = []

    # Validate all cited locators and old values against the untouched inputs.
    for decision in plan['decisions']:
        for ref in decision['source_refs']:
            if ref not in annotations or annotations[ref].get('historical_only'):
                raise ValueError('Missing active source for '+decision['id']+': '+ref)
        for op in decision['operations']:
            if op['operation'] == 'set':
                exists, old = get_pointer(original[op['file']], op['json_pointer'])
                expected_exists = op.get('old_exists', True)
                if exists != expected_exists or (exists and not exact(old, op.get('old'))):
                    raise ValueError('Stale reviewed patch: '+decision['id']+' '+op['json_pointer'])
            elif op['operation'] == 'add_class_ids':
                old_c = next((c for c in original[op['file']].get('classifications', []) if c['scheme'] == op['scheme']), {})
                if not exact(old_c.get('class_ids', []), op['old']):
                    raise ValueError('Stale classification proposal: '+decision['id'])
            if op.get('requirement_id') and op['requirement_id'] not in by_req:
                raise ValueError('Unknown requirement: '+op['requirement_id'])

    for decision in plan['decisions']:
        for op in decision['operations']:
            relative = op['file']
            file_reasons[relative].add(decision['id'])
            rid = op.get('requirement_id')
            if rid:
                req_reasons[rid].add(decision['id'])
            if op.get('fact_id'):
                fact_ids.add(op['fact_id'])
            if op['operation'] == 'set':
                set_pointer(objects[relative], op['json_pointer'], op['new'])
            elif op['operation'] == 'set_fact_fields':
                fact = next(f for f in by_req[rid]['structured']['facts'] if f['id'] == op['fact_id'])
                fact.update(copy.deepcopy(op['fields']))
            elif op['operation'] == 'add_class_ids':
                measure = objects[relative]
                if op['scheme'] == 'jrc_csp':
                    for class_id in op['added']:
                        # Curated evidence, never unconditional activity facts.
                        entry = {'code': class_id.rsplit(':', 1)[-1], 'source_refs': decision['source_refs'], 'reason': decision['reason']}
                        if decision['id'].startswith('animal-fish-class-'):
                            entry['species'] = ['fish']
                        csp_additions[measure['id']].append(entry)
                    if decision['id'].startswith('animal-buffalo-'):
                        csp_additions[measure['id']].append({
                            'code':'OANI','source_refs':decision['source_refs'],
                            'species':['horse','donkey'],
                            'reason':'Die eigene vollständige Originalzeile nennt Pferde einschließlich Esel. Die vorhandene OANI-Kategorie erhält dafür die konkret belegten Tierarten, ohne eine neue Pflicht zu erzeugen.',
                        })
                    continue
                classification = next((c for c in measure.get('classifications', []) if c['scheme'] == op['scheme']), None)
                if classification is None:
                    classification = {
                        'scheme': op['scheme'], 'class_ids': [], 'status': 'proposed',
                        'rationale': '', 'evidence_by_class': [],
                        'taxonomy_url': 'https://www.capri-model.org/dokuwiki_help/doku.php?id=annex_code_lists',
                        'taxonomy_version': 'CAPRI Online Manual, Annex Code lists, last modified 2022-11-07',
                        'method': METHOD, 'rule_kind': 'source_category',
                        'scope': 'Belegter Fördergegenstand oder ausdrücklich benannte Fördervariante der eigenen Ausgabe; keine neue Bewirtschaftungsverpflichtung.',
                        'source_refs': [],
                    }
                    measure.setdefault('classifications', []).insert(0, classification)
                changed = False
                for cid in op['added']:
                    if cid not in classification['class_ids']:
                        classification['class_ids'].append(cid)
                        classification.setdefault('evidence_by_class', []).append({
                            'class_id': cid, 'evidence_selection': 'targeted_source_clause',
                            'source_refs': list(decision['source_refs']), 'rationale': decision['reason'],
                        })
                        new_codes.append({'measure_id': measure['id'], 'scheme': op['scheme'], 'class_id': cid, 'reason_id': decision['id']})
                        changed = True
                if changed:
                    classification['status'] = 'proposed'
                    classification['rationale'] = (classification.get('rationale', '')+' V9: '+decision['reason']).strip()
                    classification['source_refs'] = list(dict.fromkeys(classification.get('source_refs', [])+decision['source_refs']))
            else:
                raise ValueError('Unsupported reviewed operation: '+op['operation'])

    # The source explicitly connects annual use and its deadline to both paths.
    # Keep stable fact IDs, original text and locators. Constraint copies follow
    # the identical fact instead of retaining the old mowing-only meaning.
    for rid in ('req-1db006e0bc072b43', 'req-096719a670b79a0b'):
        req = by_req[rid]
        facts = req['structured']['facts']
        alternatives = [f['id'] for f in facts[:2]]
        facts[2]['subject']['id'] = 'grassland_maintenance_frequency'
        facts[3]['subject']['id'] = 'grassland_main_use_date'
        facts[2].setdefault('temporal', {})['within'] = 'Vegetationsperiode'
        for fact in facts[2:4]:
            fact.setdefault('temporal', {})['related_action_ids'] = alternatives
        for rule in req['structured']['rules']:
            if not rule['id'].startswith('rule-v9-animal-alternative-'):
                continue
            evidence = rule['evidence']
            quote = evidence['quote']
            start = req['text'].index(quote)
            evidence['source_span'] = {'start':start,'end':start+len(quote)}
            evidence['source_refs'] = list(dict.fromkeys(ref for fact in facts[:4] for ref in fact['evidence']['source_refs']))
            evidence['parent_source_refs'] = list(req['source_refs'])

    # Source-specific follow-up review is recorded alongside its exact patch.
    # Existing extraction provenance remains untouched.
    decisions_by_id = {d['id']: d for d in plan['decisions']}
    for rid, reasons in req_reasons.items():
        req = by_req[rid]
        old_facts = {f['id']: f for f in old_req[rid].get('structured', {}).get('facts', [])}
        for fact in req.get('structured', {}).get('facts', []):
            if exact(old_facts.get(fact['id']), fact):
                continue
            for constraint in req.get('constraints', []):
                if constraint.get('fact_id') != fact['id']:
                    continue
                constraint['subject'] = fact['subject']['label']
                for key in ('modality','context','temporal','applies_to','animal_types','animal_labels'):
                    if key in fact:
                        constraint[key] = copy.deepcopy(fact[key])
        req['review'] = {
            'status': 'reviewed_structured', 'method': METHOD, 'reviewer': 'ChatGPT',
            'reviewed_at': DATE, 'reason': ' '.join(decisions_by_id[k]['reason'] for k in sorted(reasons)),
            'input_sha256': sha(req['text'].encode('utf-8')),
            'scope': 'Gezielte Prüfung der dokumentierten Tierattribute, Geltungsbereiche oder Alternativen an der eigenen Originalquelle. Keine pauschale Vollständigkeits- oder Förderfähigkeitsfreigabe.',
        }
    # Regenerate only the already existing typed subject index, without adding
    # new topic labels or broad text-derived search attributes.
    enriched = enrich(requirements)
    touched_ids = set(req_reasons)
    for old, new in zip(requirements, enriched):
        if not exact(old, new) and old['id'] not in touched_ids:
            raise ValueError('Unexpected normalization outside reviewed requirements: '+old['id'])
    objects['data/requirements.json'] = enriched
    requirements = enriched
    requirements_sha = sha(canonical(requirements))
    generation_options = {
        'expected_requirements_sha256': requirements_sha,
        'reviewed_fact_ids': sorted(fact_ids), 'csp_additions': dict(csp_additions),
    }
    plan['generation'] = generation_options
    vocab, measures, index, generation_report = generate_from_objects(root, objects, generation_options)
    index['method'] = METHOD
    for measure in measures:
        relative = 'data/measures/'+measure['id']+'.json'
        if canonical(measure) != before[relative] and not file_reasons[relative]:
            file_reasons[relative].add('generator-typed-species-v9')
        objects[relative] = measure
    objects['data/vocabularies.json'] = vocab
    objects['data/classification_assertions.json'] = index
    file_reasons['data/classification_assertions.json'].add('generator-typed-species-v9')
    file_reasons['data/metadata.json'].add('release-metadata-v9')

    active = [r for r in requirements if r.get('lifecycle', {}).get('status') != 'superseded']
    facts = [f for r in active for f in r.get('structured', {}).get('facts', [])]
    assertions = index['assertions']
    csp = [c for m in measures for c in m['classifications'] if c['scheme'] == 'jrc_csp']
    subjects = report_for(requirements)
    metadata['release_version'] = '9.0.0'
    metadata['built_at'] = DATE
    metadata['stats'].update({
        'structured_facts': len(facts), 'structured_rules': sum(len(r.get('structured', {}).get('rules', [])) for r in active),
        'filter_facets': sum(len(r.get('constraints', [])) for r in active),
        'review_statuses': dict(sorted(Counter(r.get('review', {}).get('status', 'unreviewed') for r in active).items())),
        'normalized_subject_facts': len(facts), 'normalized_subject_facets': subjects['active_constraints'],
        'original_subject_labels': subjects['distinct_original_subject_labels'], 'subject_topic_groups': subjects['topic_count_in_use'],
        'subject_model_statuses': subjects['statuses'],
        'classification_assertions': len(assertions),
        'classification_assertions_by_scheme': dict(sorted(Counter(a['scheme'] for a in assertions).items())),
        'fact_bound_classification_assertions': sum(bool(a.get('fact_id')) for a in assertions),
        'classification_source_facts': len({a['fact_id'] for a in assertions if a.get('fact_id')}),
        'classification_measure_links': sum(len(a['measure_ids']) for a in assertions),
        'measures_with_classification_evidence': len({mid for a in assertions for mid in a['measure_ids']}),
        'jrc_csp_assigned_measures': sum(bool(c['class_ids']) for c in csp),
        'jrc_csp_unresolved_measures': sum(not c['class_ids'] for c in csp),
    })
    metadata['classification_index'].update({
        'release':'9.0.0', 'method':METHOD, 'report':'docs/FILTERABGLEICH_V9.html',
        'audit':'docs/audit_v9/correction_summary.json',
        'requirements_sha256': requirements_sha,
        'scope_note':'Quellengeprüfte Korrekturen aus dem Vergleich der Tier-/Auflagenfilter mit allen 14 JRC-CSP- und 14 CAPRI-Kategorien. Unterschiedliche semantische Ebenen bleiben ausdrücklich getrennt; keine pauschale neue Vollprüfung sämtlicher PDFs.',
    })
    metadata['filter_reconciliation'] = {
        'release':'9.0.0','method':METHOD,'reviewed_at':DATE,
        'report':'docs/FILTERABGLEICH_V9.html','ledger':'docs/audit_v9/corrections.json',
        'comparisons_before':'docs/audit_v9/comparison_before.json',
        'comparisons_after':'docs/audit_v9/comparison_after.json',
        'baseline_archive_sha256':ARCHIVE_SHA,
    }
    metadata['notes'] += [
        'Version 9: Quellengeprüfte Tierattribute und Klassifikationen werden abgeglichen. Direkte animal_types desselben Fakts fließen auch in Klassifikationsfacetten ein; Wasserbüffel und Kamelartige erhalten konsistente Aliaswerte.',
        'Version 9: A24/B30 bewahren Mahd ODER Hüteschafhaltung als alternative jährliche Hauptnutzung. Die Streuobst-Sanktionsdefinition gilt ausschließlich für B57/H28/W07 und erzeugt keine Suchtreffer sachfremder Maßnahmen.',
        'Version 9: Fehlende Kategorien eigener historischer Übersichtsfassungen sind nur anhand ihrer eigenen Titel, Flächentypen und Prämienzeilen ergänzt. Vollständige Detailauflagen anderer Ausgaben werden nicht übertragen.',
        'Version 9: Der Vergleich von Auflagenbezug und Fördergegenstand darf begründete Unterschiede behalten, etwa Verbote, allgemeine Voraussetzungen, Vorfrüchte und unspezifizierte Tiergruppen. Einzelfallbericht und reversibler Änderungsnachweis dokumentieren Korrekturen und verbleibende Differenzen.',
    ]
    objects['data/metadata.json'] = metadata

    # Validate references, logical rules, scope, typed indexes and original PDFs
    # against the complete proposed catalogue before touching any source file.
    proposed = copy.deepcopy(metadata)
    for relative, value in objects.items():
        if relative.startswith('data/measures/') or relative=='data/metadata.json':
            continue
        proposed[Path(relative).stem] = value
    proposed['annotations'] = list(annotations.values())
    proposed['measures'] = measures
    errors = validate(proposed, root, verify_pdf=True)
    if errors:
        raise ValueError('Proposed V9 data failed validation:\n'+'\n'.join(errors))
    for relative, value in objects.items():
        if canonical(value) != before[relative]:
            write(root/relative, value)

    changed_files = {}
    for relative, old_bytes in before.items():
        now = (root/relative).read_bytes()
        if now == old_bytes:
            continue
        old, new = json.loads(old_bytes), json.loads(now)
        if relative == 'data/requirements.json':
            if len(old) != len(new) or [r['id'] for r in old] != [r['id'] for r in new]:
                raise ValueError('Requirement IDs and positions must stay unchanged.')
            changes = [{'pointer':'/'+str(i), 'before_exists':True,'before':a,'after_exists':True,'after':b,
                        'reason_ids':sorted(req_reasons[a['id']])} for i,(a,b) in enumerate(zip(old,new)) if not exact(a,b)]
            if any(not x['reason_ids'] for x in changes):
                raise ValueError('Unexplained requirement delta.')
        else:
            reasons = sorted(file_reasons[relative]) or ['derived-classification-index-v9']
            changes = [{'pointer':'','before_exists':True,'before':old,'after_exists':True,'after':new,'reason_ids':reasons}]
        changed_files[relative] = {'before_sha256':sha(old_bytes),'after_sha256':sha(now),'changes':changes}
    ledger = {'schema_version':'1.0.0','baseline_archive_sha256':ARCHIVE_SHA,'method':METHOD,
              'reviewed_at':DATE,'files':changed_files,
              'unchanged_files':{p:sha(b) for p,b in before.items() if p not in changed_files}}
    write(ledger_path, ledger)
    write(root/'docs/audit_v9/review_plan.json', plan)
    additions = []
    for m in measures:
        old = original['data/measures/'+m['id']+'.json']
        for scheme in ('capri','jrc','jrc_csp'):
            a = {cid for c in old.get('classifications',[]) if c['scheme']==scheme for cid in c['class_ids']}
            b = {cid for c in m['classifications'] if c['scheme']==scheme for cid in c['class_ids']}
            for cid in sorted(b-a):additions.append({'measure_id':m['id'],'scheme':scheme,'class_id':cid})
            if a-b:
                raise ValueError('Unexpected category removal: '+m['id']+' '+str(a-b))
    summary = {
        'release':'9.0.0','decisions':len(plan['decisions']),
        'changed_requirement_records':len(changed_files.get('data/requirements.json',{}).get('changes',[])),
        'changed_measure_files':sum(p.startswith('data/measures/') for p in changed_files),
        'measures_with_added_codes':len({a['measure_id'] for a in additions}),
        'added_classification_assignments':len(additions),
        'added_assignments_by_scheme':dict(sorted(Counter(a['scheme'] for a in additions).items())),
        'original_requirement_texts_unchanged':all(a['text']==b['text'] for a,b in zip(original['data/requirements.json'],requirements)),
        'annotation_bytes_unchanged':sha((root/'data/annotations.json').read_bytes())==sha(before['data/annotations.json']),
        'requirement_ids_and_positions_unchanged':True,'relations_unchanged':sha((root/'data/relations.json').read_bytes())==sha(before['data/relations.json']),
        'structured_facts':len(facts),'structured_rules':metadata['stats']['structured_rules'],
        'classification_assertions':len(assertions),
    }
    write(root/'docs/audit_v9/correction_summary.json',{'summary':summary,'decisions':plan['decisions'],'added_classifications':additions})
    # The reusable V8 engine reports preservation relative to its input. V9
    # records the intentional reviewed input changes separately and explicitly.
    generation_report.update({'method':METHOD,'requirements_unchanged':False,'existing_classifications_unchanged':False,
        'change_ledger':'docs/audit_v9/corrections.json','requirements_sha256':requirements_sha,
        'limitations':[
            'Gezielte Originalquellenprüfung zu den dokumentierten Filterunterschieden; keine neue vollständige Prüfung aller 306 PDF-Seiten.',
            'Klassifikationen beschreiben belegte Anwendungsbereiche; Tierverbote und allgemeine Auflagenbezüge müssen keine positive Kategorie begründen.',
            'Historische Übersichtsfassungen bleiben partielle Quellen; fehlende Detailauflagen werden nicht aus anderen Ausgaben kopiert.',
        ]})
    write(root/'docs/audit_v9/classification_generation.json',generation_report)
    package=load(root/'package.json');package['version']='9.0.0';write(root/'package.json',package)
    check(root)
    return summary


def check(root=ROOT):
    root=Path(root)
    checked=validate_ledger(root)
    ledger=load(root/'docs/audit_v9/corrections.json')
    for relative, expected in ledger.get('unchanged_files',{}).items():
        if sha((root/relative).read_bytes()) != expected:
            raise ValueError('Unexpected change to preserved canonical file: '+relative)
    plan=load(root/'docs/audit_v9/review_plan.json')
    vocab,measures,index,_=build_extensions(root,species_resolver=typed_fact_species,**plan['generation'])
    index['method']=METHOD
    if not exact(load(root/'data/vocabularies.json'),vocab):
        raise ValueError('Current vocabulary does not reproduce.')
    if not exact(load(root/'data/classification_assertions.json'),index):
        raise ValueError('Current classification index does not reproduce.')
    for m in measures:
        if not exact(load(root/'data/measures'/f"{m['id']}.json"),m):
            raise ValueError('Current measure classification does not reproduce: '+m['id'])
    return {'status':'passed','ledger_files':len(checked),'generation':'deterministic','requirements_sha256':plan['generation']['expected_requirements_sha256']}


def rebuild_review(root=ROOT):
    """Reapply an amended, documented review to the verified original V8 bytes.

    A current unlogged edit is rejected before reconstruction. Generation and
    all validation happen in an isolated directory; only a fully validated
    result is copied back. This is for authors revising this review, not a way
    to accept unexplained changes to the working catalogue.
    """
    root=Path(root)
    check(root)
    paths=sorted((root/'data').glob('*.json'))+sorted((root/'data/measures').glob('*.json'))
    relatives=[p.relative_to(root).as_posix() for p in paths]
    originals=baseline_files(root,relatives)
    with tempfile.TemporaryDirectory(prefix='deja-mett-v9-reviewed-rebuild-') as directory:
        stage=Path(directory)
        for relative,content in originals.items():
            target=stage/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(content)
        for relative in ['docs/sources/jrc_csp.json','docs/audit_v9/animal_review.json',
                         'docs/audit_v9/land_patch_proposals.json','docs/audit_v9/comparison_before.json','package.json']:
            target=stage/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/relative,target)
        shutil.copytree(root/'web/pdf',stage/'web/pdf')
        summary=apply(stage)
        outputs=relatives+['package.json']+['docs/audit_v9/'+name for name in [
            'corrections.json','review_plan.json','correction_summary.json','classification_generation.json']]
        changed=[]
        for relative in outputs:
            content=(stage/relative).read_bytes()
            target=root/relative
            if not target.exists() or target.read_bytes()!=content:
                temporary=target.with_suffix(target.suffix+'.tmp')
                temporary.write_bytes(content);temporary.replace(target);changed.append(relative)
    return {**summary,'rebuild_files':changed,**check(root)}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--apply',action='store_true');group.add_argument('--check',action='store_true')
    group.add_argument('--rebuild-review',action='store_true',help='Reapply the amended review to an exact, validated V8 reconstruction in an isolated directory.')
    parser.add_argument('--root',type=Path,default=ROOT)
    args=parser.parse_args()
    operation=apply if args.apply else rebuild_review if args.rebuild_review else check
    print(json.dumps(operation(args.root),ensure_ascii=False,indent=2))
