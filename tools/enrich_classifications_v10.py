#!/usr/bin/env python3
"""Rebuild V10's evidence index from the finite, verified source review.

The V8/V9 algorithms keep their defaults for historical replay. This entry point
adds grouped-subject matching, explicit reviewed statement bundles, and the
reviewed distinction between grassland renewal and arable conversion.
"""
from __future__ import annotations
import argparse
from collections import Counter
import copy
import hashlib
import json
from pathlib import Path
import re

if __package__:
    from .enrich_classifications_v8 import (build_extensions, typed_fact_species,
        fact_terms, jrc_fact_matches, category_fact_matches, related_facts, write)
    from .build_catalog import load_catalogue, validate
else:
    from enrich_classifications_v8 import (build_extensions, typed_fact_species,
        fact_terms, jrc_fact_matches, category_fact_matches, related_facts, write)
    from build_catalog import load_catalogue, validate

ROOT = Path(__file__).resolve().parents[1]
METHOD = 'source_reviewed_classification_facets_v10'
RENEWAL_FACT = 'fact-a408c57dde787dea'


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def exact(left, right):
    return encoded(left) == encoded(right)


def fact_terms_v10(fact, requirement, vocabulary, *, species_resolver=typed_fact_species):
    members = fact.get('subject', {}).get('items', [])
    if not members:
        return fact_terms(fact, requirement, vocabulary, species_resolver=species_resolver)
    # Read the original member subjects, not a new blended phrase. Preserve one
    # whole canonical fact and its modality; this is an index projection only.
    result = {}
    for member in members:
        projected = {**fact, 'subject': member}
        for kind, terms in fact_terms(projected, requirement, vocabulary, species_resolver=species_resolver).items():
            entries = result.setdefault(kind, {})
            for item in terms:
                entries[item['id']] = item
    return {kind: list(entries.values()) for kind, entries in result.items()}


def jrc_match_v10(code, fact, requirement):
    if code == 'G27':
        # The source for this old match prohibits a method of *renewal* on
        # existing grassland. It never says conversion of arable land.
        if fact.get('id') == RENEWAL_FACT:
            return False
        label = fact.get('subject', {}).get('label', '').lower()
        if re.search(r'grünlanderneuer', label) and not re.search(r'acker.*(?:grünland|umwand)|umwandlung.*acker', label):
            return False
    if code == 'G2X' and fact.get('id') == RENEWAL_FACT:
        return True
    members = fact.get('subject', {}).get('items', [])
    if members:
        return any(jrc_fact_matches(code, {**fact, 'subject': member}, requirement) for member in members)
    if jrc_fact_matches(code, fact, requirement):
        return True
    # This does not assign a specific code to a generic ban. The caller only
    # tests the measure's already source-reviewed primary classifications. For
    # example, the JRC definition uses F112/F113 where grazing remains allowed.
    if code in {'F112', 'F113'} and fact.get('extraction', {}).get('method') == 'source_review_v10':
        return (fact.get('subject', {}).get('id') == 'fertilizer'
                and fact.get('operator') == 'prohibited'
                and fact.get('modality') == 'prohibition')
    return False


def generate(root=ROOT):
    root = Path(root)
    proposal = read(root/'docs/audit_v10/data_review_proposal.json')
    current_hash = hashlib.sha256((root/'data/requirements.json').read_bytes()).hexdigest()
    if current_hash != proposal['after_requirements_sha256']:
        raise ValueError('Unreviewed requirements changes: refuse V10 index generation.')
    requirements = read(root/'data/requirements.json')
    by_req = {r['id']: r for r in requirements}
    for row in proposal['requirements']:
        if not exact(by_req.get(row['requirement_id']), row['after']):
            raise ValueError('Reviewed requirement no longer matches its proposal: '+row['requirement_id'])
    for row in proposal['measures']:
        if not exact(read(root/row['path']), row['after']):
            raise ValueError('Reviewed primary classification changed: '+row['path'])
    return generate_reviewed_index(root, requirements, proposal)


