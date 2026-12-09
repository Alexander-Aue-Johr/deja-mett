import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import publish_site as site


class PublishSiteTests(unittest.TestCase):
    def test_rejects_paths_and_shell_input(self):
        for value in ('../0.109', '0.109/x', '0.109;id', '0.0', '0.xx', '0.109\n'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                site.validate_version(value)
        self.assertEqual(site.validate_version('0.109'), '0.109')

    def test_upload_rejects_corrupted_archive_before_ssh(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            out = root/'var/publish-0.109'
            out.mkdir(parents=True)
            (out/'site.tar.gz').write_bytes(b'changed archive')
            (out/'package.json').write_text(json.dumps({'version':'0.109','commit':'abc','sha256':'wrong'}))
            with patch.object(site, 'ROOT', root), patch.object(site, 'git', return_value='abc'), patch.object(site.subprocess, 'Popen') as ssh:
                with self.assertRaisesRegex(RuntimeError, 'stale or corrupted'):
                    site.upload('0.109')
                ssh.assert_not_called()

    def test_upload_rejects_changed_head_before_ssh(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            out = root/'var/publish-0.109'
            out.mkdir(parents=True)
            (out/'site.tar.gz').write_bytes(b'archive')
            (out/'package.json').write_text(json.dumps({'version':'0.109','commit':'old','sha256':site.digest(out/'site.tar.gz')}))
            with patch.object(site, 'ROOT', root), patch.object(site, 'git', return_value='new'), patch.object(site.subprocess, 'Popen') as ssh:
                with self.assertRaisesRegex(RuntimeError, 'stale or corrupted'):
                    site.upload('0.109')
                ssh.assert_not_called()


if __name__ == '__main__':
    unittest.main()
