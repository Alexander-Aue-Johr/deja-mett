"""2021 GL/BB/NG combination cells, source groups and calculation boundaries."""

import collections
import json
import os
from pathlib import Path
import unittest


ROOT = Path(os.environ.get("DEJA_TEST_PROJECT", Path(__file__).resolve().parents[1]))
PREFIX = "req-ni-nib-2021-matrix-"
REL_PREFIX = "rel-ni-nib-2021-matrix-"
MAIN = "doc-supp-ni-nib-aum-kombinationen-2021"
WATER = "doc-supp-ni-nib-aum-wasserschutz-kombinationen-2021"


def mid(code):
    return "ni-2014-nib-aum-" + code.lower().replace(".", "-") + "-2021"


class NibAum2021CombinationCompletion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = {
            key: json.loads((ROOT / "data" / (key + ".json")).read_text())
            for key in ("requirements", "relations", "annotations", "documents")
        }
        applicability = json.loads((ROOT / "data/requirement_applicability.json").read_text())
        # Optional private fragment overlay allows the same durable assertions
        # to be run before integration, without changing the canonical arrays.
        fragment_path = os.environ.get("DEJA_MATRIX_COMPLETION_FRAGMENT")
        if fragment_path:
            fragment = json.loads(Path(fragment_path).read_text())
            for key in ("requirements", "relations", "annotations"):
                indexed = {row["id"]: row for row in data[key]}
                indexed.update({row["id"]: row for row in fragment[key]})
                data[key] = list(indexed.values())
            indexed = {
                (a["requirement_id"], a.get("group_id")): a
                for a in applicability["assignments"]
            }
            indexed.update({
                (a["requirement_id"], a.get("group_id")): a
                for a in fragment["applicability_assignments"]
            })
            applicability["assignments"] = list(indexed.values())
        cls.req = {r["id"]: r for r in data["requirements"]}
        cls.annotations = {a["id"]: a for a in data["annotations"]}
        cls.documents = {d["id"]: d for d in data["documents"]}
        cls.relations = [r for r in data["relations"] if r["id"].startswith(REL_PREFIX)]
        cls.assignments = {
            a["requirement_id"]: a for a in applicability["assignments"]
            if a.get("group_id", "").startswith("ni-nib-2021-matrix-")
        }
        cls.measures = {
            m["id"]: m for m in (
                json.loads(p.read_text())
                for p in (ROOT / "data/measures").glob("ni-2014-nib-aum-*-2021.json")
            )
        }

    def pair(self, a, b):
        records = [
            r for r in self.relations
            if r.get("to") and {r["from"], r["to"]} == {mid(a), mid(b)}
        ]
        self.assertEqual(len(records), 1, (a, b, [r["id"] for r in records]))
        return records[0]

    def external(self, code, partner, table=None):
        records = [
            r for r in self.relations
            if r["from"] == mid(code) and r.get("target_external", {}).get("code") == partner
            and (table is None or r["id"].startswith(REL_PREFIX + table + "-"))
        ]
        self.assertEqual(len(records), 1, (code, partner))
        return records[0]

    def test_all_43_records_survive_and_missing_matrix_codes_do_not_become_exclusions(self):
        self.assertEqual(len(self.measures), 43)
        endpoints = {r["from"] for r in self.relations} | {r["to"] for r in self.relations if r.get("to")}
        self.assertTrue(endpoints <= self.measures.keys())
        for absent in ("BV2", "AL1", "AL4", "NG2"):
            self.assertNotIn(mid(absent), endpoints)
        present_gl_bb_ng = {
            m["id"] for m in self.measures.values()
            if m["code"].startswith(("GL", "BB", "NG")) and m["code"] != "NG2"
        }
        self.assertEqual(len(present_gl_bb_ng), 19)
        self.assertTrue(present_gl_bb_ng <= endpoints)

    def test_former_external_gl_bb_ng_targets_are_local_under_their_stable_ids(self):
        localised = [
            r for r in self.relations
            if any("-external-" + prefix in r["id"] for prefix in ("gl", "bb", "ng"))
        ]
        self.assertEqual(len(localised), 234)
        for r in localised:
            self.assertIn(r["to"], self.measures)
            self.assertNotIn("target_external", r)
        self.assertFalse(any(
            r.get("target_external", {}).get("code", "").startswith(("GL", "BB", "NG"))
            for r in self.relations
        ))

    def test_no_duplicate_cell_relations_after_localising_external_endpoints(self):
        signatures = [
            (r["edition"], tuple(sorted((r["from"], r.get("to") or r["target_external"]["code"]))))
            for r in self.relations
        ]
        duplicates = [k for k, count in collections.Counter(signatures).items() if count > 1]
        self.assertFalse(duplicates)
        self.assertEqual(len(self.relations), 1202)

    def test_all_water_rows_have_all_24_real_nib_columns(self):
        rows = [r for k, r in self.req.items() if k.startswith(PREFIX + "water-fv-")]
        self.assertEqual(len(rows), 15)
        expected = {
            "BV1", "BV3", "AL2", "AL3", "AL5", "BS1", "BS2", "BS3", "BS4",
            "BS5", "BS6", "BS7", "BS8", "BS9", "GL1", "GL2", "GL3", "GL4",
            "GL5", "BB1", "BB2", "NG1", "NG3", "NG4",
        }
        for row in rows:
            facts = row["structured"]["facts"]
            self.assertEqual({f["scope"]["table_column"] for f in facts}, expected)
            self.assertEqual(len(facts), 24)
            # The five external ÖVF/EA columns remain original source context,
            # rather than being applied as conditions on all NiB measures.
            self.assertEqual(len(row["structured"]["residual_spans"]), 5)

    def test_water_group_expansion_is_explicit_and_eler_does_not_invent_group_rows(self):
        row = self.req[PREFIX + "water-fv-i-a"]
        by_code = {f["scope"]["table_column"]: f for f in row["structured"]["facts"]}
        for group in ("GL1", "GL2", "GL3"):
            self.assertEqual(
                set(by_code[group]["applies_to"]["measure_ids"]),
                {mid(group), mid(group + ".1"), mid(group + ".2")},
            )
            self.assertNotIn(PREFIX + "eler-row-" + group.lower(), self.req)
        self.assertEqual(
            set(by_code["GL5"]["applies_to"]["measure_ids"]),
            {mid("GL5"), mid("GL5.1"), mid("GL5.2"), mid("GL5.3")},
        )
        for code in ("GL5", "GL5.1", "GL5.2", "GL5.3"):
            self.assertEqual(self.pair(code, "BV1")["matrix_symbol"], "D*")
            self.assertEqual(self.external(code, "EA")["matrix_symbol"], "+3")

    def test_base_prerequisite_and_matrix_minus_are_distinct_source_assertions(self):
        for child, base, number in (("GL1.2", "GL1.1", "95"), ("GL2.2", "GL2.1", "103"), ("GL3.2", "GL3.1", "111")):
            r = self.pair(child, base)
            self.assertEqual((r["matrix_symbol"], r["type"], r["status"], r["scope"]),
                             ("-", "incompatible", "documented", "same_area"))
            self.assertTrue(r["conditional"])
            self.assertTrue(r["conflict_group"])
            self.assertIn("Nr. " + number, r["description"])
            self.assertIn("Interpretationshinweis", r["description"])
            self.assertIn("keine amtlich belegte Konfliktauflösung", r["description"])
            self.assertEqual(r["combination"]["mode"], "not_determined")
            docs = {self.annotations[a]["doc"] for a in r["source_refs"]}
            self.assertIn(MAIN, docs)
            self.assertIn("doc-ni-nib-aum-2014-fassung-2021", docs)

    def test_dstar_e_and_qualified_pluses_keep_their_distinct_meaning(self):
        for code in ("GL1.1", "GL3.1", "GL3.2", "BB1", "BB2"):
            r = self.pair(code, "BV1")
            self.assertEqual(r["matrix_symbol"], "D*")
            self.assertTrue(r["group_rule"])
            self.assertEqual(r["combination"]["mode"], "not_determined")
            self.assertIn("BV1-Prämie +", r["combination"]["note"])
        for code in ("GL1.2", "GL4"):
            r = self.pair(code, "BV1")
            self.assertEqual(r["matrix_symbol"], "E")
            self.assertTrue(r["conditional"])
        self.assertEqual(self.pair("GL4", "AL3")["matrix_symbol"], "+2")
        ng = self.pair("NG1", "AL2.2")
        self.assertEqual(ng["matrix_symbol"], "+4")
        self.assertIn("Ausnahmejahr", ng["description"])
        self.assertIn("abgesenktem Fördersatz", ng["description"])

    def test_plus_three_retains_original_or_not_silent_and(self):
        r = self.req[PREFIX + "eler-legend-plus3"]
        self.assertIn("Nutzung oder Düngung nicht eingeschränkt", r["text"])
        self.assertEqual(r["structured"]["rules"][0]["then"]["op"], "any")
        self.assertEqual(len(r["structured"]["rules"][0]["then"]["args"]), 2)
        self.assertNotIn("Weder", json.dumps(r, ensure_ascii=False))

    def test_water_biotope_double_funding_and_ng_alternatives_are_not_flattened(self):
        for code in ("BB1", "BB2"):
            r = self.external(code, "FV-I.B")
            self.assertEqual((r["matrix_symbol"], r["type"]), ("DF", "incompatible"))
            self.assertEqual(self.external(code, "FV-I.A")["matrix_symbol"], "-")
        self.assertEqual(self.external("NG1", "FV-I.F1")["matrix_symbol"], "E")
        self.assertEqual(self.external("NG1", "FV-I.C")["matrix_symbol"], "-")
        for code in ("NG3", "NG4"):
            self.assertEqual(self.external(code, "FV-I.H")["matrix_symbol"], "+")
            self.assertEqual(self.external(code, "FV-I.G")["matrix_symbol"], "DF")

    def test_supplements_and_point_coefficients_do_not_gain_automatic_pair_sums(self):
        for code in ("GL1", "GL2", "GL3", "GL5", "GL1.2", "GL2.2", "GL3.2"):
            r = self.external(code, "FV-I.A")
            self.assertEqual(r["matrix_symbol"], "+")
            self.assertEqual(r["combination"]["mode"], "not_determined")
        self.assertEqual(self.external("GL4", "FV-I.D")["combination"]["mode"], "not_determined")
        for a, b in (("GL2.1", "BV1"), ("GL2.2", "AL3"), ("GL5.3", "AL3"), ("NG3", "BV1")):
            self.assertEqual(self.pair(a, b)["combination"]["mode"], "not_determined")
        self.assertEqual(self.external("GL1.1", "FV-I.A")["combination"]["mode"], "sum")

    def test_efa_types_reuse_the_common_deduction_and_do_not_create_farming_classes(self):
        legend = self.req[PREFIX + "eler-legend-efa"]
        f = legend["structured"]["facts"][0]
        self.assertEqual(f["scope"]["canonical_requirement_id"],
                         "req-ni-nib-2021-common-ecological-focus-deduction")
        self.assertEqual(f["predicate_role"], "source_symbol_definition")
        self.assertEqual(self.external("AL2.2", "ÖVF")["matrix_symbol"], "Z")
        self.assertEqual(self.external("BS2", "ÖVF")["matrix_symbol"], "B")
        self.assertEqual(self.external("BS8", "ÖVF")["matrix_symbol"], "H")
        for code in ("GL1.1", "GL5.3", "BB1", "NG1", "NG3", "NG4"):
            self.assertEqual(self.external(code, "ÖVF")["matrix_symbol"], "-")
        for suffix in ("eler-legend-higher", "water-legend-efa-deduction"):
            r = self.req[PREFIX + suffix]
            self.assertEqual(r["role"], "source_context")
            self.assertNotIn(r["id"], self.assignments)

    def test_fact_endpoints_are_narrower_than_row_scope_and_have_exact_sources(self):
        for rid, r in self.req.items():
            if not rid.startswith(PREFIX):
                continue
            for f in r["structured"]["facts"]:
                span = f["evidence"]["source_span"]
                self.assertEqual(f["evidence"]["quote"], r["text"][span["start"]:span["end"]])
                self.assertTrue(f["evidence"]["source_refs"])
                for ref in f["evidence"]["source_refs"] + f["evidence"].get("context_source_refs", []):
                    self.assertIn(ref, self.annotations)
                endpoints = f.get("applies_to", {}).get("measure_ids")
                if endpoints:
                    self.assertTrue(set(endpoints) <= set(self.assignments[rid]["measure_ids"]))
        ea_row = self.req[PREFIX + "eler-row-ea"]
        plus_three = next(f for f in ea_row["structured"]["facts"] if f["value"] == "+3")
        self.assertEqual(set(plus_three["applies_to"]["measure_ids"]),
                         {mid("GL5"), mid("GL5.1"), mid("GL5.2"), mid("GL5.3")})


if __name__ == "__main__":
    unittest.main()
