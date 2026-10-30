"""Regressions from the independent SH original-source review of 30 October 2026."""
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def read_data(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


class SchleswigHolsteinSourceReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.requirements = {row["id"]: row for row in read_data("requirements.json")}
        cls.annotations = {row["id"]: row for row in read_data("annotations.json")}
        cls.assertions = read_data("classification_assertions.json")["assertions"]

    def test_mandatory_mowing_windows_use_g21_not_g221(self):
        # JRC133862, physical pp. 46–47: a time window forming part of a
        # mowing obligation belongs to G21, including a chosen mowing branch.
        fact_ids = [
            f"fact-sh-{programme}-{phase}-{number}-2026"
            for programme in ("wertgruenland", "gruenlandlebensraeume")
            for phase, number in (("entwicklung-jahr2", 2),
                                  ("entwicklung-jahre3bis5", 3), ("erhaltung", 5))
        ] + ["fact-sh-umwandlung-jahre2bis5-4-2026"]
        for fact_id in fact_ids:
            with self.subTest(fact_id=fact_id):
                rows = [row for row in self.assertions
                        if row.get("fact_id") == fact_id and row["scheme"] == "jrc"]
                self.assertEqual([row["class_id"] for row in rows], ["jrc:G21"])
                self.assertEqual(rows[0]["context"]["meaning"], "obligation")
                self.assertEqual(rows[0]["context"]["applicability"], "conditional")
                self.assertEqual(rows[0]["context"]["review"]["human"], "not_reviewed")

    def test_earliest_permitted_mowing_dates_keep_g221(self):
        # These are earliest permissible dates, not prescribed windows for
        # performing an obligatory cut. A blanket replacement would be wrong.
        fact_ids = {
            "fact-sh-halligprogramm-maehzuschuss-1-2026",
            "fact-sh-rastplaetze-maehweide-wahlfreiheit-1-2026",
        }
        rows = [row for row in self.assertions if row.get("fact_id") in fact_ids
                and row["scheme"] == "jrc"]
        self.assertEqual({row["fact_id"] for row in rows}, fact_ids)
        self.assertEqual({row["class_id"] for row in rows}, {"jrc:G221"})

    def test_hay_transfer_remains_possible_in_both_conversion_paths(self):
        # Conversion short information p. 1 and guideline pp. 3–4 explicitly
        # allow transferred cuttings as an alternative to a seed mixture.
        for phase in ("ansaat", "spaetansaat-ausnahme"):
            with self.subTest(phase=phase):
                requirement = self.requirements[f"req-sh-umwandlung-{phase}-2026"]
                fact = next(row for row in requirement["structured"]["facts"]
                            if row["id"] == f"fact-sh-umwandlung-{phase}-1-2026")
                self.assertIn("Mahdgutübertragung", fact["evidence"]["quote"])
                normalised = fact["subject"]["normalized"]
                self.assertEqual(normalised["object"], "land_parcel")
                self.assertEqual(normalised["mapping_status"], "partial")
                self.assertNotIn("action", normalised)

    def test_site_suitability_confirmation_is_not_cut_off(self):
        # Shared grassland guideline, physical p. 7, no. 4.1.3.
        requirement = self.requirements[
            "req-sh-wertgruenland+gruenlandlebensraeume-gebiets-zugang-2026"]
        clause = ("Die Standorteignung ist vorab durch die Beratung zu überprüfen "
                  "und mit der Antragstellung zu bestätigen.")
        self.assertTrue(requirement["text"].endswith(clause))
        anchor = self.annotations["a-sh-2026-2f11e76e8904d3e6"]
        self.assertTrue(anchor["quote"].endswith(clause))
        self.assertEqual(requirement["source_segments"][-1]["end"], len(requirement["text"]))

    def test_hallig_records_include_mowing_date_and_saltmarsh_areas(self):
        # Hallig guideline, physical p. 11, no. 7.4: the list continues
        # after "Nettogrößen und" with two further mandatory record contents.
        requirement = self.requirements["req-sh-halligprogramm-auszahlung-nachweis-2026"]
        clause = ("Benennung der Mähflächen einschl. Nettogrößen und Mähzeitpunkt sowie "
                  "• ggf. Benennung der Salzwiesenbracheflächen einschl. Nettogrößen")
        self.assertIn(clause, requirement["text"])
        anchor = self.annotations["a-sh-2026-9f459605e7357fe8"]
        self.assertIn(clause, anchor["quote"])
        self.assertEqual(requirement["source_segments"][-1]["end"], len(requirement["text"]))
        self.assertEqual([fact["value"] for fact in requirement["structured"]["facts"]],
                         ["05-15", "09-01"])
        for fact in requirement["structured"]["facts"]:
            span = fact["evidence"]["source_span"]
            self.assertEqual(fact["evidence"]["quote"],
                             requirement["text"][span["start"]:span["end"]])


if __name__ == "__main__":
    unittest.main()
