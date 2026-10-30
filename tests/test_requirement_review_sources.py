"""Independent text/geometry examples for the read-only review evidence layer."""
from contextlib import redirect_stdout, redirect_stderr
import io

import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.requirement_review_sources import source_boundary_signals, source_context


def stored_fixture(text, runs, *, segments=None):
    annotation = {
        "id": "a-test", "doc": "doc-test", "page": 1,
        "quote": "\n".join(runs),
        "boxes": [[10, 10 + 20 * index, 500, 25 + 20 * index] for index in range(len(runs))],
    }
    annotation["text_runs"] = [{"text": value, "box": box}
                               for value, box in zip(runs, annotation["boxes"])]
    requirement = {"id": "req-test", "text": text, "source_refs": ["a-test"]}
    if segments is not None:
        requirement["source_segments"] = segments
    return requirement, {"a-test": annotation}


class StoredBoundaryTests(unittest.TestCase):
    def test_zf_abbreviation_does_not_hide_a_missing_reference_target(self):
        requirement, annotations = stored_fixture("Die Dokumentation erfolgt nach Zf.", [
            "Die Dokumentation erfolgt nach Zf. D.1.3.2 g nach Zeitpunkt, Art und Menge.",
        ])
        signals = source_boundary_signals(requirement, annotations)
        self.assertEqual(len(signals), 1)
        self.assertIn("D.1.3.2", signals[0]["evidence"]["remaining_same_line"])

    def test_technical_segment_boundary_keeps_the_complete_sentence(self):
        text = "Die Wiese darf nur nach dem 15. Juni gemäht werden."
        boundary = len("Die Wiese darf nur")
        requirement, annotations = stored_fixture(text, [text], segments=[
            {"start": 0, "end": boundary, "source_refs": ["a-test"]},
            {"start": boundary, "end": len(text), "source_refs": ["a-test"]},
        ])
        self.assertEqual(source_boundary_signals(requirement, annotations), [])

    def test_segment_stops_inside_the_original_run_even_before_a_later_segment(self):
        first = "Die Wiese darf nur"
        text = first + "\n4.2 Höhe der Förderung"
        requirement, annotations = stored_fixture(text, [
            "Die Wiese darf nur nach dem 15. Juni gemäht werden.",
        ], segments=[{"start": 0, "end": len(first), "source_refs": ["a-test"]},
                     {"start": len(first) + 1, "end": len(text), "source_refs": ["a-later"]}])
        signals = source_boundary_signals(requirement, annotations)
        self.assertEqual(len(signals), 1)
        self.assertEqual(signals[0]["evidence"]["source_segment_index"], 0)
        self.assertEqual(signals[0]["evidence"]["remaining_same_line"], " nach dem 15. Juni gemäht werden.")
        self.assertIn("not_independent_pdf", signals[0]["evidence"]["evidence_layer"])

    def test_abbreviation_can_end_an_incomplete_reference_but_numbers_remain_distinct(self):
        requirement, annotations = stored_fixture("Der Antrag gilt gemäß § 4 Abs.", [
            "Der Antrag gilt gemäß § 4 Abs. 2 für alle Verpflichtungsflächen.",
        ])
        self.assertEqual(len(source_boundary_signals(requirement, annotations)), 1)
        requirement, annotations = stored_fixture("Nach Abschnitt 1.1 ist die Mahd", [
            "Nach Abschnitt 11 ist die Mahd erst im Juli zulässig.",
        ])
        self.assertEqual(source_boundary_signals(requirement, annotations), [])

    def test_long_complete_exception_and_a_following_sentence_are_not_a_cut(self):
        text = (
            "Eine Mahd vor dem 15. Juni ist unzulässig, sofern nicht die zuständige "
            "Bewilligungsstelle nach schriftlicher Prüfung der standörtlichen Bedingungen "
            "eine Ausnahme gemäß § 4 Abs. 2 genehmigt hat."
        )
        requirement, annotations = stored_fixture(text, [text + " Der Nachweis ist aufzubewahren."])
        self.assertEqual(source_boundary_signals(requirement, annotations), [])

    def test_ambiguous_repetition_and_a_single_label_do_not_create_source_evidence(self):
        for text, runs in [
            ("Die Wiese darf", ["Die Wiese darf im Juni gemäht werden.", "Die Wiese darf im Juli gemäht werden."]),
            ("Dauergrünland", ["Dauergrünland und Ackerland sind förderfähig."]),
        ]:
            with self.subTest(text=text):
                requirement, annotations = stored_fixture(text, runs)
                self.assertEqual(source_boundary_signals(requirement, annotations), [])

    def test_layout_hyphenation_maps_back_to_the_actual_run(self):
        requirement, annotations = stored_fixture("Die Kombination", ["Die Kombi-", "nation ist zulässig."])
        signals = source_boundary_signals(requirement, annotations)
        self.assertEqual(signals[0]["evidence"]["source_run"]["text"], "nation ist zulässig.")
        self.assertEqual(signals[0]["evidence"]["remaining_same_line"], " ist zulässig.")

    def test_line_break_alone_is_not_a_cut_and_end_punctuation_is_preserved(self):
        requirement, annotations = stored_fixture("Die Wiese darf im Juli gemäht werden", [
            "Die Wiese darf im Juli gemäht werden. Der Aufwuchs ist abzufahren.",
        ])
        self.assertEqual(source_boundary_signals(requirement, annotations), [])
        requirement, annotations = stored_fixture("Die Wiese darf\nim Juli gemäht werden.", [
            "Die Wiese darf", "im Juli gemäht werden.",
        ])
        self.assertEqual(source_boundary_signals(requirement, annotations), [])


