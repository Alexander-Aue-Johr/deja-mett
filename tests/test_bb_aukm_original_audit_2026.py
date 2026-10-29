"""Regressions for independent original-source corrections, 29 October 2026."""

import hashlib
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class BrandenburgOriginalAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def read(name):
            return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))

        cls.requirements = {r['id']: r for r in read('requirements.json')}
        cls.annotations = {a['id']: a for a in read('annotations.json')}
        cls.issues = {i['id']: i for i in read('classification_review.json')['open_contexts']}

    def test_foundation_quote_includes_original_last_line_and_real_rectangle(self):
        requirement = self.requirements['req-bb-3110-compatible-foundations-2026']
        annotation = self.annotations['a-bb-2026-a70ce1b3cc888f4c21']
        restored = 'ser Richtlinie) oder zur „Einführung und Beibehaltung ökologischer Anbauverfahren auf Dauergrünland“ (nach'
        self.assertIn(restored, requirement['text'])
        self.assertIn(restored, annotation['quote'])
        self.assertEqual(annotation['page'], 9)
        run = next(run for run in annotation['text_runs'] if run['text'] == restored)
        self.assertEqual(run['box'], [70.94400024414062, 739.882568359375, 527.037109375, 752.534423828125])
        self.assertIn(run['box'], annotation['boxes'])
        self.assertEqual(requirement['review']['input_sha256'], hashlib.sha256(requirement['text'].encode()).hexdigest())
        for item in requirement['structured']['facts'] + requirement['structured']['rules']:
            evidence = item['evidence']
            span = evidence['source_span']
            self.assertEqual(evidence['quote'], requirement['text'][span['start']:span['end']])

    def test_pause_authority_consent_and_notification_are_separate_branches(self):
        requirement = self.requirements['req-bb-3110-use-pause-exception-2026']
        prefix = 'fact-bb-3110-use-pause-exception-2026-'
        facts = {f['id'].removeprefix(prefix): f for f in requirement['structured']['facts']}
        rules = requirement['structured']['rules']
        branches = {rule['condition']['fact_id']: rule['then']['fact_id'] for rule in rules}
        # A species-protection reason gives the authority a power. It is not
        # the actual consent to shorten the pause or a completed deviation.
        self.assertEqual(branches[prefix + 'pause-authority-condition'], prefix + 'pause-adaptation')
        self.assertEqual(branches[prefix + 'pause-consent-condition'], prefix + 'pause-shortening')
        self.assertEqual(branches[prefix + 'deviation-condition'], prefix + 'deviation-notification')
        self.assertEqual(len(branches), 3)
        self.assertEqual(facts['pause-adaptation']['actor'], 'zuständige Naturschutzbehörde')
        self.assertEqual(facts['pause-adaptation']['modality'], 'permission')
        self.assertIn('hat der Verkürzung zugestimmt', facts['pause-consent-condition']['value'])
        self.assertNotIn('verkürzen', facts['pause-adaptation']['subject']['label'].casefold())
        self.assertEqual(facts['deviation-notification']['operator'], 'required')
        self.assertEqual(facts['deviation-notification']['actor'], 'zuständige Naturschutzbehörde')
        self.assertIn('tatsächlich festgelegt', facts['deviation-condition']['value'])
        self.assertNotEqual(branches[prefix + 'pause-authority-condition'], prefix + 'pause-shortening')

    def test_plot_records_require_all_six_documentation_fields(self):
        requirement = self.requirements['req-bb-all-plot-records-2026']
        fact = next(f for f in requirement['structured']['facts'] if f['id'].endswith('-record-fields'))
        self.assertEqual((fact['kind'], fact['operator'], fact['modality']), ('action', 'required', 'obligation'))
        self.assertNotIn('value', fact)
        items = fact['subject']['items']
        self.assertEqual({item['id'] for item in items}, {
            'record_fields_plot_designation', 'record_fields_funding_measure',
            'record_fields_soil_and_care', 'record_fields_fertilisation',
            'record_fields_plant_protection', 'record_fields_harvest',
        })
        self.assertTrue(all(item['normalized']['action'] == 'document' for item in items))

    def test_obeying_an_imposed_plan_is_not_obtaining_authority_approval(self):
        for slug, suffix in [('3110-management-plans', '-obey-plan'), ('3120-plan', '-follow-plan')]:
            with self.subTest(programme=slug):
                requirement = self.requirements[f'req-bb-{slug}-2026']
                fact = next(f for f in requirement['structured']['facts'] if f['id'].endswith(suffix))
                self.assertEqual(fact['subject']['label'], 'Vorgegebenen Nutzungsplan einhalten')
                self.assertNotIn('action', fact['subject']['normalized'])
                self.assertEqual(fact['subject']['normalized']['mapping_status'], 'partial')
                self.assertEqual(fact['operator'], 'required')
                self.assertTrue(fact['conditional'])
                self.assertIn('vorgegebener Nutzungsplan', fact['scope']['applies_when'])
                self.assertIn('zu kontrollieren und zu bestätigen', requirement['text'])

    def test_natura_or4_conflict_does_not_remain_an_unconditional_prohibition(self):
        requirement = self.requirements['req-bb-3110-bindings-and-pdf-combinations-2026']
        fact = next(f for f in requirement['structured']['facts'] if f['id'].endswith('-prohibited-or4'))
        self.assertEqual(fact['value'], 'ÖR 4 mit Bindung 3111')
        self.assertIn('oder der Bindung 11Z', requirement['text'])
        issue = self.issues['open-bb-3110-natura-or4-2026']
        self.assertEqual(issue['status'], 'edition_scope_open')
        self.assertIn('AUKM u FP 40_NATURA2000 m ÖR!', issue['dependency'])
        self.assertIn('J68', issue['dependency'])
        self.assertIn('Prämienabzug', issue['reason'])

    def test_later_local_evidence_does_not_create_a_universal_advice_obligation(self):
        issue = self.issues['open-bb-3150-advice-edition-2026']
        local_refs = [self.annotations[ref] for ref in issue['source_refs']
                      if self.annotations[ref]['doc'] == 'doc-supp-bb-lds-maiantrag-2026']
        self.assertEqual(len(local_refs), 1)
        self.assertEqual(local_refs[0]['page'], 39)
        self.assertIn('01.01.2024', local_refs[0]['quote'])
        self.assertIn('3150', local_refs[0]['quote'])
        self.assertIn('örtliche', issue['secured'])
        self.assertEqual(issue['status'], 'edition_scope_open')
        self.assertEqual(self.requirements['req-bb-3150-advice-edition-conflict-2026']['structured']['facts'], [])


if __name__ == '__main__':
    unittest.main()
