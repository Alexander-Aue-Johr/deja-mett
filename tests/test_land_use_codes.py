"""Reviewed table NC values remain exact and local to their source statement."""
import copy
import json
import unittest
from pathlib import Path

from tools.classification_context import _land_use_codes
from tools.land_use_codes import structured_land_use_codes
from tools.validate_compact_facts import validate_compact_facts


def fixture(value='020'):
    text = 'NC Bezeichnung\n020 Gemüse 300 Euro\n441 – 443 Grünland\n451 Wiesen'
    fact = {'id': 'table-nc', 'kind': 'category', 'operator': 'eq',
            'modality': 'condition', 'value': value,
            'subject': {'id': 'land_use_code', 'label': 'Nutzcode', 'normalized': {
                'version': '2', 'status': 'grouped', 'mapping_status': 'partial', 'topic': 'land_use'}},
            'evidence': {'source_refs': ['table'], 'quote': text,
                         'source_span': {'start': 0, 'end': len(text)}}}
    requirement = {'id': 'row', 'text': text, 'structured': {'facts': [fact]}}
    return requirement, fact


class StructuredLandUseCodeTests(unittest.TestCase):
    def test_nc_column_heading_and_typed_cell_preserve_leading_zero(self):
        requirement, fact = fixture()
        self.assertEqual(structured_land_use_codes(fact, requirement), (['020'], []))
        self.assertEqual(_land_use_codes({'fact_id': fact['id']}, requirement, {}), ['020'])
        self.assertEqual(validate_compact_facts({'requirements': [requirement]}), [])

    def test_no_neighboring_row_or_payment_number_leaks_into_projection(self):
        requirement, fact = fixture()
        sibling = copy.deepcopy(fact)
        sibling.update(id='unbound', value='451')
        requirement['structured']['facts'].append(sibling)
        self.assertEqual(_land_use_codes({'fact_id': fact['id']}, requirement,
                                        {'table': {'quote': 'NC 777'}}), ['020'])

    def test_ranges_are_source_tokens_without_expansion(self):
        requirement, fact = fixture('441-443')
        self.assertEqual(structured_land_use_codes(fact, requirement), (['441–443'], []))
        fact['value'] = '443'
        self.assertTrue(structured_land_use_codes(fact, requirement)[1])
        fact.update(operator='not_in', value=['020', '441–443'])
        self.assertEqual(structured_land_use_codes(fact, requirement), (['020', '441–443'], []))

    def test_official_culture_and_use_heading_identifies_its_code_column(self):
        requirement, fact = fixture('573')
        text = 'Kulturart / Nutzung* Code\nUferrandstreifenprogramm (HALM 2 C.3.6) 573'
        requirement['text'] = text
        fact['evidence'].update(quote=text, source_span={'start': 0, 'end': len(text)})
        self.assertEqual(structured_land_use_codes(fact, requirement), (['573'], []))
        self.assertEqual(_land_use_codes({'fact_id': fact['id']}, requirement, {}), ['573'])

        # A correct heading elsewhere in the requirement cannot repair an
        # unbound fact quotation; the evidence must still include the heading.
        start = text.index('Uferrand')
        fact['evidence'].update(quote=text[start:], source_span={'start': start, 'end': len(text)})
        self.assertTrue(structured_land_use_codes(fact, requirement)[1])

    def test_generic_code_heading_does_not_prove_a_land_use_code(self):
        requirement, fact = fixture('573')
        text = 'Code\nProgrammvariante 573'
        requirement['text'] = text
        fact['evidence'].update(quote=text, source_span={'start': 0, 'end': len(text)})
        self.assertEqual(structured_land_use_codes(fact, requirement)[0], [])
        self.assertTrue(structured_land_use_codes(fact, requirement)[1])

    def test_invalid_mapping_never_replaces_exact_evidence(self):
        for mutate in [
            lambda f: f.update(kind='quantity'),
            lambda f: f.update(value=20),
            lambda f: f.update(value='021'),
            lambda f: f.update(value='20'),
            lambda f: f.update(operator='gte'),
            lambda f: f['subject']['normalized'].update(topic='payments'),
            lambda f: f['evidence']['source_span'].update(start=1),
            lambda f: f['evidence'].update(quote='NC 020'),
        ]:
            requirement, fact = fixture()
            mutate(fact)
            with self.subTest(fact=fact):
                codes, errors = structured_land_use_codes(fact, requirement)
                self.assertEqual(codes, [])
                self.assertTrue(errors)
                self.assertTrue(validate_compact_facts({'requirements': [requirement]}))

    def test_header_must_belong_to_the_same_bound_quote(self):
        requirement, fact = fixture()
        start = requirement['text'].index('020')
        fact['evidence'].update(quote=requirement['text'][start:],
                                source_span={'start': start, 'end': len(requirement['text'])})
        self.assertTrue(structured_land_use_codes(fact, requirement)[1])
        self.assertEqual(_land_use_codes({'fact_id': fact['id']}, requirement,
                                        {'table': {'quote': requirement['text']}}), [])

    def test_arbitrary_number_categories_cannot_claim_nc_semantics(self):
        requirement, fact = fixture('300')
        fact['subject']['id'] = 'payment'
        self.assertEqual(structured_land_use_codes(fact, requirement), ([], []))
        self.assertEqual(_land_use_codes({'fact_id': fact['id']}, requirement, {}), [])

    def test_schema_rejects_numeric_codes_that_would_drop_leading_zero(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest('optional jsonschema not installed')
        schema = json.loads((Path(__file__).resolve().parents[1] / 'schema/catalog.schema.json').read_text())
        validator = jsonschema.Draft202012Validator({'$defs': schema['$defs'], '$ref': '#/$defs/fact'})
        _, fact = fixture()
        self.assertEqual(list(validator.iter_errors(fact)), [])
        fact['value'] = 20
        self.assertTrue(list(validator.iter_errors(fact)))


if __name__ == '__main__':
    unittest.main()
