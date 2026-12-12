import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from tools.update_changelog import export, read_history


class ChangelogExportTests(unittest.TestCase):
    def test_exact_history_tags_and_reproducible_export(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def git(*args):
                return subprocess.check_output(['git', *args], cwd=root).decode().strip()

            git('init', '-q')
            git('config', 'user.name', 'Test')
            git('config', 'user.email', 'test@example.invalid')
            git('commit', '--allow-empty', '-m', 'feat: first', '-m', 'Original body.')
            first = git('rev-parse', 'HEAD')
            git('tag', 'app/v0.1.0')
            git('tag', '-a', 'data/hh/0.1.0', '-m', 'Hamburg')
            git('commit', '--allow-empty', '-m', 'docs: second')
            head = git('rev-parse', 'HEAD')
            snapshot, commits = read_history(root)
            self.assertEqual(snapshot, {'head': head, 'commit_count': 2, 'tag_count': 2})
            self.assertEqual([row['hash'] for row in commits], [head, first])
            self.assertEqual(commits[1]['body'], 'Original body.')
            self.assertEqual(commits[1]['tags'], ['app/v0.1.0', 'data/hh/0.1.0'])
            self.assertEqual(commits[0]['tags'], [])
            (root / 'data').mkdir()
            legacy = {'current_version': '0.10', 'entries': [{'version': '0.10'}]}
            (root / 'data/changelog.json').write_text(json.dumps(legacy))
            self.assertEqual(len(export(root)), 2)
            self.assertEqual(export(root, check=True), [])
            result = json.loads((root / 'data/changelog.json').read_text(encoding='utf-8'))
            self.assertEqual(result['entries'], legacy['entries'])
            git('tag', 'data/hh/0.1.1')
            self.assertEqual(len(export(root, check=True)), 2)
            self.assertEqual(git('rev-parse', 'HEAD'), head)


if __name__ == '__main__':
    unittest.main()
