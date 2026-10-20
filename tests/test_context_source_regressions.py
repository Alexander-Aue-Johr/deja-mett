"""Source-specific context regressions from the acceptance follow-up.

The cases distinguish the meaning of individual source statements, including
their actual measure hierarchy and conditional scope. They do not certify
source reading or human approval through aggregate counts or review flags.
"""
from pathlib import Path
import unittest

from tools.build_catalog import load_catalogue


ROOT = Path(__file__).resolve().parents[1]


class ContextSourceRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_catalogue(ROOT)
        cls.assertions = {a["id"]: a for a in cls.data["classification_assertions"]["assertions"]}
        cls.contexts = cls.data["classification_context_index"]["by_measure"]
        cls.measures = {m["id"]: m for m in cls.data["measures"]}
        cls.requirements = {r["id"]: r for r in cls.data["requirements"]}
        cls.annotations = {a["id"]: a for a in cls.data["annotations"]}

    def records(self, mid, *, class_id=None, requirement_id=None):
        return [(self.assertions[aid], context)
                for aid, context in self.contexts[mid].items()
                if (class_id is None or self.assertions[aid]["class_id"] == class_id)
                and (requirement_id is None
                     or self.assertions[aid].get("requirement_id") == requirement_id)]

    def fact(self, assertion):
        return next(f for f in self.requirements[assertion["requirement_id"]]["structured"]["facts"]
                    if f["id"] == assertion["fact_id"])

    def assert_source_page(self, assertion, doc, page):
        self.assertTrue(any(self.annotations[ref]["doc"] == doc
                            and self.annotations[ref]["page"] == page
                            for ref in assertion["source_refs"]), assertion["id"])

    def test_control_cost_addons_inherit_organic_duties_but_not_crop_payments(self):
        cases = [
            ("by-2014-b11-2015", "by-2014-b10-2015", "req-63dc13b6b66c1d70", "doc-04", 28),
            ("by-2023-o12", "by-2023-o10", "req-1fb2a293ba73dfce", "doc-01", 63),
        ]
        for child, parent, rid, doc, page in cases:
            with self.subTest(measure=child):
                self.assertTrue(any(r["from"] == child and r.get("to") == parent
                                    and r["type"] == "extends" and r["status"] == "documented"
                                    for r in self.data["relations"]))
                inherited = self.records(child, class_id="jrc:O1X", requirement_id=rid)
                self.assertTrue(inherited)
                for assertion, context in inherited:
                    self.assertEqual("direct_parent", context["origin"])
                    self.assertEqual(parent, context["origin_measure_id"])
                    self.assertEqual([child, parent], context["inheritance_path"])
                    self.assertEqual("applicable", context["applicability"])
                    self.assertEqual("obligation", context["meaning"])
                    self.assertTrue(context["default_visible"])
                    self.assertEqual("measure", self.contexts[parent][assertion["id"]]["origin"])
                    self.assert_source_page(assertion, doc, page)
                parent_payment_refs = {ref for p in self.measures[parent]["payments"]
                                       for ref in p["source_refs"]}
                child_payment_refs = {ref for p in self.measures[child]["payments"]
                                      for ref in p["source_refs"]}
                self.assertTrue(parent_payment_refs)
                self.assertTrue(child_payment_refs)
                self.assertFalse(parent_payment_refs & child_payment_refs)
                for assertion, context in self.records(child):
                    if context["origin"] == "direct_parent":
                        self.assertNotEqual("payment_variant", assertion["context"]["role"])
                        self.assertFalse(parent_payment_refs & set(assertion["source_refs"]))

    def test_b11_inherited_stocking_condition_does_not_specialise_livestock(self):
        child, parent = "by-2014-b11-2015", "by-2014-b10-2015"
        rid = "req-a5eca48a4165ff3a"
        records = self.records(child, requirement_id=rid)
        livestock = [(a, c) for a, c in records if a["scheme"] == "eurostat_animals"]
        self.assertEqual({"eurostat:animals:A0010"}, {a["class_id"] for a, _ in livestock})
        self.assertFalse(any(a["scheme"] == "jrc_csp" for a, _ in records))
        for assertion, context in livestock:
            self.assertEqual("stocking_requirement", assertion["context"]["role"])
            self.assertEqual("direct_parent", context["origin"])
            self.assertEqual([child, parent], context["inheritance_path"])
            self.assertEqual("conditional", context["applicability"])
            self.assertEqual("condition", context["position"])
            self.assertTrue(context["default_visible"])
            self.assertTrue(any(r["branch"] == "then" for r in assertion["rule_context"]))
            self.assertEqual("fact-cc064e73c81d444e", self.fact(assertion)["id"])

    def test_a32_sheep_permission_is_not_the_a22_compulsory_management_alternative(self):
        sheep = self.records("by-2007-a32-2012", requirement_id="req-3cdefbf2c0079855")
        sheep = [(a, c) for a, c in sheep if a["class_id"] in {
            "capri:regio_row:SHEP", "jrc-csp:SHGT", "eurostat:animals:A4100"}]
        self.assertEqual({"capri", "jrc_csp", "eurostat_animals"}, {a["scheme"] for a, _ in sheep})
        for assertion, context in sheep:
            self.assertEqual("measure", context["origin"])
            self.assertEqual("permission", context["meaning"])
            self.assertEqual("exception", context["position"])
            self.assertEqual("conditional", context["applicability"])
            self.assertFalse(context["default_visible"])
            self.assert_source_page(assertion, "doc-02", 8)

        rid = "req-b8489a1dcb3917e4"
        alternatives = self.records("by-2007-a22-2012", requirement_id=rid)
        alternatives = [(a, c) for a, c in alternatives if a["class_id"] in {"jrc:G21", "jrc:G11"}]
        self.assertEqual({"jrc:G21", "jrc:G11"}, {a["class_id"] for a, _ in alternatives})
        facts = {a["fact_id"] for a, _ in alternatives}
        rules = {r["id"]: r for r in self.requirements[rid]["structured"]["rules"]}
        for assertion, context in alternatives:
            self.assertEqual("measure", context["origin"])
            self.assertEqual("obligation", context["meaning"])
            self.assertEqual("alternative", context["position"])
            self.assertEqual("alternative", context["marker"])
            self.assertTrue(context["default_visible"])
            rule = rules[assertion["rule_context"][0]["rule_id"]]
            self.assertEqual("any", rule["body"]["op"])
            self.assertEqual(facts, {arg["fact_id"] for arg in rule["body"]["args"]})

    def test_w18_w19_linked_grazing_does_not_choose_one_of_multiple_parents(self):
        for mid, rid in [("by-2014-w18-2015", "req-badf060a5cb3e27e"),
                         ("by-2014-w19-2015", "req-5f982b3569307b41")]:
            with self.subTest(measure=mid):
                records = self.records(mid, class_id="jrc:G11", requirement_id=rid)
                self.assertTrue(records)
                self.assertIn(rid, self.measures[mid]["requirement_ids"])
                for assertion, context in records:
                    self.assertEqual("linked_context", assertion["context"]["evidence_kind"])
                    self.assertEqual("linked_source", context["origin"])
                    self.assertEqual("conditional", context["applicability"])
                    self.assertEqual("condition", context["position"])
                    self.assertFalse(context.get("inheritance_path"))
                    self.assertFalse(context["default_visible"])
                    self.assert_source_page(assertion, "doc-04", 39)
                    self.assert_source_page(assertion, "doc-04", 40)
                self.assertFalse(any(c["origin"] in {"direct_parent", "ancestor"}
                                     for _, c in self.records(mid)))

    def test_b25_b26_grassland_example_cannot_borrow_the_hop_code(self):
        rid = "req-70547f20420a91dd"
        for mid in ["by-2014-b25-2015", "by-2014-b26-2015"]:
            with self.subTest(measure=mid):
                grass = self.records(mid, class_id="jrc-csp:GRAS", requirement_id=rid)
                hops = self.records(mid, class_id="jrc-csp:OPRM", requirement_id=rid)
                self.assertTrue(grass)
                self.assertTrue(hops)
                self.assertFalse({a["fact_id"] for a, _ in grass} & {a["fact_id"] for a, _ in hops})
                for assertion, context in grass:
                    self.assertEqual("calculation", assertion["context"]["role"])
                    self.assertEqual("qualified", assertion["context"]["mapping_status"])
                    self.assertEqual("justified_inference", assertion["context"]["evidence_kind"])
                    self.assertEqual([], context["land_use_codes"])
                    self.assertEqual("eligibility_exclusion", context["meaning"])
                    self.assertIn("Grünland", self.fact(assertion)["evidence"]["quote"])
                    self.assertNotIn("856", self.fact(assertion)["evidence"]["quote"])
                    self.assertFalse(context["default_visible"])
                for assertion, context in hops:
                    self.assertEqual("calculation", assertion["context"]["role"])
                    self.assertEqual(["856"], context["land_use_codes"])
                    self.assertEqual("eligibility", context["meaning"])
                    self.assertIn("Hopfen", self.fact(assertion)["evidence"]["quote"])
                    self.assertFalse(context["default_visible"])

    def test_b50_arable_fodder_and_permanent_grassland_have_separate_code_facts(self):
        mid, rid = "by-2014-b50-2015", "req-389f752344b8af94"
        fact_ids = {}
        for class_id, codes in [("jrc-csp:ARAB", {"421–428", "441"}),
                                ("jrc-csp:GRAS", {"451–453"})]:
            with self.subTest(class_id=class_id):
                records = self.records(mid, class_id=class_id, requirement_id=rid)
                self.assertTrue(records)
                fact_ids[class_id] = {a["fact_id"] for a, _ in records}
                for assertion, context in records:
                    self.assertEqual(codes, set(context["land_use_codes"]))
                    self.assert_source_page(assertion, "doc-04", 34)
        self.assertFalse(fact_ids["jrc-csp:ARAB"] & fact_ids["jrc-csp:GRAS"])

    def test_2015_sheep_option_uses_the_matching_fnn_code_without_adjacent_codes(self):
        cases = [("by-2014-b20-2015", "req-4606b58ddf6f648e"),
                 ("by-2014-b21-2015", "req-4606b58ddf6f648e"),
                 ("by-2014-b40-2015", "req-23eca8909bc1caf5")]
        for mid, rid in cases:
            with self.subTest(measure=mid):
                sheep = self.records(mid, class_id="eurostat:animals:A4100", requirement_id=rid)
                self.assertTrue(sheep)
                # The original collective list remains searchable. The recovered
                # FNN 2015, pp.4/12, now defines exactly which code names sheep.
                self.assertIn("460", self.requirements[rid]["text"])
                sheep_fact_ids = {a["fact_id"] for a, _ in sheep}
                collective_facts = [f for f in self.requirements[rid]["structured"]["facts"]
                                    if f["id"] not in sheep_fact_ids and isinstance(f.get("value"), list)]
                self.assertTrue(any("Sommerweiden für Wanderschafe" in f["value"]
                                    and "460" in f["evidence"]["quote"]
                                    for f in collective_facts))
                for assertion, context in sheep:
                    self.assertEqual("eligible_land_use", assertion["context"]["role"])
                    self.assertEqual("measure", context["origin"])
                    self.assertEqual("eligibility", context["meaning"])
                    self.assertEqual("alternative", context["position"])
                    self.assertEqual("conditional", context["applicability"])
                    self.assertEqual(["460"], context["land_use_codes"])
                    self.assertIn("Wanderschafe", self.fact(assertion)["value"])
                    self.assertEqual("460", self.fact(assertion)["evidence"]["quote"])
                    self.assert_source_page(assertion, "doc-supp-by-fnn-2015", 4)
                    self.assert_source_page(assertion, "doc-supp-by-fnn-2015", 12)
                    self.assertFalse(context["default_visible"])

    def test_late_cut_fertiliser_and_pesticide_ban_applies_only_to_named_variants(self):
        rid = "req-9daa9aafe5c0339d"
        allowed = {f"by-2014-{code}-2015" for code in ["h24", "f24", "h25", "f25"]}
        excluded = {f"by-2014-{code}-2015" for code in ["h21", "h22", "h23", "h26", "f22", "f23", "f26"]}
        for class_id in ["jrc:F11X", "jrc:P23"]:
            for mid in allowed:
                with self.subTest(measure=mid, class_id=class_id):
                    records = self.records(mid, class_id=class_id, requirement_id=rid)
                    bans = [(a, c) for a, c in records if c["meaning"] == "prohibition"]
                    self.assertTrue(bans)
                    for assertion, context in bans:
                        self.assertEqual("measure", context["origin"])
                        self.assertEqual("applicable", context["applicability"])
                        self.assertTrue(context["default_visible"])
                        self.assertEqual("prohibition", context["marker"])
                        self.assert_source_page(assertion, "doc-04", 37)
            for mid in excluded:
                with self.subTest(excluded_measure=mid, class_id=class_id):
                    self.assertNotIn(rid, self.measures[mid]["requirement_ids"])
                    self.assertFalse(any(c["applicability"] in {"applicable", "conditional"}
                                         for _, c in self.records(mid, class_id=class_id, requirement_id=rid)))

    def test_temporary_grass_conversion_uses_csp_arable_in_its_own_edition(self):
        cases = [("by-2023-k58", {"422"}, "fact-a-b94950f488adcae4"),
                 ("by-2023-g20", {"441", "442", "443"}, "fact-a-dc701c5fdb50810e")]
        for mid, codes, permanence_ref in cases:
            with self.subTest(measure=mid):
                own_targets = [(a, c) for a, c in self.records(mid, class_id="jrc-csp:ARAB")
                               if a["context"]["role"] == "funding_object" and c["origin"] == "measure"]
                self.assertTrue(own_targets)
                for assertion, context in own_targets:
                    self.assertTrue(context["default_visible"])
                    self.assertTrue(codes <= set(context["land_use_codes"]))
                    self.assertIn(permanence_ref, assertion["source_refs"])
                self.assertFalse(any(c["default_visible"] for _, c in self.records(mid, class_id="jrc-csp:GRAS")))
                self.assertIn("unterbrochen", self.annotations[permanence_ref]["quote"])

    def test_capri_fallow_land_is_bound_to_arable_fallow_not_stubble_or_meadow_rest(self):
        cases = [("by-2007-g12-2012", "req-8d0845fdf2c8214e", "doc-02", 11),
                 ("by-2007-g13-2012", "req-8d0845fdf2c8214e", "doc-02", 11),
                 ("by-2014-h12-2015", "req-c7d3b7275501236f", "doc-04", 35),
                 ("by-2014-h13-2015", "req-c7d3b7275501236f", "doc-04", 35),
                 ("by-2014-h14-2015", "req-c7d3b7275501236f", "doc-04", 35)]
        for mid, rid, doc, page in cases:
            with self.subTest(measure=mid):
                fallow = self.records(mid, class_id="capri:landuse:FALL", requirement_id=rid)
                self.assertTrue(fallow)
                for assertion, context in fallow:
                    self.assertEqual("measure", context["origin"])
                    self.assertTrue(context["default_visible"])
                    self.assertIn("Brachlegung", self.fact(assertion)["evidence"]["quote"])
                    self.assert_source_page(assertion, doc, page)
                self.assertTrue(self.records(mid, class_id="capri:regio_row:ARAB"))
        for mid in ["by-2007-g28-2012", "by-2014-h29-2015", "by-2014-h15-2015", "by-2014-w05-2015"]:
            with self.subTest(meadow_or_stubble=mid):
                self.assertFalse(self.records(mid, class_id="capri:landuse:FALL"))

    def test_nw_stubble_inherits_actual_cereal_parent_with_own_stubble_evidence(self):
        mid, parent = "nw-2023-aum-g-stoppel", "nw-2023-aum-g"
        inherited = self.records(mid, class_id="jrc:R12X", requirement_id="req-dee6b4ceb71e4704")
        self.assertTrue(inherited)
        for assertion, context in inherited:
            self.assertEqual("direct_parent", context["origin"])
            self.assertEqual(parent, context["origin_measure_id"])
            self.assertEqual([mid, parent], context["inheritance_path"])
            self.assertEqual("applicable", context["applicability"])
            self.assertTrue(context["default_visible"])
            self.assertEqual("measure", self.contexts[parent][assertion["id"]]["origin"])
            self.assertIn("weiter Reihe", self.fact(assertion)["evidence"]["quote"])
        own_stubble = [(a, c) for a, c in self.records(mid, class_id="jrc:S22")
                       if c["origin"] == "measure"]
        self.assertTrue(own_stubble)
        self.assertTrue(any(c["default_visible"] for _, c in own_stubble))
        self.assertFalse(any(c["origin"] == "direct_parent" and c["origin_measure_id"] != parent
                             for _, c in self.records(mid)))


if __name__ == "__main__":
    unittest.main()