class MissingSourceTests(unittest.TestCase):
    def test_missing_pdf_is_explicit_and_existing_quote_is_retained(self):
        requirement, annotations = stored_fixture("Die Wiese darf", ["Die Wiese darf im Juli gemäht werden."])
        document = {"id": "doc-test", "url": "pdf/doc-test.pdf", "sha256": "0" * 64}
        with tempfile.TemporaryDirectory() as directory:
            result = source_context(directory, requirement, annotations, {"doc-test": document}, pdf=True)
        self.assertEqual(result["documents"][0]["availability"]["status"], "missing_local_pdf")
        self.assertEqual(result["anchors"][0]["annotation"]["quote"], annotations["a-test"]["quote"])
        self.assertTrue(any(item["reason"] == "missing_local_pdf" for item in result["missing"]))

    def test_unknown_refs_and_no_refs_are_not_silently_accepted(self):
        result = source_context(".", {"source_refs": ["not-exported"]}, {}, {})
        self.assertEqual(result["missing"], [{"source_ref": "not-exported", "reason": "unknown_annotation"}])
        self.assertEqual(source_context(".", {}, {}, {})["missing"], [{"reason": "no_source_references"}])

    def test_generated_viewer_file_does_not_replace_missing_source(self):
        requirement, annotations = stored_fixture("Die Wiese darf", ["Die Wiese darf im Juli gemäht werden."])
        document = {"id": "doc-test", "url": "pdf/doc-test.pdf", "sha256": "0" * 64}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "web/pdf/doc-test.pdf"
            path.parent.mkdir(parents=True)
            path.write_bytes(b"Not the source")
            result = source_context(directory, requirement, annotations, {"doc-test": document})
        self.assertEqual(result["documents"][0]["availability"]["status"], "missing_local_pdf")


