"""Regressions for the source-bound SH GAK contracts, including conflicting originals."""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))


class SchleswigHolsteinVNS2026Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.measures = {m['code']: m for p in (ROOT / 'data/measures').glob('sh-2023-vns-*-2026.json')
                        if (m := json.loads(p.read_text(encoding='utf-8')))}
        cls.requirements = {r['id']: r for r in read('requirements.json')}
        cls.annotations = {a['id']: a for a in read('annotations.json')}
        cls.documents = {d['id']: d for d in read('documents.json')}
        cls.assertions = read('classification_assertions.json')['assertions']
        cls.issues = read('classification_review.json')['open_contexts']
        cls.assignments = read('requirement_applicability.json')['assignments']

    def requirements_for(self, code):
        return [self.requirements[r] for r in self.measures[code]['requirement_ids']]

    def facts_for(self, code):
        return [f for r in self.requirements_for(code) for f in r.get('structured', {}).get('facts', [])]

    def test_five_contracts_do_not_count_payment_options_as_new_measures(self):
        self.assertEqual(set(self.measures), {'FP 6137', 'FP 6147', 'FP 6157', 'FP 6167', 'FP 6177'})
        self.assertEqual([len(self.measures[c]['payments']) for c in sorted(self.measures)], [4, 4, 2, 4, 6])
        for measure in self.measures.values():
            self.assertEqual(measure['region'], 'SH')
            self.assertEqual(measure['period_id'], 'p2023')
            self.assertEqual(measure['record_scope'], 'measure')
            self.assertEqual(measure['extraction_status'], 'partial')
            self.assertTrue(all(p['conditions'] for p in measure['payments']))

    def test_variants_and_eco_deductions_do_not_become_unconditional_total_payments(self):
        expected = {'FP 6137': [390, 420, 860, 890], 'FP 6147': [390, 420, 830, 860],
                    'FP 6157': [2700, 2730], 'FP 6167': [130, 170, 250, 450],
                    'FP 6177': [40, 310, 320, 320, 350, 450]}
        for code, amounts in expected.items():
            self.assertEqual(sorted(p['amount'] for p in self.measures[code]['payments']), amounts)
        for code in ['FP 6137', 'FP 6147', 'FP 6157']:
            deductions = [f for f in self.facts_for(code)
                          if f.get('unit') == 'EUR/ha' and f.get('value') == 250]
            self.assertTrue(deductions, code)
            self.assertTrue(all(f['modality'] == 'consequence' and f.get('conditional') for f in deductions))
        birds = [f for f in self.facts_for('FP 6177')
                 if f.get('unit') == 'EUR/ha' and f.get('value') == 170]
        self.assertTrue(birds)
        self.assertTrue(all('Grünland' in f['scope']['applies_when'] for f in birds))
        hallig = {p['label']: p for p in self.measures['FP 6167']['payments']}
        self.assertEqual(hallig['Mähzuschuss']['kind'], 'addon')
        self.assertEqual(hallig['Gänseduldungszuschlag']['kind'], 'addon')
        self.assertEqual(hallig['Salzwiesenprämie']['kind'], 'variant')
        self.assertIn('keine Addition von 250 und 450', hallig['Salzwiesenprämie']['conditions'])

    def test_grassland_use_allows_grazing_or_mowing_with_only_source_required_removal(self):
        def evaluate(node, satisfied):
            if node['op'] == 'fact':
                return node['fact_id'] in satisfied
            operands = [evaluate(arg, satisfied) for arg in node['args']]
            return any(operands) if node['op'] == 'any' else all(operands)

        cases = [(key, slug, slug != 'erhaltung')
                 for key in ['wertgruenland', 'gruenlandlebensraeume']
                 for slug in ['entwicklung-jahr1', 'entwicklung-jahre3bis5', 'erhaltung']]
        cases.append(('umwandlung', 'jahre2bis5', True))
        for key, slug, removal_required in cases:
            with self.subTest(key=key, phase=slug):
                requirement = self.requirements[f'req-sh-{key}-{slug}-2026']
                facts = requirement['structured']['facts']
                actions = {f['subject']['normalized']['action']: f for f in facts
                           if f['kind'] == 'action'
                           and f['subject']['normalized'].get('action') in {'graze', 'mow', 'remove_cuttings'}}
                self.assertEqual(set(actions), {'graze', 'mow', 'remove_cuttings'}
                                 if removal_required else {'graze', 'mow'})
                rule = requirement['structured']['rules'][0]
                tree = {'op': rule['kind'], 'args': rule['args']}
                valid_dates = {f['id'] for f in facts if f['kind'] == 'date'}
                self.assertFalse(evaluate(tree, valid_dates))
                self.assertTrue(evaluate(tree, valid_dates | {actions['graze']['id']}))
                mowing = valid_dates | {actions['mow']['id']}
                self.assertEqual(evaluate(tree, mowing), not removal_required)
                if removal_required:
                    self.assertTrue(evaluate(tree, mowing | {actions['remove_cuttings']['id']}))
                self.assertTrue(all(f.get('conditional') and f['scope']['applies_when']
                                    for f in actions.values()))
                for action, class_id in [('graze', 'jrc:G1X'), ('mow', 'jrc:G21')]:
                    classifications = [a for a in self.assertions
                                       if a.get('fact_id') == actions[action]['id'] and a['class_id'] == class_id]
                    self.assertEqual(len(classifications), 1)
                    assertion = classifications[0]
                    self.assertEqual(assertion['context']['position'], 'alternative')
                    self.assertTrue(any(c['rule_id'] == rule['id'] and c['alternative']
                                        for c in assertion['rule_context']))
                    if slug != 'entwicklung-jahr1':
                        dates = [f for f in facts if f['kind'] == 'date'
                                 and actions[action]['id'] in f.get('temporal', {}).get('related_action_ids', [])]
                        self.assertEqual(len(dates), 1)
                        self.assertIn('Vertragsjahr' if key == 'umwandlung' else 'Variante',
                                      dates[0]['scope']['applies_when'])
                        without_date = valid_dates - {dates[0]['id']}
                        without_date.add(actions[action]['id'])
                        if removal_required and action == 'mow':
                            without_date.add(actions['remove_cuttings']['id'])
                        self.assertFalse(evaluate(tree, without_date))

    def test_hallig_table_is_not_a_universal_one_gve_per_hectare_rule(self):
        rows = [f for f in self.facts_for('FP 6167') if f.get('unit') == 'GVE/ha']
        expected = {'Gröde': (0.28, 0.7), 'Hooge': (0.56, 1.4), 'Langeneß': (0.44, 1.1),
                    'Nordstrandischmoor': (0.36, 0.9), 'Oland': (0.60, 1.5),
                    'Südfall': (0.48, 1.2), 'Süderoog': (0.20, 0.5)}
        self.assertEqual(len(rows), 14)
        for island, (minimum, maximum) in expected.items():
            pair = {f['operator']: f for f in rows if f['scope']['stocking_region'] == island}
            self.assertEqual(pair['gte']['value'], minimum)
            self.assertEqual(pair['lte']['value'], maximum)
            self.assertTrue(all(f['conditional'] for f in pair.values()))
            self.assertIn('01.06.', pair['gte']['scope']['time_basis'])
            self.assertIn('widersprüchlich', pair['lte']['scope']['time_basis'])

    def test_hallig_contradictions_do_not_turn_into_accepted_fact_rules(self):
        reqs = [r for r in self.requirements_for('FP 6167') if 'quellenkonflikt' in r['id']]
        self.assertEqual(len(reqs), 3)
        for requirement in reqs:
            self.assertEqual(requirement['review']['status'], 'reviewed_ambiguous')
            self.assertFalse(requirement['structured']['facts'])
            self.assertGreaterEqual(len(requirement['source_refs']), 2)
        issues = [x for x in self.issues if x['id'].startswith('open-sh-hallig-')]
        self.assertEqual(len(issues), 3)
        self.assertTrue(all(x['status'] == 'applicability_open' and x['dependency'] for x in issues))

    def test_exemptions_do_not_invert_hallig_prohibitions_and_annual_switch_requires_option(self):
        fill = self.requirements['req-sh-halligprogramm-entwaesserung-2026']['structured']['facts'][1]
        self.assertEqual(fill['operator'], 'prohibited')
        self.assertIn('Baustein Bewirtschaftungsentgelt', fill['scope']['applies_when'])
        self.assertIn('ausgenommen Maßnahmen zum Zwecke des Küstenschutzes', fill['scope']['applies_when'])
        care = self.requirements['req-sh-halligprogramm-pflege-2026']['structured']['facts'][0]
        self.assertEqual(care['operator'], 'prohibited')
        self.assertIn('Baustein Bewirtschaftungsentgelt', care['scope']['applies_when'])
        self.assertIn('sofern keine Ausnahme', care['scope']['applies_when'])
        meadow = self.requirements['req-sh-rastplaetze-maehweide-wahlfreiheit-2026']['structured']['facts']
        self.assertTrue(all('nur bei tatsächlich gewählter Mähweide' in f['scope']['applies_when']
                            for f in meadow[:2]))
        self.assertIn('ausschließlich bei vertraglich gewählter Option Wahlfreiheit',
                      meadow[2]['scope']['applies_when'])
        self.assertIn('kein jährliches Wechselrecht aus fest vereinbarter Mähweide',
                      meadow[2]['scope']['applies_when'])

    def test_rastplatz_stocking_has_both_rgvs_and_animal_equivalents(self):
        requirement = self.requirements['req-sh-rastplaetze-standweide-2026']
        limits = [f for f in requirement['structured']['facts'] if f.get('operator') == 'lte']
        self.assertEqual({f['unit'] for f in limits}, {'RGV/ha', 'head/ha'})
        self.assertTrue(all(f['value'] == 4 for f in limits))
        head_limit = next(f for f in limits if f['unit'] == 'head/ha')
        self.assertIn('3 Mutterschafen', head_limit['scope']['basis'])
        self.assertTrue(all('Standweide' in f['scope']['applies_when'] for f in limits))

    def test_conversion_retention_starts_after_five_year_commitment(self):
        facts = self.facts_for('FP 6157')
        retained = [f for f in facts if f.get('value') == 25 and f.get('unit') == 'year']
        self.assertEqual(len(retained), 1)
        self.assertEqual(retained[0]['operator'], 'gte')
        self.assertIn('nach dem fünften Vertragsjahr', retained[0]['scope']['time_basis'])
        self.assertTrue(any(f.get('value') == 0.3 and f.get('unit') == 'ha' for f in facts))
        exception = self.requirements['req-sh-umwandlung-spaetansaat-ausnahme-2026']
        self.assertTrue(any(f.get('value') == '08-01' for f in exception['structured']['facts']))
        self.assertTrue(all(f.get('conditional') for f in exception['structured']['facts']))

    def test_wild_birds_and_unqualified_cattle_do_not_invent_husbandry_categories(self):
        mids = {m['id'] for m in self.measures.values()}
        rows = [a for a in self.assertions if mids.intersection(a.get('measure_ids', []))]
        forbidden = {'jrc-csp:HENS', 'jrc-csp:OPOU', 'jrc-csp:DCOW', 'jrc-csp:OCAT'}
        self.assertFalse(forbidden & {a['class_id'] for a in rows})
        livestock = [a for a in rows if a['scheme'] == 'eurostat_animals']
        self.assertEqual({a['class_id'] for a in livestock},
                         {'eurostat:animals:A2000', 'eurostat:animals:A4100', 'eurostat:animals:A1100'})
        self.assertTrue(all(a['context']['applicability'] == 'conditional' for a in livestock))
        self.assertTrue(all(a['context']['review']['human'] == 'not_reviewed' for a in rows))

    def test_every_fact_has_current_own_edition_evidence_and_declared_applicability(self):
        scopes = {(mid, a['requirement_id']) for a in self.assignments for mid in a.get('measure_ids', [])}
        for measure in self.measures.values():
            docs = set(measure['source_documents'])
            for rid in measure['requirement_ids']:
                self.assertIn((measure['id'], rid), scopes)
                requirement = self.requirements[rid]
                self.assertEqual(requirement['review']['input_sha256'],
                                 hashlib.sha256(requirement['text'].encode()).hexdigest())
                for fact in requirement['structured']['facts']:
                    evidence = fact['evidence']; span = evidence['source_span']
                    self.assertEqual(evidence['quote'], requirement['text'][span['start']:span['end']])
                    for aid in evidence['source_refs']:
                        anchor = self.annotations[aid]
                        self.assertIn(anchor['doc'], docs)
                        self.assertTrue(1 <= anchor['page'] <= self.documents[anchor['doc']]['page_count'])
                        self.assertTrue(anchor['boxes'] and anchor['text_runs'])
                        page = self.documents[anchor['doc']]['pages'][anchor['page'] - 1]
                        self.assertTrue(all(0 <= box[0] < box[2] <= page['width'] + 1
                                            and 0 <= box[1] < box[3] <= page['height'] + 1
                                            for box in anchor['boxes']))


if __name__ == '__main__':
    unittest.main()
