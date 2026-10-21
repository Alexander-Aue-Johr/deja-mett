"""Source-semantic regressions for UAG and the shared Rheinland-Pfalz context.

Truth tables exercise documented alternatives and approvals. They do not
evaluate a farm's eligibility or replace the underlying administrative decision.
"""
import hashlib
import json
import os
from pathlib import Path
import unittest

ROOT = Path(os.environ.get('DEJAMETT_TEST_ROOT', Path(__file__).resolve().parents[1]))
UAG = 'rp-2023-gap-uag-2026'
EG = 'rp-2023-gap-eg-2026'
SABA = 'rp-2023-gap-saba-2026'


def read(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))


def truth(node, true_ids):
    if node['op'] == 'fact':
        return node['fact_id'] in true_ids
    if node['op'] == 'all':
        return all(truth(arg, true_ids) for arg in node['args'])
    if node['op'] == 'any':
        return any(truth(arg, true_ids) for arg in node['args'])
    raise AssertionError(node)


class RheinlandPfalzUagContext2026Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.measures = {m['id']: m for p in (ROOT / 'data/measures').glob('rp-*.json')
                        for m in [json.loads(p.read_text(encoding='utf-8'))]}
        cls.requirements = {r['id']: r for r in read('requirements.json') if r['id'].startswith('req-rp-')}
        cls.annotations = {a['id']: a for a in read('annotations.json') if a['id'].startswith('a-rp-')}
        cls.facts = {f['id']: f for r in cls.requirements.values() for f in r['structured']['facts']}
        cls.rules = {r['id']: r for q in cls.requirements.values() for r in q['structured']['rules']}
        cls.assertions = [a for a in read('classification_assertions.json')['assertions']
                          if any(m.startswith('rp-') for m in a['measure_ids'])]
        cls.relations = [r for r in read('relations.json') if r['from'].startswith('rp-')]
        cls.documents = [d for d in read('documents.json') if d['id'].startswith('doc-supp-rp-')]

    def fact(self, slug):
        return self.facts['fact-rp-uag-' + slug + '-2026']

    def rule(self, slug):
        return self.rules['rule-rp-uag-' + slug + '-2026']

    def test_four_programs_keep_variants_inside_the_measure(self):
        self.assertEqual(set(self.measures), {UAG, EG, SABA, 'rp-2023-gap-btw-2026'})
        for measure in self.measures.values():
            self.assertEqual(measure['record_scope'], 'measure')
            self.assertEqual(measure['extraction_status'], 'partial')
        self.assertEqual(len(self.measures[SABA]['payments']), 2)

    def test_eight_original_pdfs_keep_real_checksums_and_page_counts(self):
        self.assertEqual(len(self.documents), 8)
        self.assertEqual(sum(d['page_count'] for d in self.documents), 96)
        self.assertEqual(len({d['sha256'] for d in self.documents}), 8)
        for doc in self.documents:
            raw = (ROOT / 'web' / doc['url']).read_bytes()
            self.assertTrue(raw.startswith(b'%PDF-'))
            self.assertEqual(hashlib.sha256(raw).hexdigest(), doc['sha256'])
            self.assertTrue(doc['provenance']['download_url'].startswith('https://www.agrarumwelt.rlp.de/'))

    def test_codes_require_printed_evidence_and_pest_abbreviation_is_not_program_code(self):
        for mid in [UAG, SABA]:
            m = self.measures[mid]
            text = ' '.join(self.annotations[a]['quote'] for a in m['code_source_refs'])
            self.assertIn(m['code'], text)
        for mid in [EG, 'rp-2023-gap-btw-2026']:
            self.assertIsNone(self.measures[mid]['code'])
            self.assertEqual(self.measures[mid]['code_source_refs'], [])

    def test_uag_payment_is_annual_and_not_the_other_vn_conversion_program(self):
        payment, = self.measures[UAG]['payments']
        self.assertEqual((payment['amount'], payment['unit'], payment['period']), (445, 'ha', 'year'))
        for aid in payment['source_refs']:
            self.assertEqual(self.annotations[aid]['doc'], 'doc-supp-rp-praemien-2024-09')
            self.assertEqual(self.annotations[aid]['page'], 2)
        self.assertFalse(self.fact('antragsangebot-2026')['value'])

    def test_arable_origin_and_grassland_target_remain_distinct(self):
        duration = self.fact('ackerstatus-dauer')
        self.assertEqual((duration['operator'], duration['value'], duration['unit']), ('gte', 3, 'year'))
        self.assertIn('vor Verpflichtungsbeginn', duration['scope']['time_basis'])
        self.assertEqual(self.fact('ackerstatus')['value'], 'Ackerstatus')
        self.assertEqual(self.fact('zielnutzung')['value'], 'Grünland')
        self.assertIn('keine Aussage', self.fact('zielnutzung')['scope']['interpretation'])
        self.assertFalse(any(a['scheme'] == 'eurostat_animals' for a in self.assertions if UAG in a['measure_ids']))

    def test_seeding_limits_preserve_denominators_without_weight_assumption(self):
        for slug, expected in {
            'graeserarten': ('gte', 3, 'count'),
            'graeseranteil': ('gte', 80, 'percent'),
            'leguminosenanteil': ('lte', 20, 'percent'),
            'einzelartanteil': ('lte', 50, 'percent'),
            'saattermin': ('lte', '05-15', 'month_day'),
        }.items():
            f = self.fact(slug)
            self.assertEqual((f['operator'], f['value'], f['unit']), expected)
        self.assertEqual(len(self.fact('graeserliste')['value']), 10)
        self.assertIn('keine Gewichts', self.fact('graeseranteil')['scope']['interpretation'])

    def test_prior_seeding_requires_recognition_and_follow_contract_only_replaces_new_expert_review(self):
        expr = self.rule('saat-ausnahme')['exception']
        ids = {slug: self.fact(slug)['id'] for slug in
               ['vorab-ansaat', 'vorab-begutachtung', 'vorab-genehmigung', 'vorab-folgeverpflichtung']}
        expert = {ids['vorab-ansaat'], ids['vorab-begutachtung'], ids['vorab-genehmigung']}
        follow = {ids['vorab-ansaat'], ids['vorab-folgeverpflichtung'], ids['vorab-genehmigung']}
        self.assertTrue(truth(expr, expert))
        self.assertTrue(truth(expr, follow))
        for case in [expert, follow]:
            self.assertFalse(truth(expr, case - {ids['vorab-genehmigung']}))
            self.assertFalse(truth(expr, case - {ids['vorab-ansaat']}))
        self.assertFalse(truth(expr, {ids['vorab-ansaat'], ids['vorab-genehmigung']}))

    def test_requested_extension_is_not_itself_a_granted_deadline(self):
        expr = self.rule('saatfrist-ausnahmen')['exception']
        self.assertFalse(truth(expr, set()))
        self.assertTrue(truth(expr, {self.fact('nachfrist-gesetzt')['id']}))
        self.assertIn('konkrete behördliche Entscheidung', self.fact('nachfrist-gesetzt')['scope']['interpretation'])

    def test_annual_use_is_mowing_with_removal_or_grazing(self):
        rule = self.rule('nutzungsalternativen')
        expr = {'op': rule['kind'], 'args': rule['args']}
        mow, remove, graze = [self.fact(s)['id'] for s in ['mahd', 'abfuhr', 'beweidung']]
        for facts, expected in [(set(), False), ({mow}, False), ({remove}, False),
                                ({mow, remove}, True), ({graze}, True), ({mow, remove, graze}, True)]:
            self.assertEqual(truth(expr, facts), expected)
        self.assertEqual(self.fact('nutzungsfrequenz')['scope']['time_basis'], 'year')

    def test_pesticide_exceptions_need_written_request_and_actual_permission(self):
        exception, = self.fact('psm-verbot')['exceptions']
        self.assertEqual(set(exception['condition_fact_ids']),
                         {self.fact('psm-schriftantrag')['id'], self.fact('psm-zulassung')['id']})
        self.assertEqual(exception['concept'], {'role': 'action', 'id': 'apply_pesticides'})
        for mid, expected in [(UAG, 'jrc:P23'), (EG, 'jrc:P23'), (SABA, 'jrc:P2X')]:
            classes = {a['class_id'] for a in self.assertions if mid in a['measure_ids']}
            self.assertIn(expected, classes)
            self.assertNotIn('jrc:P21X', classes)
        eg = next(a for a in self.assertions if a['id'] == 'cla-rp-eg-6d40a604399d5c12')
        self.assertEqual(eg['context']['mapping_status'], 'qualified')
        self.assertIn('a-rp-eg-a8c6c4377d248a05', eg['source_refs'])

    def test_restoration_reseeding_does_not_apply_to_the_authorised_following_crop(self):
        for slug in ['wiederansaat', 'unverzueglich']:
            scope = self.fact(slug)['scope']
            self.assertIn('Wiederherstellung', scope['applies_when'])
            self.assertIn('Folgekultur', scope['interpretation'])
            self.assertTrue(self.fact(slug)['conditional'])
        self.assertEqual(self.fact('unverzueglich')['value'], 'unverzüglich')
        self.assertNotEqual(self.fact('unverzueglich').get('unit'), 'day')
        expr = self.rule('folgekultur-ausnahme')['condition']
        all_ids = {self.fact(s)['id'] for s in ['letztes-jahr', 'folgefruehestens', 'folgebegruendung', 'folgegenehmigung']}
        self.assertTrue(truth(expr, all_ids))
        for missing in all_ids:
            self.assertFalse(truth(expr, all_ids - {missing}))
        date = self.fact('folgefruehestens')
        self.assertEqual((date['value'], date['operator'], date['unit']), ('10-01', 'gte', 'month_day'))

    def test_restricted_general_slides_do_not_set_universal_area_or_contract_filters(self):
        for slug in ['mindestgroessen-kontext', 'neuverpflichtung-2027']:
            req = self.requirements['req-rp-context-' + slug + '-2026']
            self.assertEqual(req['role'], 'source_context')
            self.assertEqual(req['structured']['facts'], [])
        for slug, value in [('vertrag-beispiel-beginn', '2026-01-01'), ('vertrag-beispiel-ende', '2030-12-31')]:
            fact = self.facts['fact-rp-context-' + slug + '-2026']
            self.assertEqual(fact['value'], value)
            self.assertTrue(fact['conditional'])
            self.assertIn('Erstantrag aus 2025', fact['scope']['applies_when'])

    def test_combination_scopes_and_higher_only_rules_stay_separate(self):
        internal = [r for r in self.relations if r.get('to') in self.measures]
        self.assertEqual(len(internal), 6)
        self.assertTrue(all(r['type'] == 'incompatible' and r['scope'] == 'same_area' for r in internal))
        holding = next(r for r in self.relations if r['id'] == 'rel-rp-eg-oeww-holding-2026')
        self.assertEqual((holding['from'], holding['scope'], holding['type']), (EG, 'same_holding', 'incompatible'))
        higher = [r for r in self.relations if r.get('combination', {}).get('mode') == 'higher_only']
        self.assertEqual(len(higher), 7)
        self.assertFalse(any(r.get('combination', {}).get('mode') == 'sum' for r in self.relations))
        for rel in higher:
            quote = ' '.join(self.annotations[a]['quote'] for a in rel['source_refs'])
            self.assertIn('Auszahlung der höherwertigen Prämie', quote)

    def test_vk_footnotes_preserve_opposite_assessment_area_rules(self):
        for mid, slug, text in [(UAG, 'uag', 'Umwandlungsflächen Flächen zählen zur Bemessungsgrundlage'),
                               (SABA, 'saba', 'SaBa & VN AM Flächen zählen nicht zur Bemessungsgrundlage')]:
            rel = next(r for r in self.relations if r['id'] == f'rel-rp-{slug}-vk-assessment-2026')
            self.assertEqual(rel['from'], mid)
            self.assertIsNone(rel['to'])
            self.assertEqual(rel['target_external']['code'], 'VK')
            self.assertEqual(rel['combination']['mode'], 'not_determined')
            self.assertIn(text, ' '.join(self.annotations[a]['quote'] for a in rel['source_refs']))

    def test_machine_classifications_do_not_assert_human_approval(self):
        for assertion in self.assertions:
            self.assertEqual(assertion['status'], 'proposed')
            self.assertEqual(assertion['context']['review']['human'], 'not_reviewed')


if __name__ == '__main__':
    unittest.main()
