"""Cross-system regressions from the completed edition-specific PDF review.

These tests preserve concrete scientific decisions and their source links.
They do not turn automated validation into a human source or taxonomy review.
"""
from pathlib import Path
import unittest

from tools.build_catalog import load_catalogue


ROOT = Path(__file__).resolve().parents[1]


class ClassificationSourceContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_catalogue(ROOT)
        cls.assertions = cls.data["classification_assertions"]["assertions"]
        cls.by_id = {a["id"]: a for a in cls.assertions}
        cls.contexts = cls.data["classification_context_index"]["by_measure"]
        cls.requirements = {r["id"]: r for r in cls.data["requirements"]}
        cls.annotations = {a["id"]: a for a in cls.data["annotations"]}
        cls.measures = {m["id"]: m for m in cls.data["measures"]}

    def test_u06_common_poultry_manure_is_a_conditional_fertiliser_exception(self):
        assertion = self.by_id["cla-eurostat-366ffb0aee3353d4"]
        measure = self.measures["by-2014-u06-2015"]
        rid = "req-v4-byh-2015-steep-slope-manure"
        # Formal inclusion of the common rule is distinct from the occurrence
        # of its steep-arable-slope condition on an individual pond or farm.
        self.assertIn(rid, measure["requirement_ids"])
        self.assertIn(measure["id"], assertion["measure_ids"])
        self.assertEqual("input_origin", assertion["context"]["role"])
        projected = self.contexts[measure["id"]][assertion["id"]]
        self.assertEqual("shared_rule", projected["origin"])
        self.assertEqual("conditional", projected["applicability"])
        self.assertEqual("plot", projected["scope"])
        self.assertEqual("exception", projected["meaning"])
        self.assertIn("condition", projected["positions"])
        self.assertFalse(projected["characterizing"])
        self.assertFalse(projected["default_visible"])
        self.assertTrue(assertion["source_refs"])

    def test_k10_sheep_option_cannot_borrow_the_separate_gv_or_rgv_limit(self):
        sheep_codes = {"capri:regio_row:SHEP", "jrc-csp:SHGT", "eurostat:animals:A4100"}
        numeric_requirements = {"req-9694dc80b4bd3945", "req-e18fd537bf3e08ef"}
        self.assertFalse(any(a["class_id"] in sheep_codes
                             and a.get("requirement_id") in numeric_requirements
                             for a in self.assertions))
        options = [a for a in self.assertions
                   if a.get("requirement_id") == "req-59033e966b6ee27f"
                   and a["class_id"] in sheep_codes]
        self.assertEqual({"capri", "jrc_csp", "eurostat_animals"}, {a["scheme"] for a in options})
        for assertion in options:
            with self.subTest(scheme=assertion["scheme"], assertion=assertion["id"]):
                self.assertEqual("eligible_land_use", assertion["context"]["role"])
                projected = self.contexts["by-2023-k10"][assertion["id"]]
                self.assertEqual("eligibility", projected["meaning"])
                self.assertEqual("land_use", projected["scope"])
                self.assertFalse(projected["default_visible"])
                # doc-01 physical p.64 names several uses and then one shared
                # code list. It does not individually identify a sheep code.
                # Bind the actual sheep words, retaining the complete original
                # list only on the existing collective fact.
                self.assertEqual("fact-review-k10-wanderschaf-option", assertion["fact_id"])
                own_fact = next(f for f in self.requirements[assertion["requirement_id"]]["structured"]["facts"]
                                if f["id"] == assertion["fact_id"])
                self.assertEqual("Sommerweiden für Wanderschafe", own_fact["evidence"]["quote"])
                self.assertEqual([], projected["land_use_codes"])
                self.assertTrue(any(f["id"] == "fact-c97118682d4a6971" and "441" in f["evidence"]["quote"]
                                    for f in self.requirements[assertion["requirement_id"]]["structured"]["facts"]))
        minimum = [a for a in self.assertions if a.get("requirement_id") == "req-e18fd537bf3e08ef"
                   and a["class_id"] in {"jrc:A8", "eurostat:animals:A0011"}]
        self.assertEqual({"jrc", "eurostat_animals"}, {a["scheme"] for a in minimum})
        for assertion in minimum:
            self.assertEqual("stocking_requirement", assertion["context"]["role"])
            self.assertEqual("measure", self.contexts["by-2023-k10"][assertion["id"]]["scope"])

    def test_mixed_nc_lists_keep_each_reviewed_land_use_branch_separate(self):
        # These exact words/code spans belong to the February 2023 source.
        # G18 (physical p.77) supplies the same-edition arable-forage context;
        # G30/D30 (p.78) explicitly supplies permanent grassland for 451/452.
        cases = [
            ("by-2023-k12", "ARAB", ["421–428"]),
            ("by-2023-k12", "GRAS", []),
            ("by-2023-k14", "ARAB", []),
            ("by-2023-k14", "GRAS", ["451", "452"]),
            ("by-2023-k16", "ARAB", ["441", "442"]),
            ("by-2023-k16", "GRAS", ["451", "452"]),
            ("by-2023-k17", "ARAB", ["441", "442"]),
            ("by-2023-k17", "GRAS", ["451", "452"]),
            ("by-2023-k18", "ARAB", ["441–443"]),
            ("by-2023-k18", "GRAS", []),
            ("by-2023-g19", "ARAB", ["441", "442"]),
            ("by-2023-g19", "GRAS", ["451", "452"]),
            ("by-2023-e19", "GRAS", ["451", "452"]),
            ("by-2023-g31", "ARAB", ["442", "443"]),
            ("by-2023-g31", "GRAS", []),
        ]
        by_id = {a["id"]: a for a in self.assertions}
        for mid, code, expected in cases:
            with self.subTest(measure=mid, code=code):
                rows = [(by_id[aid], p) for aid, p in self.contexts[mid].items()
                        if by_id[aid]["class_id"] == "jrc-csp:" + code and p["origin"] == "measure"
                        and by_id[aid]["context"]["role"] == "eligible_land_use"]
                self.assertTrue(rows)
                for assertion, projected in rows:
                    self.assertEqual(expected, projected["land_use_codes"])
                    self.assertEqual("conditional", projected["applicability"])
                    self.assertEqual("eligible_land_use", assertion["context"]["role"])
                    self.assertFalse(projected["default_visible"])
                    if code == "GRAS" and mid in {"by-2023-k12", "by-2023-k18"}:
                        # Original v3 O5/O6 says Grassland, not exclusively
                        # permanent grassland. This resolves the taxonomy scope
                        # without inventing a code for the source's general word.
                        self.assertEqual("qualified", assertion["context"]["mapping_status"])
                        self.assertEqual("verified_synonym", assertion["context"]["evidence_kind"])
                    if code == "GRAS" and expected:
                        self.assertEqual("qualified", assertion["context"]["mapping_status"])
                        self.assertIn("a-da0c3a2a37abafab", assertion["source_refs"])

    def test_k18_management_alternatives_are_distinct_from_the_land_use_option(self):
        by_id = {a['id']: a for a in self.assertions}
        contexts = self.contexts['by-2023-k18']
        for aid in ['cla-1d341e950f8125e0', 'cla-26f711386edefc02']:
            with self.subTest(assertion=aid):
                assertion, projected = by_id[aid], contexts[aid]
                self.assertEqual('management', assertion['context']['role'])
                self.assertEqual('measure', projected['origin'])
                self.assertEqual('alternative', projected['position'])
                self.assertEqual('alternative', projected['marker'])
                self.assertEqual('conditional', projected['applicability'])
                self.assertEqual([], projected['land_use_codes'])
                self.assertTrue(projected['default_visible'])
                self.assertTrue(assertion['rule_context'])
        option = by_id['cla-context-5df6184542a85d07']
        self.assertEqual('eligible_land_use', option['context']['role'])
        self.assertFalse(contexts[option['id']]['default_visible'])
        prohibition = contexts['cla-d21e88d716ee17ba']
        self.assertEqual('prohibition', prohibition['meaning'])
        self.assertEqual('applicable', prohibition['applicability'])
        self.assertFalse(prohibition['conditional'])
        self.assertFalse(prohibition['default_visible'])

    def test_permission_for_other_species_does_not_name_the_primary_species(self):
        requirement_ids = {"req-230f4ebbd265d6b4", "req-cdb033561836fef3",
                           "req-a32b7ef0e77bf387", "req-dd63762b2e483d86",
                           "req-aaa620d4b2358e91", "req-bf18585ffb16e667"}
        unsupported_classes = {"capri:regio_row:BUFF", "capri:regio_row:CATT", "capri:regio_row:EUQI",
                               "capri:regio_row:GOAT", "capri:regio_row:SHEP",
                               "jrc-csp:SHGT", "jrc-csp:OANI", "jrc-csp:DCOW", "jrc-csp:OCAT"}
        for rid in requirement_ids:
            with self.subTest(requirement=rid):
                self.assertIn("anderen Tierarten", self.requirements[rid]["text"])
                self.assertFalse(any(a.get("requirement_id") == rid and a["class_id"] in unsupported_classes
                                     for a in self.assertions))
        # The actual 2015 heading names these animals and still supports them.
        # Its replacement evidence must come from that edition, not a later
        # compatibility table that additionally names camelids.
        heading_ref = "a-e9aa59f145e813fc"
        self.assertEqual(("doc-04", 39),
                         (self.annotations[heading_ref]["doc"], self.annotations[heading_ref]["page"]))
        for mid in ["by-2014-f31-2015", "by-2014-h31-2015"]:
            for code in ["SHEP", "CATT", "EUQI", "BUFF"]:
                self.assertTrue(any(mid in a["measure_ids"] and a["class_id"] == "capri:regio_row:" + code
                                    and heading_ref in a["source_refs"] for a in self.assertions), (mid, code))

    def test_generic_permanent_crops_do_not_prove_three_specific_crop_classes(self):
        cases = {
            "by-2023-o10": {"a-v5-byc-345e752e5b26fa30", "a-a2af36d71a1594e6"},
            "by-2023-o12": {"a-7e616a362f01784c", "a-v5-byc-345e752e5b26fa30"},
            "by-2014-b10-2015": {"a-b14e02367b66263a", "a-25881604f4af44f0", "a-35c784f25d90df62"},
            "by-2014-b11-2015": {"a-a7bf39ee7c77e9c6", "a-b14e02367b66263a", "a-35c784f25d90df62", "a-25881604f4af44f0"},
            "by-2007-a11-2012": {"a-9c01f7d889e9cee6", "a-85aa678c510b99f9", "a-2de36e5c33f262b5"},
            "nw-2023-aum-e": {"a-bc68e6fe10d13e14"},
            "nw-2014-aum-d": {"a-0ff5349e78073d31"},
        }
        crop_classes = {"jrc-csp:ORCH", "jrc-csp:VINE", "jrc-csp:OPRM"}
        for mid, generic_refs in cases.items():
            with self.subTest(measure=mid):
                text = " ".join(self.annotations[ref].get("quote", "") for ref in generic_refs)
                self.assertIn("Dauerkultur", text)
                self.assertFalse(any(mid in a["measure_ids"] and a["class_id"] in crop_classes
                                     and set(a["source_refs"]) <= generic_refs for a in self.assertions))

    def test_b25_b26_device_suitability_is_a_conditional_calculation_rule(self):
        refs = {"a-3b504d9caa3f7e17", "a-1c4e2ba41e3ce766"}
        for mid in ["by-2014-b25-2015", "by-2014-b26-2015"]:
            records = [a for a in self.assertions if mid in a["measure_ids"]
                       and a["scheme"] == "jrc_csp" and set(a["source_refs"]) <= refs
                       and a["source_refs"]]
            # The paragraph names unsuitable grassland and hop NC 856.
            # It does not justify an additional arable class. The hop
            # calculation belongs only to the annotation that names it.
            self.assertEqual({"jrc-csp:GRAS", "jrc-csp:OPRM"}, {a["class_id"] for a in records})
            for assertion in records:
                with self.subTest(measure=mid, code=assertion["class_id"]):
                    self.assertEqual("calculation", assertion["context"]["role"])
                    projected = self.contexts[mid][assertion["id"]]
                    self.assertEqual("condition", projected["position"])
                    self.assertEqual("conditional", projected["applicability"])
                    self.assertFalse(projected["default_visible"])
                    if assertion["class_id"] == "jrc-csp:GRAS":
                        self.assertEqual(refs, set(assertion["source_refs"]))
                        self.assertEqual("eligibility_exclusion", projected["meaning"])
                    elif assertion["class_id"] == "jrc-csp:OPRM":
                        self.assertEqual({"a-3b504d9caa3f7e17"}, set(assertion["source_refs"]))
                        self.assertEqual("eligibility", projected["meaning"])
                        self.assertIn("856", projected["land_use_codes"])
                        self.assertIn("Hopfen", assertion["context"]["qualification"])

    def test_nc_tokens_do_not_turn_compulsory_grassland_management_into_an_option(self):
        # Parallel title evidence must not reintroduce the truncated NC 441
        # fragment after the shared full-paragraph evidence has been corrected.
        for aid in {"cla-context-eb0818799ea6e92c", "cla-context-e6dd90b1e7acacd5"}:
            assertion = next(a for a in self.assertions if a["id"] == aid)
            self.assertEqual("req-ef281f614d45d762", assertion["requirement_id"])
            self.assertEqual("fact-review-a22-a23-permanent-grassland", assertion["fact_id"])
        cases = [("req-05f17c8cc0dbb9cc", {"by-2023-k10"}),
                 ("req-ef281f614d45d762", {"by-2007-a22-2012", "by-2007-a23-2012"})]
        classes = {"capri:landuse_aggregate:GRAS", "jrc-csp:GRAS"}
        for rid, measures in cases:
            records = [a for a in self.assertions if a.get("requirement_id") == rid and a["class_id"] in classes]
            self.assertEqual({"capri", "jrc_csp"}, {a["scheme"] for a in records})
            self.assertIn("gesamten Dauergrünlandfläche", self.requirements[rid]["text"])
            for assertion in records:
                with self.subTest(assertion=assertion["id"]):
                    self.assertEqual("management", assertion["context"]["role"])
                    own_measures = measures & set(assertion["measure_ids"])
                    self.assertTrue(own_measures)
                    for mid in own_measures:
                        projected = self.contexts[mid][assertion["id"]]
                        self.assertEqual("obligation", projected["meaning"])
                        self.assertEqual("branch", projected["scope"])
                        if assertion["scheme"] == "jrc_csp":
                            # The paragraph's NC list also includes arable fodder.
                            # The explicit Dauergrünland word proves the permanent
                            # class, without defining every programme code as GRAS.
                            fact = next(f for f in self.requirements[rid]["structured"]["facts"]
                                        if f["id"] == assertion["fact_id"])
                            self.assertEqual("Dauergrünlandfläche", fact["evidence"]["quote"])
                            self.assertEqual([], projected["land_use_codes"])
                        else:
                            # CAPRI's wider aggregate has its own class meaning.
                            self.assertTrue(projected["land_use_codes"])
                        self.assertTrue(projected["default_visible"])

    def test_herbicide_ban_and_its_single_funded_crop_keep_different_roles(self):
        cases = [("by-2023-k70", "req-1708d1759e751138", {"capri:regio_row:HOPS", "jrc-csp:OPRM"}),
                 ("by-2023-k72", "req-383285c450fa0486", {"capri:regio_row:VINE", "jrc-csp:VINE"})]
        for mid, rid, crop_classes in cases:
            records = [a for a in self.assertions if a.get("requirement_id") == rid
                       and a["class_id"] in crop_classes | {"jrc:P211"}]
            self.assertEqual({"capri", "jrc_csp", "jrc"}, {a["scheme"] for a in records})
            for assertion in records:
                with self.subTest(assertion=assertion["id"]):
                    projected = self.contexts[mid][assertion["id"]]
                    self.assertEqual("plot", projected["scope"])
                    self.assertTrue(projected["default_visible"])
                    if assertion["scheme"] == "jrc":
                        self.assertEqual("management", assertion["context"]["role"])
                        self.assertEqual("prohibition", projected["meaning"])
                        self.assertEqual("prohibition", projected["marker"])
                    else:
                        self.assertEqual("funding_object", assertion["context"]["role"])
                        self.assertEqual("eligibility", projected["meaning"])

    def test_k78_excluded_nc_list_never_means_eligible_orchards(self):
        rid = "req-d74a3bb61b45b185"
        self.assertTrue(self.requirements[rid]["text"].startswith("Nicht förderfähig"))
        for assertion in self.assertions:
            if assertion.get("requirement_id") != rid:
                continue
            with self.subTest(assertion=assertion["id"]):
                projected = self.contexts["by-2023-k78"][assertion["id"]]
                self.assertEqual("eligibility_exclusion", projected["meaning"])
                self.assertEqual("eligibility_exclusion", projected["marker"])
                self.assertFalse(projected["default_visible"])

    def supported(self, mid, class_id):
        return [a for a in self.assertions
                if a['class_id'] == class_id and a['id'] in self.contexts[mid]
                and a['context']['mapping_status'] in {'exact', 'qualified'}
                and self.contexts[mid][a['id']]['applicability'] in {'applicable', 'conditional'}]

    def test_f26_annual_mowing_keeps_the_common_rule_but_excludes_suspension_facts(self):
        mid, rid = 'by-2014-f26-2015', 'req-ae19716b07b1d99e'
        self.assertIn(rid, self.measures[mid]['requirement_ids'])
        requirement = self.requirements[rid]
        excluded = {'fact-b6f53740d331860a', 'fact-8bdfe1ae3e01cfed',
                    'fact-ae1ca1ca333d8991', 'fact-e449143d7f45746c',
                    'fact-f92adaa2c66ba3e7'}
        for fact in requirement['structured']['facts']:
            if fact['id'] in excluded:
                with self.subTest(fact=fact['id']):
                    self.assertIn(mid, fact['applies_to']['excluded_measure_ids'])
        for assertion in self.assertions:
            if assertion.get('requirement_id') == rid and assertion['id'] in self.contexts[mid]:
                bound = set(assertion.get('fact_ids', [])) | set(assertion.get('facet_fact_ids', []))
                if assertion.get('fact_id'):
                    bound.add(assertion['fact_id'])
                if bound & excluded:
                    self.assertEqual('not_applicable', self.contexts[mid][assertion['id']]['applicability'])
        main = self.by_id['cla-0473315018d1ef7c']
        self.assertFalse(set(main['facet_fact_ids']) & excluded)
        self.assertNotIn('exception', main.get('facet_terms', {}))
        self.assertNotIn('alternative', self.contexts[mid][main['id']]['positions'])

    def test_injection_slit_permission_does_not_make_fertilisation_optional(self):
        requirement = self.requirements['req-0786dfd2dc09fd3c']
        fact = next(f for f in requirement['structured']['facts']
                    if f['id'] == 'fact-1ab87783f381613c')
        self.assertIn('Schließen der Schlitze', fact['evidence']['quote'])
        self.assertEqual('closing_injection_slits', fact['subject']['id'])
        self.assertEqual('permission', fact['modality'])
        self.assertNotEqual('fertilise', fact['subject']['normalized'].get('action'))
        self.assertTrue(self.supported('by-2014-b25-2015', 'jrc:F21X'))

    def test_overview_column_is_an_own_source_context_not_a_measure_parent(self):
        # doc-03 p.43 is the separate 2012–2016 overview. Its meadow column
        # describes this exact row; the surrounding 2022 directive does not.
        mid = 'by-2007-e22-2012-2016'
        header = 'a-context-doc03-43-meadow'
        self.assertIn(header, self.measures[mid]['title_source_refs'])
        for cid in ['capri:landuse_aggregate:GRAS', 'jrc-csp:GRAS']:
            records = self.supported(mid, cid)
            own = [a for a in records if self.contexts[mid][a['id']]['origin'] == 'measure']
            self.assertTrue(own, cid)
            self.assertTrue(any(self.contexts[mid][a['id']]['default_visible'] for a in own), cid)
            self.assertTrue(any(header in a['source_refs'] for a in own), cid)
        self.assertTrue(self.supported(mid, 'jrc:G21'))
        self.assertFalse(self.supported(mid, 'jrc:G221'))

    def test_b60_2022_cattle_cannot_be_copied_into_the_2018_overview(self):
        current, overview = 'by-2014-b60-2022', 'by-2014-b60-2018'
        cattle = self.supported(current, 'capri:regio_row:CATT')
        self.assertTrue(cattle)
        own = [a for a in cattle if self.contexts[current][a['id']]['origin'] == 'measure']
        self.assertTrue(own)
        self.assertTrue(any(self.annotations[ref]['page'] == 28
                            for a in own for ref in a['source_refs']))
        self.assertFalse(self.supported(overview, 'capri:regio_row:CATT'))
        # The 2018 overview names summer grazing and its duration, but no
        # concrete species. Both editions remain independently navigable.
        self.assertTrue(self.supported(overview, 'jrc:G11'))
        self.assertNotEqual(self.measures[current]['edition'], self.measures[overview]['edition'])

    def test_b56_vineyard_context_is_bound_to_eligibility_not_the_authoritys_name(self):
        mid = 'by-2014-b56-2022'
        for cid in ['capri:regio_row:VINE', 'jrc-csp:VINE']:
            records = self.supported(mid, cid)
            self.assertTrue(records)
            self.assertTrue(any('genutzten Rebfläche' in self.annotations[ref].get('quote', '')
                                for a in records for ref in a['source_refs']))
        self.assertFalse(self.supported(mid, 'jrc-csp:ARAB'))
        self.assertFalse(self.supported(mid, 'jrc-csp:GRAS'))
        # Original exclusion markers survive with their actual requirement.
        self.assertIn('a-9c3a12e1efb2f246',
                      self.requirements['req-v4-byh-2022-b56-eligibility']['source_refs'])

    def test_reared_trichogramma_remain_input_origin_not_farm_husbandry(self):
        for mid in ['by-2014-b63-2022-reference', 'by-2023-k54']:
            animals = [a for a in self.assertions if a['id'] in self.contexts[mid]
                       and a['class_id'] == 'eurostat:animals:A6720']
            self.assertTrue(animals, mid)
            for assertion in animals:
                self.assertEqual('input_origin', assertion['context']['role'])
                self.assertEqual('qualified', assertion['context']['mapping_status'])
                self.assertEqual('justified_inference', assertion['context']['evidence_kind'])
                # JKI documents mass-reared beneficial insects, not rearing by
                # the participating farm. Keep the input origin as a detail.
                jki_pages = {self.annotations[ref]['page'] for ref in assertion['source_refs']
                             if self.annotations[ref]['doc'] == 'doc-supp-jki-biopflanzenschutz-2018'}
                self.assertEqual({90, 97, 123}, jki_pages)
                self.assertFalse(self.contexts[mid][assertion['id']]['default_visible'])
        self.assertTrue(self.supported('by-2014-b63-2022-reference', 'jrc:P11'))

    def test_fallow_payment_consequence_is_not_a_fertilisation_ban(self):
        req = self.requirements['req-ded24da65b76c07d']
        facts = {f['id']: f for f in req['structured']['facts']}
        consequence = facts['fact-1b5affc6dfc2b392']
        self.assertEqual('consequence', consequence['modality'])
        self.assertEqual('funding_reductions', consequence['subject']['normalized']['topic'])
        self.assertIn('591', consequence['context'])
        self.assertFalse(any(a.get('fact_id') == consequence['id'] and
                             a['class_id'] in {'jrc:F11X', 'jrc:F111', 'jrc:F112', 'jrc:F113'}
                             for a in self.assertions))
        mulch = facts['fact-a9c8b694ce50a5c9']
        self.assertEqual(('permission', 'mulch', '08-31'),
                         (mulch['modality'], mulch['subject']['normalized']['action'], mulch['value']))
        year_limit = facts['fact-eed1a4c85e14bcba']
        self.assertEqual(('permission', 'lte', 1),
                         (year_limit['modality'], year_limit['operator'], year_limit['value']))
        self.assertNotEqual('commitment', year_limit['subject']['normalized']['topic'])

    def test_ea_only_rule_is_not_formally_assigned_to_parallel_vnp_measures(self):
        rid = 'req-984598287692453c'
        for number in range(21, 26):
            mid = f'by-2007-g{number}-2012'
            self.assertNotIn(rid, self.measures[mid]['requirement_ids'])
            self.assertFalse(any(a.get('requirement_id') == rid and mid in a['measure_ids']
                                 for a in self.assertions))
        for number in range(22, 26):
            self.assertIn(rid, self.measures[f'by-2007-e{number}-2012']['requirement_ids'])

    def test_b37_orchard_subrules_are_not_inherited_by_b38(self):
        # One shared paragraph names permanent crops specifically for B37.
        # Similar codes and neighbouring text do not extend that scope to B38.
        mid = 'by-2014-b38-2015'
        for cid in ['capri:regio_row:HOPS', 'capri:regio_row:VINE',
                    'jrc-csp:ORCH', 'jrc-csp:VINE', 'jrc-csp:OPRM']:
            self.assertFalse(self.supported(mid, cid), cid)
        self.assertTrue(self.supported('by-2014-b37-2015', 'jrc-csp:ORCH'))


if __name__ == "__main__":
    unittest.main()
