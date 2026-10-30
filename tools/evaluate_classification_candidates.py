#!/usr/bin/env python3
"""Compare local embeddings with BM25 on an explicitly reviewed small case set.

This evaluates candidate retrieval, never the correctness of a classification
assertion. Expected classes live only in the evaluator, not in query generation.
Use --split development first and reserve holdout for the final frozen setup.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

from .classification_candidates import CandidateSearch, ROOT, SCORE_NOTE, SYSTEMS, make_search, text_digest


def retrieval_metrics(rows, method):
    """Macro set recall and any-acceptable hit rate, excluding negative cases.

    Multiple acceptable classes are a set, not votes. Missing-primary-source
    references are descriptive only and excluded from the main denominator.
    """
    eligible = [r for r in rows if r['acceptable_class_ids'] and r['primary_reference_verified']]
    result = {'eligible_cases': len(eligible)}
    for k in (5, 10):
        recalls, hits = [], []
        for row in eligible:
            expected = set(row['acceptable_class_ids'])
            retrieved = set(row['methods'][method]['class_ids'][:k])
            found = expected.intersection(retrieved)
            recalls.append(len(found) / len(expected))
            hits.append(bool(found))
        result['macro_recall_at_' + str(k)] = round(sum(recalls) / len(recalls), 6) if recalls else None
        result['hit_rate_at_' + str(k)] = round(sum(hits) / len(hits), 6) if hits else None
        result['cases_with_hit_at_' + str(k)] = sum(hits)
    return result


def validate_cases(document, known_classes):
    """Fail on broken identities rather than silently reducing the denominator."""
    cases = document.get('cases', [])
    identifiers = [case.get('id') for case in cases]
    if not cases or not all(identifiers) or len(set(identifiers)) != len(identifiers):
        raise ValueError('Prüfset benötigt eindeutige Fall-IDs')
    for case in cases:
        if case.get('split') not in ('development', 'holdout') or case.get('system') not in SYSTEMS:
            raise ValueError(case['id'] + ': unbekannter Split oder unbekanntes System')
        query = case.get('query', {})
        if not query.get('fact_id') and not query.get('requirement_id'):
            raise ValueError(case['id'] + ': fehlende Fakt-/Auflagen-ID')
        verified = case.get('primary_reference_verified', False)
        if type(verified) is not bool:
            raise ValueError(case['id'] + ': primary_reference_verified muss boolesch sein')
        if verified:
            for field in ('source_evidence', 'definition_evidence'):
                evidence = case.get(field, [])
                if not evidence or any(not row.get('file') or len(row.get('sha256', '')) != 64
                                       for row in evidence):
                    raise ValueError(case['id'] + ': primärgeprüfte Referenz benötigt Dateien und SHA-256 in ' + field)
        accepted = case.get('acceptable_class_ids', [])
        contrasts = case.get('contrast_class_ids', [])
        if len(set(accepted)) != len(accepted) or set(accepted).intersection(contrasts):
            raise ValueError(case['id'] + ': widersprüchliche Referenzklassen')
        for identifier in accepted + contrasts:
            if (case['system'], identifier) not in known_classes:
                raise ValueError(case['id'] + ': unbekannte Klassenidentität ' + identifier)


def resolve_case_queries(data, cases):
    """Use canonical query identities to separate development from holdout.

    A requirement alias and its unique fact alias must not cross the split.
    Conversely, equal local fact IDs in different requirements are different
    objects once explicitly qualified. No rankings are computed here.
    """
    resolved, split_queries = {}, {}
    for case in cases:
        spec = case['query']
        identifier = spec.get('fact_id') or spec['requirement_id']
        if spec.get('fact_id') and spec.get('requirement_id'):
            identifier = spec['requirement_id'] + '/' + spec['fact_id']
        queries = data.queries(identifier)
        if len(queries) != 1:
            raise ValueError(case['id'] + ': Prüfquery muss genau einen Fakt oder ein Textfenster bezeichnen')
        query = queries[0]
        key = query['query_id']
        if key in split_queries and split_queries[key] != case['split']:
            raise ValueError(case['id'] + ': dieselbe Anfrage in Entwicklung und Holdout')
        split_queries[key] = case['split']
        resolved[case['id']] = query
    return resolved


def verify_evidence_files(root, cases):
    """Verify every supplied evidence digest without modifying source files."""
    verified = {}
    for case in cases:
        for evidence in case.get('source_evidence', []) + case.get('definition_evidence', []):
            relative = evidence.get('file')
            expected = evidence.get('sha256')
            if not relative or not expected:
                continue
            path = (Path(root) / relative).resolve()
            if not path.is_relative_to(Path(root).resolve()):
                raise ValueError('Quellenpfad außerhalb des Projekts: ' + relative)
            if relative not in verified:
                verified[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
            if verified[relative] != expected:
                raise ValueError('Geänderte Evaluationsquelle: ' + relative)
    return dict(sorted(verified.items()))


def evaluate(data, document, searchers, *, split='all'):
    """Run both methods on exactly the same untouched query and class corpus."""
    all_classes = data.classes()
    known = {(row['scheme'], row['class_id']) for row in all_classes}
    validate_cases(document, known)
    resolved_queries = resolve_case_queries(data, document['cases'])
    cases = [case for case in document['cases'] if split == 'all' or case['split'] == split]
    if not cases:
        raise ValueError('Keine Fälle für den gewählten Split')
    evidence = verify_evidence_files(data.root, cases)
    results = []
    for case in cases:
        query = resolved_queries[case['id']]
        row = {
            'id': case['id'], 'split': case['split'], 'system': case['system'],
            'query_id': query['query_id'], 'search_text': query['search_text'],
            'search_text_sha256': text_digest(query['search_text']),
            'acceptable_class_ids': case['acceptable_class_ids'],
            'contrast_class_ids': case.get('contrast_class_ids', []),
            'primary_reference_verified': case.get('primary_reference_verified', False),
            'expected_decision': case.get('expected_decision'), 'methods': {},
        }
        for method, search in searchers.items():
            packet = search.search([query], systems=[case['system']], top_k=10)[0]
            hits = packet['systems'][0]['candidates']
            ids = [hit['class_id'] for hit in hits]
            row['methods'][method] = {
                'class_ids': ids, 'scores': [hit['score'] for hit in hits],
                'acceptable_ranks': {identifier: ids.index(identifier) + 1 if identifier in ids else None
                                     for identifier in case['acceptable_class_ids']},
                'contrast_ranks': {identifier: ids.index(identifier) + 1 if identifier in ids else None
                                  for identifier in case.get('contrast_class_ids', [])},
            }
        results.append(row)
    groups = {'all_selected': results}
    for part in ('development', 'holdout'):
        groups[part] = [row for row in results if row['split'] == part]
    for system in SYSTEMS:
        groups[system] = [row for row in results if row['system'] == system]
    summary = {}
    for group_name, group in groups.items():
        if group:
            summary[group_name] = {name: retrieval_metrics(group, name) for name in searchers}
    return {
        'schema_version': '1.0', 'tool': 'evaluate-classification-candidates',
        'score_note': SCORE_NOTE, 'snapshot': data.snapshot,
        'selection': {
            'split': split, 'cases': len(cases),
            'systems': dict(sorted(Counter(case['system'] for case in cases).items())),
            'negative_cases': sum(not case['acceptable_class_ids'] for case in cases),
            'limited_reference_cases': sum(not case.get('primary_reference_verified', False) for case in cases),
            'no_parameter_optimisation_performed_by_evaluator': True,
        },
        'metric_definitions': {
            'macro_recall_at_k': 'Mean |retrieved top k intersect acceptable classes| / |acceptable classes|.',
            'hit_rate_at_k': 'Fraction of eligible queries with at least one acceptable class in top k.',
            'denominator': 'Positive cases with independently checked available primary references only.',
            'negative_cases': 'Descriptive rankings only; retrieval does not decide semantic acceptance.',
            'excluded_from_retrieval': 'All additionally displayed existing assignments and neighbours.',
        },
        'methods': {name: search.metadata for name, search in searchers.items()},
        'verified_evidence_files': evidence, 'metrics': summary, 'results': results,
        'limitations': [
            'Kleines gezielt zusammengestelltes Prüfset, kein repräsentativer Genauigkeitsnachweis.',
            'Referenzen sind begründete Fachbewertungen, keine menschliche Freigabe.',
            'Treffer belegen weder Modalität noch fachliche Anwendbarkeit noch ein Standardlabel.',
            'Hohe Scores negativer Fälle sind ausdrücklich möglich; kein kalibrierter Ablehnungsschwellwert.',
        ],
    }


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--cases', type=Path)
    parser.add_argument('--split', choices=('development', 'holdout', 'all'), default='all')
    parser.add_argument('--model-dir', type=Path)
    parser.add_argument('--cache-dir', type=Path)
    parser.add_argument('--threads', type=int, default=2)
    parser.add_argument('--batch-size', type=int, default=8)
    parser.add_argument('--lexical-only', action='store_true', help='Kein Embedding-Qualitätsnachweis')
    args = parser.parse_args(argv)
    args.model_dir = args.model_dir or args.root / 'var/classification-candidates/model'
    args.cache_dir = args.cache_dir or args.root / 'var/classification-candidates/cache'
    args.cases = args.cases or args.root / 'tests/fixtures/classification_candidate_cases.json'
    args.backend = 'embedding'
    try:
        from .classification_candidate_data import CandidateData
        data = CandidateData(args.root)
        content = args.cases.read_text(encoding='utf-8')
        document = json.loads(content)
        searchers = {'lexical': CandidateSearch(data.classes())}
        if not args.lexical_only:
            searchers['embedding'] = make_search(data, args)
            embedding = searchers['embedding']
            searchers['hybrid'] = CandidateSearch(
                embedding.classes, backend='hybrid', encoder=embedding.encoder, vectors=embedding.vectors,
            )
        result = evaluate(data, document, searchers, split=args.split)
        result['cases_sha256'] = text_digest(content)
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
        print(json.dumps(result['metrics'], ensure_ascii=False, indent=2), file=sys.stderr)
    except (OSError, ValueError, UnicodeError, ImportError) as error:
        parser.exit(2, 'Evaluation abgebrochen: ' + str(error) + '\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
