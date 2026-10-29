"""Keep dated Sommerweide forms separate from programme facts and approval."""

import json
from pathlib import Path
import unittest

from tools.fact_search import build_fact_search_index


ROOT = Path(__file__).resolve().parents[1]
SUMMER = "hh-2023-sommerweide-milchkuehe-2025"
FORMS = (
    ("abweichung", "anzeigeformular-flaechenzustand"),
    ("ausnahme", "genehmigungsformular"),
)


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class HamburgSommerweideFormContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.documents = {row["id"]: row for row in load("data/documents.json")}
        cls.requirements = {row["id"]: row for row in load("data/requirements.json")}
        cls.annotations = {row["id"]: row for row in load("data/annotations.json")}
        cls.downloads = {
            row["document_id"]: row
            for row in load("docs/HAMBURG_QUELLEN_DOWNLOADS_2026-10-29.json")["documents"]
        }

    def test_form_date_does_not_replace_download_or_payment_edition(self):
        for short, name in FORMS:
            with self.subTest(form=short):
                doc_id = f"doc-supp-ni-hh-sommerweide-{short}"
                provenance = self.documents[doc_id]["provenance"]
                self.assertEqual(provenance["retrieved_at"], "2026-10-29")
                self.assertEqual(
                    provenance["edition"],
                    "Formularstand 28.02.2023; Downloadstand 29.10.2026",
                )
                self.assertEqual(self.downloads[doc_id]["edition"], provenance["edition"])
                requirement = self.requirements[f"req-hh-sommerweide-{name}-2025"]
                self.assertIn("Stand 28.02.2023", requirement["text"])
                self.assertIn("aktuelle Vollzugsgeltung ist nicht bestätigt", requirement["review"]["reason"])
        measure = load(f"data/measures/{SUMMER}.json")
        self.assertIn("01.03.2025", measure["edition"])
        payment, = measure["payments"]
        self.assertEqual((payment["amount"], payment["unit"]), (75, "gv"))

    def test_subset_form_options_do_not_create_participation_or_approval_facts(self):
        contexts = [
            self.requirements[f"req-hh-sommerweide-{name}-2025"]
            for _, name in FORMS
        ]
        for context in contexts:
            self.assertEqual(context["role"], "source_context")
            self.assertIn("einzelne Tiere/ Gruppen", context["text"])
            self.assertIn("Ohrmarkennummern ist dann anzuhängen", context["text"])
            self.assertEqual(context["structured"]["rules"], [])
        self.assertEqual(build_fact_search_index({"requirements": contexts})["facts"], [])

        whole_herd = self.requirements["req-hh-sommerweide-gesamtbetrieb-2025"]
        herd_fact, = whole_herd["structured"]["facts"]
        self.assertEqual(herd_fact["value"], "Alle Milchkühe in NI und FHH")
        approval = self.requirements["req-hh-sommerweide-vorherige-genehmigung-2025"]
        approval_fact = next(
            fact for fact in approval["structured"]["facts"]
            if fact["id"] == "fact-hh-sommerweide-vorherige-genehmigung-2025"
        )
        self.assertEqual(approval_fact["operator"], "required")
        self.assertNotIn("value", approval_fact)

    def test_new_form_anchors_match_actual_pdf_text_geometry(self):
        try:
            import fitz
        except ImportError:
            self.skipTest("Original-PDF rectangle check requires PyMuPDF")
        for short, _ in FORMS:
            doc_id = f"doc-supp-ni-hh-sommerweide-{short}"
            with fitz.open(ROOT / "sources/pdf" / f"{doc_id}.pdf") as pdf:
                actual_lines = [
                    ("".join(span["text"] for span in line["spans"]).strip(), line["bbox"])
                    for block in pdf[0].get_text("dict")["blocks"]
                    for line in block.get("lines", [])
                ]
            for suffix in ("tierumfang", "formularstand"):
                annotation = self.annotations[f"a-hh-sommerweide-{short}-{suffix}-2023-p1"]
                self.assertEqual((annotation["doc"], annotation["page"]), (doc_id, 1))
                for run in annotation["text_runs"]:
                    self.assertTrue(any(
                        text == run["text"] and
                        all(abs(actual - stored) < 0.002 for actual, stored in zip(box, run["box"]))
                        for text, box in actual_lines
                    ), f"Unbelegtes Textrechteck: {annotation['id']} / {run['text']}")
                if suffix == "formularstand":
                    self.assertEqual(annotation["quote"], "Stand 28.02.2023")


if __name__ == "__main__":
    unittest.main()
