"""JSONL exchange and resumable batch search for the local candidate queue."""
import argparse
import json
from itertools import islice
from pathlib import Path
import sys

from . import candidate_review_queue as queue
from .classification_candidate_data import CandidateData, fingerprint
from .classification_candidates import DEFAULT_SYSTEMS, SYSTEMS, make_search
from .validate_requirement_lifecycle import is_active


def write_jsonl(path, rows):
    """Create a new export; never overwrite an existing review file."""
    with Path(path).open('x', encoding='utf-8', newline='\n') as stream:
        for row in rows:
            stream.write(queue.encoded(row) + '\n')


def read_jsonl(path):
    with Path(path).open(encoding='utf-8-sig') as stream:
        for number, line in enumerate(stream, 1):
            if line.strip():
                row = json.loads(line)
                if not isinstance(row, dict):
                    raise ValueError(f'Line {number}: expected an object')
                yield row


def decision_token(decision):
    return fingerprint(dict(decision)) if decision else None


def review_rows(connection, current):
    for item in queue.list_pairs(connection, current):
        if item['current_review_fingerprint'] is None:
            continue
        yield {
            'format': 'candidate-review/1', 'pair_id': item['pair_id'],
            'fingerprint': item['current_review_fingerprint'],
            'previous_decision': decision_token(item['decision']),
            'requirement_text': item['requirement_text'],
            'review_context': item['review_context'], 'state': item['state'],
            'review': {'verdict': None, 'reason': '', 'evidence': [],
                       'reviewer': '', 'reviewer_kind': 'llm'},
        }


def import_reviews(connection, current, rows):
    """Validate a whole packet before appending any decisions, atomically."""
    pending, seen = [], set()
    connection.execute('BEGIN IMMEDIATE')
    for item in rows:
        if item.get('format') != 'candidate-review/1':
            raise ValueError('Unsupported review packet format')
        review = item['review']
        if review.get('verdict') is None:
            continue
        identifier = item['pair_id']
        if identifier in seen:
            raise ValueError('Duplicate pair in review packet')
        seen.add(identifier)
        entry = connection.execute('SELECT * FROM entries WHERE pair_id=?', (identifier,)).fetchone()
        if entry is None:
            raise ValueError('Unknown pair; sync candidates before importing reviews')
        previous = queue.latest_decision(connection, identifier)
        state = current.inspect(entry, previous)
        if (state['current_review_fingerprint'] != item['fingerprint']
                or fingerprint(item['review_context']) != item['fingerprint']
                or item['requirement_text'] != state['requirement_text']):
            raise ValueError('Changed review context; export a fresh packet')
        values = (identifier, item['fingerprint'], review['verdict'], review['reason'].strip(),
                  queue.encoded(review['evidence']), review['reviewer'].strip(), review['reviewer_kind'])
        if (review['verdict'] not in queue.DECISIONS or not values[3] or not values[5]
                or review['reviewer_kind'] not in ('human', 'llm')
                or not isinstance(review['evidence'], list)
                or not all(isinstance(value, str) for value in review['evidence'])
                or (review['verdict'] != 'unclear' and not any(value.strip() for value in review['evidence']))):
            raise ValueError('Invalid decision: verdict, reason, evidence and reviewer required')
        if previous and tuple(previous[key] for key in (
                'pair_id', 'review_fingerprint', 'verdict', 'reason', 'evidence_json',
                'reviewer', 'reviewer_kind')) == values:
            continue  # Retrying the same completed import is harmless.
        if decision_token(previous) != item['previous_decision']:
            raise ValueError('A newer decision exists; export a fresh packet')
        pending.append((*values, queue.now(), queue.encoded(state['review_context'])))
    connection.executemany('''INSERT INTO decisions
        (pair_id, review_fingerprint, verdict, reason, evidence_json, reviewer,
         reviewer_kind, created_at, review_context_json) VALUES (?,?,?,?,?,?,?,?,?)''', pending)
    return len(pending)


def archive_rows(connection):
    """All historical decisions, with enough identity to restore a fresh store."""
    for entry in connection.execute('SELECT * FROM entries ORDER BY query_id, scheme, class_id'):
        for decision in connection.execute('SELECT * FROM decisions WHERE pair_id=? ORDER BY id', (entry['pair_id'],)):
            event = dict(decision)
            event.pop('id')
            yield {'format': 'candidate-decision-archive/1', 'entry': dict(entry),
                   'event': event, 'event_hash': fingerprint(event)}


