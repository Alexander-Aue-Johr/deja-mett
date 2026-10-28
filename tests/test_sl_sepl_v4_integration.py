"""SEPL V4 common rules and the existing SQL projection, scoped to four procedures.

Source expectations are from pp. 83, 86, 96–103; these tests do not decide
individual eligibility or certify completeness of the PDF transcription.
"""
import json
from pathlib import Path
import unittest

from tools.build_catalog import load_catalogue
from tools.relational_projection import build_relational_projection, open_projection_database


ROOT = Path(__file__).resolve().parents[1]
DOC = 'doc-sl-sepl-2023-2027-v4'
IDS = {f'sl-2023-{key}-2026' for key in ('akul', 'mblueh', 'legu', 'n2k')}


def evaluate(node, true_facts):
    if node['op'] == 'fact':
        return node['fact_id'] in true_facts
    if node['op'] == 'not':
        return not evaluate(node['arg'], true_facts)
    values = [evaluate(child, true_facts) for child in node['args']]
    return all(values) if node['op'] == 'all' else any(values)


class SaarlandSeplV4IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_catalogue(ROOT)
        cls.requirements = {r['id']: r for r in cls.data['requirements']}
        cls.measures = {m['id']: m for m in cls.data['measures']}
        cls.annotations = {a['id']: a for a in cls.data['annotations']}
        cls.db = open_projection_database(build_relational_projection(cls.data))

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def req(self, slug):
        return self.requirements['req-sl-v4-common-' + slug]

    def fact(self, requirement, slug):
        return next(f for f in self.req(requirement)['structured']['facts']
                    if f['id'] == 'fact-sl-v4-common-' + slug)

    def rule(self, requirement, slug):
        return next(r for r in self.req(requirement)['structured']['rules']
                    if r['id'] == 'rule-sl-v4-common-' + slug)

    def test_four_added_procedures_have_one_source_and_no_variant_records(self):
        expected = {'421': 'akul', '422': 'mblueh', '423': 'legu', '427': 'n2k'}
        rows = self.db.execute(
            "SELECT id,code,record_scope FROM measures WHERE region='SL' "
            "AND code IN ('421','422','423','427') ORDER BY code").fetchall()
        self.assertEqual([(f'sl-2023-{key}-2026', code, 'measure')
                          for code, key in expected.items()], rows)
        for mid in IDS:
            self.assertEqual([DOC], self.measures[mid]['source_documents'])
            self.assertEqual('partial', self.measures[mid]['extraction_status'])
            self.assertEqual([(DOC,)], self.db.execute(
                'SELECT document_id FROM measure_documents WHERE measure_id=?', (mid,)).fetchall())

    def test_new_common_assignments_do_not_modify_old_procedure_applicability(self):
        assignments = self.data['requirement_applicability']['assignments']
        new = [a for a in assignments if a['requirement_id'].startswith('req-sl-v4-')]
        self.assertTrue(new)
        self.assertTrue(all(set(a['measure_ids']) <= IDS for a in new))
        for mid in IDS:
            row = self.db.execute(
                'SELECT origin,assignment_scope FROM measure_requirements '
                'WHERE measure_id=? AND requirement_id=?',
                (mid, self.req('subsidiaritaet')['id'])).fetchone()
            self.assertEqual(('shared_rule', 'common'), row)
        self.assertFalse(self.db.execute(
            "SELECT 1 FROM requirement_inheritance WHERE measure_id LIKE 'sl-2023-%' "
            "AND requirement_id LIKE 'req-sl-v4-%'").fetchall())

    def test_assignment_exception_needs_both_consent_and_unthreatened_purpose(self):
        rule = self.rule('abtretung', 'abtretung-ausnahme')
        consent = self.fact('abtretung', 'abtretungszustimmung')['id']
        safe = self.fact('abtretung', 'abtretung-zweck-ungefaehrdet')['id']
        self.assertTrue(evaluate(rule['exception'], {consent, safe}))
        for partial in (set(), {consent}, {safe}):
            self.assertFalse(evaluate(rule['exception'], partial))
        ban = self.fact('abtretung', 'abtretungsverbot')
        self.assertEqual([rule['id']], ban['exceptions'][0]['rule_ids'])
        self.assertEqual('unless', rule['kind'])

    def test_bookkeeping_requires_one_of_two_documented_alternatives(self):
        tree = self.rule('buchfuehrung', 'buchfuehrung-alternativen')['body']
        system = self.fact('buchfuehrung', 'buchfuehrung-system')['id']
        code = self.fact('buchfuehrung', 'buchfuehrung-code')['id']
        self.assertTrue(evaluate(tree, {system}))
        self.assertTrue(evaluate(tree, {code}))
        self.assertFalse(evaluate(tree, set()))

    def test_retention_minima_are_conjunctive_and_longer_special_rules_survive(self):
        years = self.fact('aufbewahrung', 'aufbewahrung-fuenf-jahre')
        date = self.fact('aufbewahrung', 'aufbewahrung-mindestdatum')
        purpose = self.fact('aufbewahrung', 'aufbewahrung-zweckbindung')
        self.assertEqual((5, 'year', 'gte'), (years['value'], years['unit'], years['operator']))
        self.assertEqual(('2032-12-31', 'gte'), (date['value'], date['operator']))
        self.assertIn('Nach Vorlage', years['scope']['timing'])
        tree = self.rule('aufbewahrung', 'aufbewahrung-minima')['body']
        required = {years['id'], date['id'], purpose['id']}
        self.assertTrue(evaluate(tree, required))
        for missing in required:
            self.assertFalse(evaluate(tree, required - {missing}))
        longer = self.rule('aufbewahrung', 'laengere-aufbewahrung')
        self.assertEqual('if', longer['kind'])
        self.assertEqual(self.fact('aufbewahrung', 'aufbewahrung-laenger-vorgegeben')['id'],
                         longer['condition']['fact_id'])

    def test_fixed_amount_proof_exception_does_not_remove_bescheid_evidence(self):
        rule = self.rule('festbetrag-ausgabennachweis', 'festbetrag-nachweise')
        waived = self.fact('festbetrag-ausgabennachweis', 'ausgabennachweis-entfaellt')['id']
        proof = self.fact('festbetrag-ausgabennachweis', 'festbetrag-bescheidbelege')['id']
        self.assertTrue(evaluate(rule['then'], {waived, proof}))
        self.assertFalse(evaluate(rule['then'], {waived}))
        self.assertEqual('if', rule['kind'])
        # The financial time window is context, not a new universal commitment.
        self.assertEqual([], self.req('bewilligungsrahmen')['structured']['facts'])
        self.assertEqual([], self.req('verwendungsnachweis-vorrang')['structured']['facts'])

    def test_context_specific_recovery_and_sanctions_are_not_automatic_deadlines(self):
        recovery = self.fact('rueckforderung', 'rueckforderung-sollfrist')
        self.assertEqual((60, 'day', 'definition'),
                         (recovery['value'], recovery['unit'], recovery['modality']))
        self.assertTrue(recovery['conditional'])
        self.assertEqual('Bewilligungsbehörde', recovery['actor'])
        maximum = self.fact('sanktionen', 'ausschluss-hoechstdauer')
        self.assertEqual((3, 'year', 'lte'),
                         (maximum['value'], maximum['unit'], maximum['operator']))
        self.assertTrue(maximum['conditional'])
        self.assertIn('erneutem Verstoß', maximum['scope']['applies_when'])

    def test_binding_consequences_are_not_described_as_optional(self):
        offset = self.fact('rueckforderung', 'verrechnung')
        sanctions = self.fact('sanktionen', 'kuerzung')
        for fact in (offset, sanctions):
            self.assertNotIn('k\u00f6nnen', fact['subject']['label'])
            self.assertEqual(fact['subject']['label'], fact['context'])
            self.assertTrue(fact['conditional'])
            self.assertTrue(fact['scope']['applies_when'])
        self.assertIn('werden', offset['subject']['label'])
        self.assertIn('werden Verwaltungssanktionen', sanctions['subject']['label'])
        self.assertIn('m\u00f6gliche', sanctions['scope']['interpretation'])

    def test_proof_source_includes_the_report_combination_exception(self):
        requirement = self.req('verwendungsnachweis-vorrang')
        annotation = self.annotations['a-sl-v4-4-1-2-6-1-p98']
        self.assertEqual(requirement['text'], annotation['quote'])
        self.assertIn('mit dem n\u00e4chst f\u00e4lligen Sachbericht verbunden werden', requirement['text'])
        self.assertTrue(requirement['text'].endswith(
            'Berichtszeitraum f\u00fcr ein Haushaltsjahr drei Monate nicht \u00fcberschreitet.'))
        self.assertNotIn('4.1.2.6.2 Der Verwendungsnachweis', requirement['text'])
        for span in requirement['source_segments'] + requirement['structured']['residual_spans']:
            self.assertEqual(len(requirement['text']), span['end'])
        self.assertEqual(annotation['text_runs'][-1]['box'], annotation['boxes'][-1])

    def test_sql_fertiliser_prohibition_finds_the_bound_fact_not_natura_examples(self):
        placeholders = ','.join('?' for _ in IDS)
        found = {row[0] for row in self.db.execute(f'''
            SELECT DISTINCT mf.measure_id
            FROM measure_facts mf
            JOIN facts f ON f.requirement_id=mf.requirement_id AND f.id=mf.fact_id
            JOIN fact_subjects s ON s.requirement_id=f.requirement_id AND s.fact_id=f.id
            WHERE mf.measure_id IN ({placeholders}) AND f.indexable=1
              AND s.action='fertilise' AND f.modality='prohibition'
        ''', tuple(sorted(IDS))).fetchall()}
        self.assertEqual({'sl-2023-akul-2026', 'sl-2023-mblueh-2026'}, found)

    def test_sql_new_fact_sources_are_reachable_and_only_use_the_requested_pdf(self):
        docs = self.db.execute('''
            SELECT DISTINCT s.document_id
            FROM fact_sources fs JOIN sources s ON s.id=fs.source_id
            WHERE fs.requirement_id LIKE 'req-sl-v4-%'
        ''').fetchall()
        self.assertEqual([(DOC,)], docs)
        self.assertEqual([], self.db.execute('PRAGMA foreign_key_check').fetchall())
        new_annotations = [a for a in self.data['annotations'] if a['id'].startswith('a-sl-v4-')]
        self.assertTrue(new_annotations)
        self.assertTrue(all(a['owners'] for a in new_annotations))

    def test_regular_constraints_preserve_exact_fact_values_and_subjects(self):
        for req in self.data['requirements']:
            if not req['id'].startswith('req-sl-v4-'):
                continue
            facts = {f['id']: f for f in req['structured']['facts']}
            for facet in req['constraints']:
                fact = facts[facet['fact_id']]
                self.assertEqual(fact['value'], facet['value'])
                self.assertEqual(fact['operator'], facet['operator'])
                self.assertEqual(fact['unit'], facet['unit'])
                self.assertEqual(fact['subject']['normalized'], facet['subject_model'])
                self.assertEqual(fact.get('scope'), facet.get('scope'))


if __name__ == '__main__':
    unittest.main()
