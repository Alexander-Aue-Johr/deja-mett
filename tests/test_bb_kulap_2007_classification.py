"""Preserve source-specific taxonomy boundaries in the KULAP 20.11.2007 edition.

The cases protect funding alternatives, canopy/understorey, units of livestock,
and the difference between an optional premium and a compulsory activity.
"""
from pathlib import Path
import unittest
from tools.build_catalog import load_catalogue

ROOT = Path(__file__).resolve().parents[1]


class BrandenburgKULAP2007ClassificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_catalogue(ROOT)
        cls.assertions = {a['id']: a for a in cls.data['classification_assertions']['assertions']}
        cls.contexts = cls.data['classification_context_index']['by_measure']
        cls.requirements = {r['id']: r for r in cls.data['requirements']}
        cls.annotations = {a['id']: a for a in cls.data['annotations']}

    def records(self, code, class_id=None, fact_id=None):
        mid = f'bb-2007-kulap-{code}-2007'
        return [(self.assertions[aid], ctx) for aid, ctx in self.contexts[mid].items()
                if (class_id is None or self.assertions[aid]['class_id'] == class_id)
                and (fact_id is None or self.assertions[aid].get('fact_id') == fact_id)]

    def test_dung_equivalent_is_not_a_livestock_density_requirement(self):
        fid = 'fact-bb-kulap-2007-a1-manure-limit-limit'
        rows = [a for a, _ in self.records('a1', fact_id=fid) if a['scheme'] == 'jrc']
        self.assertEqual({'jrc:F122'}, {a['class_id'] for a in rows})
        holding = self.records('a1', 'jrc:A8', 'fact-bb-kulap-2007-a1-holding-stocking-range')
        pasture = self.records('a1', 'jrc:G132', 'fact-bb-kulap-2007-a1-pasture-stocking-maximum')
        self.assertTrue(holding)
        self.assertTrue(pasture)
        self.assertFalse(self.records('a4', 'jrc:G131'))
        self.assertTrue(self.records('a4', 'jrc:A8', 'fact-bb-kulap-2007-a4-stocking-holding-min'))

    def test_synthetic_fertiliser_is_not_all_mineral_or_all_fertiliser(self):
        for code in ['a1', 'a2', 'a5']:
            own = [a for a, ctx in self.records(code) if ctx['origin'] == 'measure']
            self.assertTrue(any(a['class_id'] == 'jrc:F1X' for a in own))
            self.assertFalse({'jrc:F11X', 'jrc:F112'} & {a['class_id'] for a in own})
        manure = self.records('a2', 'jrc:F113')
        self.assertTrue(manure)
        for a, ctx in manure:
            self.assertEqual('conditional', ctx['applicability'])
            self.assertTrue(a['rule_context'])
            self.assertIn('besonders extensiv', a['context']['qualification'].lower())

    def test_rgv_tables_do_not_prove_specific_livestock_or_grazing_aggregate(self):
        # This edition's RGV table also includes farmed deer, llamas and alpacas.
        # Eurostat A0011 has a different scope; only broad livestock is justified.
        for code in ['a1', 'a2', 'a3', 'a4', 'a5', 'b1', 'b2', 'b3', 'c2']:
            rows = [a for a, ctx in self.records(code)
                    if a['scheme'] == 'eurostat_animals' and ctx['origin'] == 'measure']
            self.assertTrue(all(a['class_id'] in {None, 'eurostat:animals:A0010'} for a in rows))
        for code in ['a1', 'a4']:
            self.assertTrue(self.records(code, 'eurostat:animals:A0010'))
            self.assertFalse(self.records(code, 'eurostat:animals:A0011'))

    def test_streuobst_separates_fruit_trees_from_the_grassland_understorey(self):
        orch = self.records('a5', 'jrc-csp:ORCH')
        grass = self.records('a5', 'jrc-csp:GRAS')
        self.assertTrue(orch)
        self.assertTrue(grass)
        self.assertTrue(all(a['requirement_id'].endswith('-funding-subject') for a, _ in orch))
        self.assertTrue(all(a['requirement_id'].endswith('-understorey-use') for a, _ in grass))
        self.assertTrue(all(c['default_visible'] for _, c in orch + grass))
        self.assertTrue(self.records('a5', 'jrc:L41'))
        # L113/L114 are explicitly non-productive isolated trees in the JRC definition.
        self.assertFalse(self.records('a5', 'jrc:L113'))
        self.assertFalse(self.records('a5', 'jrc:L114'))

    def test_mowing_alternative_and_optional_mower_are_distinct(self):
        for code, slug in [('a1', 'annual-use'), ('a3', 'annual-use'), ('a5', 'understorey-use')]:
            for name, cid in [('mow', 'jrc:G21'), ('graze', 'jrc:G11')]:
                rows = self.records(code, cid, f'fact-bb-kulap-2007-{code}-{slug}-{name}')
                self.assertTrue(rows)
                for a, ctx in rows:
                    self.assertEqual('alternative', ctx['position'])
                    self.assertEqual('conditional', ctx['applicability'])
                    self.assertTrue(ctx['default_visible'])
                    self.assertTrue(a['rule_context'])
        bonus = [(a, c) for a, c in self.records('a3') if a.get('requirement_id', '').endswith('-mower-addon')]
        self.assertTrue(bonus)
        self.assertTrue(all(a['context']['role'] == 'payment_variant' and not c['default_visible'] for a, c in bonus))
        extra = self.records('a4', fact_id='fact-bb-kulap-2007-a4-additional-care-mow')
        self.assertTrue(extra)
        self.assertTrue(all(a['class_id'] != 'jrc:G21' and not c['default_visible'] for a, c in extra))

    def test_watercourse_strip_keeps_the_order_condition(self):
        rows = self.records('a3', 'jrc:W131')
        self.assertTrue(rows)
        for a, ctx in rows:
            self.assertEqual('conditional', ctx['applicability'])
            self.assertEqual('fact-bb-kulap-2007-a3-water-edge-strip-retain', a['fact_id'])
            self.assertTrue(any(r['branch'] == 'then' for r in a['rule_context']))

    def test_cattle_breed_is_not_a_milk_production_obligation(self):
        self.assertFalse(self.records('c1', 'jrc-csp:DCOW'))
        own = [a for a, _ in self.records('c1') if a['scheme'] == 'capri']
        self.assertFalse(any(str(a['class_id']).endswith(':DCOW') for a in own))
        breed = [a for a, _ in self.records('c1')
                 if a['scheme'] == 'jrc_csp' and a.get('fact_id') == 'fact-bb-2007-c1-funding-scope-option-c']
        self.assertEqual([None], [a['class_id'] for a in breed])
        self.assertTrue(self.records('c1', 'capri:regio_row:CATT'))
        self.assertTrue(self.records('c1', 'eurostat:animals:A2500'))
        bulls = self.records('c1', 'jrc-csp:OCAT')
        self.assertTrue(bulls)
        self.assertTrue(all(a['context']['role'] == 'payment_variant' and not c['default_visible'] for a, c in bulls))

    def test_b2_company_stocking_and_c1_breeds_keep_their_variant_scope(self):
        # B2 p. 11 applies this company-level density only "Zusätzlich für a".
        # Its denominator is the company's fodder area, not a production branch.
        density_id = 'fact-bb-2007-b2-a-holding-stocking-holding-density'
        density = self.records('b2', fact_id=density_id)
        self.assertEqual(2, len(density))
        for assertion, context in density:
            self.assertEqual('variant', assertion['context']['scope'])
            self.assertEqual('variant', context['scope'])
            self.assertTrue(assertion['context']['conditional'])
            self.assertEqual('conditional', context['applicability'])
            qualification = assertion['context']['qualification']
            for source_basis in ('B2 a', 'gesamte Unternehmen', 'Futterfläche'):
                self.assertIn(source_basis, qualification)
        fact = next(f for f in self.requirements['req-bb-2007-b2-a-holding-stocking']['structured']['facts']
                    if f['id'] == density_id)
        self.assertEqual('Unternehmen', fact['scope']['holding'])
        self.assertEqual('Futterfläche', fact['scope']['denominator'])

        # C1 p. 13 lists four breed alternatives, not four whole business branches.
        for suffix in ('a', 'b', 'c', 'd'):
            rows = self.records('c1', fact_id=f'fact-bb-2007-c1-funding-scope-option-{suffix}')
            self.assertEqual({'capri', 'jrc_csp', 'eurostat_animals'}, {a['scheme'] for a, _ in rows})
            self.assertEqual(3, len(rows))
            for assertion, context in rows:
                self.assertEqual('variant', assertion['context']['scope'])
                self.assertEqual('variant', context['scope'])
                self.assertTrue(assertion['context']['conditional'])
                self.assertEqual('conditional', context['applicability'])
                self.assertEqual('alternative', context['position'])
        premiums = [(a, c) for a, c in self.records('c1') if a['context']['role'] == 'payment_variant']
        self.assertTrue(premiums)
        self.assertTrue(all(a['context']['scope'] == 'option' and c['scope'] == 'option'
                            for a, c in premiums))

    def test_organic_land_categories_are_options_and_historic_law_is_qualified(self):
        organic = self.records('b2', 'jrc:O1X')
        self.assertTrue(organic)
        self.assertTrue(all(a['context']['mapping_status'] == 'qualified' for a, _ in organic))
        self.assertTrue(any('2092/91' in a['context']['qualification'] for a, _ in organic))
        categories = [(a, c) for a, c in self.records('b2')
                      if a.get('requirement_id') == 'req-bb-2007-b2-funding-scope' and a['scheme'] in {'capri', 'jrc_csp'}]
        self.assertTrue(categories)
        self.assertTrue(all(a['context']['role'] == 'eligible_land_use' and not c['default_visible'] for a, c in categories))
        self.assertFalse(self.records('b2', 'jrc-csp:OPRM'))
        # Missing evidence of stricter organic-baseline limits cannot create extra labels.
        direct = [a for a, c in self.records('b2') if c['origin'] == 'measure']
        self.assertFalse({'jrc:F122', 'jrc:A8', 'jrc:G132'} & {a['class_id'] for a in direct})

    def test_small_seed_legumes_are_not_automatically_grain_pulses(self):
        self.assertTrue(self.records('b3', 'jrc:R121'))
        rows = [a for a, _ in self.records('b3') if a['scheme'] == 'capri']
        self.assertFalse(any(str(a['class_id']).endswith(':PULS') for a in rows))
        self.assertTrue(self.records('b3', 'jrc:R18'))

    def test_mulching_existing_grass_is_not_imported_mulch_material(self):
        # JRC S21X expressly requires cover material from outside the field.
        cases = [('a1', 'fact-bb-kulap-2007-a1-annual-use-aftermulch'),
                 ('a4', 'fact-bb-kulap-2007-a4-additional-care-mulch'),
                 ('b2', 'fact-bb-2007-b2-a-annual-use-after-mulch')]
        for code, fid in cases:
            self.assertTrue(self.records(code, 'jrc:G2X', fid))
            self.assertFalse(self.records(code, 'jrc:S21X', fid))

    def test_common_net_grassland_area_rule_is_not_parcel_conversion_ban(self):
        rid = 'req-bb-kulap-2007-common-i3-2-3'
        rows = [a for a in self.assertions.values() if a.get('requirement_id') == rid]
        self.assertEqual(1, len(rows))
        self.assertEqual('jrc:G2X', rows[0]['class_id'])
        self.assertNotIn('bb-2007-kulap-c1-2007', rows[0]['measure_ids'])
        self.assertEqual(9, len(rows[0]['measure_ids']))
        self.assertTrue(rows[0]['rule_context'])
        for code in ['a1', 'a2', 'a3', 'a4', 'a5', 'b1', 'b2', 'b3', 'c2']:
            ctx = self.contexts[f'bb-2007-kulap-{code}-2007'][rows[0]['id']]
            self.assertEqual('shared_rule', ctx['origin'])
            self.assertFalse(ctx['default_visible'])

    def test_garden_crop_options_include_ornamentals_without_guessing_herb_classes(self):
        for code, expected_options in [('b1', {'option-b', 'option-c'}), ('b2', {'option-c'})]:
            flowers = self.records(code, 'capri:regio_row:FLOW')
            self.assertEqual(expected_options, {a['fact_id'].rsplit('scope-', 1)[-1] for a, _ in flowers})
            self.assertTrue(all(a['context']['role'] == 'eligible_land_use' and not c['default_visible']
                                for a, c in flowers))
            herbs = [a for a, _ in self.records(code) if a['scheme'] == 'capri'
                     and a['context'].get('mention') == 'Heil- und Gewürzpflanzen']
            self.assertEqual(len(expected_options), len(herbs))
            self.assertTrue(all(a['class_id'] is None and a['context']['mapping_status'] == 'unmapped'
                                for a in herbs))

    def test_annex_variety_options_are_linked_sources_not_universal_crop_labels(self):
        rows = [(a, c) for a, c in self.records('c2') if a['context'].get('source_kind') == 'linked_source']
        crop = [(a, c) for a, c in rows if a['scheme'] == 'capri']
        self.assertTrue(crop)
        self.assertTrue(all(c['origin'] == 'linked_source' and not c['default_visible'] for _, c in crop))
        self.assertTrue(all(a['context']['role'] == 'eligible_land_use' and c['scope'] == 'option' for a, c in crop))
        self.assertTrue(all(all(self.annotations[r]['page'] in {19, 20, 21} for r in a['source_refs']) for a, _ in crop))
        # The historical horse-feeding note on oats is not a livestock holding measure.
        self.assertFalse(any(a['scheme'] == 'eurostat_animals' and a['class_id'] == 'eurostat:animals:A1100'
                             for a, _ in self.records('c2')))

    def test_sources_and_reviews_remain_machine_attributed(self):
        for code in ['a1', 'a2', 'a3', 'a4', 'a5', 'b1', 'b2', 'b3', 'c1', 'c2']:
            self.assertTrue(self.records(code))
            for a, _ in self.records(code):
                self.assertEqual('not_reviewed', a['context']['review']['human'])
                self.assertEqual('machine_reviewed', a['context']['review']['taxonomy'])
                for ref in a['source_refs']:
                    ann = self.annotations[ref]
                    self.assertEqual('doc-bb-kulap-2007-fassung-2007', ann['doc'])
                    self.assertTrue(1 <= ann['page'] <= 22)
                    self.assertTrue(ann['boxes'])
                    self.assertTrue(ann['quote'].strip())
        # The source action must reach the substantive production standard,
        # not merely a sentence saying that "the measure" applies to a branch.
        integrated = self.records('b1', 'jrc:P3X')
        organic = self.records('b2', 'jrc:O1X')
        self.assertTrue(any('kontrolliert-integrierte Gartenbau' in self.annotations[ref]['quote']
                            for a, _ in integrated for ref in a['source_refs']))
        self.assertTrue(any('2092/1991' in self.annotations[ref]['quote']
                            for a, _ in organic for ref in a['source_refs']))
        for a, _ in self.records('b3', 'capri:regio_row:ARAB'):
            cited_text = ' '.join(self.annotations[ref]['quote'] for ref in a['source_refs'])
            self.assertIn('vierjähriger Anbau', cited_text)
            self.assertIn('Folgefrucht', cited_text)


if __name__ == '__main__':
    unittest.main()
