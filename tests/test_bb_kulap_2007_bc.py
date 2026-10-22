"""Source decisions in KULAP 2007, 20 November 2007, physical pages 9–15.

These regressions protect meaningful scope and denominator distinctions. They
do not claim to prove that every passage of the guideline has been extracted.
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = 'doc-bb-kulap-2007-fassung-2007'


def ast_holds(node, facts):
    """Evaluate supplied compliance facts, without inferring an approval."""
    if node['op'] == 'fact':
        return facts.get(node['fact_id'], False)
    if node['op'] == 'not':
        return not ast_holds(node['arg'], facts)
    if node['op'] == 'all':
        return all(ast_holds(arg, facts) for arg in node['args'])
    if node['op'] == 'any':
        return any(ast_holds(arg, facts) for arg in node['args'])
    raise AssertionError(f"Unexpected AST operator: {node['op']}")


def all_rules_hold(requirement, facts):
    results = []
    for rule in requirement['structured']['rules']:
        if rule['kind'] == 'if':
            result = not ast_holds(rule['condition'], facts) or ast_holds(rule['then'], facts)
        elif rule['kind'] == 'unless':
            result = ast_holds(rule['exception'], facts) or ast_holds(rule['body'], facts)
        elif rule['kind'] == 'require':
            result = ast_holds(rule['body'], facts)
        else:
            result = ast_holds({'op': rule['kind'], 'args': rule['args']}, facts)
        results.append(result)
    return all(results)


class BrandenburgKulap2007BC(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.requirements = {r['id']: r for r in json.loads((ROOT / 'data/requirements.json').read_text())}
        cls.annotations = {a['id']: a for a in json.loads((ROOT / 'data/annotations.json').read_text())}
        cls.measures = {code: json.loads((ROOT / 'data/measures' / f'bb-2007-kulap-{code}-2007.json').read_text())
                        for code in ('b1', 'b2', 'b3', 'c1', 'c2')}

    def req(self, code, slug):
        return self.requirements[f'req-bb-2007-{code}-{slug}']

    def fact(self, code, requirement, slug):
        rid = f'req-bb-2007-{code}-{requirement}'
        fid = f'fact-bb-2007-{code}-{requirement}-{slug}'
        return next(f for f in self.requirements[rid]['structured']['facts'] if f['id'] == fid)

    def test_different_geographic_scope_without_duplicate_measures(self):
        for code in ('b1', 'b3', 'c2'):
            self.assertEqual(self.measures[code]['region_ids'], ['BB'])
        for code in ('b2', 'c1'):
            self.assertEqual(self.measures[code]['region_ids'], ['BB', 'BE'])
        for code, measure in self.measures.items():
            self.assertEqual(measure['code'], code.upper())
            self.assertEqual(measure['period_id'], 'p2007')
            self.assertEqual(measure['record_scope'], 'measure')

    def test_horticulture_variants_and_herbicide_supplement_stay_distinct(self):
        payments = self.measures['b1']['payments']
        self.assertEqual(sorted(p['amount'] for p in payments if p['kind'] == 'variant'), [75, 300, 510])
        addon = next(p for p in payments if p['kind'] == 'addon')
        self.assertEqual(addon['amount'], 150)
        self.assertIn('Dauerkulturen', addon['conditions'])
        ban = self.fact('b1', 'herbicide-addon-condition', 'herbicide-waiver')
        rule = self.req('b1', 'herbicide-addon-condition')['structured']['rules'][0]
        self.assertEqual(rule['kind'], 'if')
        self.assertEqual(rule['then']['fact_id'], ban['id'])
        self.assertIn('zuschlag', ban['scope']['applies_when'].lower())

    def test_horticulture_percentages_have_different_local_denominators(self):
        noncrop = self.fact('b1', 'b-noncrop-greening', 'green-share')
        winter = self.fact('b1', 'b-winter-greening', 'winter-green-share')
        self.assertEqual((noncrop['operator'], noncrop['value'], noncrop['unit']), ('gte', 50, 'percent'))
        self.assertIn('nicht bestellte Flächen', noncrop['scope']['denominator'])
        self.assertEqual((winter['operator'], winter['value']), ('gte', 80))
        self.assertEqual(winter['scope']['denominator'], 'jährlich mit Gemüse bestellte Fläche')
        self.assertIn('nachfolgender Winter', winter['temporal']['within'])
        self.assertNotEqual(noncrop['scope']['denominator'], winter['scope']['denominator'])

    def test_frost_irrigation_exception_belongs_to_daily_water_limit(self):
        limit = self.fact('b1', 'additional-water', 'daily-water')
        self.assertEqual((limit['value'], limit['unit']), (20, 'mm/day'))
        exception = limit['exceptions'][0]
        self.assertEqual(exception['concept'], {'role': 'method', 'id': 'frost_protection_irrigation'})
        self.assertEqual(exception['applies_to'], [limit['subject']['id']])
        self.assertTrue(exception['rule_ids'])
        # It is not an exemption from the separate organic grassland irrigation ban.
        organic_ban = self.fact('b2', 'a-water-melioration', 'irrigation-ban')
        self.assertFalse(organic_ban.get('exceptions'))

    def test_horticulture_exceptions_survive_every_parallel_rule_path(self):
        # PDF p10: fruit thinning is excepted from the B1-a regulator ban;
        # B1-c's exclusive beneficial-organism requirement has a separately
        # confirmed urgent-need exception. Neither is a universal B1 waiver.
        for slug, obligation, exception, permission in (
            ('a-growth-regulators', 'regulator-ban', 'fruit-thinning', 'thinning-permission'),
            ('c-beneficial-organisms', 'beneficial-only', 'urgent-need-confirmed', 'exception-permission'),
        ):
            with self.subTest(requirement=slug):
                req = self.req('b1', slug)
                prefix = f'fact-bb-2007-b1-{slug}-'
                facts = {prefix + 'variant': True, prefix + obligation: False,
                         prefix + exception: True, prefix + permission: True}
                self.assertTrue(all_rules_hold(req, facts))
                facts[prefix + exception] = False
                self.assertFalse(all_rules_hold(req, facts))
                facts[prefix + obligation] = True
                self.assertTrue(all_rules_hold(req, facts))
                facts[prefix + 'variant'] = False
                facts[prefix + obligation] = False
                self.assertTrue(all_rules_hold(req, facts))
                live_rules = {r['id'] for r in req['structured']['rules']}
                subject = self.fact('b1', slug, obligation)
                self.assertTrue(subject['exceptions'])
                self.assertTrue(all(set(e['rule_ids']) <= live_rules
                                    for e in subject['exceptions']))
                # Exception links must describe the permission, not point back
                # to the prohibited/required default branch.
                linked = {r['id']: r for r in req['structured']['rules']}
                for exception_link in subject['exceptions']:
                    for rule_id in exception_link['rule_ids']:
                        self.assertEqual(linked[rule_id]['kind'], 'if')
                        self.assertEqual(linked[rule_id]['then']['fact_id'], prefix + permission)
                self.assertEqual(self.fact('b1', slug, permission)['modality'], 'permission')
                facts[prefix + exception] = True
                facts[prefix + permission] = False
                self.assertTrue(all_rules_hold(req, facts))  # Outside its own variant.

    def test_organic_manure_equivalent_and_stocking_keep_units_and_bases(self):
        manure = self.fact('b2', 'a-manure-limit', 'manure-equivalent')
        holding = self.fact('b2', 'a-holding-stocking', 'holding-density')
        pasture = self.fact('b2', 'a-pasture-stocking', 'pasture-density')
        self.assertEqual((manure['dimension'], manure['unit']), ('manure_equivalent_density', 'gv/ha'))
        self.assertEqual(manure['scope']['denominator'], 'Dauergrünlandfläche')
        self.assertEqual((holding['operator'], holding['value'], holding['max_value'], holding['unit']), ('between', .3, 1.4, 'rgv/ha'))
        self.assertEqual(holding['scope']['denominator'], 'Futterfläche')
        self.assertEqual(pasture['scope']['denominator'], 'jährlich einbezogene Weidefläche')
        self.assertEqual(pasture['unit'], 'rgv/ha')
        self.assertFalse(self.measures['b2'].get('animal_types'))

    def test_organic_grassland_has_local_alternatives_and_no_invented_confirmation(self):
        req = self.req('b2', 'a-annual-use')
        usage = next(r for r in req['structured']['rules'] if r['id'].endswith('-annual-use'))
        self.assertEqual(usage['kind'], 'if')
        self.assertEqual(usage['then']['args'][0]['op'], 'any')
        self.assertEqual(usage['then']['args'][0]['args'][0]['op'], 'all')
        self.assertNotIn('energetische', req['text'])
        self.assertNotIn('bestätigte', req['text'])
        care = self.fact('b2', 'a-annual-use', 'after-mow')
        ordinary_mow = self.fact('b2', 'a-annual-use', 'mow')
        self.assertEqual(care['exception_status'], 'documented')
        self.assertFalse(ordinary_mow.get('exceptions'))
        self.assertEqual(care['exceptions'][0]['applies_to'], [care['subject']['id']])

    def test_organic_extra_care_only_for_exclusive_grazing_without_nature_exception(self):
        # PDF pp11–12: regular mowing is sufficient without grazing aftercare.
        # Contrary nature-conservation grounds waive only the additional care,
        # not the independent annual use and its deadline.
        req = self.req('b2', 'a-annual-use')
        prefix = 'fact-bb-2007-b2-a-annual-use-'
        facts = {prefix + key: True for key in (
            'variant', 'mow', 'remove-cuttings', 'use-cuttings',
            'annual-minimum', 'use-deadline')}
        self.assertTrue(all_rules_hold(req, facts))
        for key in ('mow', 'remove-cuttings', 'use-cuttings'):
            facts[prefix + key] = False
        facts[prefix + 'graze'] = True
        facts[prefix + 'only-grazing'] = True
        self.assertFalse(all_rules_hold(req, facts))
        facts[prefix + 'after-mow'] = True
        facts[prefix + 'care-deadline'] = True
        self.assertTrue(all_rules_hold(req, facts))
        facts[prefix + 'after-mow'] = False
        facts[prefix + 'care-deadline'] = False
        facts[prefix + 'nature-reasons'] = True
        facts[prefix + 'omit-care'] = True
        self.assertTrue(all_rules_hold(req, facts))
        facts[prefix + 'graze'] = False
        self.assertFalse(all_rules_hold(req, facts))
        self.assertTrue(all_rules_hold(req, {}))
        live_rules = {r['id'] for r in req['structured']['rules']}
        for slug in ('after-mow', 'after-mulch'):
            fact = self.fact('b2', 'a-annual-use', slug)
            self.assertTrue(all(set(e['rule_ids']) <= live_rules
                                for e in fact['exceptions']))
            self.assertEqual(fact['exceptions'][0]['rule_ids'],
                             ['rule-bb-2007-b2-a-annual-use-nature-exception'])
        permission = self.fact('b2', 'a-annual-use', 'omit-care')
        self.assertEqual(permission['modality'], 'permission')
        exception_rule = next(r for r in req['structured']['rules']
                              if r['id'].endswith('-nature-exception'))
        self.assertEqual(exception_rule['then']['fact_id'], permission['id'])

    def test_permanent_crop_stock_is_seventy_percent_of_selected_reference(self):
        req = self.req('b2', 'd-tree-density')
        share = self.fact('b2', 'd-tree-density', 'minimum-reference-share')
        self.assertEqual((share['operator'], share['value'], share['unit']), ('gte', 70, 'percent'))
        self.assertEqual(share['scope']['denominator'], 'Richtwert der jeweiligen Wuchsform')
        references = [f for f in req['structured']['facts'] if f['modality'] == 'definition']
        self.assertEqual(sorted(f['value'] for f in references), [70, 195, 290, 700, 2300])
        self.assertTrue(all(f['operator'] == 'eq' for f in references))
        self.assertEqual(req['structured']['rules'][0]['then']['args'][1]['op'], 'any')

    def test_reclamation_cultivation_and_legume_share_do_not_become_seed_constraints(self):
        duration = self.fact('b3', 'four-year-cultivation', 'cultivation-duration')
        self.assertEqual((duration['value'], duration['unit']), (4, 'year'))
        follow = self.fact('b3', 'four-year-cultivation', 'root-crop-successor-ban')
        self.assertEqual(follow['modality'], 'prohibition')
        self.assertEqual(follow['scope']['role'], 'Folgefrucht')
        share = self.fact('b3', 'mixture-legume-share', 'legume-share')
        self.assertEqual((share['value'], share['unit']), (40, 'percent'))
        self.assertEqual(share['scope']['denominator'], 'Leguminosen-Gras-Gemenge im Bestand')
        self.assertIn('Kein ausdrücklicher', share['scope']['unresolved'])

    def test_livestock_rates_preserve_litter_head_and_gve(self):
        payments = {p['id'].removeprefix('pay-bb-2007-c1-'): p for p in self.measures['c1']['payments']}
        expected = {'a-litter': (80, 'litter'), 'a-boar': (55, 'head'), 'b': (25, 'head'), 'c': (170, 'gv'), 'd': (140, 'head')}
        self.assertEqual({k: (v['amount'], v['unit']) for k, v in payments.items()}, expected)
        for payment in payments.values():
            self.assertEqual(payment['period'], 'year')
            self.assertTrue(any(self.annotations[a]['doc'] == DOC and self.annotations[a]['page'] == 15 for a in payment['source_refs']))
        rule = self.req('c1', 'breeding-participation')['structured']['rules'][0]
        self.assertEqual(rule['args'][0]['op'], 'any')
        self.assertEqual(rule['args'][0]['args'][0]['op'], 'all')

    def test_crop_genetic_resource_supplement_cap_is_per_holding(self):
        payments = self.measures['c2']['payments']
        base = next(p for p in payments if p['kind'] == 'base')
        addon = next(p for p in payments if p['kind'] == 'addon')
        cap = next(p for p in payments if p['kind'] == 'cap')
        self.assertEqual((base['amount'], addon['amount'], cap['amount']), (150, 300, 400))
        self.assertEqual((cap['basis'], cap['unit']), ('operation', 'operation'))
        self.assertIn('Sorte/Art und Hektar', addon['conditions'])
        self.assertIn('ausschließlich für C2 b', cap['conditions'])

    def test_twenty_years_is_lapsed_variety_protection_not_cultivation_duration(self):
        age = self.fact('c2', 'eligible-historical-varieties', 'lapsed-protection-duration')
        self.assertEqual((age['operator'], age['value'], age['unit']), ('gte', 20, 'year'))
        self.assertEqual(age['temporal']['relative_to'], 'Auflassung des Sortenschutzes')
        cap = self.fact('c2', 'variety-list-area-cap', 'individual-area-cap')
        self.assertEqual(cap['kind'], 'category')
        self.assertEqual(cap['scope']['basis'], 'je Sorte und Unternehmen')

    def test_specific_evidence_preserves_exact_current_text_and_pdf_identity(self):
        for req in self.requirements.values():
            if not req['id'].startswith(('req-bb-2007-b1-', 'req-bb-2007-b2-', 'req-bb-2007-b3-', 'req-bb-2007-c1-', 'req-bb-2007-c2-')):
                continue
            for fact in req['structured']['facts']:
                ev = fact['evidence']
                span = ev['source_span']
                self.assertEqual(req['text'][span['start']:span['end']], ev['quote'])
                self.assertEqual(ev['alignment_coverage'], 1)
                self.assertTrue(ev['source_refs'])
                for aid in ev['source_refs']:
                    annotation = self.annotations[aid]
                    self.assertEqual(annotation['doc'], DOC)
                    self.assertTrue(annotation['text_runs'])
                    self.assertGreaterEqual(annotation['page'], 9)
                    self.assertLessEqual(annotation['page'], 14)


if __name__ == '__main__':
    unittest.main()
