"""Persistent candidate review decisions, separate from canonical assertions.

Run python -B -m tools.candidate_review_queue --help. Explicit sync/decide
commands write only the selected SQLite store. Listing is read-only and checks
current canonical content; fingerprints are not a claim of semantic correctness.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
import sys

from .classification_candidate_data import CandidateData, fingerprint
from .classification_candidates import DEFAULT_SYSTEMS, ROOT, SYSTEMS, make_search

STATES = ('open', 'stale', 'supported_missing', 'rejected', 'unclear',
          'recorded', 'unavailable')
PENDING = ('open', 'stale', 'supported_missing', 'unclear', 'unavailable')
DECISIONS = ('supported', 'rejected', 'unclear')
VERSION = 1


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def now():
    return datetime.now(timezone.utc).isoformat()


def pair_id(query_id, scheme, class_id):
    return fingerprint([query_id, scheme, class_id])


def review_material(query, candidate):
    """Bind a decision to source context and the complete candidate definition.

    Retrieval rank/model changes alone do not invalidate a semantic decision.
    Existing assertions are deliberately excluded: adding a canonical assertion
    must change the live recorded state, not destroy the supporting decision.
    Machine-local PDF paths and optional extraction are also excluded.
    """
    context = query['context']
    sources = context.get('sources', {})
    return {
        'version': VERSION,
        'query_id': query['query_id'],
        'requirement_id': query['requirement_id'], 'fact_id': query.get('fact_id'),
        'context': {key: context[key] for key in (
            'requirement', 'selected_fact', 'measures', 'applicability',
            'fact_applicability', 'rule_positions', 'related_facts',
            'external_evidence_requirements',
        ) if key in context},
        'anchors': [row['annotation'] for row in sources.get('anchors', [])],
        'documents': [{key: value for key, value in document.items()
                       if key != 'availability'} for document in sources.get('documents', [])],
        'candidate': {key: value for key, value in candidate.items() if key not in (
            'rank', 'score', 'score_type', 'retrieval_origin', 'assignment_status',
        )},
    }


def review_fingerprint(query, candidate):
    return fingerprint(review_material(query, candidate))


def has_recorded_assignment(query, scheme, class_id):
    """Require an exact existing principal-fact link; preserve its review status.

    This means present in canonical data, not independently confirmed correct.
    Requirement-level suggestions are not equivalent to a fact assertion.
    """
    for item in query.get('existing_assignments', []):
        assertion = item.get('assertion', item)
        if (assertion.get('scheme') == scheme and assertion.get('class_id') == class_id
                and assertion.get('requirement_id') == query['requirement_id']
                and assertion.get('fact_id') == query.get('fact_id')
                and assertion.get('status') != 'rejected'
                and assertion.get('context', {}).get('applicability') != 'not_applicable'):
            return True
    return False


class CurrentContext:
    """Resolve each stored query once per invocation against the current input."""

    def __init__(self, data):
        self.data = data
        self.classes = {(row['scheme'], row['class_id']): row for row in data.classes()}
        self.queries = {}

    def query(self, row):
        identifier = row['requirement_id']
        if row['fact_id']:
            identifier += '/' + row['fact_id']
        if identifier not in self.queries:
            try:
                self.queries[identifier] = {
                    query['query_id']: query for query in self.data.queries(identifier)
                }
            except ValueError as error:
                # Missing/retired identities are expected after a split. Other
                # malformed data must fail, rather than look like an empty queue.
                if not str(error).startswith(('Unknown requirement/fact ID:',)) and 'superseded requirement' not in str(error):
                    raise
                self.queries[identifier] = {}
        return self.queries[identifier].get(row['query_id'])

    def inspect(self, row, decision):
        query = self.query(row)
        candidate = self.classes.get((row['scheme'], row['class_id']))
        current = review_fingerprint(query, candidate) if query and candidate else None
        recorded = bool(query and candidate and has_recorded_assignment(
            query, row['scheme'], row['class_id']))
        if current is None:
            state = 'unavailable'
        elif decision and decision['review_fingerprint'] != current:
            state = 'stale'
        elif recorded:
            state = 'recorded'
        elif not decision:
            state = 'open'
        else:
            state = {'supported': 'supported_missing', 'rejected': 'rejected',
                     'unclear': 'unclear'}[decision['verdict']]
        return {
            'pair_id': row['pair_id'], 'query_id': row['query_id'],
            'requirement_id': row['requirement_id'], 'fact_id': row['fact_id'],
            'scheme': row['scheme'], 'class_id': row['class_id'], 'state': state,
            'current_review_fingerprint': current,
            'search_changed_since_sync': bool(query and fingerprint(query['search_text'])
                                              != row['search_fingerprint']),
            'context_changed_since_sync': current != row['review_fingerprint'],
            'recorded_in_canonical_data': recorded,
            'decision': dict(decision) if decision else None,
            'last_retrieval': json.loads(row['retrieval_json']),
            'requirement_text': query['context']['requirement']['text'] if query else None,
            'candidate': candidate,
            'review_context': review_material(query, candidate) if query and candidate else None,
            'note': 'Recorded means an existing assertion, not a validated or human-approved classification.',
        }


def validate_store_path(root, store):
    root, store = Path(root).resolve(), Path(store).resolve()
    if store.is_relative_to(root) and not store.is_relative_to(root / 'var'):
        raise ValueError('A store inside the project must be under var/; canonical files are protected.')
    return store


@contextmanager
def open_store(path, *, write=False):
    path = Path(path).resolve()
    if write:
        path.parent.mkdir(parents=True, exist_ok=True)
    elif not path.is_file():
        raise ValueError('Review store does not exist; run sync first.')
    uri = path.as_uri() + ('?mode=rwc' if write else '?mode=ro')
    connection = sqlite3.connect(uri, uri=True, timeout=30)
    connection.row_factory = sqlite3.Row
    try:
        version = connection.execute('PRAGMA user_version').fetchone()[0]
        if version == 0 and write:
            if connection.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall():
                raise ValueError('Refusing to initialise an unrelated SQLite database.')
            connection.executescript('''
                CREATE TABLE entries (
                    pair_id TEXT PRIMARY KEY, query_id TEXT NOT NULL,
                    requirement_id TEXT NOT NULL, fact_id TEXT,
                    scheme TEXT NOT NULL, class_id TEXT NOT NULL,
                    search_fingerprint TEXT NOT NULL, review_fingerprint TEXT NOT NULL,
                    retrieval_json TEXT NOT NULL, last_seen TEXT NOT NULL,
                    UNIQUE(query_id, scheme, class_id)
                );
                CREATE TABLE decisions (
                    id INTEGER PRIMARY KEY, pair_id TEXT NOT NULL REFERENCES entries(pair_id),
                    review_fingerprint TEXT NOT NULL, verdict TEXT NOT NULL,
                    reason TEXT NOT NULL, evidence_json TEXT NOT NULL,
                    reviewer TEXT NOT NULL, reviewer_kind TEXT NOT NULL, created_at TEXT NOT NULL,
                    review_context_json TEXT NOT NULL
                );
                CREATE INDEX decisions_pair ON decisions(pair_id, id);
                CREATE TABLE searches (
                    id INTEGER PRIMARY KEY, created_at TEXT NOT NULL, details_json TEXT NOT NULL
                );
                PRAGMA user_version = 1;
            ''')
        elif version != VERSION:
            raise ValueError('Unsupported review store version; no automatic migration performed.')
        connection.execute('PRAGMA foreign_keys=ON')
        yield connection
        if write:
            connection.commit()
    except BaseException:
        connection.rollback()
        raise
    finally:
        connection.close()


def latest_decision(connection, identifier):
    return connection.execute(
        'SELECT * FROM decisions WHERE pair_id=? ORDER BY id DESC LIMIT 1', (identifier,),
    ).fetchone()


def sync_pairs(connection, packets, method, coverage=None):
    """Upsert only observed candidates; never remove a previous decision/pair."""
    count = 0
    for query in packets:
        if not query.get('requirement_id'):
            raise ValueError('Persistent review requires a canonical requirement/fact identity.')
        for group in query['systems']:
            for candidate in group['candidates']:
                scheme, cid = candidate['scheme'], candidate['class_id']
                identifier = pair_id(query['query_id'], scheme, cid)
                retrieval = {
                    'method': method, 'rank': candidate['rank'], 'score': candidate['score'],
                    'origin': candidate['retrieval_origin'],
                }
                connection.execute('''
                    INSERT INTO entries VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(pair_id) DO UPDATE SET
                        search_fingerprint=excluded.search_fingerprint,
                        review_fingerprint=excluded.review_fingerprint,
                        retrieval_json=excluded.retrieval_json, last_seen=excluded.last_seen
                ''', (identifier, query['query_id'], query['requirement_id'], query.get('fact_id'),
                      scheme, cid, fingerprint(query['search_text']),
                      review_fingerprint(query, candidate), encoded(retrieval), now()))
                count += 1
    if coverage is not None:
        connection.execute('INSERT INTO searches(created_at, details_json) VALUES (?, ?)',
                           (now(), encoded(coverage)))
    return count


def list_pairs(connection, current, states=PENDING):
    rows = []
    for row in connection.execute('SELECT * FROM entries ORDER BY query_id, scheme, class_id'):
        item = current.inspect(row, latest_decision(connection, row['pair_id']))
        if item['state'] in states:
            rows.append(item)
    return rows


def decide(connection, current, identifier, expected, verdict, reason, evidence, reviewer, kind):
    if verdict not in DECISIONS or not reason.strip() or not reviewer.strip() or kind not in ('human', 'llm'):
        raise ValueError('A decision needs a verdict, reason, reviewer and explicit human/llm provenance.')
    if verdict != 'unclear' and not any(item.strip() for item in evidence):
        raise ValueError('Supported/rejected decisions need evidence references, not just a score.')
    # Serialize decisions against other writers; reject stale UI/LLM work.
    connection.execute('BEGIN IMMEDIATE')
    row = connection.execute('SELECT * FROM entries WHERE pair_id=?', (identifier,)).fetchone()
    if row is None:
        raise ValueError('Unknown pair ID.')
    state = current.inspect(row, latest_decision(connection, identifier))
    if not state['current_review_fingerprint'] or state['current_review_fingerprint'] != expected:
        raise ValueError('Review context changed or disappeared; list the pair again before deciding.')
    connection.execute('''INSERT INTO decisions
        (pair_id, review_fingerprint, verdict, reason, evidence_json, reviewer, reviewer_kind,
         created_at, review_context_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
        (identifier, expected, verdict, reason.strip(), encoded(evidence), reviewer.strip(), kind, now(),
         encoded(review_material(current.query(row), current.classes[(row['scheme'], row['class_id'])]))))
    return state


def parser():
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument('--root', type=Path, default=ROOT)
    result.add_argument('--store', type=Path, help='Default: ROOT/var/classification-candidates/reviews.sqlite3')
    commands = result.add_subparsers(dest='command', required=True)
    sync = commands.add_parser('sync', help='Explicitly search and retain candidate pairs without deleting decisions')
    sync.add_argument('--fact', action='append', default=[])
    sync.add_argument('--requirement', action='append', default=[])
    sync.add_argument('--system', choices=SYSTEMS, action='append', default=[])
    sync.add_argument('--top-k', type=int, default=10)
    sync.add_argument('--backend', choices=('lexical', 'embedding', 'hybrid'), default='lexical')
    sync.add_argument('--model-dir', type=Path)
    sync.add_argument('--cache-dir', type=Path)
    sync.add_argument('--threads', type=int, default=2)
    sync.add_argument('--batch-size', type=int, default=8)
    listing = commands.add_parser('list', help='Read-only live checklist; default: pending states')
    listing.add_argument('--status', choices=STATES, action='append', default=[])
    listing.add_argument('--all', action='store_true')
    listing.add_argument('--limit', type=int, default=10)
    listing.add_argument('--offset', type=int, default=0)
    listing.add_argument('--format', choices=('json', 'text'), default='json')
    decision = commands.add_parser('decide', help='Append a reasoned decision; never write a canonical assertion')
    decision.add_argument('--pair', required=True)
    decision.add_argument('--expected-fingerprint', required=True)
    decision.add_argument('--verdict', choices=DECISIONS, required=True)
    decision.add_argument('--reason', required=True)
    decision.add_argument('--evidence', action='append', default=[])
    decision.add_argument('--reviewer', required=True)
    decision.add_argument('--reviewer-kind', choices=('human', 'llm'), required=True)
    history = commands.add_parser('history', help='Read previous decisions and their original evidence snapshots')
    history.add_argument('--pair', required=True)
    return result


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')
    arguments = parser()
    args = arguments.parse_args(argv)
    try:
        store = validate_store_path(args.root, args.store or args.root / 'var/classification-candidates/reviews.sqlite3')
        if args.command == 'history':
            with open_store(store) as connection:
                if connection.execute('SELECT 1 FROM entries WHERE pair_id=?', (args.pair,)).fetchone() is None:
                    raise ValueError('Unknown pair ID.')
                events = []
                for record in connection.execute('SELECT * FROM decisions WHERE pair_id=? ORDER BY id', (args.pair,)):
                    event = dict(record)
                    event['evidence'] = json.loads(event.pop('evidence_json'))
                    event['review_context'] = json.loads(event.pop('review_context_json'))
                    events.append(event)
            print(json.dumps({'pair_id': args.pair, 'decisions': events}, ensure_ascii=False, indent=2))
            return 0
        data = CandidateData(args.root)
        if args.command == 'sync':
            if not args.fact and not args.requirement:
                raise ValueError('Select at least one --fact or --requirement; no implicit full scan.')
            queries = {}
            for identifier in sorted(set(args.fact + args.requirement)):
                for query in data.queries(identifier):
                    queries[query['query_id']] = query
            args.model_dir = args.model_dir or args.root / 'var/classification-candidates/model'
            args.cache_dir = args.cache_dir or args.root / 'var/classification-candidates/cache'
            if not 1 <= args.threads <= 32 or not 1 <= args.batch_size <= 64:
                raise ValueError('threads: 1-32; batch-size: 1-64')
            search = make_search(data, args)
            packets = search.search(list(queries.values()), systems=args.system or DEFAULT_SYSTEMS, top_k=args.top_k)
            with open_store(store, write=True) as connection:
                count = sync_pairs(connection, packets, search.metadata, {
                    'snapshot': data.snapshot, 'method': search.metadata,
                    'class_corpus_fingerprint': fingerprint(search.classes),
                    'query_fingerprints': {key: fingerprint(query['search_text'])
                                           for key, query in queries.items()},
                    'systems': sorted(set(args.system or DEFAULT_SYSTEMS)),
                    'top_k': args.top_k, 'returned_pairs': sum(
                        len(group['candidates']) for packet in packets for group in packet['systems']),
                })
            output = {'observed_pairs': count, 'queries': len(queries),
                      'note': 'Previous pairs/decisions retained. Candidate coverage is not classification completeness.'}
        else:
            if not store.is_file():
                raise ValueError('Review store does not exist; run sync first.')
            current = CurrentContext(data)
            with open_store(store, write=args.command == 'decide') as connection:
                if args.command == 'decide':
                    decide(connection, current, args.pair, args.expected_fingerprint, args.verdict,
                           args.reason, args.evidence, args.reviewer, args.reviewer_kind)
                    output = {'status': 'decision_appended', 'pair_id': args.pair,
                              'canonical_data_changed': False}
                else:
                    if not 1 <= args.limit <= 200 or args.offset < 0:
                        raise ValueError('limit: 1-200; offset must be non-negative')
                    rows = list_pairs(connection, current, STATES if args.all else args.status or PENDING)
                    output = {'matching_pairs': len(rows), 'offset': args.offset,
                              'pairs': rows[args.offset:args.offset + args.limit]}
        if args.command == 'list' and args.format == 'text':
            print(f"{output['matching_pairs']} matching review pairs; {len(output['pairs'])} shown.")
            for row in output['pairs']:
                print(f"\n{row['state']} {row['scheme']} {row['class_id']} | {row['query_id']}")
                print('Pair: ' + row['pair_id'])
                print('Fingerprint: ' + str(row['current_review_fingerprint']))
                print(row['requirement_text'] or '[Current identity unavailable]')
                if row['decision']:
                    print('Previous decision: ' + row['decision']['verdict'] + ': ' + row['decision']['reason'])
        else:
            print(json.dumps(output, ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, ValueError, sqlite3.Error) as error:
        arguments.exit(2, 'Candidate review failed: ' + str(error) + '\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
