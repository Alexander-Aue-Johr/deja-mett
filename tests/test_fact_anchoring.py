"""Authoring precise evidence must preserve references and never persist indexes."""
import json
from pathlib import Path
import tempfile
import unittest

from tools.anchor_semantic_facts import ORIGIN, make_anchors


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False), encoding='utf-8')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


class FactAnchoringTests(unittest.TestCase):
    def prepare(self, root):
        (root / 'docs').mkdir()
        text = 'Mindestfläche 10 ha.'
        start = text.index('10')
        write(root / 'data/requirements.json', [
            {'id': 'r', 'text': text, 'source_refs': ['paragraph'],
             'structured': {'facts': [{'id': 'fact', 'subject': {'label': 'Fläche'},
                                      'evidence': {'source_refs': ['paragraph'],
                                                   'source_span': {'start': start, 'end': start + 2},
                                                   'quote': '10'}}]}}])
        write(root / 'data/annotations.json', [
            {'id': 'paragraph', 'doc': 'd', 'page': 1, 'boxes': [[0, 0, 100, 10]],
             'quote': text, 'text_runs': [{'text': text, 'box': [0, 0, 100, 10]}],
             'owners': [{'measure_id': 'legacy-cache', 'field_id': 'r'}]}])

    def test_generated_and_existing_anchors_are_written_without_owners(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.prepare(root)
            report = make_anchors(root, apply=True)
            self.assertEqual(report['new_annotations'], 1)
            annotations = read(root / 'data/annotations.json')
            self.assertTrue(all('owners' not in annotation for annotation in annotations))
            fact = read(root / 'data/requirements.json')[0]['structured']['facts'][0]
            self.assertTrue(fact['evidence']['source_refs'][0].startswith('fact-a-'))
            self.assertEqual(next(a for a in annotations if a['id'] == fact['evidence']['source_refs'][0])['origin'], ORIGIN)

    def test_other_current_table_keeps_its_precise_anchor_across_reanchoring(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.prepare(root)
            make_anchors(root, apply=True)
            first = read(root / 'data/annotations.json')
            aid = next(a['id'] for a in first if a.get('origin') == ORIGIN)
            write(root / 'data/classification_assertions.json', {'assertions': [{'source_refs': [aid]}]})
            report = make_anchors(root, apply=True)
            self.assertEqual(report['new_annotations'], 0)
            self.assertEqual(first, read(root / 'data/annotations.json'))
            self.assertEqual([aid], read(root / 'data/classification_assertions.json')['assertions'][0]['source_refs'])


if __name__ == '__main__':
    unittest.main()
