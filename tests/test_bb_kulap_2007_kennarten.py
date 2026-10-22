"""Historical A2 indicator list: conditional survey choices, never crop labels.

These regressions protect the source decisions. Passing them does not replace
visual checking of the original flyer or prove complete source extraction.
"""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
DOC = 'doc-supp-bb-kennarten-2007'
MID = 'bb-2007-kulap-a2-2007'
PREFIX = 'req-bb-kulap-2007-a2-supp-'


def read(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))


def evaluate(node, true_facts):
    if node['op'] == 'fact':
        return node['fact_id'] in true_facts
    if node['op'] == 'not':
        return not evaluate(node['arg'], true_facts)
    results = [evaluate(x, true_facts) for x in node['args']]
    return any(results) if node['op'] == 'any' else all(results)


class BrandenburgKennarten2007Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reqs = {r['id'].removeprefix(PREFIX): r for r in read('requirements.json') if r['id'].startswith(PREFIX)}
        cls.document = next(d for d in read('documents.json') if d['id'] == DOC)
        cls.annotations = {a['id']: a for a in read('annotations.json') if a['doc'] == DOC}
        cls.measure = read('measures/' + MID + '.json')
        cls.applicability = read('requirement_applicability.json')

    def facts(self, slug):
        prefix = 'fact-bb-kulap-2007-a2-supp-' + slug + '-'
        return {f['id'].removeprefix(prefix): f for f in self.reqs[slug]['structured']['facts']}

    def test_document_is_the_2007_two_page_original_not_an_undated_draft(self):
        self.assertEqual(self.document['page_count'], 2)
        self.assertEqual(self.document['provenance']['edition'], '1. Auflage, 2007')
        self.assertIn('MLUV', self.document['provenance']['publisher'])
        self.assertEqual(self.document['sha256'], '4b5ebf1f290ae8e8713f1ab5ee4cabd60c6198296decc7221b233a4154f6b408')
        pdf = ROOT / 'web' / self.document['url']
        self.assertEqual(hashlib.sha256(pdf.read_bytes()).hexdigest(), self.document['sha256'])

    def test_twenty_seven_options_keep_historical_groups_and_exclusion(self):
        facts = self.facts('catalogue')
        items = {k: f for k, f in facts.items() if k.startswith('item-')}
        self.assertEqual(set(items), {f'item-{i:02}' for i in range(1, 28)})
        self.assertEqual(items['item-20']['value'], 'Wiesen-Rotklee')
        self.assertEqual(items['item-21']['value'], 'Gamander-Ehrenpreis')
        self.assertEqual(items['item-24']['value'], 'Klein- und Mittelseggen (ohne Behaarte Segge)')
        self.assertTrue(items['item-03']['scope']['catalogue_group'])
        self.assertTrue(items['item-24']['scope']['catalogue_group'])
        self.assertFalse(items['item-20']['scope']['catalogue_group'])
        for item in items.values():
            self.assertTrue(item['conditional'])
            self.assertEqual(item['modality'], 'definition')
            self.assertEqual(item['subject']['normalized']['object'], 'indicator_species')
            self.assertNotIn('action', item['subject']['normalized'])
        exact = self.facts('group-definition')['exact-species']
        self.assertEqual(exact['modality'], 'permission')
        self.assertIn('nicht erforderlich', exact['evidence']['quote'])

    def test_four_is_required_in_each_section_not_summed_across_the_field(self):
        facts = self.facts('method')
        for name in ['default-four', 'short-four', 'small-four']:
            f = facts[name]
            self.assertEqual((f['operator'], f['value'], f['unit']), ('gte', 4, 'species'))
            self.assertEqual(f['scope']['basis'], 'each_transect_section')
        self.assertEqual(facts['different-per-section']['modality'], 'permission')
        self.assertEqual(facts['default-sections']['value'], 3)
        self.assertEqual(facts['default-length']['value'], 100)
        self.assertTrue(facts['default-width']['scope']['approximate'])
        self.assertEqual(facts['exclude-margins']['modality'], 'prohibition')

    def test_small_field_rule_suspends_both_longer_methods(self):
        facts = self.facts('method')
        rules = {r['id'].split('supp-method-')[-1]: r for r in self.reqs['method']['structured']['rules']}
        self.assertEqual((facts['short-300']['operator'], facts['short-300']['value']), ('lt', 300))
        self.assertEqual((facts['short-200']['operator'], facts['short-200']['value']), ('lt', 200))
        self.assertEqual((facts['small-area']['operator'], facts['small-area']['value'], facts['small-area']['unit']), ('lt', 1, 'ha'))
        tiny = {facts['small-area']['id'], facts['short-300']['id'], facts['short-200']['id']}
        self.assertFalse(evaluate(rules['standard']['condition'], tiny))
        self.assertFalse(evaluate(rules['short']['condition'], tiny))
        self.assertFalse(evaluate(rules['very-short']['condition'], tiny))
        self.assertTrue(evaluate(rules['small']['condition'], tiny))
        self.assertEqual((facts['small-sections']['value'], facts['small-length']['value'], facts['small-width']['value']), (2, 50, 2))
        for name in ['default-length', 'short-length']:
            ex = facts[name]['exceptions'][0]
            self.assertEqual(ex['applies_to'], [facts[name]['subject']['id']])
            self.assertIn(facts['small-area']['id'], ex['condition_fact_ids'])

    def test_flowering_is_identification_help_and_2008_does_not_rewrite_a2(self):
        flowering = [f for k, f in self.facts('catalogue').items() if k.startswith('flowering-')]
        self.assertEqual(len(flowering), 27)
        for fact in flowering:
            self.assertEqual(fact['kind'], 'category')
            self.assertEqual(fact['modality'], 'definition')
            self.assertNotIn('temporal', fact)
        self.assertEqual(self.facts('option-start')['start-2008']['value'], 2008)
        self.assertIn('20. November 2007', self.measure['edition'])
        self.assertEqual(self.measure['period_id'], 'p2007')
        self.assertEqual(self.measure['region_ids'], ['BB', 'BE'])

    def test_supplement_is_bound_only_to_a2_and_never_assigns_all_crop_classes(self):
        rids = {r['id'] for r in self.reqs.values()}
        rows = [a for a in self.applicability['assignments'] if a['requirement_id'] in rids]
        self.assertEqual({a['requirement_id'] for a in rows}, rids)
        for row in rows:
            self.assertEqual(row['measure_ids'], [MID])
            self.assertEqual(row['scope'], 'common')
        self.assertTrue(rids <= set(self.measure['requirement_ids']))
        for assertion in read('classification_assertions.json')['assertions']:
            if set(assertion.get('source_refs', [])) & self.annotations.keys():
                self.assertEqual(assertion['context']['source_kind'], 'linked_source')
                self.assertNotIn(assertion['context']['role'], {'funding_object', 'management'})
        for req in self.reqs.values():
            for fact in req['structured']['facts']:
                ev = fact['evidence']; span = ev['source_span']
                self.assertEqual(ev['quote'], req['text'][span['start']:span['end']])
                self.assertTrue(set(ev['source_refs']) <= self.annotations.keys())


if __name__ == '__main__':
    unittest.main()