@unittest.skipUnless(importlib.util.find_spec("fitz"), "Optional PyMuPDF is not installed")
class PdfContextTests(unittest.TestCase):
    def setUp(self):
        import fitz
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / "sources/pdf/doc-test.pdf"
        self.path.parent.mkdir(parents=True)
        with fitz.open() as pdf:
            page = pdf.new_page(width=600, height=800)
            page.insert_text((40, 70), "Vorheriger Absatz", fontsize=10)
            page.insert_text((40, 100), "Die Wiese darf erst im Juli gemaeht werden.", fontsize=10)
            page.insert_text((40, 120), "Der Aufwuchs ist abzufahren.", fontsize=10)
            # The next extraction item is in a separate column, not a logical continuation.
            page.insert_text((340, 100), "Andere Spalte: Foerderbetrag", fontsize=10)
            pdf.new_page(width=600, height=800).insert_text((40, 70), "Naechste Seite", fontsize=10)
            pdf.save(self.path)
        with fitz.open(self.path) as pdf:
            box = list(pdf[0].search_for("Die Wiese darf")[0])
        self.requirement, self.annotations = stored_fixture("Die Wiese darf", ["Die Wiese darf erst im Juli gemaeht werden."])
        self.annotations["a-test"]["boxes"] = [box]
        self.document = {
            "id": "doc-test", "url": "pdf/doc-test.pdf", "title": "Testausgabe 2026",
            "sha256": hashlib.sha256(self.path.read_bytes()).hexdigest(), "page_count": 2,
            "pages": [{"number": number, "width": 600, "height": 800} for number in (1, 2)],
            "provenance": {"edition": "2026"},
        }

    def context(self, **kwargs):
        return source_context(self.root, self.requirement, self.annotations, {"doc-test": self.document}, **kwargs)

    def test_optional_import_diagnostics_do_not_pollute_json_stdout(self):
        import pymupdf
        stdout, stderr = io.StringIO(), io.StringIO()

        def noisy_import(name):
            print("optional dependency diagnostic")
            return pymupdf

        with patch("tools.requirement_review_sources.importlib.import_module", side_effect=noisy_import):
            with redirect_stdout(stdout), redirect_stderr(stderr):
                result = self.context(pdf=True)
        self.assertEqual(result["anchors"][0]["pdf_context"]["status"], "extracted")
        self.assertEqual(stdout.getvalue(), "")
        self.assertIn("optional dependency diagnostic", stderr.getvalue())

    def test_verified_original_line_and_neighbours_use_real_geometry(self):
        before = json.dumps(self.annotations, sort_keys=True)
        result = self.context(pdf=True)
        self.assertEqual(result["documents"][0]["availability"]["status"], "verified_local_source")
        context = result["anchors"][0]["pdf_context"]
        self.assertEqual(context["status"], "extracted")
        marked = context["windows"][0]["marked_lines"]
        self.assertEqual([line["text"] for line in marked], ["Die Wiese darf erst im Juli gemaeht werden."])
        self.assertEqual(marked[0]["physical_page"], 1)
        self.assertEqual(json.dumps(self.annotations, sort_keys=True), before)
        self.assertFalse((self.root / "web").exists())

    def test_columns_are_not_joined_or_claimed_as_logical_continuation(self):
        context = self.context(pdf=True)["anchors"][0]["pdf_context"]
        self.assertIn("kein Nachweis", context["reading_order"])
        self.assertNotIn("Andere Spalte", " ".join(
            line["text"] for window in context["windows"] for line in window["marked_lines"]
        ))
        self.assertIn("Andere Spalte", " ".join(
            line["text"] for window in context["windows"] for line in window["following_lines"]
        ))

    def test_dependency_missing_leaves_stored_evidence_available(self):
        with patch("tools.requirement_review_sources.importlib.import_module", side_effect=ImportError):
            result = self.context(pdf=True)
        self.assertEqual(result["anchors"][0]["pdf_context"]["status"], "dependency_missing")
        self.assertTrue(result["anchors"][0]["annotation"]["quote"])

    def test_hash_mismatch_prevents_geometry_claims_even_without_pdf_option(self):
        self.document["sha256"] = "0" * 64
        result = self.context()
        self.assertEqual(result["documents"][0]["availability"]["status"], "source_integrity_mismatch")
        self.assertEqual(self.context(pdf=True)["anchors"][0]["pdf_context"]["status"], "source_integrity_mismatch")

    def test_bad_boxes_and_wrong_page_geometry_are_explicit(self):
        self.annotations["a-test"]["boxes"] = [[0, 0, 900, 900]]
        self.assertEqual(self.context(pdf=True)["anchors"][0]["pdf_context"]["status"], "invalid_stored_boxes")
        self.document["pages"][0]["width"] = 500
        self.assertEqual(self.context(pdf=True)["anchors"][0]["pdf_context"]["status"], "page_geometry_unverified")

    def test_text_reconstruction_is_not_described_as_an_original(self):
        self.document["pdf_files"] = {"source": {"sha256": self.document["sha256"], "kind": "text_reconstruction"}}
        result = self.context(pdf=True)
        self.assertTrue(any("technische Arbeitsfassung" in value for value in result["limitations"]))


if __name__ == "__main__":
    unittest.main()