def generate_reviewed_index(root, requirements, proposal, *, extra_reviewed_fact_ids=(),
                            fact_redirects=None, method=METHOD, release='10.0.0',
                            source_review='docs/audit_v10/data_review_proposal.json',
                            jrc_matcher=jrc_match_v10, category_matcher=category_fact_matches):
    """Shared index kernel for callers that validated their exact review inputs.

    generate() above remains the strict V10 entry point. The V10.1 entry point
    independently verifies its finite changes against the original V10 bytes
    before calling this kernel; it never changes V10's documented after-state.
    """
    root = Path(root)
    current_hash = hashlib.sha256((root/'data/requirements.json').read_bytes()).hexdigest()
    if not exact(read(root/'data/requirements.json'), requirements):
        raise ValueError('Index inputs differ from current canonical requirements.')
    by_req = {r['id']: r for r in requirements}
    fact_redirects = fact_redirects or {}
    options = copy.deepcopy(read(root/'docs/audit_v9/review_plan.json')['generation'])
    options['expected_requirements_sha256'] = current_hash
    options['reviewed_fact_ids'] = sorted(set(options['reviewed_fact_ids']) | {
        fact['id'] for row in proposal['requirements']
        for fact in row['after'].get('structured', {}).get('facts', [])
        if fact.get('extraction', {}).get('method') == 'source_review_v10'
    })
    options['reviewed_fact_ids'] = sorted({fact_redirects.get(fid, fid) for fid in
                                         [*options['reviewed_fact_ids'], *extra_reviewed_fact_ids]})
    bundles = []
    for original in proposal.get('classification_fact_bundles', []):
        bundle = copy.deepcopy(original)
        bundle['fact_ids'] = list(dict.fromkeys(fact_redirects.get(fid, fid) for fid in bundle['fact_ids']))
        if len(bundle['fact_ids']) > 1:
            bundles.append(bundle)
    companions = {}
    for bundle in bundles:
        for fact_id in bundle['fact_ids']:
            companions.setdefault((bundle['requirement_id'], fact_id), set()).update(set(bundle['fact_ids']) - {fact_id})

    def resolve_facets(requirement, fact_id):
        return sorted(set(related_facts(requirement, fact_id)) | companions.get((requirement['id'], fact_id), set()))

    vocabulary, measures, index, report = build_extensions(
        root, species_resolver=typed_fact_species, **options,
        fact_terms_builder=fact_terms_v10, jrc_matcher=jrc_matcher,
        facet_fact_resolver=resolve_facets, category_matcher=category_matcher,
    )
    index['method'] = method
    index['reviewed_fact_bundles'] = bundles
    for assertion in index['assertions']:
        req = by_req.get(assertion.get('requirement_id'))
        if not req:
            continue
        bound = {assertion.get('fact_id'), *assertion.get('facet_fact_ids', [])}
        refs = set(assertion['source_refs'])
        for fact in req.get('structured', {}).get('facts', []):
            if fact['id'] in bound:
                refs.update(fact.get('evidence', {}).get('context_source_refs', []))
                for exception in fact.get('exceptions', []):
                    refs.update(exception.get('evidence', {}).get('source_refs', []))
        assertion['source_refs'] = sorted(refs)
    current = load_catalogue(root)
    proposed = {**current, 'vocabularies': vocabulary, 'measures': measures, 'classification_assertions': index}
    errors = validate(proposed, root)
    if errors:
        raise ValueError('Generated V10 data failed validation:\n'+'\n'.join(errors))
    before = current['classification_assertions']['assertions']
    before_by_id = {a['id']: a for a in before}
    after_by_id = {a['id']: a for a in index['assertions']}
    report.update({
        'release': release, 'method': method,
        'source_review': source_review,
        'requirements_sha256': current_hash, 'reviewed_fact_bundles': len(bundles),
        'reviewed_source_requirements': len(proposal['requirements']),
        'removed_assertion_ids': sorted(set(before_by_id)-set(after_by_id)),
        'added_assertion_ids': sorted(set(after_by_id)-set(before_by_id)),
        'changed_existing_assertion_ids': sorted(key for key in set(before_by_id)&set(after_by_id) if not exact(before_by_id[key],after_by_id[key])),
        'corrections': [
            {'fact_id': RENEWAL_FACT, 'removed_class': 'jrc:G27', 'retained_reference': 'jrc:G2X',
             'reason': 'Erneuerung vorhandenen Grünlands belegt keine Umwandlung von Ackerland in Grünland.'},
        ],
        'limitations': [
            'Endliche Einzelprüfung der im Vorschlag aufgeführten Originalstellen, keine vollständige Neuprüfung aller 306 PDF-Seiten.',
            'Ausnahmen stammen aus ausdrücklich geprüften Fakten; unreviewed und fehlende Angaben bedeuten nicht ausnahmefrei.',
            'Bedingungen seltener Ausnahmen bleiben im Originaltext und sind durch conditional=true auffindbar.',
            'JRC-Elternsuche erweitert Suchergebnisse, ohne gespeicherte direkte Klassifikationen zu verändern.',
        ],
    })
    return vocabulary, measures, index, report


def run(root=ROOT, check=False):
    root = Path(root)
    vocabulary, measures, index, report = generate(root)
    outputs = {'data/vocabularies.json': vocabulary, 'data/classification_assertions.json': index}
    outputs.update({'data/measures/'+m['id']+'.json': m for m in measures})
    changed = [name for name, value in outputs.items() if not exact(read(root/name), value)]
    if check and changed:
        raise ValueError('Current V10 index does not reproduce: '+', '.join(changed))
    if not check:
        for name in changed:
            write(root/name, outputs[name])
        write(root/'docs/audit_v10/classification_generation.json', report)
    return {'status':'passed','mode':'check' if check else 'apply','changed_files':changed,
            'assertions':len(index['assertions']),'by_scheme':dict(Counter(a['scheme'] for a in index['assertions'])),
            'requirements_sha256':report['requirements_sha256']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--apply',action='store_true');mode.add_argument('--check',action='store_true')
    parser.add_argument('--root',type=Path,default=ROOT)
    args=parser.parse_args()
    print(json.dumps(run(args.root,args.check),ensure_ascii=False,indent=2))
