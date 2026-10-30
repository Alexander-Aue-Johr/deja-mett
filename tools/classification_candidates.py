#!/usr/bin/env python3
"""Find classification candidates for an authored fact or requirement, read-only.

Use ``python -B -m tools.classification_candidates --help``. Only the explicit
``prepare-model --download`` command can contact a network. Search never calls
an LLM or writes canonical data. See docs/CLASSIFICATION_CANDIDATES.md.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from itertools import zip_longest
import math
from pathlib import Path
import re
import sys
import unicodedata


ROOT = Path(__file__).resolve().parents[1]
SYSTEMS = ('jrc', 'capri', 'jrc_csp', 'eurostat_animals')
DEFAULT_SYSTEMS = ('jrc', 'capri')
DEFAULT_TOP_K = 10
SCORE_NOTE = (
    'Nur ein Suchscore, keine Wahrscheinlichkeit fachlicher Richtigkeit. '
    'Scores verschiedener Systeme oder Suchmethoden sind nicht vergleichbar. '
    'Auch bei hohen Scores kann keine passende Klasse vorliegen.'
)
DECISIONS = (
    {'id': 'supported_detail_reference',
     'label': 'Belegter Detailbezug mit ausdrücklich bestimmter Modalität und Rolle'},
    {'id': 'no_suitable_class', 'label': 'Keine passende Klasse gefunden'},
    {'id': 'insufficient_evidence', 'label': 'Ohne zusätzliche Belege nicht entscheidbar'},
)
LEXICAL_METHOD = {
    'name': 'BM25', 'k1': 1.2, 'b': 0.75,
    'tokenization': 'Unicode NFKC, casefold, Unicode letters/numbers; tokens of length >= 2',
    'stemming': False, 'translation': False, 'stop_words': False,
    'document_frequency_scope': 'each classification system separately',
}


def text_digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def tokens(text):
    """The deliberately simple multilingual lexical baseline; no class aliases."""
    return re.findall(r'[^\W_]{2,}', unicodedata.normalize('NFKC', text).casefold())


class LexicalIndex:
    """BM25 over the same full class search texts used by the embedding index."""

    def __init__(self, classes):
        self.terms = [Counter(tokens(row['search_text'])) for row in classes]
        self.groups = defaultdict(list)
        for i, row in enumerate(classes):
            self.groups[row['scheme']].append(i)
        self.statistics = {}
        for system, indices in self.groups.items():
            frequencies = Counter(term for i in indices for term in self.terms[i])
            average = sum(sum(self.terms[i].values()) for i in indices) / len(indices)
            self.statistics[system] = (frequencies, average)

    def scores(self, text):
        query = set(tokens(text))
        result = [0.0] * len(self.terms)
        for system, indices in self.groups.items():
            frequencies, average = self.statistics[system]
            for i in indices:
                document = self.terms[i]
                length = sum(document.values())
                normaliser = 1.2 * (1 - 0.75 + 0.75 * length / (average or 1))
                for token in sorted(query.intersection(document)):
                    df = frequencies[token]
                    idf = math.log(1 + (len(indices) - df + 0.5) / (df + 0.5))
                    result[i] += idf * document[token] * 2.2 / (document[token] + normaliser)
        return result


def assigned_class_keys(query):
    """Only an explicit selected-fact reference counts as an existing assignment.

    Other assertions on a shared requirement remain separately visible context.
    They neither influence the query nor add a hit to the retrieval list.
    """
    result = set()
    fact_id = query.get('fact_id')
    for item in query.get('existing_assignments', []):
        assertion = item.get('assertion', item)
        if fact_id and assertion.get('fact_id') != fact_id:
            continue
        if assertion.get('scheme') and assertion.get('class_id'):
            result.add((assertion['scheme'], assertion['class_id']))
    return result


class CandidateSearch:
    """Direct matrix search, or a dependency-free BM25 baseline.

    Classes must be the identical ordered corpus used by ``load_cache``. The
    constructor accepts an encoder/vector pair for tests and offline evaluation;
    the CLI always obtains them from the verified local embedding cache.
    """

    def __init__(self, classes, *, backend='lexical', encoder=None, vectors=None):
        if backend not in ('lexical', 'embedding', 'hybrid'):
            raise ValueError('Unbekannte Suchmethode: ' + backend)
        keys = [(row['scheme'], row['class_id']) for row in classes]
        if len(keys) != len(set(keys)):
            raise ValueError('Doppelte Klassenidentität im Suchbestand')
        if any(row['scheme'] not in SYSTEMS for row in classes):
            raise ValueError('Unbekanntes Klassifikationssystem im Suchbestand')
        if not classes:
            raise ValueError('Leerer Klassenbestand')
        self.classes = classes
        self.backend = backend
        self.encoder = encoder
        self.vectors = vectors
        self.lexical = LexicalIndex(classes) if backend in ('lexical', 'hybrid') else None
        if backend in ('embedding', 'hybrid'):
            if encoder is None or vectors is None or len(vectors) != len(classes):
                raise ValueError('Embedding-Suche benötigt den geprüften, kompatiblen Klassencache')
        self.metadata = LEXICAL_METHOD if backend == 'lexical' else encoder.metadata
        if backend == 'hybrid':
            self.metadata = {
                'name': 'alternating_semantic_lexical',
                'selection': 'Alternate embedding and BM25 ranks, embedding first; skip duplicate class IDs.',
                'score_type': 'cosine_similarity; final rank is the alternating selection order',
                'components': {'embedding': encoder.metadata, 'lexical': LEXICAL_METHOD},
            }

    def search(self, queries, *, systems=DEFAULT_SYSTEMS, top_k=DEFAULT_TOP_K, min_score=None):
        """Rank each system independently; existing assertions never affect scores."""
        systems = tuple(sorted(set(systems)))
        if not systems or set(systems) - set(SYSTEMS):
            raise ValueError('Mindestens ein bekanntes Klassifikationssystem auswählen')
        if not 1 <= top_k <= 50:
            raise ValueError('top_k muss zwischen 1 und 50 liegen')
        if min_score is not None and not math.isfinite(min_score):
            raise ValueError('min_score muss endlich sein')
        if not queries:
            return []
        if self.backend in ('embedding', 'hybrid'):
            encoded = self.encoder.encode([q['search_text'] for q in queries], role='query')
            scores_by_query = encoded @ self.vectors.T
        else:
            scores_by_query = [self.lexical.scores(q['search_text']) for q in queries]
        packets = []
        for query, scores in zip(queries, scores_by_query):
            if len(scores) != len(self.classes) or any(not math.isfinite(float(v)) for v in scores):
                raise ValueError('Ungültige Suchscores; keine Kandidaten ausgegeben')
            assigned = assigned_class_keys(query)
            lexical_scores = self.lexical.scores(query['search_text']) if self.backend == 'hybrid' else None
            groups = []
            for system in systems:
                rows = []
                for position, record in enumerate(self.classes):
                    if record['scheme'] != system:
                        continue
                    score = float(scores[position])
                    if self.backend == 'lexical' and score <= 0:
                        continue
                    if min_score is not None and score < min_score:
                        continue
                    rows.append((score, record))
                rows.sort(key=lambda pair: (-pair[0], pair[1]['class_id']))
                component_ranks, component_scores = {}, {}
                selected = [(score, record, self.backend) for score, record in rows]
                if self.backend == 'hybrid':
                    eligible = {record['class_id'] for _, record in rows}
                    lexical_rows = [
                        (lexical_scores[i], record) for i, record in enumerate(self.classes)
                        if record['scheme'] == system and record['class_id'] in eligible and lexical_scores[i] > 0
                    ]
                    lexical_rows.sort(key=lambda pair: (-pair[0], pair[1]['class_id']))
                    for method, ranked in (('embedding', rows), ('lexical', lexical_rows)):
                        for rank, (score, record) in enumerate(ranked, 1):
                            key = record['class_id']
                            component_ranks.setdefault(key, {})[method] = rank
                            component_scores.setdefault(key, {})[method] = round(score, 6)
                    cosine = {record['class_id']: score for score, record in rows}
                    selected, seen = [], set()
                    for semantic, lexical in zip_longest(rows, lexical_rows):
                        for method, pair in (('embedding', semantic), ('lexical', lexical)):
                            if pair is None or pair[1]['class_id'] in seen:
                                continue
                            record = pair[1]
                            seen.add(record['class_id'])
                            selected.append((cosine[record['class_id']], record, method))
                hits = []
                for rank, (score, record, selected_by) in enumerate(selected[:top_k], 1):
                    origin = {
                        'method': self.backend, 'query_id': query['query_id'],
                        'query_text_sha256': text_digest(query['search_text']),
                        'class_search_text_sha256': text_digest(record['search_text']),
                        'supplemental_context': False,
                    }
                    if self.backend == 'lexical':
                        origin['matched_tokens'] = sorted(
                            set(tokens(query['search_text'])).intersection(tokens(record['search_text']))
                        )
                    if self.backend == 'hybrid':
                        origin.update({
                            'selected_by': selected_by,
                            'component_ranks': component_ranks[record['class_id']],
                            'component_scores': component_scores[record['class_id']],
                            'matched_tokens': sorted(set(tokens(query['search_text'])).intersection(tokens(record['search_text']))),
                        })
                    hits.append({
                        **record, 'rank': rank, 'score': round(score, 6), 'retrieval_origin': origin,
                        'score_type': 'bm25' if self.backend == 'lexical' else 'cosine_similarity',
                        'assignment_status': (
                            'already_assigned_to_query' if (system, record['class_id']) in assigned
                            else 'new_candidate_for_query'
                        ),
                    })
                groups.append({
                    'system': system,
                    'status': 'candidates_for_review' if hits else 'no_candidates_retrieved',
                    'candidate_count': len(hits), 'candidates': hits,
                    'new_candidate_ids': [r['class_id'] for r in hits
                                          if r['assignment_status'] == 'new_candidate_for_query'],
                })
            packets.append({
                **query, 'systems': groups,
                'existing_assignments_note': (
                    'Zusätzlich eingeblendeter Bestand; keine Suchtreffer und keine Referenzwahrheit. '
                    'Primärfakt, weitere Fakten und Auflagenkontext bleiben zu unterscheiden.'
                ),
                'decision': None, 'decision_options': list(DECISIONS),
            })
        return packets


def overview(report):
    """Compact view; complete evidence, definitions and original text stay in JSON."""
    lines = [SCORE_NOTE]
    preparation = report.get('snapshot', {}).get('definition_preparation', {}).get('jrc', {})
    if preparation.get('status') == 'not_prepared_using_registry_excerpts':
        lines.append('JRC-Primärdefinitionen nicht vorbereitet; es werden gekennzeichnete Auszüge verwendet.')
        lines.append(preparation.get('command', ''))
    selection = report['selection']
    lines.append(f"{len(report['queries'])}/{selection['total_queries']} Suchanfragen; "
                 f"{selection['top_k']} Kandidaten je System; {selection['backend']}.")
    if selection['backend'] == 'hybrid':
        lines.append('Ränge wechseln semantisch/lexikalisch, ohne Duplikate; angezeigter Score ist Kosinus, kein Mischscore.')
    for query in report['queries']:
        lines.append('\n' + query['query_id'])
        text = query['search_text'].replace('\n', ' ')
        lines.append('Suchtext: ' + (text if len(text) <= 300 else text[:297] + '…'))
        for group in query['systems']:
            lines.append('  ' + group['system'] + ': ' + group['status'])
            for row in group['candidates']:
                marker = ' [Bestand]' if row['assignment_status'] == 'already_assigned_to_query' else ''
                if row['retrieval_origin'].get('selected_by'):
                    marker += ' [' + row['retrieval_origin']['selected_by'] + ']'
                lines.append(f"    {row['rank']}. {row['class_id']} {row.get('label', '')} "
                             f"({row['score']:.6f}){marker}")
                if not row.get('definition') or row.get('definition_status') == 'source_excerpt':
                    lines.append('       Definitionsstatus: ' + str(row.get('definition_status')))
        lines.append('  Entscheidung offen: Detailbezug / keine passende Klasse / weitere Belege.')
    if selection['remaining_after_page']:
        lines.append(f"Weitere {selection['remaining_after_page']} Suchanfragen: --offset verwenden.")
    return '\n'.join(lines) + '\n'


def make_search(data, args):
    """Explicit backend selection: never silently fall back when a model is missing."""
    classes = data.classes()
    if args.backend == 'lexical':
        return CandidateSearch(classes)
    from .classification_candidate_embeddings import Encoder, load_cache
    encoder = Encoder(args.model_dir, threads=args.threads, batch_size=args.batch_size)
    vectors = load_cache(args.cache_dir, classes, encoder)
    return CandidateSearch(classes, backend=args.backend, encoder=encoder, vectors=vectors)


def selected_queries(data, args):
    """IDs and explicit text input are the only selectors; no implicit full scan."""
    queries = []
    for identifier in sorted(set(args.fact + args.requirement)):
        queries.extend(data.queries(identifier))
    if args.text_file is not None:
        text = args.text_file.read_text(encoding='utf-8')
        queries.extend(data.text_queries(text, origin=args.text_file.as_posix()))
    if args.text is not None:
        queries.extend(data.text_queries(args.text, origin='explicit_cli_text'))
    unique = {}
    for query in queries:
        identifier = query['query_id']
        if identifier in unique and unique[identifier] != query:
            raise ValueError('Mehrdeutige Suchanfragen-ID: ' + identifier)
        unique[identifier] = query
    return [unique[key] for key in sorted(unique)]


def argument_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument('--root', type=Path, default=ROOT, help='Kanonischer Projektstand')
    common.add_argument('--model-dir', type=Path, help='Standard: ROOT/var/classification-candidates/model')
    common.add_argument('--cache-dir', type=Path, help='Standard: ROOT/var/classification-candidates/cache')
    common.add_argument('--threads', type=int, default=2)
    common.add_argument('--batch-size', type=int, default=8)
    model = commands.add_parser('prepare-model', parents=[common],
                                help='Explizite Vorbereitung der gepinnten Modelldateien')
    model.add_argument('--download', action='store_true',
                       help='Öffentliche Modelldateien herunterladen; einzige Netzwerkoperation')
    commands.add_parser('prepare-index', parents=[common],
                        help='Alle Klassen lokal einbetten und Cache mit Fingerabdrücken schreiben')
    search = commands.add_parser('search', parents=[common], help='Lokale Kandidatensuche')
    search.add_argument('--fact', action='append', default=[], metavar='ID',
                        help='Fakt-ID oder AUFLAGEN-ID/FAKT-ID, wiederholbar')
    search.add_argument('--requirement', action='append', default=[], metavar='ID',
                        help='Auflagen-ID; sucht je Fakt, sonst je Textfenster, wiederholbar')
    search.add_argument('--text-file', type=Path, help='Unstrukturierter Originaltext, UTF-8')
    search.add_argument('--text', help='Expliziter unstrukturierter Text')
    search.add_argument('--system', action='append', choices=SYSTEMS, default=[],
                        help='Wiederholbar; Standard jrc und capri')
    search.add_argument('--top-k', type=int, default=DEFAULT_TOP_K)
    search.add_argument('--limit', type=int, default=10, help='Suchpakete pro Seite, 1–200')
    search.add_argument('--offset', type=int, default=0)
    search.add_argument('--backend', choices=('embedding', 'lexical', 'hybrid'), default='lexical')
    search.add_argument('--min-score', type=float,
                        help='Optionaler technischer Cutoff; kein geprüfter fachlicher Schwellwert')
    search.add_argument('--pdf-context', action='store_true',
                        help='Zusätzlich lokale Original-PDF-Zeilen lesen (optional PyMuPDF)')
    search.add_argument('--format', choices=('json', 'text'), default='json')
    return parser


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')
    parser = argument_parser()
    args = parser.parse_args(argv)
    args.model_dir = args.model_dir or args.root / 'var/classification-candidates/model'
    args.cache_dir = args.cache_dir or args.root / 'var/classification-candidates/cache'
    if not 1 <= args.threads <= 32 or not 1 <= args.batch_size <= 64:
        parser.error('--threads: 1–32; --batch-size: 1–64')
    if args.command == 'search':
        if not (args.fact or args.requirement or args.text_file or args.text is not None):
            parser.error('Gezielt --fact, --requirement, --text oder --text-file angeben')
        if not 1 <= args.limit <= 200 or args.offset < 0:
            parser.error('--limit: 1–200; --offset: mindestens 0')
        if not 1 <= args.top_k <= 50 or (args.min_score is not None and not math.isfinite(args.min_score)):
            parser.error('--top-k: 1–50; --min-score muss endlich sein')
    try:
        if args.command == 'prepare-model':
            from .classification_candidate_embeddings import prepare_model
            result = prepare_model(args.model_dir, online_download=args.download)
            print(json.dumps({'status': 'model_prepared', 'model': result}, ensure_ascii=False, indent=2))
            return 0
        from .classification_candidate_data import CandidateData
        data = CandidateData(args.root, pdf=getattr(args, 'pdf_context', False))
        if args.command == 'prepare-index':
            from .classification_candidate_embeddings import Encoder, write_cache
            encoder = Encoder(args.model_dir, threads=args.threads, batch_size=args.batch_size)
            classes = data.classes()
            write_cache(args.cache_dir, classes, encoder)
            print(json.dumps({'status': 'index_prepared', 'class_count': len(classes),
                              'definition_preparation': data.snapshot.get('definition_preparation', {}),
                              'model': encoder.metadata}, ensure_ascii=False, indent=2))
            return 0
        queries = selected_queries(data, args)
        page = queries[args.offset:args.offset + args.limit]
        search = make_search(data, args)
        packets = search.search(page, systems=args.system or DEFAULT_SYSTEMS,
                                top_k=args.top_k, min_score=args.min_score)
        report = {
            'schema_version': '1.0', 'tool': 'classification-candidates',
            'snapshot': data.snapshot, 'method': search.metadata, 'score_note': SCORE_NOTE,
            'selection': {
                'backend': args.backend, 'systems': sorted(set(args.system or DEFAULT_SYSTEMS)),
                'top_k': args.top_k, 'min_score': args.min_score,
                'limit': args.limit, 'offset': args.offset, 'total_queries': len(queries),
                'remaining_after_page': max(0, len(queries) - args.offset - len(page)),
                'pdf_context': args.pdf_context,
            },
            'queries': packets,
        }
        if args.format == 'json':
            print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
            print(overview(report), end='', file=sys.stderr)
        else:
            print(overview(report), end='')
    except (OSError, ValueError, UnicodeError, ImportError) as error:
        parser.exit(2, 'Kandidatensuche abgebrochen: ' + str(error) + '\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
