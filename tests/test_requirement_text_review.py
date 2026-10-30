"""Review hints must preserve source meaning and distinguish context from duties.

The examples exercise observable editorial risks, not a particular score or
regular expression. Actual catalogue examples need only the exported files.
"""

import copy
import json
from pathlib import Path
import unittest

from tools.requirement_text_review import (
    analyse_text,
    build_profile,
    count_sentences_heuristic,
)


ROOT = Path(__file__).resolve().parents[1]


def requirement(text, *, identifier="fixture", kind="management", **fields):
    """Small authored record; no generated catalogue or Git history is needed."""
    return {
        "id": identifier,
        "text": text,
        "kind": kind,
        "source_refs": [],
        "structured": {
            "schema_version": "2.0",
            "status": "partial",
            "facts": [],
            "rules": [],
            "coverage_note": "Fixture: fachliche Prüfung bleibt offen.",
        },
        **fields,
    }


def ordinary_requirements():
    texts = [
        "Die Fläche ist jährlich einmal zu mähen.",
        "Das Mähgut ist von der Fläche zu entfernen.",
        "Eine zusätzliche Beweidung ist zulässig.",
        "Pflanzenschutzmittel dürfen nicht eingesetzt werden.",
    ]
    return [
        requirement(texts[index % len(texts)], identifier=f"ordinary-{index}")
        for index in range(40)
    ]


def signal_kinds(result):
    return {signal["kind"] for signal in result["signals"]}


class TextBoundaryHints(unittest.TestCase):
    def setUp(self):
        self.profile = build_profile(ordinary_requirements())

    def test_zf_at_text_end_is_an_incomplete_reference(self):
        row = requirement("Die Dokumentation erfolgt nach Zf.")
        self.assertIn("incomplete_reference", signal_kinds(analyse_text(row, self.profile)))

    def test_short_following_heading_is_visible_without_a_length_outlier(self):
        # HALM E.1.5 is a short sentence. E.2 belongs to the next section.
        row = requirement(
            "E.1.5 Sonstige Bestimmungen Ein Wechsel der Fläche ist zulässig. "
            "E.2 Erhaltung"
        )
        longer_population = [
            {**entry, "text": (entry["text"] + " ") * 5}
            for entry in ordinary_requirements()
        ]
        result = analyse_text(row, build_profile(longer_population))
        self.assertIn("trailing_heading", signal_kinds(result))
        self.assertNotIn("length_outlier", signal_kinds(result))
        heading = next(
            signal for signal in result["signals"]
            if signal["kind"] == "trailing_heading"
        )
        self.assertIn("E.2", json.dumps(heading["evidence"], ensure_ascii=False))

    def test_numeric_following_section_is_not_lost_as_sentence_punctuation(self):
        row = requirement(
            "Die Fläche ist während des Verpflichtungszeitraums zu erhalten. "
            "6.2.4 Weitere Zuwendungsbestimmungen"
        )
        self.assertIn(
            "trailing_heading", signal_kinds(analyse_text(row, self.profile))
        )

    def test_heading_at_the_start_is_useful_context(self):
        row = requirement(
            "C.1.2 Zuwendungsempfänger\n"
            "Zuwendungsempfänger müssen einen landwirtschaftlichen Betrieb führen."
        )
        kinds = signal_kinds(analyse_text(row, self.profile))
        self.assertNotIn("trailing_heading", kinds)
        self.assertNotIn("internal_sections", kinds)

    def test_completed_nominal_payment_field_is_not_a_bare_following_heading(self):
        row = requirement(
            "Die Zuwendung wird jährlich gewährt. 6.3 Form der Zuwendung: Zuschuss"
        )
        self.assertNotIn(
            "trailing_heading", signal_kinds(analyse_text(row, self.profile))
        )

    def test_legal_cross_references_are_not_embedded_headings(self):
        row = requirement(
            "Die Vorgaben nach Nr. 4.2 und § 6 Abs. 1 sind zu erfüllen."
        )
        kinds = signal_kinds(analyse_text(row, self.profile))
        self.assertNotIn("internal_sections", kinds)
        self.assertNotIn("trailing_heading", kinds)
        self.assertNotIn("incomplete_reference", kinds)

    def test_plural_parentheses_are_not_lettered_list_items(self):
        row = requirement(
            "Die Weidegruppe(n) und die zugehörige(n) Fläche(n) sind im "
            "Weidetagebuch zu dokumentieren."
        )
        result = analyse_text(row, self.profile)
        self.assertNotIn("multiple_list_items", signal_kinds(result))
        self.assertEqual(result["metrics"]["list_items"], 0)

    def test_incomplete_reference_has_a_specific_hint(self):
        row = requirement("Die Bewirtschaftung richtet sich nach Maßgabe der Nr.")
        self.assertIn(
            "incomplete_reference", signal_kinds(analyse_text(row, self.profile))
        )

    def test_missing_final_period_alone_does_not_claim_truncation(self):
        result = analyse_text(
            requirement("Die Fläche ist mindestens einmal jährlich zu nutzen"),
            self.profile,
        )
        self.assertFalse(
            any(signal["family"] == "ending" for signal in result["signals"]),
            result,
        )

    def test_line_wraps_alone_do_not_change_the_semantic_risk(self):
        text = "Die Fläche ist im Verpflichtungsjahr mindestens einmal zu nutzen."
        plain = analyse_text(requirement(text), self.profile)
        wrapped = analyse_text(requirement(text.replace(" ", "\n")), self.profile)
        self.assertEqual(signal_kinds(plain), signal_kinds(wrapped))

    def test_long_integrated_exception_is_only_a_review_hint(self):
        row = requirement(
            "Das Mähgut muss innerhalb von einundzwanzig Tagen entfernt werden, "
            "es sei denn, dass wegen besonders nasser Witterung ein Befahren der "
            "Fläche nachweislich nicht möglich ist und die zuständige "
            "Bewilligungsbehörde nach rechtzeitiger Anzeige eine spätere "
            "Beräumung genehmigt hat, wobei die im Bescheid genannte Ersatzfrist "
            "einzuhalten und der Nachweis der Genehmigung aufzubewahren ist."
        )
        before = copy.deepcopy(row)
        result = analyse_text(row, self.profile)
        self.assertIn("length_outlier", signal_kinds(result))
        self.assertFalse(
            any(signal["strength"] == "direct" for signal in result["signals"]),
            result,
        )
        self.assertEqual(row, before, "Analysis must not split or edit source text")


