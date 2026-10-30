"""Regression for the complete D.1 E recording duty in the 2025 original.

HALM 2, physical page 18, D.1.3.1 E.d requires the date, type and amount
of fertilisation to be documented. The exported PDF line already contained
the full sentence; the stored requirement and its quotation were truncated.
"""
import json
import os
from pathlib import Path
import unittest


ROOT = Path(os.environ.get('DEJAMETT_TEST_ROOT', Path(__file__).resolve().parents[1]))
RECORDING_SENTENCE = (
    'd. In der Schlagkartei nach Zf. D.1.3.2 g ist die Düngung nach Zeitpunkt, '
    'Art und Menge zu dokumentieren.'
)


class HessenHalm2D1SourceReviewTests(unittest.TestCase):
    def test_e_recording_duty_is_complete_at_each_evidence_level(self):
        requirements = json.loads((ROOT / 'data/requirements.json').read_text(encoding='utf-8'))
        annotations = json.loads((ROOT / 'data/annotations.json').read_text(encoding='utf-8'))
        requirement = next(row for row in requirements
                           if row['id'] == 'req-he-d-1-e-fertiliser-2026')
        fact = next(row for row in requirement['structured']['facts']
                    if row['id'] == 'fact-he-d-1-e-fertiliser-fertiliser-record-2026')
        annotation = next(row for row in annotations
                          if row['id'] == 'a-he-2026-27115dd56f621881')

        for level, text in [('requirement', requirement['text']),
                            ('fact evidence', fact['evidence']['quote']),
                            ('source annotation', annotation['quote'])]:
            with self.subTest(level=level):
                self.assertIn(RECORDING_SENTENCE, text)

        span = fact['evidence']['source_span']
        self.assertEqual(requirement['text'][span['start']:span['end']], fact['evidence']['quote'])
        self.assertEqual((fact['operator'], fact['modality']), ('required', 'obligation'))
        self.assertEqual((annotation['doc'], annotation['page']),
                         ('doc-supp-he-halm2-richtlinie-2025', 18))
        self.assertTrue(any(run['text'] == RECORDING_SENTENCE for run in annotation['text_runs']))


if __name__ == '__main__':
    unittest.main()
