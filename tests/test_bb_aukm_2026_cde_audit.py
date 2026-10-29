"""Regressions from the independent reading of Brandenburg AUKM parts C–E.

Source scope: directive 31 March 2026, physical pages 14–19; application
brochure 24 February 2026, physical pages 83, 88 and 94–97. These tests protect
the recorded distinctions; they do not decide an individual funding claim.
"""

import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class BrandenburgCDEAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.requirements = {
            item["id"]: item
            for item in json.loads(
                (ROOT / "data/requirements.json").read_text(encoding="utf-8")
            )
        }
        cls.measures = {
            code: json.loads(
                (ROOT / f"data/measures/bb-2023-aukm-fp{code}-2026.json").read_text(
                    encoding="utf-8"
                )
            )
            for code in (3150, 3210, 3230)
        }

    def facts(self, slug):
        requirement = self.requirements[f"req-bb-{slug}-2026"]
        return {
            fact["id"].removeprefix(f"fact-bb-{slug}-2026-"): fact
            for fact in requirement["structured"]["facts"]
        }

    def test_legume_payment_preserves_holding_wide_organic_exclusion(self):
        """A conventionally managed parcel alone does not remove E 3.2."""
        excluded = self.facts("3230-eligibility")["organic-excluded"]
        self.assertEqual(excluded["subject"]["normalized"]["object"], "holding")
        self.assertEqual(excluded["operator"], "prohibited")
        payment = self.facts("3230-payment")
        conditions = [
            self.measures[3230]["payments"][0]["conditions"],
            payment["amount-base"]["scope"]["applies_when"],
            payment["rate-base-condition"]["value"],
        ]
        for condition in conditions:
            self.assertIn("Ökologisch wirtschaftende Betriebe sind ausgeschlossen", condition)
        self.assertEqual(payment["amount-base"]["unit"], "EUR/ha/year")

    def test_conversion_confirmation_does_not_create_an_unbounded_extension_trigger(self):
        """C 4.4.1 names the 2024 cohort and parenthetical extensions."""
        facts = self.facts("3210-permanent-conversion")
        condition = facts["confirmation-2024-condition"]["value"]
        self.assertIn("Beginn 01.01.2024 (gilt auch für neue Flächen", condition)
        self.assertNotIn("01.01.2024 oder", condition)
        self.assertIn("keine daraus abgeleitete Geltung für andere", condition)
        self.assertEqual(facts["nature-confirmation"]["scope"]["applies_when"], condition)
        # The separate 2026 spatial/confirmation source question remains open.
        question = self.requirements["req-bb-3210-conversion-edition-conflict-2026"]
        self.assertEqual(question["review"]["status"], "reviewed_ambiguous")
        self.assertEqual(question["structured"]["facts"], [])

    def test_orchard_example_code_is_not_given_unproved_historical_provenance(self):
        requirement = self.requirements["req-bb-3150-application-binding-2026"]
        self.assertIn("Bindung 3151A", requirement["text"])
        self.assertIn("Bindung 2151A", requirement["text"])
        self.assertEqual(
            self.facts("3150-application-binding")["binding"]["value"],
            "3151A und Baumanzahl je Parzelle",
        )
        notes = " ".join(self.measures[3150]["quality_notes"])
        self.assertNotIn("Altcode", notes)
        self.assertNotIn("Altcode", requirement["structured"]["coverage_note"])

    def test_orchard_density_boundaries_are_per_parcel_not_per_holding(self):
        """D 3.2 permits exactly 48–120 trees on a 1.2 ha parcel."""
        density = self.facts("3150-eligibility")["tree-density"]
        self.assertEqual((density["operator"], density["unit"]), ("between", "tree/ha"))
        self.assertIn("Antragsparzelle", density["scope"]["basis"])
        for trees, expected in [(47, False), (48, True), (120, True), (121, False)]:
            with self.subTest(trees=trees):
                observed = density["value"] * 1.2 <= trees <= density["max_value"] * 1.2
                self.assertEqual(observed, expected)
        # The grant's base remains tree count, not a flat hectare rate.
        self.assertEqual(self.measures[3150]["payments"][0]["basis"], "tree")

    def test_legume_seed_threshold_includes_sixty_and_is_only_nc250(self):
        """E 4.2 uses seed mass, including the 60% boundary."""
        mixture = self.facts("3230-mixture")["legume-seed-share"]
        self.assertEqual((mixture["operator"], mixture["unit"]), ("gte", "percent"))
        self.assertIn("Gewichtsanteil an Aussaatmenge", mixture["scope"]["basis"])
        self.assertIn("Nur Gemenge", mixture["scope"]["applies_when"])
        self.assertIn("NC 250", mixture["scope"]["applies_when"])
        for seed_mass_percent, expected in [(59.9, False), (60, True), (60.1, True)]:
            with self.subTest(seed_mass_percent=seed_mass_percent):
                self.assertEqual(seed_mass_percent >= mixture["value"], expected)
        dispute = self.requirements["req-bb-3230-nc213-edition-conflict-2026"]
        self.assertEqual(dispute["structured"]["facts"], [])


if __name__ == "__main__":
    unittest.main()
