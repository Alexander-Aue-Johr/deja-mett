"""Source-semantic regressions for Rheinland-Pfalz EG, January 2025 edition.

Reads the canonical project tables and original PDFs. No research fragment,
authoring script, network request, UI or third-party PDF library is needed.
After installation in tests/, the project root is its parent directory;
DEJAMETT_TEST_ROOT can select another complete integration checkout.
"""
from pathlib import Path
import copy
import hashlib
import json
import os
import sys
import unittest

ROOT = Path(os.environ.get('DEJAMETT_TEST_ROOT', Path(__file__).resolve().parents[1]))
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from tools.classification_rules import rule_context
from tools.validate_classification_assertions import validate_classification_assertions
from tools.validate_compact_facts import validate_compact_facts

MID = 'rp-2023-gap-eg-2026'
DOC = 'doc-supp-rp-eg-2025-01'
PREMIUM_DOC = 'doc-supp-rp-praemien-2024-09'


def read(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))


def fact_ids(node):
    if not isinstance(node, dict):
        return set()
    if node.get('op') == 'fact':
        return {node['fact_id']}
    return set().union(*(fact_ids(child) for value in node.values()
                         for child in (value if isinstance(value, list) else [value])
                         if isinstance(child, dict)))


def evaluate(node, true_facts):
    """Truth tables for documented alternatives only; no grant eligibility evaluator."""
    if node['op'] == 'fact':
        return node['fact_id'] in true_facts
    if node['op'] == 'all':
        return all(evaluate(child, true_facts) for child in node['args'])
    if node['op'] == 'any':
        return any(evaluate(child, true_facts) for child in node['args'])
    if node['op'] == 'not':
        return not evaluate(node['arg'], true_facts)
    raise AssertionError('Unsupported rule expression: ' + str(node))


