#!/usr/bin/env python3
"""Rebuild classification references after the finite V10.1 fact reconciliation.

The exact V10 baseline and every reviewed requirement after-state are checked
before the shared index kernel runs. V10 and earlier audit receipts are immutable.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import json
from pathlib import Path

try:
    from .review_ledger_v10_1 import archive_snapshot, baseline_files
    from .enrich_classifications_v10 import generate_reviewed_index, jrc_match_v10, category_fact_matches, encoded, exact, read, write
except ImportError:
    from review_ledger_v10_1 import archive_snapshot, baseline_files
    from enrich_classifications_v10 import generate_reviewed_index, jrc_match_v10, category_fact_matches, encoded, exact, read, write

ROOT = Path(__file__).resolve().parents[1]
PROPOSAL = 'docs/audit_v10_1/duplicate_review_proposal.json'
METHOD = 'source_reviewed_fact_reconciliation_v10_1'
REVIEWED_MOWING_WINDOWS = {
    'fact-0df24175966f33ef': ('req-6b971d5b237f0813', '06-15'),
    'fact-04d9b60119ec0296': ('req-6e68c8dc486a2536', '07-01'),
}
REVIEWED_CROP_SHARES = {
    'fact-3103bfe5d10d47db': 'req-74ece950828fcd2f',
    'fact-83edb8e551d262b5': 'req-8a9af7c77b639c2b',
    'fact-01bcdc1549f74ae9': 'req-b610ac86e6d07025',
    'fact-1d84ee6b5da62fd0': 'req-ee59a2b1d1e4851f',
}
REVIEWED_GRAZING_DENSITY = {'fact-1735812e4d0a346f': 'req-e4f513dc0b79f889'}
REVIEWED_ARABLE_SEED_MIXTURES = {
    'fact-1d90f9b419ab3a5a': 'req-ff896b306df48a28',
    'fact-a4ee83c073f665d7': 'req-ff896b306df48a28',
}


def jrc_match_v10_1(code, fact, requirement):
    # K16/K17 already have a source-reviewed G221 primary assignment. Their
    # general use ban includes mowing, but is broader than mowing. Preserve
    # that precise fact and modality instead of restoring the old duplicate
    # subject solely to make a label regex recognize the date. No general
    # usage_date/mulching -> mowing classification is introduced.
    expected = REVIEWED_MOWING_WINDOWS.get(fact.get('id'))
    if code == 'G221' and expected:
        return (requirement.get('id') == expected[0]
                and fact.get('subject', {}).get('id') == 'usage_date'
                and fact.get('value') == expected[1]
                and fact.get('unit') == 'date'
                and fact.get('operator') == 'lt'
                and fact.get('modality') == 'prohibition')
    if code == 'R14' and fact.get('id') in REVIEWED_CROP_SHARES:
        return (requirement.get('id') == REVIEWED_CROP_SHARES[fact['id']]
                and fact.get('scope', {}).get('area_basis') == 'arable_land'
                and fact.get('dimension') == 'percentage'
                and fact.get('unit') == 'percent')
    return jrc_match_v10(code, fact, requirement)


def category_match_v10_1(code, fact, requirement, scheme, *, species_resolver):
    fid = fact.get('id')
    if code == 'GRAS' and scheme in {'capri', 'jrc_csp'} and fid in REVIEWED_GRAZING_DENSITY:
        return (requirement.get('id') == REVIEWED_GRAZING_DENSITY[fid]
                and fact.get('subject', {}).get('id') == 'stocking_density'
                and fact.get('scope', {}).get('area_basis') == 'grazing_area')
    if code == 'PERM' and scheme == 'capri' and fid in REVIEWED_ARABLE_SEED_MIXTURES:
        # B35 can cover several land uses, but this Greening seed-mixture rule
        # explicitly concerns its arable-land option, not perennial crops.
        return False
    return category_fact_matches(code, fact, requirement, scheme, species_resolver=species_resolver)


def verified_inputs(root, archive=None):
    root = Path(root)
    measure_paths = sorted(p.relative_to(root).as_posix() for p in (root/'data/measures').glob('*.json'))
    needed = ['data/requirements.json', 'data/vocabularies.json', 'data/classification_filter_policy.json',
              'docs/audit_v10/data_review_proposal.json', *measure_paths]
    original = archive_snapshot(archive) if archive else baseline_files(root, needed)
    proposal = read(root/PROPOSAL)
    original_requirements = original['data/requirements.json']
    if hashlib.sha256(original_requirements).hexdigest() != proposal['baseline_requirements_sha256']:
        raise ValueError('The duplicate review starts from another V10 requirement baseline.')
    before = json.loads(original_requirements)
    rebuilt = copy.deepcopy(before)
    changes = proposal.get('changes', [])
    touched, redirects, reviewed = set(), {}, set()
    for change in changes:
        index = change['requirement_index']
        if index in touched or not 0 <= index < len(before):
            raise ValueError('Duplicate or invalid requirement index in the finite review.')
        touched.add(index)
        old, new = change['before'], change['after']
        if not exact(before[index], old) or old['id'] != change['requirement_id']:
            raise ValueError('The documented original requirement differs from V10.')
        for field in ('id', 'text', 'source_refs', 'source_segments'):
            if not exact(old.get(field), new.get(field)):
                raise ValueError(f'{old["id"]}: protected source field changed: {field}')
        rebuilt[index] = new
        active = {f['id'] for f in new.get('structured', {}).get('facts', [])}
        for history in new.get('structured', {}).get('fact_history', []):
            original_id = history['original_fact']['id']
            target = history['replacement_fact_id']
            if target not in active or original_id in active:
                raise ValueError('Fact reconciliation has no unique active replacement.')
            if original_id in redirects and redirects[original_id] != target:
                raise ValueError('Ambiguous cross-requirement fact ID alias.')
            redirects[original_id] = target
        for group in change.get('groups', []):
            reviewed.add(group['survivor_fact_id'])
        for correction in change.get('quality_corrections', []):
            reviewed.add(correction['fact_id'])
    actual = (root/'data/requirements.json').read_bytes()
    if encoded(rebuilt) != actual or hashlib.sha256(actual).hexdigest() != proposal['after_requirements_sha256']:
        raise ValueError('Current requirements contain changes outside the documented review.')
    for relative in measure_paths:
        old, new = json.loads(original[relative]), read(root/relative)
        if new.get('version') != '0.10' or not exact(old, {k: v for k, v in new.items() if k != 'version'}):
            raise ValueError('Only the version field may change in a V10.1 measure: '+relative)
    for relative in ('data/vocabularies.json', 'data/classification_filter_policy.json', 'docs/audit_v10/data_review_proposal.json'):
        if (root/relative).read_bytes() != original[relative]:
            raise ValueError('Protected taxonomy or historical review changed: '+relative)
    return rebuilt, proposal, read(root/'docs/audit_v10/data_review_proposal.json'), redirects, reviewed


def generate(root=ROOT, archive=None):
    root = Path(root)
    requirements, review, inherited, redirects, reviewed = verified_inputs(root, archive)
    vocabulary, measures, index, report = generate_reviewed_index(
        root, requirements, inherited, extra_reviewed_fact_ids=reviewed,
        fact_redirects=redirects, method=METHOD, release='10.1.0', source_review=PROPOSAL,
        jrc_matcher=jrc_match_v10_1, category_matcher=category_match_v10_1)
    if not exact(vocabulary, read(root/'data/vocabularies.json')):
        raise ValueError('Reconciliation unexpectedly changes the vocabulary.')
    for measure in measures:
        if not exact(measure, read(root/'data/measures'/(measure['id']+'.json'))):
            raise ValueError('Reconciliation unexpectedly changes a primary measure classification: '+measure['id'])
    retired = set(redirects)
    for assertion in index['assertions']:
        bound = {assertion.get('fact_id'), *assertion.get('facet_fact_ids', [])}
        if bound & retired:
            raise ValueError('A classification still refers to an inactive fact.')
    original = archive_snapshot(archive) if archive else baseline_files(root, ['data/classification_assertions.json'])
    before = {a['id']: a for a in json.loads(original['data/classification_assertions.json'])['assertions']}
    after = {a['id']: a for a in index['assertions']}
    report.update({'catalog_version': '0.10', 'inherited_v10_source_requirements': len(inherited['requirements']),
                   'reviewed_source_requirements': len(review['changes']), 'reviewed_current_fact_ids': sorted(reviewed),
                   'retired_fact_redirects': redirects,
                   'removed_assertion_ids': sorted(set(before)-set(after)),
                   'added_assertion_ids': sorted(set(after)-set(before)),
                   'changed_existing_assertion_ids': sorted(key for key in set(before)&set(after) if not exact(before[key], after[key])),
                   'reviewed_preserved_class_bindings': [
                       {'fact_id': fid, 'requirement_id': value[0], 'class_id': 'jrc:G221',
                        'reason': 'Das Nutzungsverbot von K16/K17 schließt die Mahd ein. Der breitere usage_date-Fakt ersetzt den alten Schnittzeitpunkt-Dubletteneintrag; der bestehende G221-Datumsbezug bleibt erhalten, mit der quellentreuen Verbotsmodalität.'}
                       for fid, value in REVIEWED_MOWING_WINDOWS.items()] + [
                       {'fact_id': fid, 'requirement_id': rid, 'class_id': 'jrc:R14',
                        'reason': 'Der konkretisierte Kulturartenanteil bleibt ein Detail der vorhandenen Diversifizierungsmaßnahme; seine eigene Pflicht- oder Bedingungsmodalität bleibt maßgeblich.'}
                       for fid, rid in REVIEWED_CROP_SHARES.items()] + [
                       {'fact_id': fid, 'requirement_id': rid, 'class_id': cid,
                        'reason': 'Der Beweidungsdichte-Fakt bezieht sich ausdrücklich auf grazing_area; der neutrale Subject-Name stocking_density soll den vorhandenen Grünlandbezug nicht verlieren.'}
                       for fid, rid in REVIEWED_GRAZING_DENSITY.items()
                       for cid in ('capri:landuse_aggregate:GRAS', 'jrc-csp:GRAS')],
                   'reviewed_excluded_class_bindings': [
                       {'fact_id': fid, 'requirement_id': rid, 'class_id': 'capri:regio_row:PERM',
                        'reason': 'Der Arten-/Grasanteil betrifft die Greening-Zwischenfruchtmischung auf Ackerland. Die ebenfalls gespeicherte Dauerkultur-Hauptzuordnung von B35 gilt nicht für diesen speziellen Auflagenbeleg.'}
                       for fid, rid in REVIEWED_ARABLE_SEED_MIXTURES.items()],
                   'limitations': ['Only the finite documented duplicate/quality review is re-indexed; primary taxonomy assignments and original source texts remain unchanged.',
                                   'Inactive fact history is retained for provenance and is not indexed as current evidence.']})
    return index, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--baseline-zip', type=Path, help='Verified V10 input ZIP; optional once the maintenance ledger has been frozen.')
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--check', action='store_true')
    action.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    index, report = generate(args.root, args.baseline_zip)
    path = args.root/'data/classification_assertions.json'
    changed = not exact(index, read(path))
    if args.check and changed:
        raise ValueError('Current classification index does not reproduce from the reviewed facts.')
    if args.apply:
        if changed:
            write(path, index)
        write(args.root/'docs/audit_v10_1/classification_generation.json', report)
    print(json.dumps({'status': 'passed', 'release': '10.1.0', 'assertions': len(index['assertions']),
                      'retired_fact_ids': len(report['retired_fact_redirects']), 'changed': changed}, ensure_ascii=False))


if __name__ == '__main__':
    main()
