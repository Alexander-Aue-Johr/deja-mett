"""Source decisions from the 20 November 2007 BB/BE guideline, physical pp. 1–22."""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'req-bb-kulap-2007-common-'
DOC = 'doc-bb-kulap-2007-fassung-2007'


def load(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))


def evaluate(node, truth):
    if node['op'] == 'fact':
        return truth.get(node['fact_id'], False)
    if node['op'] == 'not':
        return not evaluate(node['arg'], truth)
    return (all if node['op'] == 'all' else any)(evaluate(n, truth) for n in node['args'])


class BrandenburgBerlin2007Common(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.measures = {p.stem: json.loads(p.read_text()) for p in (ROOT / 'data/measures').glob('bb-2007-kulap-*-2007.json')}
        cls.requirements = {r['id']: r for r in load('requirements.json')}
        cls.annotations = {a['id']: a for a in load('annotations.json')}
        cls.assignments = {a['requirement_id']: a for a in load('requirement_applicability.json')['assignments']}

    def req(self, suffix):
        return self.requirements[PREFIX + suffix]

    def facts(self, suffix):
        namespace = 'fact-' + (PREFIX + suffix)[4:] + '-'
        facts = self.req(suffix)['structured']['facts']
        self.assertTrue(all(f['id'].startswith(namespace) for f in facts))
        return {f['id'].removeprefix(namespace): f for f in facts}

    def codes(self, suffix):
        return {self.measures[mid]['code'] for mid in self.assignments[PREFIX + suffix]['measure_ids']}

    def test_ten_measures_with_seven_shared_country_scopes(self):
        self.assertEqual({m['code'] for m in self.measures.values()}, {'A1','A2','A3','A4','A5','B1','B2','B3','C1','C2'})
        self.assertEqual(len(self.measures), 10)
        shared = {'A1','A2','A3','A4','A5','B2','C1'}
        for m in self.measures.values():
            self.assertEqual(m['region_ids'], ['BB','BE'] if m['code'] in shared else ['BB'])
            self.assertEqual((m['period_id'], m['record_scope']), ('p2007','measure'))

    def test_original_bytes_and_edition_are_not_the_print_date(self):
        doc = next(d for d in load('documents.json') if d['id'] == DOC)
        original = (ROOT / 'web' / doc['url']).read_bytes()
        self.assertEqual(hashlib.sha256(original).hexdigest(), '362594d031fbede6632a8f629df04d81663bd46da3a63b0c418771597045f648')
        self.assertEqual(doc['page_count'], 22)
        self.assertEqual(self.facts('document-edition')['edition']['value'], '2007-11-20')
        self.assertIn('1. Januar 2007', self.req('iii2')['text'])
        self.assertIn('31. Dezember 2010', self.req('iii2')['text'])
        self.assertIn('2007 - 2013', self.req('iii1-5')['text'])
        for m in self.measures.values():
            self.assertIn('20.', m['edition'])
            self.assertNotIn('2026', m['edition'])

    def test_common_area_rules_do_not_become_animal_measure_rules(self):
        area = {'A1','A2','A3','A4','A5','B1','B2','B3','C2'}
        self.assertEqual(self.codes('i3-2-1'), area)
        self.assertEqual(self.codes('i3-2-3'), area)
        self.assertEqual(self.codes('i3-2-2'), area | {'C1'})
        f = self.facts('i3-2-2')['max-stocking']
        self.assertEqual((f['value'], f['operator'], f['unit']), (2, 'lte', 'gv/ha'))
        self.assertEqual(f['scope']['area_basis'], 'agricultural_area')

    def test_net_grassland_area_has_three_locally_bound_exceptions(self):
        rule = self.req('i3-2-3')['structured']['rules'][0]
        facts = self.facts('i3-2-3')
        self.assertEqual((rule['kind'], rule['body']['fact_id']), ('unless',facts['no-reduction']['id']))
        self.assertEqual({n['fact_id'] for n in rule['exception']['args']}, {facts[key]['id'] for key in ['holding-change','set-aside','afforestation']})
        self.assertIn('nicht verringert werden darf', facts['no-reduction']['evidence']['quote'])

    def test_c1_special_proof_and_june_stock_date_remain_local(self):
        for suffix in ['iii1-3-c1','iii1-4-c1']:
            self.assertEqual(self.codes(suffix), {'C1'})
        self.assertNotIn('C1', self.codes('iii1-4-area'))
        self.assertIn('per 30. Juni', self.req('iii1-3-c1')['text'])
        self.assertIn('Sachbericht', self.req('iii1-4-c1')['text'])

    def test_force_majeure_notice_uses_working_days_from_ability(self):
        f = self.facts('i5-5')['ten-working-days']
        self.assertEqual((f['value'], f['unit'], f['operator']), (10,'workday','lte'))
        self.assertIn('Handlungsfähigkeit', f['temporal']['relative_to'])
        self.assertEqual(f['temporal']['related_action_ids'], [self.facts('i5-5')['notify']['id']])

    def test_repayment_does_not_survive_force_majeure_or_granted_waiver(self):
        r = next(r for r in self.req('i5-3')['structured']['rules'] if r['id'] == 'rule-bb-kulap-2007-common-i5-3-repayment')
        facts = self.facts('i5-3')
        def holds(truth):
            return evaluate(r['condition'], {facts[key]['id']: value for key, value in truth.items()})
        baseline = {'transfer': True, 'no-take-over': True}
        self.assertTrue(holds(baseline))
        self.assertTrue(holds({**baseline, 'waiver': True}))
        self.assertFalse(holds({**baseline, 'force-majeure': True}))
        self.assertFalse(holds({**baseline, 'waiver-granted': True}))
        self.assertFalse(holds({'transfer': False, 'no-take-over': True}))

    def test_conversion_requires_all_three_conditions(self):
        r = self.req('i5-2')['structured']['rules'][0]
        self.assertEqual(r['condition']['op'], 'all')
        self.assertEqual({n['fact_id'] for n in r['condition']['args']}, {self.facts('i5-2')[key]['id'] for key in ['environment','extension','approval']})

    def test_annex_definitions_do_not_capture_earlier_mentions(self):
        for suffix, expected in [('annex-1-permanent-crops',{16}), ('annex-1-reclamation',{17})]:
            req = self.req(suffix)
            self.assertEqual({self.annotations[a]['page'] for a in req['source_refs']}, expected)
        self.assertEqual(self.codes('annex-1-reclamation'), {'B3'})
        f = self.facts('annex-1-reclamation')
        self.assertEqual((f['reclamation-years']['value'],f['max-agricultural-years']['value']), (7,35))
        self.assertEqual(self.codes('annex-1-orchards'), {'A5'})
        self.assertIn('Mähwiese oder Weide', self.facts('annex-1-orchards')['understorey']['evidence']['quote'])

    def test_conversion_tables_are_definitions_not_holdings(self):
        for suffix, count, unit in [('annex-3-rgv',16,'rgv'), ('annex-4-gve',23,'gv')]:
            req = self.req(suffix)
            self.assertEqual(len(req['structured']['facts']), count)
            self.assertEqual(req['constraints'], [])
            for f in req['structured']['facts']:
                self.assertEqual((f['modality'],f['unit']), ('definition',unit))
                self.assertNotIn('animal_types', f)
        rule = self.req('annex-4-gve')['structured']['rules'][0]
        self.assertEqual(rule['kind'], 'any')
        self.assertEqual(self.facts('annex-4-gve')['pig-whole']['value'], .13)
        self.assertEqual(self.facts('annex-4-gve')['pig-weaners']['value'], .06)
        self.assertEqual(self.facts('annex-4-gve')['pig-other']['value'], .16)

    def test_variety_table_known_areas_are_not_payment_caps(self):
        rows = [r for rid,r in self.requirements.items() if rid.startswith(PREFIX+'annex-5-variety-')]
        self.assertEqual(len(rows),27)
        for r in rows:
            self.assertEqual(self.assignments[r['id']]['measure_ids'], ['bb-2007-kulap-c2-2007'])
            self.assertEqual(r['constraints'], [])
            for f in r['structured']['facts']:
                if f['id'] == 'fact-' + r['id'][4:] + '-known-cultivation':
                    self.assertEqual(f['modality'], 'definition')
        c2 = self.measures['bb-2007-kulap-c2-2007']
        p = next(p for p in c2['payments'] if p['id']=='pay-bb-2007-c2-b-small-lots')
        self.assertEqual((p['amount'],p['unit']), (300,'ha_variety'))

    def test_shared_sources_are_not_fictitious_measure_parents(self):
        fields = []
        for rid,a in self.assignments.items():
            if rid.startswith(PREFIX):
                self.assertEqual(a['scope'],'common')
                self.assertTrue(a['group_id'].startswith('group-bb-kulap-2007-'))
                for kind, singular in [('facts','fact'),('rules','rule')]:
                    for field in self.requirements[rid]['structured'][kind]:
                        self.assertTrue(field['id'].startswith(singular + '-' + rid[4:] + '-'))
                        fields.append(field['id'])
        self.assertEqual(len(fields), len(set(fields)), 'Shared table rows must have unique dashboard field addresses.')
        relations = [r for r in load('relations.json') if r.get('from') in self.measures or r.get('to') in self.measures]
        self.assertEqual(len(relations),2)
        self.assertTrue(all(r['from']=='bb-2007-kulap-a2-2007' for r in relations))
        self.assertEqual({r['to'] for r in relations}, {'bb-2007-kulap-a1-2007','bb-2007-kulap-b2-2007'})


if __name__ == '__main__':
    unittest.main()
