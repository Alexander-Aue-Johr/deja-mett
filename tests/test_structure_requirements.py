"""Semantic regression tests: source precision, conditional logic, safe units."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("structure_requirements", ROOT / "tools/structure_requirements.py")
SEM = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SEM)


def extract(text):
    return SEM.transform([{"id": "req-test", "kind": "management", "text": text, "constraints": [], "source_refs": ["source-test"]}])[0]


class StructureTests(unittest.TestCase):
    def test_word_einem_never_becomes_one_metre(self):
        req = extract("Die Fläche liegt in einem Feldstück. Dabei darf einem Betrieb ein Antrag gewährt werden.")
        self.assertFalse(any(f.get("unit") == "m" for f in req["structured"]["facts"]))

    def test_joint_sheep_goat_minimum_and_decimal_area(self):
        req = extract("Im Jahresdurchschnitt müssen mindestens 10 Mutterschafe/-ziegen im Betrieb gehalten werden. Die Mindestgröße einer Maßnahmenfläche beträgt 0,05 ha.")
        counts = [f for f in req["structured"]["facts"] if f.get("dimension") == "animal_count"]
        self.assertEqual(len(counts), 1)
        self.assertEqual((counts[0]["operator"], counts[0]["value"], counts[0]["unit"]), ("gte", 10, "head"))
        self.assertEqual(set(counts[0]["animal_types"]), {"sheep", "goat"})
        self.assertTrue(any(f.get("unit") == "ha" and f["value"] == .05 and f["operator"] == "gte" for f in req["structured"]["facts"]))

    def test_unrelated_species_not_attached_to_numeric_clause(self):
        req = extract("Mindestens 12 Rinder sind zu halten. Schafe dürfen zusätzlich gehalten werden.")
        numeric = next(f for f in req["structured"]["facts"] if f.get("unit") == "head")
        self.assertEqual(numeric["animal_types"], ["cattle"])

    def test_rates_and_equivalence_tables_not_thresholds(self):
        for text in ["Der Fördersatz beträgt 80 Prozent.", "Höhe der Förderung: 200 €/ha.", "Umrechnungsschlüssel: Mutterschafe 0,15 GVE; Rinder über 2 Jahre 1 GVE. Das sind Umrechnungsfaktoren, keine Mindestbestände."]:
            req = extract(text)
            self.assertFalse(req["constraints"], text)

    def test_prohibited_window_does_not_invert_later_permission(self):
        forbidden = extract("Nutzungsverbot (inkl. Mulchen) vor dem 15.06.")
        f = next(f for f in forbidden["structured"]["facts"] if f.get("unit") == "date")
        self.assertEqual((f["operator"], f["value"], f["predicate_role"]), ("lt", "06-15", "prohibited_window"))
        permitted = extract("Nach Ende der Bewirtschaftungsruhe ist ein Mulchen der Fläche erst nach dem 31.08. erlaubt.")
        f = next(f for f in permitted["structured"]["facts"] if f.get("unit") == "date")
        self.assertEqual((f["operator"], f["value"]), ("gt", "08-31"))
        self.assertNotIn("predicate_role", f)

    def test_percentage_condition_and_density_consequence(self):
        req = extract("Bei Betrieben mit mehr als 70 % Hauptfutterfläche muss jährlich ein Mindestviehbesatz von 0,3 GV/ha HFF eingehalten werden.")
        facts = req["structured"]["facts"]
        share = next(f for f in facts if f.get("unit") == "percent")
        density = next(f for f in facts if f.get("unit") == "gv/ha")
        self.assertEqual(share["modality"], "condition")
        self.assertEqual(density["modality"], "obligation")
        self.assertTrue(any(r["kind"] == "if" for r in req["structured"]["rules"]))

    def test_year_wrapping_and_relative_notice(self):
        req = extract("Bewirtschaftungsruhe vom 16.09. bis 28.02. Der Termin des Ablassens ist dem AELF mindestens 5 Tage vorher anzuzeigen.")
        dates = [f for f in req["structured"]["facts"] if f.get("unit") == "date"]
        self.assertEqual((dates[0]["value"], dates[0]["max_value"]), ("09-16", "02-28"))
        self.assertTrue(dates[0]["temporal"]["wraps_year"])
        duration = next(f for f in req["structured"]["facts"] if f.get("unit") == "day")
        self.assertEqual((duration["value"], duration["operator"], duration["temporal"]["direction"]), (5, "gte", "before"))

    def test_ea_is_one_complete_source_with_linked_exception(self):
        requirements = json.loads((ROOT / "data/requirements.json").read_text(encoding="utf-8"))
        original = next(r for r in requirements if r["id"] == "req-ae19716b07b1d99e")
        req = SEM.transform([original])[0]
        obj = req["structured"]
        self.assertEqual(obj["status"], "curated")
        self.assertEqual(req["text"], original["text"])
        self.assertIn("Altgrasstreifen/-flächen", req["text"])
        facts = {f["subject"]["id"]: f for f in obj["facts"]}
        self.assertEqual(facts["complete_mowing_years"]["value"], 2)
        self.assertEqual(facts["complete_mowing_years"]["temporal"]["period"]["value"], 5)
        self.assertEqual(facts["mowing_exception_years"]["value"], 3)
        self.assertEqual(facts["reporting_deadline"]["temporal"]["year_offset"], 1)
        self.assertEqual(facts["reporting"]["recipient"]["id"], "AELF")
        self.assertEqual(facts["reporting"]["communication"]["form"], "written")
        self.assertEqual(facts["unmown_area_share"]["operator"], "gt")
        self.assertEqual(facts["unmown_area_share"]["value"], 20)
        self.assertEqual(facts["payment"]["modality"], "consequence")
        self.assertEqual(len(facts["protected_biotope"]["legal_basis"]), 2)
        exception_targets = [r["exception"]["fact_id"] for r in obj["rules"] if r["kind"] == "unless"]
        self.assertIn(facts["mowing_exception_year"]["id"], exception_targets)
        self.assertNotIn(facts["mowing_exception_years"]["id"], exception_targets)
        self.assertFalse(SEM.validate([req]))

    def test_ea_annual_performance_is_not_unconditional(self):
        requirements = json.loads((ROOT / "data/requirements.json").read_text(encoding="utf-8"))
        req = SEM.transform([next(r for r in requirements if r["id"] == "req-ae19716b07b1d99e")])[0]
        obj = req["structured"]
        facts = {f["subject"]["id"]: f for f in obj["facts"]}
        mower = facts["mowing"]["id"]
        exception = facts["mowing_exception_year"]["id"]
        def refs(node):
            if not isinstance(node, dict):
                return set()
            result = {node["fact_id"]} if node.get("op") == "fact" else set()
            for child in node.get("args", []):
                result |= refs(child)
            return result | refs(node.get("arg"))
        self.assertFalse(any(mower in refs(r.get("body")) for r in obj["rules"] if r["kind"] == "require"))
        annual = next(r for r in obj["rules"] if r["kind"] == "unless" and mower in refs(r["body"]))
        self.assertEqual(annual["exception"]["fact_id"], exception)
        necessary = next(r for r in obj["rules"] if r.get("implication") == "necessary_condition")
        self.assertEqual(necessary["status"], "partial")
        self.assertEqual(necessary["evaluation"], "requires_context")
        alternatives = necessary["then"]["args"][0]
        self.assertEqual(alternatives["op"], "any")
        self.assertIn(exception, refs(alternatives))
        # Equal dates serve different activities and must remain separate facets.
        dates = [c for c in req["constraints"] if c.get("unit") == "date" and c.get("value") == "03-14"]
        self.assertEqual(len(dates), 2)
        self.assertEqual({c["fact_id"] for c in dates}, {facts["mowing_removal_deadline"]["id"], facts["reporting_deadline"]["id"]})

    def test_equivalent_prior_fact_is_reconciled_and_facet_relinked(self):
        req = {"id": "req-duplicate", "text": "Die Stammhöhe muss mindestens 1,6 m betragen.", "kind": "management", "source_refs": ["source-test"],
               "constraints": [{"dimension": "length", "subject": "Stammhöhe", "context": "Stammhöhe", "operator": "gte", "value": 1.6, "unit": "m"}]}
        result = SEM.transform([req])[0]
        facts = result["structured"]["facts"]
        numeric = [f for f in facts if f.get("unit") == "m"]
        self.assertEqual(len(numeric), 1)
        self.assertEqual(numeric[0]["extraction"]["method"], "pattern")
        self.assertEqual(result["constraints"][0]["fact_id"], numeric[0]["id"])
        self.assertNotIn("reconciled_prior_facts", result["structured"])
        self.assertEqual(result, SEM.transform([result])[0])

    def test_different_contexts_or_scopes_are_not_reconciled(self):
        def fact(label, scope, modality="obligation"):
            return {"kind": "quantity", "dimension": "area", "subject": {"id": label, "label": label}, "operator": "gte", "value": 5,
                    "unit": "ha", "scope": scope, "modality": modality, "evidence": {"source_span": {"start": 0, "end": 12}}}
        self.assertFalse(SEM.same_numeric_meaning(fact("Förderfähige Fläche", {"holding": "entire_farm"}),
                                                 fact("Förderfähige Fläche", {"holding": "single_plot"}), "Mind. 5 ha."))
        self.assertFalse(SEM.same_numeric_meaning(fact("Förderfähige Fläche", {}), fact("Teichfläche", {}), "Mind. 5 ha."))
        self.assertFalse(SEM.same_numeric_meaning(fact("Förderfähige Fläche", {}, "condition"),
                                                 fact("Förderfähige Fläche", {}), "Mind. 5 ha."))

    def test_regeneration_is_idempotent_and_evidence_exact(self):
        first = extract("Mindestens 10 Mutterschafe/-ziegen sind jährlich zu halten. Bewirtschaftungsruhe vom 15.03. bis 30.06.")
        second = SEM.transform([first])[0]
        self.assertEqual(first, second)
        self.assertFalse(SEM.validate([second]))

    def test_narrow_fact_anchors_keep_explicit_source_scope_and_must_exist(self):
        req = extract("Mindestens 10 Schafe sind zu halten.")
        fact = req['structured']['facts'][0]
        fact['evidence']['parent_source_refs'] = ['source-test']
        fact['evidence']['source_refs'] = ['narrow-source']
        self.assertEqual(SEM.validate([req], [{'id': 'source-test'}, {'id': 'narrow-source'}]), [])
        self.assertTrue(any('unknown annotation' in e for e in SEM.validate([req], [{'id': 'source-test'}])))
        fact['evidence']['parent_source_refs'] = ['unrelated']
        self.assertTrue(any('unrelated source' in e for e in SEM.validate([req])))


if __name__ == "__main__":
    unittest.main()
