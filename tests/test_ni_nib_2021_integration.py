"""Cross-area regressions for the bounded NiB-AUM edition of 1 March 2021."""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
DOC = 'doc-ni-nib-aum-2014-fassung-2021'
CODES = ['BV1', 'BV2', 'BV3', 'AL1', 'AL2', 'AL2.1', 'AL2.2', 'AL3', 'AL4', 'AL5',
         'BS1', 'BS1.1', 'BS1.2', 'BS2', 'BS3', 'BS4', 'BS5', 'BS6', 'BS7', 'BS7.1', 'BS7.2', 'BS8', 'BS9']


def mid(code):
    return 'ni-2014-nib-aum-' + code.lower().replace('.', '-') + '-2021'


class NiBNib2021Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        read = lambda name: json.loads((ROOT / 'data' / (name + '.json')).read_text())
        cls.measures = {c: read('measures/' + mid(c)) for c in CODES}
        cls.requirements = {r['id']: r for r in read('requirements')}
        cls.annotations = {a['id']: a for a in read('annotations')}
        cls.documents = {d['id']: d for d in read('documents')}
        cls.assignments = read('requirement_applicability')['assignments']
        cls.relations = read('relations')
        cls.assertions = [a for a in read('classification_assertions')['assertions']
                          if set(a['measure_ids']) & {mid(c) for c in CODES}]

    def test_enactment_version_period_and_effective_dates_are_distinct(self):
        d = self.documents[DOC]
        self.assertEqual(d['page_count'], 84)
        meta = d['legal_metadata']
        self.assertEqual(meta['enactment_date'], '2015-07-15')
        self.assertEqual(meta['version_date'], '2021-03-01')
        self.assertEqual((meta['version_valid_from'], meta['version_valid_to']), ('2021-03-01', '2023-12-31'))
        self.assertEqual(meta['directive_effective_from'], '2015-01-01')
        self.assertEqual(meta['funding_period_id'], 'p2014')
        for m in self.measures.values():
            self.assertEqual(m['period_id'], 'p2014')
            self.assertEqual(m['legal_metadata']['enactment_date'], '2015-07-15')
            self.assertEqual(m['legal_metadata']['version_date'], '2021-03-01')

    def test_shared_countries_do_not_clone_measures_or_override_county_lists(self):
        self.assertEqual(len({m['id'] for m in self.measures.values()}), 23)
        membership = [(code, region) for code, m in self.measures.items() for region in m['region_ids']]
        self.assertEqual(sum(region == 'NI' for _, region in membership), 23)
        self.assertEqual(sum(region == 'HB' for _, region in membership), 20)
        self.assertEqual({code for code, m in self.measures.items() if m['region_ids'] == ['NI']}, {'BS4', 'BS5', 'BS6'})

    def test_real_aggregate_parents_have_no_extra_payment(self):
        for parent in ['AL2', 'BS1', 'BS7']:
            self.assertEqual(self.measures[parent]['record_scope'], 'program_group')
            self.assertEqual(self.measures[parent]['payments'], [])
        edges = {(r['from'], r['to']) for r in self.relations if r.get('scope') == 'source_hierarchy'}
        for child, parent in [('AL2.1','AL2'), ('AL2.2','AL2'), ('BS1.1','BS1'),
                              ('BS1.2','BS1'), ('BS7.1','BS7'), ('BS7.2','BS7')]:
            self.assertIn((mid(child), mid(parent)), edges)

    def test_water_access_is_one_canonical_rule_for_five_measures(self):
        rid = 'req-ni-nib-2021-common-water-eligibility'
        self.assertIn(rid, self.requirements)
        actual = {code for code, m in self.measures.items() if rid in m['requirement_ids']}
        self.assertEqual(actual, {'BV3', 'AL2.2', 'AL3', 'AL4', 'AL5'})
        targets = {i for a in self.assignments if a['requirement_id'] == rid for i in a['measure_ids']}
        self.assertEqual(targets, {mid(c) for c in actual})

    def test_common_rules_keep_explicit_subsets(self):
        expected = {
            'conservation-area': {'BS3','BS4','BS5','BS6'},
            'revision': {'BS3','BS4','BS5','BS6'},
            'regional-strategy': {'BS3','BS4','BS5','BS6'},
            'nature-authorities': {'BS3','BS4','BS5','BS6'},
            'nature-evaluation': {'BS1','BS1.1','BS1.2','BS2','BS3','BS4','BS5','BS6'},
            'single-commitment': set(CODES) - {'BS8','BS9'},
            'area-sanctions': set(CODES) - {'BV2'},
        }
        for slug, codes in expected.items():
            rid = 'req-ni-nib-2021-common-' + slug
            actual = {code for code, m in self.measures.items() if rid in m['requirement_ids']}
            self.assertEqual(actual, codes, slug)

    def test_ecological_focus_deductions_are_conditional_reductions(self):
        expected = {'AL2.1':75, 'AL2.2':75, 'BS1.1':380, 'BS1.2':380, 'BS2':380,
                    'BS7.1':380, 'BS7.2':380, 'BS8':510, 'BS9':510}
        actual = {}
        for code, m in self.measures.items():
            rows = [p for p in m['payments'] if p['id'].endswith('-oevf-deduction')]
            if rows:
                self.assertEqual(len(rows), 1)
                p = rows[0]
                self.assertEqual((p['kind'], p['unit'], p['period']), ('reduction','ha','year'))
                self.assertIn('gleiche Fläche', p['conditions'])
                self.assertIn('ÖVF', p['conditions'])
                actual[code] = p['amount']
        self.assertEqual(actual, expected)

    def test_annex_sources_are_original_bytes_with_real_physical_pages(self):
        expected = {
            'doc-supp-ni-nib-aum-anlagen-2019': (109, '634b07beefd7449fc49fc8e1cdb897e995f12478415e3e72d3cb8976a9669e34'),
            'doc-supp-ni-nib-aum-aenderung-2020': (20, '2a97c5491ce14eeecf75c5fc69ab060b07f576e6854cbbb206a5528e12873db1'),
            'doc-supp-ni-nib-aum-aenderung-2021': (32, '1072dc1faf36d1a8e18800be6aa8cedc67e72c33bdd25b6e743ae1bd4409e7f9'),
            'doc-supp-de-duev-neufassung-2007': (20, 'a1fc883a7ce2377e92af86346d662ad019b2b7a22d8f7684ab8730c27422bd23'),
        }
        for did, (pages, digest) in expected.items():
            d = self.documents[did]
            self.assertEqual(d['page_count'], pages)
            self.assertEqual(len(d['pages']), pages)
            self.assertEqual(d['sha256'], digest)
            self.assertEqual(hashlib.sha256((ROOT/'web'/d['url']).read_bytes()).hexdigest(), digest)
            self.assertTrue(d['provenance']['download_url'].startswith('https://'))

    def test_annex_definitions_are_shared_and_not_assigned_to_al(self):
        rid = 'req-ni-nib-2021-bs-annex3'
        self.assertIn(rid, self.requirements)
        actual = {code for code, m in self.measures.items() if rid in m['requirement_ids']}
        self.assertTrue(actual)
        self.assertNotIn('BS6', actual)
        self.assertFalse(any(code.startswith('AL') for code in actual))
        self.assertTrue(all(code.startswith('BS') for code in actual))
        docs = {self.annotations[a]['doc'] for a in self.requirements[rid]['source_refs']}
        self.assertEqual(docs, {'doc-supp-ni-nib-aum-anlagen-2019'})

    def test_new_quotes_and_spans_are_source_bound(self):
        for rid, r in self.requirements.items():
            if not rid.startswith('req-ni-nib-2021-'):
                continue
            for fact in r.get('structured', {}).get('facts', []):
                ev = fact['evidence']
                self.assertTrue(ev['source_refs'], fact['id'])
                if 'source_span' in ev:
                    start, end = ev['source_span']['start'], ev['source_span']['end']
                    self.assertEqual(r['text'][start:end], ev['quote'], fact['id'])
                for aid in ev['source_refs']:
                    a = self.annotations[aid]
                    self.assertTrue(a['boxes'])
                    self.assertGreaterEqual(a['page'], 1)
                    self.assertLessEqual(a['page'], self.documents[a['doc']]['page_count'])

    def test_context_review_never_claims_human_approval(self):
        self.assertTrue(self.assertions)
        self.assertEqual({a['scheme'] for a in self.assertions}, {'capri','jrc','jrc_csp','eurostat_animals'})
        for a in self.assertions:
            self.assertEqual(a['context']['review']['human'], 'not_reviewed')
            self.assertNotIn('origin', a['context'])
            self.assertTrue(a['source_refs'])

    def test_bv3_confirmed_application_year_rule_does_not_rewrite_shared_al_water_access(self):
        rid = 'req-ni-nib-2021-bv3-application-context-2019'
        r = self.requirements[rid]
        self.assertEqual(r['review']['status'], 'reviewed_structured')
        self.assertNotEqual(r.get('role'), 'source_context')
        self.assertEqual({c for c,m in self.measures.items() if rid in m['requirement_ids']}, {'BV3'})
        facts = {f['id'].rsplit('-2019-',1)[-1]:f for f in r['structured']['facts']}
        self.assertEqual((facts['applications-new']['value'],facts['applications-new']['operator']), (2019,'gte'))
        self.assertEqual((facts['applications-old']['value'],facts['applications-old']['operator']), (2018,'lte'))
        self.assertEqual(facts['share']['value'], 25)
        self.assertTrue(all('unresolved' not in f.get('scope',{}) for f in facts.values()))
        common = self.requirements['req-ni-nib-2021-common-water-eligibility']
        self.assertIn('10 ha',common['text'])
        for code in ['AL2.2','AL3','AL4','AL5']:
            self.assertIn(common['id'],self.measures[code]['requirement_ids'])
            self.assertNotIn(rid,self.measures[code]['requirement_ids'])

    def test_archived_official_html_is_preserved_with_its_hash_not_invented_pdf_pages(self):
        originals = [
            ('doc-supp-ni-al3-merkblatt-2019','source_archive/ni-al3-2021/official-page-20210411.html','6c274ba28b68ecd79892658d8e39deac89b88933f470daec1154c560768fb32b'),
            ('doc-supp-ni-bv3-merkblatt-2019','source_archive/ni-bv3-2021/official-page-20210410.html','8ef5d990afa5eef33fb77219e08cdc9999bdd676706e9ca459b73712d02b5e9a'),
        ]
        for did,path,digest in originals:
            doc=self.documents[did]
            self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),digest)
            self.assertTrue(any(path in note and digest in note for note in doc['notes']))
            self.assertTrue(any('web.archive.org' in url for url in doc['provenance']['alternative_urls']))
            self.assertEqual(doc['page_count'],1)


if __name__ == '__main__':
    unittest.main()
