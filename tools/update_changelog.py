"""Export the committed Git history and its direct tags for the static dashboard."""

import argparse
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]


def git(root, *args):
    return subprocess.check_output(['git', *args], cwd=root).decode('utf-8')


def read_history(root):
    """Keep topological commit order; dates need not increase monotonically."""
    tag_targets = {}
    tag_rows = git(root, 'for-each-ref',
                   '--format=%(refname:strip=2)%09%(objecttype)%09%(objectname)%09%(*objecttype)%09%(*objectname)',
                   'refs/tags')
    for row in tag_rows.splitlines():
        name, kind, target, peeled_kind, peeled_target = row.split('\t')
        if kind == 'tag':
            kind, target = peeled_kind, peeled_target
        if kind == 'commit':
            tag_targets.setdefault(target, []).append(name)

    fields = '%H%x00%P%x00%aI%x00%cI%x00%s%x00%b%x1e'
    output = git(root, 'log', '--reverse', '--topo-order', '--format=' + fields, 'HEAD')
    commits = []
    for record in output.split('\x1e'):
        if not record.strip():
            continue
        commit, parents, authored, committed, subject, body = record.lstrip('\n').split('\x00', 5)
        commits.append({
            'hash': commit,
            'sequence': len(commits) + 1,
            'parents': parents.split(),
            'authored_at': authored,
            'committed_at': committed,
            'subject': subject,
            'body': body.rstrip('\n'),
            'tags': sorted(tag_targets.get(commit, [])),
        })
    commits.reverse()
    return {
        'head': commits[0]['hash'],
        'commit_count': len(commits),
        'tag_count': sum(len(row['tags']) for row in commits),
    }, commits


def markdown(history):
    snapshot = history['git_history']
    lines = [
        '# Changelog', '',
        'Diese Datei wird aus Git erzeugt. Jeder Eintrag entspricht genau einem Commit; '
        'Betreff, Beschreibung und direkte Tags werden unverändert übernommen.', '',
        f"Stand: `{snapshot['head']}` · {snapshot['commit_count']} Commits · "
        f"{snapshot['tag_count']} direkte Tags.", '',
        'App-Tags versionieren Funktionen; `data/<land>/…` versioniert die jeweilige '
        'Datenreihe. Die Nummern beschreiben Bearbeitungsstände, keine Vollständigkeit. '
        'Commits ohne Tag gehören ebenfalls zur Historie.', '',
        'Aktualisieren: `python -B -m tools.update_changelog`',
        'Prüfen: `python -B -m tools.update_changelog --check`', '',
    ]
    for row in history['commits']:
        lines += [f"## {row['sequence']}. {row['subject']}", '',
                  f"`{row['hash'][:7]}` · {row['committed_at']}", '',
                  'Tags: ' + (', '.join('`' + tag + '`' for tag in row['tags']) or 'kein direkter Tag'), '']
        if row['body']:
            lines += [row['body'], '']
    return '\n'.join(lines).rstrip() + '\n'


def export(root, check=False):
    data_path = root / 'data/changelog.json'
    history = json.loads(data_path.read_text(encoding='utf-8'))
    snapshot, commits = read_history(root)
    # The old catalogue entries remain the version references of measure records.
    history['git_history'] = snapshot
    history['commits'] = commits
    outputs = {
        data_path: json.dumps(history, ensure_ascii=False, indent=2) + '\n',
        root / 'docs/CHANGELOG.md': markdown(history),
    }
    changed = [path for path, content in outputs.items()
               if not path.exists() or path.read_text(encoding='utf-8') != content]
    if check:
        return changed
    for path in changed:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(outputs[path], encoding='utf-8', newline='\n')
    return changed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Report drift without writing files')
    args = parser.parse_args()
    try:
        changed = export(ROOT, check=args.check)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(2, f'Changelog konnte nicht aus Git gelesen werden: {error}\n')
    if args.check and changed:
        parser.exit(1, 'Changelog weicht von Git ab. Ausführen: python -B -m tools.update_changelog\n')
    print('Changelog stimmt mit Git überein.' if args.check else
          f'Changelog aktualisiert: {len(changed)} Dateien.')


if __name__ == '__main__':
    main()