class RheinlandPfalzEG2026Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.measures = [json.loads(path.read_text(encoding='utf-8'))
                        for path in (ROOT / 'data/measures').glob('*.json')]
        cls.measure = next(m for m in cls.measures if m['id'] == MID)
        cls.requirements = read('requirements.json')
        cls.reqs = {r['id']: r for r in cls.requirements}
        cls.own_requirements = [r for r in cls.requirements if r['id'].startswith('req-rp-eg-')]
        cls.facts = {f['id']: f for r in cls.own_requirements for f in r['structured']['facts']}
        cls.annotations = {a['id']: a for a in read('annotations.json')}
        cls.documents = {d['id']: d for d in read('documents.json')}
        cls.assertion_model = read('classification_assertions.json')
        cls.assertions = [a for a in cls.assertion_model['assertions'] if a['id'].startswith('cla-rp-eg-')]
        cls.applicability = read('requirement_applicability.json')
        cls.review = read('classification_review.json')
        cls.vocabulary = read('vocabularies.json')

    def req(self, slug):
        return self.reqs['req-rp-eg-' + slug]

    def fact(self, slug):
        return self.facts['fact-rp-eg-' + slug]

    def rule(self, requirement, slug):
        return next(r for r in self.req(requirement)['structured']['rules'] if r['id'] == 'rule-rp-eg-' + slug)

    def classes(self, fact):
        return {a['class_id'] for a in self.assertions if a.get('fact_id') == self.fact(fact)['id']}

    def validation_data(self):
        model = copy.deepcopy(self.assertion_model)
        model['assertions'] = copy.deepcopy(self.assertions)
        return {'measures': self.measures, 'requirements': self.requirements,
                'annotations': list(self.annotations.values()), 'vocabularies': self.vocabulary,
                'classification_assertions': model, 'classification_review': self.review,
                'requirement_applicability': self.applicability}

    def test_one_program_one_annual_base_payment_and_no_invented_official_code(self):
        same_program = [m for m in self.measures if m['id'].startswith('rp-2023-gap-eg') and m['id'].endswith('-2026')]
        self.assertEqual([m['id'] for m in same_program], [MID])
        self.assertEqual(self.measure['title'], 'Extensive Grünlandbewirtschaftung im Unternehmen')
        self.assertIsNone(self.measure['code'])
        self.assertEqual(self.measure['code_source_refs'], [])
        self.assertNotIn('classifications', self.measure)
        self.assertEqual(len(self.measure['payments']), 1)
        payment = self.measure['payments'][0]
        self.assertEqual((payment['amount'], payment['currency'], payment['unit'], payment['period'], payment['kind']),
                         (80, 'EUR', 'ha', 'year', 'base'))
        self.assertTrue(payment['source_refs'])
        self.assertEqual({self.annotations[a]['doc'] for a in payment['source_refs']}, {PREMIUM_DOC})

    def test_initial_farm_area_and_annual_stocking_denominator_are_preserved(self):
        area = self.fact('mindestflaeche-8ha')
        self.assertEqual((area['operator'], area['value'], area['unit']), ('gte', 8, 'ha'))
        self.assertIn('Beginn', area['temporal']['relative_to'])
        self.assertIn('Unternehmens', area['scope']['area'])
        density = self.fact('rgv-jahresmittel')
        self.assertEqual((density['operator'], density['value'], density['max_value'], density['unit']),
                         ('between', .3, 1.0, 'RGV/ha'))
        self.assertEqual(density['aggregation'], 'mean')
        self.assertEqual(density['temporal']['recurrence'], 'year')
        self.assertIn('Gesamtes Dauergrünland', density['scope']['area'])
        self.assertIn('31. Dezember', density['temporal']['reference_period'])
        self.assertEqual(self.classes('rgv-jahresmittel'), {'jrc:A8'})
        self.assertFalse({'jrc:G13', 'jrc:G132'} & self.classes('rgv-jahresmittel'))

    def test_rgv_coefficients_and_age_groups_do_not_become_animal_payments(self):
        expected = [('rinder-ueber2', 1, 'über 2 Jahre'), ('rinder-6bis24', .6, '6 Monate bis 2 Jahre'),
                    ('rinder-unter6', .4, 'unter 6 Monaten'), ('equiden-ueber6', 1, 'Ponys ausgeschlossen'),
                    ('ponys-ueber6', .7, 'nur Ponys'), ('schafe', .15, 'über 1 Jahr'),
                    ('ziegen', .15, 'über 1 Jahr'), ('damwild', .15, 'Damwild'), ('rotwild', .3, 'Rotwild')]
        for slug, value, age in expected:
            with self.subTest(group=slug):
                fact = self.fact('rgv-' + slug)
                self.assertEqual((fact['operator'], fact['value'], fact['unit'], fact['modality']),
                                 ('eq', value, 'RGV', 'definition'))
                self.assertIn(age, fact['scope']['age_stage'])
        conversions = [a for a in self.assertions if a.get('requirement_id') == self.req('rgv-schluessel')['id']]
        self.assertEqual(len(conversions), 9)
        for assertion in conversions:
            with self.subTest(assertion=assertion['id']):
                self.assertEqual(assertion['context']['role'], 'calculation')
                self.assertEqual(assertion['context']['mapping_status'], 'qualified')
                self.assertEqual(assertion['taxonomy_version'], 'ESTAT:ANIMALS(7.0)')
                self.assertNotIn(assertion['class_id'], {'eurostat:animals:A2010', 'eurostat:animals:A2020', 'eurostat:animals:A2030'})
        self.assertIn('nicht berücksichtigt', self.fact('rgv-andere-alter')['evidence']['quote'])

    def test_mowing_requires_removal_but_grazing_is_an_alternative(self):
        rule = self.rule('nutzung', 'mahd-oder-weide')
        expression = {'op': rule['kind'], 'args': rule['args']}
        mow, remove, graze = [self.fact(s)['id'] for s in ('maehen', 'maehgut', 'beweiden')]
        cases = [(set(), False), ({mow}, False), ({remove}, False), ({mow, remove}, True),
                 ({graze}, True), ({mow, remove, graze}, True)]
        for present, expected in cases:
            with self.subTest(present=sorted(present)):
                self.assertEqual(evaluate(expression, present), expected)
        annual = self.fact('nutzung-jaehrlich')
        self.assertEqual((annual['operator'], annual['value'], annual['temporal']['recurrence']), ('gte', 1, 'year'))

    def test_pesticide_derogations_retain_written_application_and_authority_approval(self):
        ban = self.fact('psm-verbot')
        self.assertEqual(ban['operator'], 'prohibited')
        self.assertEqual({(e['concept']['role'], e['concept']['id']) for e in ban['exceptions']},
                         {('method', 'spot_treatment'), ('material', 'rodenticide')})
        approval = self.fact('psm-antrag')
        self.assertIn('schriftlicher Antrag', approval['value'])
        self.assertIn('Zulassung erforderlich', approval['value'])
        permission = self.rule('pflanzenschutz', 'psm-ausnahme')
        self.assertFalse(evaluate(permission['condition'], set()))
        self.assertTrue(evaluate(permission['condition'], {approval['id']}))

    def test_external_wandering_stock_and_night_pen_are_distinct(self):
        self.assertEqual(self.fact('wandertiere-hueten')['modality'], 'permission')
        self.assertEqual(self.fact('wandertiere-nichtanrechnung')['operator'], 'prohibited')
        night = self.rule('wandertiere-dritter', 'nachtkoppel-ausnahme')
        self.assertEqual(night['kind'], 'unless')
        approval = self.fact('nachtkoppel-erlaubnis')
        self.assertIn('schriftliche Erlaubnis', approval['evidence']['quote'])
        self.assertIn('jederzeit vorlegen', approval['evidence']['quote'])
        self.assertFalse(evaluate(night['exception'], set()))
        self.assertTrue(evaluate(night['exception'], {approval['id']}))
        self.assertIn('Dauer der Weideperiode', self.fact('pensionsvieh-anrechnung')['value'])

    def test_roughage_rule_keeps_product_exceptions_and_winter_foreign_land(self):
        self.assertEqual(self.classes('grundfutter-eigen'), {'jrc:A12X'})
        own = self.fact('grundfutter-eigen')
        self.assertEqual(len(own['exceptions']), 2)
        groups = self.fact('futter-zukaufgruppen')
        self.assertEqual(set(groups['value']), {'Futterstroh', 'Produkte der Zuckerindustrie',
                         'Produkte der Gemüse- und Kartoffelverarbeitung', 'Produkte der Malz-, Bier- und Alkoholherstellung'})
        winter = self.fact('wandertier-winter')
        self.assertEqual((winter['value'], winter['max_value'], winter['temporal']['wraps_year']), ('10-01', '03-31', True))
        herd = self.fact('wandertierhaltung-eigen')['id']
        exception = self.rule('grundfutter', 'grundfutter-ausnahmen')['exception']
        cases = [(set(), False), ({herd}, False), ({winter['id']}, False),
                 ({herd, winter['id']}, True), ({groups['id']}, True)]
        for present, expected in cases:
            with self.subTest(present=sorted(present)):
                self.assertEqual(evaluate(exception, present), expected)

    def test_organic_n_is_a_total_dgl_mean_and_external_manure_is_not_additive(self):
        rows = [('org-duenger-rgv-grenze', 1, 'RGV/ha'), ('fremd-wirtschaftsduenger-grenze', 1, 'RGV'),
                ('n-rgv-faktor', 100, 'kg/rgv'), ('n-obergrenze-dgl', 100, 'kgN/ha')]
        for slug, value, unit in rows:
            with self.subTest(fact=slug):
                self.assertEqual((self.fact(slug)['value'], self.fact(slug)['unit']), (value, unit))
        ceiling = self.fact('n-obergrenze-dgl')
        self.assertEqual((ceiling['operator'], ceiling['aggregation']), ('lte', 'mean'))
        self.assertIn('gesamte DGL', ceiling['scope']['aggregation'])
        self.assertEqual(set(self.fact('n-herkunft')['value']), {'eigene Tierhaltung', 'betriebsfremde Tierhaltung'})
        ban = self.fact('fremdduenger-verbot')
        self.assertEqual({e['concept']['id'] for e in ban['exceptions']}, {'slurry', 'solid_manure'})
        self.assertEqual(self.fact('fremd-wirtschaftsduenger-erlaubt')['modality'], 'permission')
        self.assertTrue(self.fact('gaerrest-erlaubt')['conditional'])
        self.assertTrue(self.fact('gaerrest-analysen')['conditional'])
        example = self.req('n-rechenbeispiel')
        self.assertEqual(example['role'], 'source_context')
        self.assertEqual(example['structured']['facts'], [])

    def test_mineral_n_ban_is_not_a_phosphate_or_potassium_ban(self):
        fact = self.fact('mineral-n-verbot')
        self.assertEqual(fact['subject']['normalized']['material'], 'mineral_nitrogen_fertiliser')
        self.assertEqual(fact['operator'], 'prohibited')
        assertions = [a for a in self.assertions if a.get('fact_id') == fact['id']]
        self.assertEqual([a['class_id'] for a in assertions], ['jrc:F112'])
        self.assertEqual(assertions[0]['context']['mapping_status'], 'qualified')
        self.assertIn('Stickstoff', assertions[0]['context']['qualification'])

    def test_dairy_grazing_is_four_months_and_includes_dry_cows(self):
        duration = self.fact('milchkuehe-weidemonate')
        self.assertEqual((duration['value'], duration['unit']), (4, 'month'))
        self.assertNotEqual(duration.get('value'), 120)
        season = self.fact('milchkuehe-weidefenster')
        self.assertEqual((season['value'], season['max_value']), ('05-01', '10-31'))
        area = self.fact('milchkuehe-weideflaeche')
        self.assertEqual((area['value'], area['unit']), (.15, 'ha/head'))
        self.assertIn('einschließlich Trockensteher', area['scope']['animal_type'])
        branch = self.rule('milchkuhweide', 'milchkuhhaltung-anforderungen')
        dairy = self.fact('milchkuehe-kontext')['id']
        self.assertFalse(evaluate(branch['condition'], set()))
        self.assertTrue(evaluate(branch['condition'], {dairy}))
        for slug in ('milchkuehe-weidegang', 'milchkuehe-weidemonate', 'milchkuehe-weidefenster',
                     'milchkuehe-weideflaeche', 'milchkuehe-flaechennachweis', 'milchkuehe-weidetagebuch'):
            with self.subTest(fact=slug):
                self.assertTrue(self.fact(slug)['conditional'])
                self.assertIn(self.fact(slug)['id'], fact_ids(branch['then']))
        weather = self.rule('milchkuhweide', 'milchkuhweide-witterung')
        self.assertEqual(fact_ids(weather['body']), {self.fact(s)['id'] for s in
                         ('milchkuehe-weidegang', 'milchkuehe-weidemonate', 'milchkuehe-weidefenster')})
        self.assertIn('behördlich zugelassener', self.fact('milchkuehe-extremwetter')['value'])

    def test_register_submission_is_noncattle_and_annex_samples_add_no_duration(self):
        deadline = self.fact('register-frist')
        self.assertEqual((deadline['value'], deadline['temporal']['year_offset']), ('01-31', 1))
        condition = self.rule('bestandsregister-abgabe', 'register-nichtrinder')['condition']
        self.assertEqual(fact_ids(condition), {self.fact('register-nichtrinder')['id']})
        for slug in ('equiden', 'paarhufer', 'gehegewild', 'schafe', 'ziegen'):
            with self.subTest(register=slug):
                fact = self.fact('register-fuehren-' + slug)
                self.assertEqual(fact['modality'], 'obligation')
                self.assertTrue(fact['conditional'])
                self.assertIn('fortlaufend und immer aktuell', fact['evidence']['quote'])
        self.assertFalse(any(f.get('kind') == 'duration' and f.get('value') == 5 for f in self.facts.values()))

    def test_ploughing_requires_both_allowed_reason_and_approval_before_reseeding(self):
        self.assertEqual(self.fact('gruenlandumbruch')['operator'], 'prohibited')
        exception = self.rule('umbruch', 'umbruch-ausnahme')['exception']
        reason, approval = [self.fact(s)['id'] for s in ('umbruch-grund', 'umbruch-genehmigung')]
        for present, expected in [(set(), False), ({reason}, False), ({approval}, False), ({reason, approval}, True)]:
            with self.subTest(present=sorted(present)):
                self.assertEqual(evaluate(exception, present), expected)
        reseed = self.rule('umbruch', 'umbruch-wiederansaat')
        self.assertEqual(fact_ids(reseed['condition']), {reason, approval})
        self.assertEqual(self.fact('umbruch-unverzueglich')['temporal']['relation'], 'unverzüglich')
        self.assertTrue(self.fact('umbruch-unverzueglich')['conditional'])

    def test_new_land_needs_two_remaining_declarations_not_an_invented_two_year_term(self):
        fact = self.fact('zugang-zwei-nachweise')
        self.assertEqual((fact['operator'], fact['value'], fact['unit']), ('gte', 2, 'count'))
        self.assertNotEqual(fact['kind'], 'duration')
        self.assertIn('mindestens zweimal', fact['evidence']['quote'])

    def test_original_pdf_identity_and_annotation_coordinates_are_preserved(self):
        expected = [(DOC, 15, 799814, '05dd923a5e0186de4eb974002ec48272a3c8cbf0590841d21cdd06758c2f269a'),
                    (PREMIUM_DOC, 3, 377327, '43957526f922aa25041946870568b8cd2feb3f2a7070408c334b379559d19f73')]
        for did, pages, size, digest in expected:
            with self.subTest(document=did):
                doc = self.documents[did]
                raw = (ROOT / 'web' / doc['url']).read_bytes()
                self.assertTrue(raw.startswith(b'%PDF-'))
                self.assertEqual(len(raw), size)
                self.assertEqual(hashlib.sha256(raw).hexdigest(), digest)
                self.assertEqual(doc['sha256'], digest)
                self.assertEqual(doc['page_count'], pages)
                self.assertTrue(doc['provenance']['download_url'].startswith('https://www.agrarumwelt.rlp.de/'))
        for annotation in (a for a in self.annotations.values() if a['id'].startswith('a-rp-eg-')):
            with self.subTest(annotation=annotation['id']):
                self.assertEqual(annotation['locator_status'], 'source_text_span')
                self.assertTrue(annotation['text_runs'])
                self.assertEqual(len(annotation['boxes']), len(annotation['text_runs']))
                page = self.documents[annotation['doc']]['pages'][annotation['page'] - 1]
                for x0, y0, x1, y1 in annotation['boxes']:
                    self.assertTrue(0 <= x0 < x1 <= page['width'] + .01)
                    self.assertTrue(0 <= y0 < y1 <= page['height'] + .01)

    def test_evidence_spans_assignments_and_review_limits_remain_explicit(self):
        for req in self.own_requirements:
            with self.subTest(requirement=req['id']):
                self.assertIn(req['id'], self.measure['requirement_ids'])
                assignments = [a for a in self.applicability['assignments']
                               if a['requirement_id'] == req['id'] and MID in a['measure_ids']]
                self.assertEqual(len(assignments), 1)
                self.assertEqual(req['review']['input_sha256'], hashlib.sha256(req['text'].encode()).hexdigest())
                self.assertEqual(req['review']['human'], 'not_reviewed')
                for fact in req['structured']['facts']:
                    evidence = fact['evidence']; span = evidence['source_span']
                    self.assertEqual(req['text'][span['start']:span['end']], evidence['quote'])
                    self.assertTrue(evidence['source_refs'])
                    self.assertTrue(set(evidence['source_refs']) <= self.annotations.keys())
        for assertion in self.assertions:
            self.assertEqual(assertion['context']['review']['human'], 'not_reviewed')
            self.assertEqual(assertion['rule_context'], rule_context(self.reqs[assertion['requirement_id']], assertion['fact_id']))
        self.assertEqual(self.measure['extraction_status'], 'partial')
        self.assertIn('open-rp-eg-rgv-formulargrenzen', {issue['id'] for issue in self.review['open_contexts']})

    def test_missing_typed_exception_concept_is_rejected_by_project_validator(self):
        data = {'requirements': copy.deepcopy(self.own_requirements),
                'annotations': list(self.annotations.values())}
        self.assertEqual(validate_compact_facts(data), [])
        req = next(r for r in data['requirements'] if r['id'] == self.req('pflanzenschutz')['id'])
        ban = next(f for f in req['structured']['facts'] if f['id'] == self.fact('psm-verbot')['id'])
        ban['exceptions'][0].pop('concept')
        self.assertTrue(validate_compact_facts(data))

    def test_deleted_dairy_rule_context_is_rejected_by_project_validator(self):
        data = self.validation_data()
        self.assertEqual(validate_classification_assertions(data), [])
        assertion = next(a for a in data['classification_assertions']['assertions']
                         if a.get('fact_id') == self.fact('milchkuehe-weidemonate')['id'])
        assertion['rule_context'] = []
        self.assertTrue(any('rule context' in e for e in validate_classification_assertions(data)))


if __name__ == '__main__':
    unittest.main(verbosity=2)
