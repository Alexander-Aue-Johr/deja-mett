from pathlib import Path
import unittest
from start import normalize_public_url
ROOT=Path(__file__).resolve().parents[1]

class CompatibilityTests(unittest.TestCase):
    def test_public_url_keeps_prefix(self):
        self.assertEqual(normalize_public_url('https://example.org/deja-mett'),'https://example.org/deja-mett/')
        self.assertEqual(normalize_public_url('https://example.org/'),'https://example.org/')
    def test_public_url_rejects_unsafe_parts(self):
        for url in ['https://u:p@example.org/','https://example.org/a?b=2','https://example.org/#x','https://example.org/../a','https://example.org/%2e%2e/a','javascript:hi','https://example.org:abc/','https://example.org/a\\b','https://example.org/a\nb','https://example.org//other']:
            with self.subTest(url=url),self.assertRaises(ValueError):normalize_public_url(url)


if __name__=='__main__':unittest.main()