class GermanSentenceEstimates(unittest.TestCase):
    def test_abbreviations_dates_decimals_and_legal_references(self):
        text = (
            "Bis zum 15.06.2026 gelten gemäß § 4 Abs. 2 Nr. 3 z. B. höchstens "
            "1,5 GV/ha. Eine Ausnahme ist u. a. mit Zustimmung von Dr. Müller zulässig."
        )
        self.assertEqual(count_sentences_heuristic(text), 2)

    def test_compact_abbreviations_do_not_inflate_sentence_count(self):
        text = (
            "Eine Ausnahme ist z.B. bei Nässe bzw. Frost möglich, d.h. nach "
            "schriftlicher Genehmigung. Die Unterlagen sind aufzubewahren."
        )
        self.assertEqual(count_sentences_heuristic(text), 2)

    def test_spelled_month_does_not_turn_the_day_into_a_sentence(self):
        text = "Die Mahd ist ab 15. Juni zulässig. Eine Ausnahme ist möglich."
        self.assertEqual(count_sentences_heuristic(text), 2)

    def test_complete_legal_cross_reference_is_one_sentence(self):
        text = "Die Vorgaben nach Nr. 4.2 und § 6 Abs. 1 sind zu erfüllen."
        self.assertEqual(count_sentences_heuristic(text), 1)


class PopulationCalibration(unittest.TestCase):
    def test_order_does_not_change_the_profile(self):
        rows = ordinary_requirements()
        self.assertEqual(build_profile(rows), build_profile(list(reversed(rows))))

    def test_retired_records_do_not_move_current_thresholds(self):
        rows = ordinary_requirements()
        retired = requirement(
            "Alter Text. " * 1000,
            identifier="retired",
            lifecycle={"status": "superseded", "replaced_by": ["ordinary-0"]},
        )
        self.assertEqual(build_profile(rows), build_profile(rows + [retired]))

    def test_source_context_does_not_move_requirement_thresholds(self):
        rows = ordinary_requirements()
        context = requirement(
            "Die Anlage beschreibt den historischen Quellenzusammenhang. " * 100,
            kind="source_context",
            role="source_context",
            review={"status": "reviewed_context"},
        )
        before = build_profile(rows)["populations"]["requirement"]
        profile = build_profile(rows + [context])
        self.assertEqual(before, profile["populations"]["requirement"])
        self.assertNotIn(
            "length_outlier", signal_kinds(analyse_text(context, profile))
        )

    def test_source_context_role_is_respected_even_with_a_general_kind(self):
        context = requirement(
            "Die Anlage beschreibt den historischen Quellenzusammenhang. " * 100,
            kind="general",
            role="source_context",
            review={"status": "reviewed_context"},
        )
        result = analyse_text(context, build_profile(ordinary_requirements()))
        self.assertNotIn("length_outlier", signal_kinds(result))

    def test_prior_review_does_not_hide_a_new_boundary_suspicion(self):
        row = requirement(
            "Ein Wechsel der Fläche ist zulässig. E.2 Erhaltung",
            review={"status": "reviewed_structured"},
        )
        self.assertIn(
            "trailing_heading",
            signal_kinds(analyse_text(row, build_profile(ordinary_requirements()))),
        )


class ExportedCatalogueExamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rows = json.loads((ROOT / "data/requirements.json").read_text(encoding="utf-8"))
        cls.by_id = {row["id"]: row for row in rows}
        cls.profile = build_profile(rows)

    def test_short_and_long_actual_heading_contamination_are_both_candidates(self):
        for identifier in ("req-he-e-1-plot-change-2026", "req-he-c-1-object-2026"):
            with self.subTest(requirement=identifier):
                row = self.by_id[identifier]
                before = copy.deepcopy(row)
                result = analyse_text(row, self.profile)
                self.assertIn("trailing_heading", signal_kinds(result))
                self.assertEqual(row, before)

    def test_actual_lime_exception_keeps_its_complete_source_text(self):
        row = self.by_id["req-he-d-1-a-fertiliser-2026"]
        before = copy.deepcopy(row)
        result = analyse_text(row, self.profile)
        kinds = signal_kinds(result)
        self.assertNotIn("trailing_heading", kinds)
        self.assertNotIn("dangling_ending", kinds)
        self.assertNotIn("incomplete_reference", kinds)
        self.assertEqual(row, before)

    def test_actual_large_context_is_not_a_length_based_fault(self):
        row = self.by_id["req-he-c-3-2-common-kulisse-context-2026"]
        result = analyse_text(row, self.profile)
        self.assertGreater(result["metrics"]["characters"], 5000)
        self.assertNotIn("length_outlier", signal_kinds(result))


if __name__ == "__main__":
    unittest.main()