def restore_archive(connection, rows):
    count = 0
    connection.execute('BEGIN IMMEDIATE')
    existing_events = set()
    for record in connection.execute('SELECT * FROM decisions'):
        event = dict(record)
        event.pop('id')
        existing_events.add(fingerprint(event))
    # Restoring older history into a live store could make old events look newer.
    # A nonempty decision store therefore permits only exact replay.
    for item in rows:
        entry, event = item['entry'], item['event']
        if (item.get('format') != 'candidate-decision-archive/1'
                or fingerprint(event) != item['event_hash']
                or entry['pair_id'] != queue.pair_id(entry['query_id'], entry['scheme'], entry['class_id'])
                or event['pair_id'] != entry['pair_id']
                or fingerprint(json.loads(event['review_context_json'])) != event['review_fingerprint']):
            raise ValueError('Invalid decision archive')
        if existing_events and item['event_hash'] not in existing_events:
            raise ValueError('Restore new history only into a store without decisions; use import for reviews')
        connection.execute('INSERT OR IGNORE INTO entries VALUES (?,?,?,?,?,?,?,?,?,?)',
                           tuple(entry[key] for key in ('pair_id', 'query_id', 'requirement_id', 'fact_id',
                           'scheme', 'class_id', 'search_fingerprint', 'review_fingerprint', 'retrieval_json', 'last_seen')))
        existing = connection.execute('SELECT * FROM decisions WHERE pair_id=?', (event['pair_id'],))
        if any({key: row[key] for key in event} == event for row in existing):
            continue
        keys = ('pair_id', 'review_fingerprint', 'verdict', 'reason', 'evidence_json',
                'reviewer', 'reviewer_kind', 'created_at', 'review_context_json')
        connection.execute('INSERT INTO decisions (' + ','.join(keys) + ') VALUES (?,?,?,?,?,?,?,?,?)',
                           tuple(event[key] for key in keys))
        count += 1
    return count


def batch(connection, data, search, systems, top_k):
    """Commit one query at a time; searches double as durable completion markers."""
    completed = set()
    for row in connection.execute('SELECT details_json FROM searches'):
        details = json.loads(row[0])
        if 'batch_key' in details:
            completed.add(details['batch_key'])
    configuration = {'method': search.metadata, 'classes': fingerprint(search.classes),
                     'systems': sorted(set(systems)), 'top_k': top_k}
    searched = skipped = 0
    for requirement in data.data['requirements']:
        if not is_active(requirement):
            continue
        for query in data.queries(requirement['id']):
            # Include full evidence context: changed evidence also refreshes retrieval.
            key = fingerprint({'configuration': configuration, 'query': query})
            if key in completed:
                skipped += 1
                continue
            packets = search.search([query], systems=systems, top_k=top_k)
            queue.sync_pairs(connection, packets, search.metadata,
                             {'batch_key': key, 'query_id': query['query_id'], **configuration})
            connection.commit()
            completed.add(key)
            searched += 1
            print(f'Searched {searched}; unchanged {skipped}; {query["query_id"]}', file=sys.stderr, flush=True)
    return {'searched': searched, 'unchanged': skipped}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=queue.ROOT)
    parser.add_argument('--store', type=Path)
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ('export', 'import', 'archive', 'restore'):
        command = commands.add_parser(name)
        command.add_argument('--file', type=Path, required=True)
        if name == 'export':
            command.add_argument('--offset', type=int, default=0)
            command.add_argument('--limit', type=int, default=100)
    command = commands.add_parser('batch')
    command.add_argument('--system', choices=SYSTEMS, action='append', default=[])
    command.add_argument('--top-k', type=int, default=20)
    command.add_argument('--backend', choices=('lexical', 'embedding', 'hybrid'), default='lexical')
    command.add_argument('--model-dir', type=Path)
    command.add_argument('--cache-dir', type=Path)
    command.add_argument('--threads', type=int, default=2)
    command.add_argument('--batch-size', type=int, default=8)
    args = parser.parse_args(argv)
    try:
        store = queue.validate_store_path(args.root, args.store or args.root / 'var/classification-candidates/reviews.sqlite3')
        with queue.open_store(store, write=args.command in ('import', 'restore', 'batch')) as connection:
            if args.command == 'archive':
                write_jsonl(args.file, archive_rows(connection))
            elif args.command == 'restore':
                print(json.dumps({'restored': restore_archive(connection, read_jsonl(args.file))}))
            else:
                data = CandidateData(args.root)
                if args.command == 'batch':
                    if not 1 <= args.top_k <= 50 or not 1 <= args.threads <= 32 or not 1 <= args.batch_size <= 64:
                        raise ValueError('top-k: 1-50; threads: 1-32; batch-size: 1-64')
                    args.model_dir = args.model_dir or args.root / 'var/classification-candidates/model'
                    args.cache_dir = args.cache_dir or args.root / 'var/classification-candidates/cache'
                    print(json.dumps(batch(connection, data, make_search(data, args), args.system or DEFAULT_SYSTEMS, args.top_k)))
                elif args.command == 'export':
                    if args.offset < 0 or args.limit < 1:
                        raise ValueError('offset must be nonnegative; limit must be positive')
                    write_jsonl(args.file, islice(review_rows(connection, queue.CurrentContext(data)),
                                                 args.offset, args.offset + args.limit))
                else:
                    print(json.dumps({'imported': import_reviews(connection, queue.CurrentContext(data), read_jsonl(args.file))}))
    except (OSError, ValueError, KeyError, TypeError, queue.sqlite3.Error) as error:
        parser.exit(2, 'Candidate exchange failed: ' + str(error) + '\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
