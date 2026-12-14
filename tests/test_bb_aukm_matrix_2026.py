"""Source-bound regression cases for the March 2026 Brandenburg XLSX matrix.

The expectations below were checked against the original workbook, including
its legends and the footnote attached to the 3216 row heading. They do not
replace a source review or evaluate an applicant's complete eligibility.
"""
import hashlib
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
PROGRAMMES = {"3110", "3120", "3210", "3150", "3230"}
SOURCE_SHA256 = "408ca4f80fe629e9c8a0bd8867e4adfe05df8cce427444a588f387a6727fbdda"


class BrandenburgMatrix2026Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        relations = json.loads((ROOT / "data/relations.json").read_text(encoding="utf-8"))
        cls.relations = [r for r in relations if r["id"].startswith("rel-bb-matrix-2026-")]
        cls.requirements = {
            r["id"]: r for r in json.loads((ROOT / "data/requirements.json").read_text(encoding="utf-8"))
        }

    def external(self, programme, binding, target, target_programme):
        rows = [
            r for r in self.relations
            if r["from"] == f"bb-2023-aukm-fp{programme}-2026"
            and r.get("target_external", {}).get("program") == target_programme
            and any(
                binding in condition["from_bindings"]
                and target in condition["target_bindings"]
                for condition in r["eligibility_conditions"]
            )
        ]
        self.assertEqual(len(rows), 1, (programme, binding, target, target_programme))
        return rows[0]

    def oer(self, programme, binding, target):
        return self.external(programme, binding, target, "Öko-Regelungen")

    def natura(self, programme, binding, target):
        return self.external(programme, binding, target, "Natura-2000-Ausgleich FP 3050")

    def organic(self, programme, binding):
        rows = [
            relation for relation in self.relations
            if relation["from"] == f"bb-2023-aukm-fp{programme}-2026"
            and relation.get("to") == "bb-2023-aukm-fp3180-dgl-2026"
            and any(binding in condition["from_bindings"]
                    and "3182" in condition["target_bindings"]
                    for condition in relation["eligibility_conditions"])
        ]
        self.assertEqual(len(rows), 1, (programme, binding, "3182"))
        return rows[0]

    def test_xlsx_locators_are_real_sheet_cells_not_fabricated_pdf_annotations(self):
        self.assertEqual(len(self.relations), 93)
        allowed_sheets = {
            "Kombi AUKM_AUKM", "AUKM_FP 40_Natura2000",
            "AUKM u FP 40_NATURA2000 m ÖR",
        }
        for relation in self.relations:
            locator = relation["source_locator"]
            if relation["id"] == "rel-bb-matrix-2026-40ad6a1316e4e3ca":
                # This PDF proves only the additional GL-ELP exclusion. The
                # triangle symbol itself still comes from the XLSX locator.
                self.assertTrue(relation["source_refs"])
                self.assertTrue(set(relation["source_refs"]).issubset(
                    self.requirements["req-bb-3120-bindings-2026"]["source_refs"]
                ))
            else:
                self.assertEqual(relation["source_refs"], [])
            self.assertEqual(locator["format"], "xlsx")
            self.assertEqual(locator["sha256"], SOURCE_SHA256)
            self.assertEqual(locator["path"], "sources/xlsx/doc-supp-bb-kombinationen-2026.xlsx")
            self.assertIn(locator["worksheet"], allowed_sheets)
            self.assertTrue(locator["header_ranges"] and locator["legend"])
            for cell_range in locator["ranges"]:
                self.assertRegex(cell_range, r"^[A-Z]+[1-9][0-9]*(?::[A-Z]+[1-9][0-9]*)?$")
            self.assertNotIn("page", locator)
            self.assertNotIn("boxes", locator)
            if locator["worksheet"] == "AUKM u FP 40_NATURA2000 m ÖR":
                self.assertIn("27.03.2025", locator["edition"])
                self.assertIn("11.03.2026", locator["edition"])

    def test_all_ten_programme_pairs_are_scoped_to_the_same_parcel(self):
        expected_ids = {f"bb-2023-aukm-fp{p}-2026" for p in PROGRAMMES}
        # Keep the original ten A-E pairs separate from newly resolved F targets.
        pairs = [r for r in self.relations
                 if r["from"] in expected_ids and r.get("to") in expected_ids]
        self.assertEqual(len(pairs), 10)
        self.assertEqual(len({frozenset((r["from"], r["to"])) for r in pairs}), 10)
        for relation in pairs:
            self.assertIn(relation["from"], expected_ids)
            self.assertIn(relation["to"], expected_ids)
            self.assertEqual(relation["type"], "incompatible")
            self.assertEqual(relation["matrix_symbol"], "leer")
            self.assertEqual(relation["scope"], "same_area")
            self.assertTrue(relation["conditional"])
            self.assertTrue(relation["eligibility_conditions"][0]["same_area"])
            self.assertEqual(len(relation["source_locator"]["ranges"]), 2)

    def test_resolved_organic_targets_keep_binding_and_same_area_conditions(self):
        rows = [r for r in self.relations
                if r.get("to") == "bb-2023-aukm-fp3180-dgl-2026"]
        self.assertEqual(len(rows), 8)
        for relation in rows:
            self.assertNotIn("target_external", relation)
            self.assertEqual(relation["scope"], "same_area")
            self.assertTrue(relation["conditional"])
            self.assertTrue(all("3182" in c["target_bindings"]
                                and c["same_area"] for c in relation["eligibility_conditions"]))
            self.assertEqual(relation["source_locator"]["sha256"], SOURCE_SHA256)

    def test_3120_heath_and_grassland_variants_have_different_eco_scheme_relations(self):
        for binding in ["3121", "3122"]:
            for target in ["ÖR1d", "ÖR3", "ÖR4", "ÖR5", "ÖR7"]:
                self.assertEqual(self.oer("3120", binding, target)["type"], "incompatible")
        for binding in ["3123", "3124"]:
            for target in ["ÖR1d", "ÖR3", "ÖR4", "ÖR5", "ÖR7"]:
                self.assertEqual(self.oer("3120", binding, target)["type"], "combinable")
            for target in ["ÖR1a", "ÖR1b", "ÖR1c", "ÖR2", "ÖR6"]:
                self.assertEqual(self.oer("3120", binding, target)["type"], "incompatible")

    def test_3110_eco_scheme_four_does_not_inherit_the_addon_permission_for_the_base(self):
        self.assertEqual(self.oer("3110", "3111", "ÖR4")["type"], "incompatible")
        self.assertEqual(self.oer("3110", "3111", "ÖR1d")["type"], "combinable")
        for binding in ["3111A", "3111B", "3111C", "3115", "3116", "3112", "3113", "3114"]:
            self.assertEqual(self.oer("3110", binding, "ÖR4")["type"], "combinable")
            self.assertEqual(self.oer("3110", binding, "ÖR1d")["type"], "incompatible")

    def test_3216_eco_scheme_five_keeps_the_heading_footnote_despite_the_blank_cell(self):
        relation = self.oer("3210", "3216", "ÖR5")
        self.assertEqual(relation["type"], "combinable")
        self.assertEqual(relation["matrix_symbol"], "x2)")
        self.assertTrue(relation["conditional"])
        self.assertEqual(set(relation["source_locator"]["ranges"]), {"K45", "A45:B45", "H86:M86"})
        self.assertIn("nach der Übergangsphase", relation["eligibility_conditions"][0]["condition"])
        self.assertIn("leer", relation["description"])
        for binding in ["3211", "3213A", "3213B", "3214", "3215", "3215A", "3215B"]:
            self.assertEqual(self.oer("3210", binding, "ÖR5")["type"], "incompatible")

    def test_arable_orchard_and_legume_eco_scheme_permissions_remain_variant_specific(self):
        for binding in ["3213A", "3213B"]:
            self.assertEqual(self.oer("3210", binding, "ÖR2")["type"], "combinable")
        self.assertEqual(self.oer("3210", "3211", "ÖR2")["type"], "incompatible")
        for target in ["ÖR2", "ÖR6"]:
            self.assertEqual(self.oer("3230", "3231", target)["type"], "combinable")
        self.assertEqual(self.oer("3230", "3231", "ÖR7")["type"], "incompatible")
        self.assertEqual(self.oer("3150", "3151A", "ÖR7")["type"], "combinable")
        self.assertEqual(self.oer("3150", "3151A", "ÖR4")["type"], "incompatible")

    def test_natura_late_use_condition_is_not_lost_or_extended_to_other_variants(self):
        for binding in ["3112", "3113", "3114"]:
            relation = self.natura("3110", binding, "11Z")
            self.assertEqual(relation["matrix_symbol"], "x1)")
            self.assertIn("Keine NSG-Auflage zur späten Nutzung", relation["eligibility_conditions"][0]["condition"])
        for binding in ["3111", "3111A", "3111C"]:
            self.assertEqual(self.natura("3110", binding, "11Z")["type"], "incompatible")
        self.assertEqual(self.natura("3110", "3111B", "11Z")["matrix_symbol"], "x")
        for binding in ["3115", "3116"]:
            for target in ["11Z", "21Z", "22Z", "24Z", "25Z"]:
                self.assertEqual(self.natura("3110", binding, target)["matrix_symbol"], "x")
        self.assertEqual(self.natura("3110", "3112", "21Z")["type"], "incompatible")

    def test_only_the_specific_arable_addon_is_positive_for_natura_51z(self):
        self.assertEqual(self.natura("3210", "3215B", "51Z")["matrix_symbol"], "x")
        for binding in ["3211", "3213A", "3213B", "3214", "3216", "3215", "3215A"]:
            self.assertEqual(self.natura("3210", binding, "51Z")["type"], "incompatible")
        self.assertEqual(self.natura("3210", "3215B", "52Z")["type"], "incompatible")
        self.assertEqual(self.natura("3210", "3215B", "53Z")["type"], "incompatible")

    def test_organic_higher_rate_requires_both_obligations_without_a_numeric_formula(self):
        for programme, binding in [("3120", "3121"), ("3120", "3123"), ("3210", "3216")]:
            relation = self.organic(programme, binding)
            self.assertEqual(relation["matrix_symbol"], "▲")
            self.assertIn("Beide Verpflichtungen", relation["eligibility_conditions"][0]["condition"])
            self.assertIn("beantragen", relation["eligibility_conditions"][0]["condition"])
            self.assertEqual(relation["combination"]["mode"], "not_determined")
        for binding in ["3122", "3124"]:
            self.assertEqual(self.organic("3120", binding)["type"], "incompatible")
        self.assertEqual(self.organic("3230", "3231")["type"], "incompatible")

    def test_every_matrix_relation_preserves_unknown_total_and_external_target_scope(self):
        for relation in self.relations:
            self.assertEqual(relation["combination"]["mode"], "not_determined")
            self.assertNotIn("total", relation["combination"])
            self.assertNotIn("adjustment", relation["combination"])
            self.assertTrue(relation["conditional"])
            if relation.get("target_external"):
                self.assertIsNone(relation["to"])
                self.assertEqual(relation["target_external"]["region"], "BB")
                self.assertEqual(relation["target_external"]["period_id"], "p2023")

    def test_3123_organic_triangle_preserves_the_brochure_exclusion_for_nc492(self):
        relation = self.organic("3120", "3123")
        self.assertEqual(relation["matrix_symbol"], "▲")
        condition = relation["eligibility_conditions"][0]["condition"]
        self.assertIn("3123", condition)
        self.assertIn("NC 492", condition)
        self.assertIn("ausgeschlossen", condition)
        self.assertIn("NC 492", relation["description"])
        self.assertEqual(relation["combination"]["mode"], "not_determined")

    def test_internal_contexts_are_attributed_summaries_without_invented_facts_or_triples(self):
        for programme in ["3110", "3210"]:
            requirement = self.requirements[f"req-bb-{programme}-matrix-internal-combinations-2026"]
            self.assertEqual(requirement["role"], "source_context")
            self.assertEqual(requirement["source_refs"], [])
            self.assertEqual(requirement["structured"]["facts"], [])
            self.assertEqual(requirement["structured"]["rules"], [])
            self.assertIn("Dreierkombination", requirement["text"])
            self.assertIn("Kombi AUKM_AUKM", requirement["text"])
            self.assertEqual(requirement["review"]["input_sha256"], hashlib.sha256(requirement["text"].encode()).hexdigest())
        requirement = self.requirements["req-bb-3210-matrix-internal-combinations-2026"]
        self.assertIn("3213A und 3213B teilen eine Matrixzeile", requirement["text"])


if __name__ == "__main__":
    unittest.main()
