"""Scientific boundaries of the imported ANIMALS codelist and offline build."""
import copy
import hashlib
from pathlib import Path
import unittest
from unittest.mock import patch

from tools.taxonomy_sources.eurostat_animals_data import (
    NAMESPACE, VERSION, build_eurostat_animals, validate_eurostat_animals,
)


class EurostatAnimalsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # A normal build must use only the pinned repository source files.
        with patch("urllib.request.urlopen", side_effect=AssertionError("network during offline taxonomy build")):
            cls.tree, cls.vocab, cls.source = build_eurostat_animals()
        cls.nodes = {node["code"]: node for node in cls.tree["nodes"]}
        cls.edges = cls.tree["graph"]["relations"]

    def reaches(self, child, parent, relation_types=("subclass_of", "member_of", "component_of")):
        """Follow a declared graph path; this is not the UI class-search policy."""
        active = [NAMESPACE + child]
        seen = set()
        while active:
            identity = active.pop()
            if identity == NAMESPACE + parent:
                return True
            if identity in seen:
                continue
            seen.add(identity)
            active.extend(edge["to"] for edge in self.edges
                          if edge["from"] == identity and edge["type"] in relation_types)
        return False

    def test_current_full_source_and_older_mirror(self):
        self.assertEqual(213, len(self.vocab))
        self.assertEqual("7.0", self.source["version"])
        self.assertEqual("2026-06-09T23:00:00+0200", self.source["source_last_modified"])
        self.assertEqual(202, self.source["mirror_comparison"]["valid_codes"])
        self.assertEqual(11, len(self.source["mirror_comparison"]["added_in_current"]))
        self.assertEqual([], self.source["mirror_comparison"]["missing_from_current"])
        self.assertEqual(0, self.source["official_parent_count"])

    def test_original_codes_labels_and_namespace_preserved(self):
        for item in self.vocab:
            self.assertEqual(NAMESPACE + item["code"], item["id"])
            self.assertEqual(VERSION, item["taxonomy_version"])
            self.assertTrue(item["original_labels"]["de"])
            self.assertTrue(item["original_labels"]["en"])
        self.assertNotIn("A2320", self.nodes)  # older diagram-only code

    def test_labels_and_local_corrections_are_distinct(self):
        node = self.nodes["A4210KA"]
        self.assertEqual("Ziegen, erstmalig gezickelt", node["original_labels"]["de"])
        self.assertEqual("Erstmals gedeckte Ziegen", node["labels"]["de"])
        self.assertEqual("local_editorial_translation", node["label_origins"]["de"])
        self.assertEqual("official_eurostat", node["label_origins"]["en"])
        self.assertFalse(self.tree["mapping_policy"]["aliases_are_equivalence"])

    def test_documented_group_and_subclass_graph_paths_are_directed(self):
        self.assertTrue(self.reaches("A4110K", "A4100"))
        self.assertTrue(self.reaches("A4110K", "A0011"))
        self.assertTrue(self.reaches("A4200", "A4000"))
        self.assertTrue(self.reaches("A2500", "A0011"))
        self.assertFalse(self.reaches("A0011", "A4100"))
        self.assertFalse(self.reaches("A0011", "A4200"))
        self.assertFalse(self.reaches("A2000", "A2300F"))
        self.assertFalse(self.reaches("A6210", "A0011"))

    def test_broader_class_search_expands_only_subclasses(self):
        for edge in self.edges:
            self.assertEqual(edge["type"] == "subclass_of", edge["hierarchy_eligible"])
        self.assertTrue(self.reaches("A4110K", "A4100", ("subclass_of",)))
        self.assertFalse(self.reaches("A4110K", "A0011", ("subclass_of",)))
        self.assertFalse(self.reaches("A4200", "A4000", ("subclass_of",)))
        self.assertFalse(self.reaches("A2300", "A2230_2300", ("subclass_of",)))

    def test_cows_are_not_automatically_two_years_old(self):
        self.assertTrue(self.reaches("A2300", "A2230_2300"))
        self.assertFalse(self.reaches("A2300", "A2030"))
        self.assertFalse(self.reaches("A2230_2300", "A2030"))
        self.assertTrue(self.reaches("A2330", "A2030"))

    def test_hives_are_not_bees_and_ostrich_contexts_do_not_collapse(self):
        self.assertFalse(self.reaches("A6710R", "A6710"))
        self.assertFalse(self.reaches("A5410", "A6521"))
        self.assertFalse(self.reaches("A6521", "A5410"))
        self.assertFalse(self.reaches("A6520", "A5000"))

    def test_production_purpose_and_mating_are_not_inferred(self):
        self.assertFalse(self.reaches("A6011", "A6010"))
        self.assertFalse(self.reaches("A4121", "A4120"))
        self.assertFalse(self.reaches("A2410", "A2300"))
        self.assertFalse(self.reaches("A4210KA", "A4210K"))
        self.assertIn("live_weight_at_least_50_kg", self.nodes["A3120"]["required_evidence"])
        self.assertIn("ausgemusterte Mutterschafe", self.nodes["A4110K"]["definition_note"])
        self.assertIn("put_to_ram_or_has_lambed", self.nodes["A4110K"]["required_evidence"])
        self.assertEqual(["goat", "female", "has_kidded"], self.nodes["A4210KB"]["required_evidence"])

    def test_global_wildlife_scope_and_fish_gap_are_explicit(self):
        self.assertIn("Non-domesticated animals are excluded", self.source["description"])
        self.assertIn("captivity", self.source["description"])
        gaps = {gap["key"] for gap in self.tree["coverage_gaps"]}
        self.assertIn("fish", gaps)
        self.assertIn("free_living_wildlife", gaps)
        self.assertIn("fish", self.nodes["A6000"]["description"])

    def test_all_relations_are_evidenced_and_cycle_validation_works(self):
        self.assertEqual([], validate_eurostat_animals(self.tree))
        broken = copy.deepcopy(self.tree)
        broken["graph"]["relations"].append({
            "id": "test-cycle", "from": NAMESPACE + "A4100", "to": NAMESPACE + "A4110",
            "type": "subclass_of", "hierarchy_eligible": True, "evidence_ids": ["sdmx_labels"],
        })
        self.assertTrue(any("cycle" in error for error in validate_eurostat_animals(broken)))

    def test_current_definition_adaptations_are_not_claimed_as_literal_diagram_edges(self):
        edges = {(edge["from"].removeprefix(NAMESPACE), edge["to"].removeprefix(NAMESPACE)): edge
                 for edge in self.edges if edge["type"] == "subclass_of"}
        for pair in [("A2300", "A2000"), ("A2410", "A2400"), ("A4210KA", "A4210"),
                     ("A4210KB", "A4210"), ("A4210F", "A4210"), ("A5310", "A5300"),
                     ("A5320", "A5300"), ("A5330", "A5300")]:
            self.assertEqual("local_definition_interpretation", edges[pair]["origin"])
            self.assertIn("sdmx_labels", edges[pair]["evidence_ids"])
        self.assertEqual("official_diagram_transcription", edges[("A4110K", "A4110")]["origin"])

    def test_all_relation_sources_resolve_to_existing_pinned_documents(self):
        sources = {"eurostat_animals_7": self.source, **self.source["supporting_sources"]}
        self.assertEqual(4, len(self.source["supporting_sources"]))
        self.assertEqual([], validate_eurostat_animals(self.tree, sources))
        root = Path(__file__).resolve().parents[1]
        for source in sources.values():
            path = root / source["file"]
            self.assertTrue(path.is_file())
            self.assertEqual(source["sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
        manual_ids = {e["source_id"] for key, e in self.tree["graph"]["evidence"].items() if key.startswith("ifs_")}
        self.assertEqual({"eurostat_ifs2020"}, manual_ids)
        incomplete = {key: value for key, value in sources.items() if key != "eurostat_ifs2020"}
        self.assertTrue(any("Unknown Eurostat evidence source" in error for error in validate_eurostat_animals(self.tree, incomplete)))


if __name__ == "__main__":
    unittest.main()
