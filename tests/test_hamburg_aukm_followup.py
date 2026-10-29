"""Source-bound regressions for AUKM changes and transfer of commitments.

The supplied directive distinguishes a request to adapt a commitment from an
approval, and AN 3 has a specific repayment consequence on a transfer without
takeover. These cases must retain their scope in the existing rule projection.
"""

import json
from pathlib import Path
import unittest

from tools.classification_rules import ast_occurrences, fact_applies, rule_context


ROOT = Path(__file__).resolve().parents[1]
NEW_REQUIREMENTS = {
    "req-hh-aukm-flaechenzugang-2026",
    "req-hh-aukm-verpflichtungsanpassung-2026",
    "req-hh-aukm-uebergang-ohne-uebernahme-2026",
    "req-hh-aukm-aenderung-rechtsrahmen-2026",
}


def read(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


class HamburgAukmFollowupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.requirements = {r["id"]: r for r in read("data/requirements.json")}
        cls.annotations = {a["id"]: a for a in read("data/annotations.json")}
        cls.assignments = read("data/requirement_applicability.json")["assignments"]
        cls.measures = {
            m["code"].replace(" ", ""): m
            for p in (ROOT / "data/measures").glob("hh-2023-aukm-*.json")
            for m in [json.loads(p.read_text(encoding="utf-8"))]
        }

    def test_an3_repayment_does_not_apply_to_other_hamburg_procedures(self):
        requirement = self.requirements["req-hh-aukm-uebergang-ohne-uebernahme-2026"]
        repayment = next(f for f in requirement["structured"]["facts"]
                         if f["subject"]["normalized"].get("action") == "repay_funding")
        applicable_codes = {
            code for code, measure in self.measures.items()
            if fact_applies(repayment, measure)
        }
        self.assertEqual({"AN3"}, applicable_codes)
        self.assertTrue(repayment["conditional"])
        self.assertEqual(("required", "obligation"),
                         (repayment["operator"], repayment["modality"]))

    def test_repayment_rule_requires_a_transfer_and_absent_takeover(self):
        requirement = self.requirements["req-hh-aukm-uebergang-ohne-uebernahme-2026"]
        rule = requirement["structured"]["rules"][0]
        self.assertEqual("if", rule["kind"])
        self.assertEqual("all", rule["condition"]["op"])
        self.assertEqual({
            ("fact-hh-aukm-an3-bewirtschafterwechsel-2026", False, False),
            ("fact-hh-aukm-an3-verpflichtungsuebernahme-2026", True, False),
        }, set(ast_occurrences(rule["condition"])))
        context = rule_context(requirement, "fact-hh-aukm-an3-rueckzahlung-bei-nichtuebernahme-2026")
        self.assertEqual([{
            "rule_id": rule["id"], "branch": "then", "negated": False, "alternative": False,
        }], context)

    def test_gn5_adaptation_keeps_both_necessary_conditions(self):
        requirement = self.requirements["req-hh-aukm-verpflichtungsanpassung-2026"]
        self.assertIn(requirement["id"], self.measures["GN5"]["requirement_ids"])
        request = next(f for f in requirement["structured"]["facts"]
                       if f["id"] == "fact-hh-aukm-anpassung-beantragen-2026")
        self.assertEqual(("permitted", "permission"),
                         (request["operator"], request["modality"]))
        rule = requirement["structured"]["rules"][0]
        self.assertEqual("necessary_condition", rule["implication"])
        self.assertEqual({"op": "fact", "fact_id": request["id"]}, rule["condition"])
        self.assertEqual("all", rule["then"]["op"])
        self.assertEqual({
            "fact-hh-aukm-anpassung-strategieplan-2026",
            "fact-hh-aukm-anpassung-begruendung-2026",
        }, {fact_id for fact_id, _, _ in ast_occurrences(rule["then"])})
        self.assertIn("keine Feststellung einer erteilten Genehmigung", request["scope"]["applies_when"])

    def test_new_contexts_do_not_import_old_editions_or_other_countries(self):
        for requirement_id in NEW_REQUIREMENTS:
            requirement = self.requirements[requirement_id]
            self.assertEqual("partial", requirement["structured"]["status"])
            self.assertEqual({"doc-supp-ni-aukm-richtlinie-2025"}, {
                self.annotations[ref]["doc"] for ref in requirement["source_refs"]
            })
            assigned = {
                measure_id for item in self.assignments
                if item["requirement_id"] == requirement_id
                for measure_id in item["measure_ids"]
            }
            self.assertEqual({m["id"] for m in self.measures.values()}, assigned)
            for measure in self.measures.values():
                self.assertIn(requirement_id, measure["requirement_ids"])
                self.assertEqual("partial", measure["extraction_status"])

    def test_original_cross_reference_and_both_pages_remain_available(self):
        requirement = self.requirements["req-hh-aukm-uebergang-ohne-uebernahme-2026"]
        self.assertIn("nach Nummer 6.8", requirement["text"])
        self.assertIn("ansonsten muss der bisher gewährte Zuwendungsbetrag zurückgezahlt werden", requirement["text"])
        self.assertEqual({15, 16}, {
            self.annotations[ref]["page"] for ref in requirement["source_refs"]
        })
        contexts = read("data/classification_review.json")["open_contexts"]
        conflict = next(c for c in contexts if c["id"] == "open-hh-aukm-uebernahme-querverweis")
        self.assertIn("Nr. 6.9", conflict["reason"])
        self.assertIn("nicht eigenmächtig", conflict["resolution"])


if __name__ == "__main__":
    unittest.main()
