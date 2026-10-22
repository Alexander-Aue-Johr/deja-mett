"""Source-meaning regressions for NiB-AUM BS, edition 01.03.2021.

Run against canonical project data after copying this file into tests/.
For the isolated authoring fragment set DEJA_METT_BS_FRAGMENT to fragment.json.
"""
import json
import os
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'ni-2014-nib-aum-'

def mid(code):
    return PREFIX + code.lower().replace('.', '-') + '-2021'

def req(code):
    return 'req-ni-nib-2021-' + code

class NiBAumBS2021(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fragment = os.environ.get('DEJA_METT_BS_FRAGMENT')
        if fragment:
            data = json.loads(Path(fragment).read_text())
            cls.measures = {m['id']: m for m in data['measures']}
            cls.requirements = {r['id']: r for r in data['requirements']}
            cls.assignments = data['assignments']
            cls.assertions = data['assertions']
            cls.relations = data['relations']
        else:
            cls.measures = {m['id']: m for path in (ROOT/'data/measures').glob('*.json') for m in [json.loads(path.read_text())]}
            cls.requirements = {r['id']: r for r in json.loads((ROOT/'data/requirements.json').read_text())}
            cls.assignments = json.loads((ROOT/'data/requirement_applicability.json').read_text())['assignments']
            cls.assertions = json.loads((ROOT/'data/classification_assertions.json').read_text())['assertions']
            cls.relations = json.loads((ROOT/'data/relations.json').read_text())

    def facts(self, key):
        return self.requirements[req(key)]['structured']['facts']

    def fact(self, key, name):
        return next(f for f in self.facts(key) if f['id'] == 'fact-ni21-' + key + '-' + name)

    def test_true_codes_and_single_base_payment(self):
        expected = {'BS1', 'BS1.1', 'BS1.2', 'BS2', 'BS3', 'BS4', 'BS5', 'BS6', 'BS7', 'BS7.1', 'BS7.2', 'BS8', 'BS9'}
        actual = {m['code'] for m in self.measures.values() if m['id'].startswith(PREFIX+'bs') and m['id'].endswith('-2021')}
        self.assertEqual(actual, expected)
        for code in ['BS1', 'BS7']:
            self.assertFalse(self.measures[mid(code)]['payments'])
        child = self.measures[mid('BS1.2')]
        self.assertFalse(any(p['kind']=='base' for p in child['payments']))
        self.assertEqual({p['amount'] for p in child['payments'] if p['kind']=='cap'}, {975})
        relation = next(r for r in self.relations if r['id']=='rel-ni21-bs1-2-extends-bs1-1')
        self.assertEqual(set(relation['combination']['payment_ids']), {'pay-ni21-bs1-1-51-1','pay-ni21-bs1-2-55-1'})
        self.assertTrue(any(a['scope']=='parent' and mid('BS1.2') in a['measure_ids'] and a['requirement_id']==req('bs1-1-51-3') for a in self.assignments))

    def test_area_shares_keep_their_distinct_denominators(self):
        winter = self.fact('bs1-1-53-8', 'winter-share')
        mosaic = self.fact('bs1-2-57-1', 'sown-share')
        cut = self.fact('bs2-61-8', 'cut-share')
        self.assertEqual((winter['value'], winter['operator'], winter['scope']['denominator']), (30,'gte','insgesamt bestehende Verpflichtung'))
        self.assertEqual((mosaic['value'], mosaic['max_value'], mosaic['scope']['denominator']), (50,70,'jede betreffende Fläche'))
        self.assertEqual((cut['value'], cut['max_value'], cut['scope']['denominator']), (30,70,'jeder Blühstreifen bzw. jede Blühfläche'))
        self.assertEqual(self.fact('bs1-1-53-8','removal')['temporal']['year_offset'],1)
        self.assertEqual(self.fact('bs2-61-9','window')['max_value'],'04-01')

    def test_bs5_mixture_years_do_not_turn_every_year_into_two_simultaneous_crops(self):
        frequency = self.fact('bs5-73-3','twice')
        self.assertEqual((frequency['value'], frequency['unit'], frequency['temporal']['period']), (2,'year',{'value':5,'unit':'year'}))
        rules = self.requirements[req('bs5-73-3')]['structured']['rules']
        crop_rule = next(r for r in rules if r['id'].endswith('-crop-options'))
        self.assertEqual(crop_rule['kind'], 'any')
        self.assertEqual(len(crop_rule['args']),2)
        self.assertEqual(self.fact('bs5-73-3-1','forbidden-window')['value'],'04-16')
        self.assertEqual(self.fact('bs5-73-3-1','forbidden-window')['max_value'],'07-15')
        self.assertEqual(self.fact('bs5-73-3-2-1','earliest')['value'],'08-01')

    def test_bs6_rest_geometry_and_establishment_exception(self):
        share = self.fact('bs6-77-5','rest-share'); width = self.fact('bs6-77-5','rest-width')
        self.assertEqual((share['value'],share['max_value'],share['unit']),(20,50,'percent'))
        self.assertEqual((width['value'],width['max_value'],width['unit']),(2,15,'m'))
        self.assertEqual(self.fact('bs6-77-5','rest-end')['value'],'08-16')
        self.assertEqual(self.fact('bs6-77-4','once-first')['value'],1)
        self.assertEqual(self.fact('bs6-77-4','first-date')['value'],'07-31')
        self.assertNotIn(req('bs-annex3'),self.measures[mid('BS6')]['requirement_ids'])

    def test_bs7_subcodes_have_distinct_eligibility(self):
        erosion = self.measures[mid('BS7.1')]['requirement_ids']; water = self.measures[mid('BS7.2')]['requirement_ids']
        self.assertIn(req('bs7-80-2'),erosion); self.assertNotIn(req('bs7-80-2'),water)
        self.assertIn(req('bs7-80-3'),water); self.assertNotIn(req('bs7-80-3'),erosion)
        for code, amount in [('BS7.1',760),('BS7.2',540)]:
            self.assertEqual([p['amount'] for p in self.measures[mid(code)]['payments'] if p['kind']=='base'],[amount])
        fertiliser = self.fact('bs7-81-4','no-fertiliser')
        self.assertEqual(fertiliser['exceptions'][0]['concept'],{'role':'action','id':'lime'})
        self.assertFalse(fertiliser['exceptions'][0]['conditional'])
        tolerance=self.fact('bs7-81-5','water-maintenance')
        self.assertEqual(tolerance['modality'],'permission')
        self.assertNotIn('action',tolerance['subject']['normalized'])

    def test_hedge_commitment_is_separate_from_permanent_removal_ban(self):
        for key in ['bs8-85-5','bs9-89-4']:
            self.assertEqual((self.fact(key,'seven-years')['value'],self.fact(key,'seven-years')['unit']),(7,'year'))
        for key in ['bs8-85-6','bs9-89-5']:
            self.assertEqual(self.fact(key,'permanent-ban')['modality'],'prohibition')
            self.assertIn('dauerhaft',self.fact(key,'permanent-ban')['temporal']['within'])
        self.assertEqual(self.fact('bs8-85-1','rows')['value'],3)
        self.assertFalse(any(f['id'].endswith('-rows') for f in self.facts('bs9-89-1')))

    def test_annex3_and_expanded_positive_list_have_explicit_scope(self):
        attached = {mid_ for a in self.assignments if a['requirement_id']==req('bs-annex3') for mid_ in a['measure_ids']}
        self.assertNotIn(mid('BS6'),attached)
        self.assertIn(mid('BS3'),attached)
        self.assertEqual(self.fact('bs-annex5a','unlisted')['applies_to']['measure_codes'],['BS3'])
        self.assertTrue(any('Calciumcarbonat' in v for v in self.fact('bs-annex5b','additions')['value']))
        self.assertNotIn(req('bs-annex5b'),self.measures[mid('BS3')]['requirement_ids'])

    def test_seed_recipe_weights_and_table_rows(self):
        species=[f for f in self.facts('bs-annex2') if f['id'].split('-')[-1].startswith('species')]
        self.assertEqual(len(species),29)
        for group,total,count in [('wild',70,21),('crop',30,12)]:
            rows=[f for f in self.facts('bs-annex4') if f['id'].startswith('fact-ni21-bs-annex4-'+group+'-') and f['id'].split('-')[-1].isdigit()]
            self.assertEqual(len(rows),count);self.assertAlmostEqual(sum(f['value'] for f in rows),total)
        for annex in ['6','7']:
            for mix in range(1,5):
                rows=[f for f in self.facts('bs-annex'+annex) if '-mix'+str(mix)+'-part' in f['id']]
                self.assertEqual(sum(f['value'] for f in rows),100)
                self.assertTrue(all(f['scope']['denominator']=='Gesamtgewicht der Saatmischung' for f in rows))

    def test_species_are_conservation_or_seed_context_not_livestock(self):
        bs={mid(c) for c in ['BS1','BS1.1','BS1.2','BS2','BS3','BS4','BS5','BS6','BS7','BS7.1','BS7.2','BS8','BS9']}
        assertions=[a for a in self.assertions if bs.intersection(a['measure_ids'])]
        animals=[a for a in assertions if a['scheme']=='eurostat_animals']
        self.assertTrue(animals)
        self.assertTrue(all(a['class_id'] is None and a['context']['role']=='conservation_target' for a in animals))
        self.assertFalse(any(a['class_id']=='jrc:L152' for a in assertions))
        self.assertFalse(any(a.get('requirement_id','').startswith(req('bs-annex')) and a['scheme'] in ['capri','jrc_csp','eurostat_animals'] and a['class_id'] for a in assertions))
        self.assertTrue(all(a['context']['review']['human']=='not_reviewed' for a in assertions))

    def test_geography_is_not_mechanically_duplicated(self):
        for code in ['BS4','BS5','BS6']:
            self.assertEqual(self.measures[mid(code)]['region_ids'],['NI'])
        self.assertEqual(self.measures[mid('BS9')]['region_ids'],['NI','HB'])
        rules=self.requirements[req('bs9-88-2')]['structured']['rules']
        self.assertEqual(rules[0]['kind'],'if')
        self.assertEqual(rules[0]['condition']['fact_id'],'fact-ni21-bs9-88-2-ni')

if __name__=='__main__':
    unittest.main()
