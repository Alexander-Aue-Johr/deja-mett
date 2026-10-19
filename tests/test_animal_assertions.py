"""Source-bound semantic acceptance cases for Eurostat animals model 1.0.0.

These tests protect decisions made against the delivered PDFs. They read the
canonical assertions, original facts, applicability and evidence together;
they deliberately do not reconstruct an animal classifier from keywords.
"""

import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
NS = "eurostat:animals:"


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def ast_nodes(value):
    """Visit stored rule nodes, without interpreting their legal meaning."""
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from ast_nodes(child)
    elif isinstance(value, list):
        for child in value:
            yield from ast_nodes(child)


class AnimalAssertionAcceptanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = read("data/classification_assertions.json")
        cls.animals = [a for a in cls.index["assertions"]
                       if a["scheme"] == "eurostat_animals"]
        cls.by_id = {a["id"]: a for a in cls.animals}
        cls.requirements = {r["id"]: r for r in read("data/requirements.json")}
        cls.annotations = {a["id"]: a for a in read("data/annotations.json")}
        cls.applicability = read("data/requirement_applicability.json")["assignments"]

    def records(self, *, requirement=None, measure=None, code=None, mention=None):
        return [a for a in self.animals
                if (requirement is None or a.get("requirement_id") == requirement)
                and (measure is None or measure in a["measure_ids"])
                and (code is None or a["class_id"] == NS + code)
                and (mention is None or a["animal_context"]["mention"] == mention)]

    def one(self, **kwargs):
        records = self.records(**kwargs)
        self.assertEqual(1, len(records), kwargs)
        return records[0]

    def fact(self, assertion):
        return next(f for f in self.requirements[assertion["requirement_id"]]
                    ["structured"]["facts"] if f["id"] == assertion["fact_id"])

    def meaning(self, assertion):
        explicit = assertion["animal_context"].get("meaning")
        return explicit if explicit else self.fact(assertion)["modality"]

    def pages(self, assertion):
        return {(self.annotations[ref]["doc"], self.annotations[ref]["page"])
                for ref in assertion["source_refs"]}

    def source_text(self, assertion):
        return " ".join(self.annotations[ref].get("quote", "")
                        for ref in assertion["source_refs"])

    def assignment(self, requirement):
        found = [a for a in self.applicability if a["requirement_id"] == requirement]
        self.assertEqual(1, len(found), requirement)
        return found[0]

    def test_k10_group_minimum_and_sheep_land_use_are_separate_statements(self):
        minimum = self.one(requirement="req-e18fd537bf3e08ef", code="A0011")
        sheep = self.one(requirement="req-59033e966b6ee27f", code="A4100")
        for assertion in (minimum, sheep):
            self.assertEqual(["by-2023-k10"], assertion["measure_ids"])
            self.assertEqual({("doc-01", 64)}, self.pages(assertion))
        self.assertEqual("stocking_requirement", minimum["animal_context"]["role"])
        self.assertEqual("qualified", minimum["animal_context"]["mapping_status"])
        self.assertEqual("obligation", self.meaning(minimum))
        fact = self.fact(minimum)
        self.assertEqual((0.3, "gte", "rgv/ha"),
                         (fact["value"], fact["operator"], fact["unit"]))
        self.assertEqual("main_fodder_area", fact["scope"]["area_basis"])
        # A group plus a unit must not create a list of individual species.
        self.assertEqual([minimum], self.records(requirement=minimum["requirement_id"]))
        self.assertEqual("eligible_land_use", sheep["animal_context"]["role"])
        self.assertEqual("land_use", sheep["animal_context"]["scope"])
        self.assertEqual("eligibility", self.meaning(sheep))
        self.assertTrue(sheep["animal_context"]["conditional"])
        self.assertIn("Sommerweiden für Wanderschafe", self.source_text(sheep))
        self.assertNotEqual(minimum["fact_id"], sheep["fact_id"])
        self.assertFalse(set(minimum["source_refs"]) & set(sheep["source_refs"]))

    def test_b20_b21_share_their_source_parent_but_not_statement_roles(self):
        minimum = self.one(requirement="req-8812f3176ead97ba", code="A0011")
        sheep = self.one(requirement="req-4606b58ddf6f648e", code="A4100")
        owners = {"by-2014-b20-2015", "by-2014-b21-2015"}
        for assertion in (minimum, sheep):
            self.assertEqual(owners, set(assertion["measure_ids"]))
            self.assertEqual({("doc-04", 28)}, self.pages(assertion))
            assignment = self.assignment(assertion["requirement_id"])
            self.assertEqual("parent", assignment["scope"])
            self.assertEqual(owners, set(assignment["measure_ids"]))
        self.assertEqual("stocking_requirement", minimum["animal_context"]["role"])
        self.assertEqual("obligation", self.meaning(minimum))
        self.assertEqual("eligible_land_use", sheep["animal_context"]["role"])
        self.assertEqual("eligibility", self.meaning(sheep))
        self.assertNotEqual(minimum["fact_id"], sheep["fact_id"])
        self.assertNotIn(minimum["fact_id"], sheep["facet_fact_ids"])

    def test_b40_has_its_own_sheep_land_use_without_adjacent_minimum(self):
        sheep = self.one(requirement="req-23eca8909bc1caf5", code="A4100")
        self.assertEqual(["by-2014-b40-2015"], sheep["measure_ids"])
        self.assertEqual({("doc-04", 32)}, self.pages(sheep))
        self.assertEqual("eligible_land_use", sheep["animal_context"]["role"])
        self.assertEqual("eligibility", self.meaning(sheep))
        self.assertFalse(self.records(measure="by-2014-b40-2015", code="A0011"))
        self.assertFalse(any(a["animal_context"]["role"] == "stocking_requirement"
                             for a in self.records(measure="by-2014-b40-2015")))

    def test_mowing_or_herded_sheep_preserves_the_actual_or_rule(self):
        cases = [
            ("cla-eurostat-e8921dd769ed38d2", "fact-e75a6bd25e0a6b93", "doc-02", 6),
            ("cla-eurostat-9d7a1dceb6bfa493", "fact-f03141af117d9513", "doc-04", 30),
            ("cla-eurostat-2407d7bbee302ad2", "fact-v4-d6147e9680fcaa1e", "doc-01", 65),
        ]
        for assertion_id, mowing_id, doc, page in cases:
            with self.subTest(assertion=assertion_id):
                sheep = self.by_id[assertion_id]
                self.assertEqual(NS + "A4100", sheep["class_id"])
                self.assertEqual("management", sheep["animal_context"]["role"])
                self.assertEqual("permission", self.meaning(sheep))
                self.assertTrue(sheep["animal_context"]["conditional"])
                self.assertEqual("condition", self.fact(sheep)["modality"])
                self.assertEqual({(doc, page)}, self.pages(sheep))
                self.assertTrue(sheep["rule_context"])
                self.assertTrue(all(c["alternative"] and not c["negated"]
                                    for c in sheep["rule_context"]))
                rules = self.requirements[sheep["requirement_id"]]["structured"]["rules"]
                for context in sheep["rule_context"]:
                    rule = next(r for r in rules if r["id"] == context["rule_id"])
                    alternatives = [n for n in ast_nodes(rule) if n.get("op") == "any"]
                    self.assertTrue(any(
                        {n.get("fact_id") for n in alternative["args"]}
                        == {sheep["fact_id"], mowing_id}
                        for alternative in alternatives))

    def test_cattle_prohibitions_do_not_become_sheep_prohibitions_or_dairy_classes(self):
        pairs = [
            ("cla-eurostat-e8921dd769ed38d2", "cla-eurostat-c6fa8523ad3f910b"),
            ("cla-eurostat-9d7a1dceb6bfa493", "cla-eurostat-bf41d70a36789f93"),
            ("cla-eurostat-2407d7bbee302ad2", "cla-eurostat-633c47bea088159b"),
        ]
        for sheep_id, cattle_id in pairs:
            with self.subTest(cattle=cattle_id):
                sheep, cattle = self.by_id[sheep_id], self.by_id[cattle_id]
                self.assertEqual(NS + "A2000", cattle["class_id"])
                self.assertEqual("prohibition", self.meaning(cattle))
                self.assertEqual("permission", self.meaning(sheep))
                self.assertEqual("plot", cattle["animal_context"]["scope"])
                self.assertIn("Rindern", self.source_text(cattle))
                self.assertNotEqual(sheep["fact_id"], cattle["fact_id"])
                self.assertNotIn(cattle["fact_id"], sheep["facet_fact_ids"])
                self.assertNotIn(sheep["fact_id"], cattle["facet_fact_ids"])
                self.assertEqual({NS + "A2000"},
                                 {a["class_id"] for a in self.animals
                                  if a.get("fact_id") == cattle["fact_id"]})

    def test_a32_and_k18_keep_explicit_herded_sheep_permission(self):
        cases = [("cla-eurostat-bbfe07d32cc0291a", "doc-02", 8),
                 ("cla-eurostat-922d92550f4076fd", "doc-01", 65)]
        for assertion_id, doc, page in cases:
            with self.subTest(assertion=assertion_id):
                a = self.by_id[assertion_id]
                self.assertEqual(NS + "A4100", a["class_id"])
                self.assertEqual("Hüteschafhaltung", a["animal_context"]["mention"])
                self.assertEqual("management", a["animal_context"]["role"])
                self.assertEqual("permission", self.fact(a)["modality"])
                self.assertEqual("permission", self.meaning(a))
                self.assertEqual({(doc, page)}, self.pages(a))
                self.assertIn("Hüteschafhaltung", self.source_text(a))

    def test_explicit_sheep_and_goats_do_not_require_unstated_subclass_features(self):
        records = self.records(requirement="req-5fa6349e81919711")
        self.assertEqual({NS + "A4100", NS + "A4200"}, {a["class_id"] for a in records})
        self.assertEqual({"Schafe", "Ziegen"},
                         {a["animal_context"]["mention"] for a in records})
        for a in records:
            self.assertEqual("permission", self.meaning(a))
            self.assertEqual("explicit_mention", a["animal_context"]["evidence_kind"])
            self.assertEqual({("doc-02", 6)}, self.pages(a))

    def test_mother_animals_use_specific_supported_classes_and_one_combined_count(self):
        records = self.records(requirement="req-76b8ab5dd17dd248")
        self.assertEqual({NS + "A4110K", NS + "A4210KB"},
                         {a["class_id"] for a in records})
        self.assertEqual({"fact-f3be66feae31c2ba"}, {a["fact_id"] for a in records})
        fact = self.fact(records[0])
        self.assertEqual((10, "gte", "head", "combined_sheep_goat_count"),
                         (fact["value"], fact["operator"], fact["unit"], fact["logic_group"]))
        self.assertEqual(records[0]["source_refs"], records[1]["source_refs"])
        for a in records:
            self.assertEqual("verified_synonym", a["animal_context"]["evidence_kind"])
            self.assertEqual("stocking_requirement", a["animal_context"]["role"])
            self.assertEqual("condition", self.meaning(a))
            self.assertTrue(a["animal_context"]["conditional"])
            self.assertIn("Gemeinsamer Mindestbestand", a["animal_context"]["qualification"])
            self.assertEqual({("doc-02", 6)}, self.pages(a))
            for field in ("value", "unit", "aggregation", "temporal"):
                self.assertNotIn(field, a)
                self.assertNotIn(field, a["animal_context"])

    def test_old_nrw_conversion_table_is_applied_only_to_its_explicit_measure(self):
        records = self.records(requirement="req-8c999abc051b29c6")
        self.assertEqual(14, len(records))
        for a in records:
            self.assertEqual(["nw-2014-aum-b"], a["measure_ids"])
            self.assertEqual("calculation", a["animal_context"]["role"])
            self.assertEqual("appendix", a["animal_context"]["scope"])
            self.assertEqual("definition", self.meaning(a))
            self.assertEqual({("doc-05", 1)}, self.pages(a))
            self.assertNotIn("fact_id", a)  # Coefficients are retained once in the source table.
            self.assertEqual([], a["facet_fact_ids"])
        self.assertEqual(["nw-2014-aum-b"],
                         self.assignment("req-8c999abc051b29c6")["measure_ids"])
        stocking = self.one(requirement="req-fb980ebc5837aee3", code="A0011")
        self.assertEqual("qualified", stocking["animal_context"]["mapping_status"])
        self.assertIn("Damwild und Rotwild", stocking["animal_context"]["qualification"])
        fact = self.fact(stocking)
        self.assertEqual((0.6, 1.4, "rgv/ha"), (fact["value"], fact["max_value"], fact["unit"]))
        self.assertEqual("permanent_grassland", fact["scope"]["area_basis"])
        self.assertEqual([stocking], self.records(requirement=stocking["requirement_id"]))

    def test_nrw_age_boundaries_are_not_coerced_to_incompatible_subclasses(self):
        examples = [
            ("cla-eurostat-151f4375ac3da4b9", "A2010", "Unter 6 Monaten"),
            ("cla-eurostat-643286306452dd57", "A2000", "6 Monate bis 2 Jahre"),
            ("cla-eurostat-335e949755e7b1a5", "A2030", "Mehr als 2 Jahre"),
            ("cla-eurostat-a69d51783edebee7", "A4100", "Mehr als 1 Jahr"),
            ("cla-eurostat-c8aa502a22e2b673", "A4200", "Mehr als 1 Jahr"),
            ("cla-eurostat-6d98712cb616429c", "A6210", "Über 2 Jahre"),
            ("cla-eurostat-c89f46e0dd2ce562", "A6210", "Bis 2 Jahre"),
            ("cla-eurostat-8831e7db291bce87", "A6210", "Über 18 Monate"),
            ("cla-eurostat-e14a93227a94104a", "A6210", "Bis 18 Monate"),
        ]
        for assertion_id, code, qualification in examples:
            with self.subTest(assertion=assertion_id):
                a = self.by_id[assertion_id]
                self.assertEqual(NS + code, a["class_id"])
                self.assertIn(qualification, a["animal_context"]["qualification"])
        others = self.by_id["cla-eurostat-a69d51783edebee7"]
        self.assertIn("Zuchtlämmer", others["animal_context"]["qualification"])
        self.assertEqual("linked_context",
                         self.by_id["cla-eurostat-151f4375ac3da4b9"]
                         ["animal_context"]["evidence_kind"])

    def test_current_nrw_table_keeps_its_thirteen_owners_and_new_goat_definition(self):
        records = self.records(requirement="req-e31b297e1f850f20")
        expected = {"nw-2023-vns-" + str(code)
                    for code in list(range(5131, 5137)) + list(range(5141, 5147)) + [5170]}
        self.assertEqual(10, len(records))
        assignment = self.assignment("req-e31b297e1f850f20")
        self.assertEqual("common", assignment["scope"])
        self.assertEqual(expected, set(assignment["measure_ids"]))
        for a in records:
            self.assertEqual(expected, set(a["measure_ids"]))
            self.assertEqual({("doc-16", 13), ("doc-18", 25)}, self.pages(a))
            self.assertEqual("calculation", a["animal_context"]["role"])
            self.assertEqual("definition", self.meaning(a))
        goat = self.one(requirement="req-e31b297e1f850f20", code="A4200")
        self.assertIn("Ohne Altersgrenze", goat["animal_context"]["qualification"])
        self.assertNotIn("Mehr als 1 Jahr", goat["animal_context"]["qualification"])
        self.assertFalse(any(a["class_id"] == NS + "A6210" for a in records))
        case = self.one(requirement="req-2fcb4cd90246476f")
        self.assertEqual(["nw-2023-vns-5200"], case["measure_ids"])
        self.assertIsNone(case["class_id"])
        self.assertEqual("open", case["animal_context"]["mapping_status"])
        self.assertTrue(case["animal_context"]["conditional"])

    def test_wandering_sheep_exception_keeps_unless_rule_and_not_mowing_condition(self):
        a = self.by_id["cla-eurostat-21070aa1eda8f9a2"]
        self.assertEqual(NS + "A4100", a["class_id"])
        self.assertEqual("exception", self.meaning(a))
        self.assertEqual("fact-8b63ef0740a4c833", a["fact_id"])
        self.assertEqual([{"rule_id": "rule-8a648067972fe6c7", "branch": "exception",
                           "negated": False, "alternative": False}], a["rule_context"])
        rules = self.requirements[a["requirement_id"]]["structured"]["rules"]
        rule = next(r for r in rules if r["id"] == "rule-8a648067972fe6c7")
        self.assertEqual("unless", rule["kind"])
        self.assertEqual(a["fact_id"], rule["exception"]["fact_id"])
        self.assertEqual("fact-c952b77fac73bb0a", rule["body"]["fact_id"])
        self.assertNotIn("fact-323c6134fb0d668b", a["facet_fact_ids"])

    def test_festmist_origin_is_an_exception_to_fertilisation_not_animal_keeping(self):
        for assertion_id, page in [("cla-eurostat-23f1066dbc9d2dc0", 75),
                                   ("cla-eurostat-ed612ebaa35d71d7", 79)]:
            with self.subTest(assertion=assertion_id):
                a = self.by_id[assertion_id]
                self.assertIsNone(a["class_id"])
                self.assertEqual("Huf- und Klauentiere", a["animal_context"]["mention"])
                self.assertEqual("input_origin", a["animal_context"]["role"])
                self.assertEqual("exception", self.meaning(a))
                self.assertEqual("prohibition", self.fact(a)["modality"])
                self.assertEqual("fertiliser_application", self.fact(a)["subject"]["id"])
                self.assertEqual({("doc-01", page)}, self.pages(a))
                self.assertIn("Festmist von Huf- und Klauentieren", self.source_text(a))

    def test_poultry_manure_prohibition_stays_in_the_correct_table_columns(self):
        cases = [
            ("req-63e05cb1340486eb", [5131, 5133, 5135, 5141, 5143, 5145]),
            ("req-f11b7c067deadd15", [5151, 5153, 5155, 5157, 5159, 5161, 5163, 5165, 5167]),
        ]
        for requirement, codes in cases:
            with self.subTest(requirement=requirement):
                a = self.one(requirement=requirement, code="A5000")
                self.assertEqual({"nw-2023-vns-" + str(c) for c in codes}, set(a["measure_ids"]))
                self.assertEqual("input_origin", a["animal_context"]["role"])
                self.assertEqual("prohibition", self.meaning(a))
                self.assertIn("Geflügelmist", self.source_text(a))

    def test_organic_bee_and_aquaculture_exceptions_do_not_become_obligations(self):
        for requirement, doc, page in [
            ("req-1fb2a293ba73dfce", "doc-01", 63),
            ("req-0d19430e653d112f", "doc-02", 5),
            ("req-63dc13b6b66c1d70", "doc-04", 28),
        ]:
            with self.subTest(requirement=requirement):
                bee = self.one(requirement=requirement, code="A6710")
                aqua = self.one(requirement=requirement, mention="Aquakulturen")
                self.assertIsNone(aqua["class_id"])
                self.assertEqual(bee["fact_id"], aqua["fact_id"])
                for a in (bee, aqua):
                    self.assertEqual("husbandry", a["animal_context"]["role"])
                    self.assertEqual("branch", a["animal_context"]["scope"])
                    self.assertEqual("exception", self.meaning(a))
                    self.assertEqual("obligation", self.fact(a)["modality"])
                    self.assertTrue(a["animal_context"]["conditional"])
                    self.assertEqual({(doc, page)}, self.pages(a))
                    self.assertIn("Aquakulturen und Bienen", self.source_text(a))

    def test_conservation_bees_wildlife_and_birds_are_not_farm_animal_holding(self):
        targets = self.records(requirement="req-1214c4b442e67fb4")
        self.assertEqual({"Bienen", "Wildtiere", "Nützlinge"},
                         {a["animal_context"]["mention"] for a in targets})
        for a in targets:
            self.assertIsNone(a["class_id"])
            self.assertEqual("conservation_target", a["animal_context"]["role"])
            self.assertEqual("definition", self.meaning(a))
            self.assertEqual("unmapped", a["animal_context"]["mapping_status"])
            self.assertEqual({("doc-01", 71)}, self.pages(a))
        birds = [a for a in self.animals if "Wiesenbrüter" in a["animal_context"]["mention"]]
        self.assertTrue(birds)
        self.assertTrue(all(a["class_id"] is None for a in birds))
        for assertion_id in ["cla-eurostat-db4e6b46b0233ee5",
                             "cla-eurostat-47035cec05f48d2b",
                             "cla-eurostat-cc1f2acfc861d1d2"]:
            self.assertEqual("conservation_target", self.by_id[assertion_id]["animal_context"]["role"])

    def test_feldhamster_section_starts_after_5042_and_reuses_two_heading_evidences(self):
        records = self.records(mention="Feldhamster")
        owners = {m for a in records for m in a["measure_ids"]}
        self.assertEqual({"nw-2023-vns-" + c for c in
                          ["5021", "5022f", "5024f", "5025f", "5032", "5035", "5036", "5037", "5042f"]}, owners)
        headings = {"animal-evidence-c411230379afe0bf", "animal-evidence-a5aa3c374524fddd"}
        for a in records:
            self.assertTrue(headings <= set(a["source_refs"]))
            self.assertIsNone(a["class_id"])
            self.assertEqual("conservation_target", a["animal_context"]["role"])
        self.assertEqual({("doc-16", 3), ("doc-18", 15)},
                         {(self.annotations[r]["doc"], self.annotations[r]["page"]) for r in headings})

    def test_fish_stocking_and_angling_bans_remain_searchable_coverage_gaps(self):
        for assertion_id, mention in [("cla-eurostat-1d0e43d17e472efd", "Fische"),
                                      ("cla-eurostat-bd87dfbe967d6d23", "Angelfischerei")]:
            with self.subTest(assertion=assertion_id):
                a = self.by_id[assertion_id]
                self.assertIsNone(a["class_id"])
                self.assertEqual(mention, a["animal_context"]["mention"])
                self.assertEqual("unmapped", a["animal_context"]["mapping_status"])
                self.assertEqual("management", a["animal_context"]["role"])
                self.assertEqual("prohibition", self.meaning(a))
                self.assertEqual({("doc-01", 84)}, self.pages(a))

    def test_skipping_fish_harvest_is_not_positive_harvest_obligation(self):
        r04 = self.by_id["cla-eurostat-4f6a249e44d3b892"]
        u04 = self.by_id["cla-eurostat-4d91f59c893de6b5"]
        self.assertEqual("permission", self.meaning(r04))
        self.assertEqual("exception", self.meaning(u04))
        self.assertEqual("fact-d59ccb6aa6693031", u04["fact_id"])
        self.assertEqual("duration", self.fact(u04)["kind"])
        for a in (r04, u04):
            self.assertEqual("Aussetzen des Abfischens", a["animal_context"]["mention"])
            self.assertIsNone(a["class_id"])
            self.assertEqual("option", a["animal_context"]["scope"])
            self.assertTrue(a["animal_context"]["conditional"])

    def test_heumilch_does_not_create_a_dairy_species_or_copy_base_obligations(self):
        for measure in ["by-2023-k12", "by-2014-b50-2015", "by-2014-b50-2018"]:
            with self.subTest(measure=measure):
                records = self.records(measure=measure)
                # Other explicit shared references (e.g. poultry manure) may remain.
                self.assertFalse(any((a["class_id"] or "").startswith(NS + "A2")
                                     for a in records))
                self.assertFalse(any(a["class_id"] in {NS + "A4100", NS + "A4200"}
                                     for a in records))
        base_reference = self.one(requirement="req-b2df8fefb5540c62", code="A0011")
        self.assertEqual("payment_variant", base_reference["animal_context"]["role"])
        self.assertEqual("condition", self.meaning(base_reference))
        self.assertTrue(base_reference["animal_context"]["conditional"])
        self.assertEqual(["B20", "B21", "B10"], self.fact(base_reference)["value"])
        self.assertEqual([], base_reference["facet_fact_ids"])

    def test_goat_payment_option_really_refers_to_goat_management(self):
        a = self.one(requirement="req-d4cd858bbdbae2bf", code="A4200")
        self.assertEqual(["nw-2023-vns-5500"], a["measure_ids"])
        self.assertEqual("payment_variant", a["animal_context"]["role"])
        self.assertEqual("option", a["animal_context"]["scope"])
        self.assertEqual("eligibility", self.meaning(a))
        self.assertTrue(a["animal_context"]["conditional"])
        self.assertIn("Ziegen", self.source_text(a))

    def test_conflicting_old_extraction_facts_are_retained_but_not_reused_as_animal_facets(self):
        cases = [
            ("cla-eurostat-db4e6b46b0233ee5", "fact-adf7232480e2a784", "eligibility_exclusion"),
            ("cla-eurostat-9596204bc80fe2ff", "fact-0a0610c189a04d28", "obligation"),
            ("cla-eurostat-2701f61c6fdbb605", "fact-fe9c1a7212d15d24", "prohibition"),
            ("cla-eurostat-00d08437368b20d1", "fact-e581647f7d494dd6", "example"),
        ]
        for assertion_id, old_fact_id, meaning in cases:
            with self.subTest(assertion=assertion_id):
                a = self.by_id[assertion_id]
                self.assertNotIn("fact_id", a)
                self.assertNotIn(old_fact_id, a["facet_fact_ids"])
                self.assertEqual(meaning, self.meaning(a))
                self.assertTrue(a["source_refs"])
                facts = self.requirements[a["requirement_id"]]["structured"]["facts"]
                self.assertIn(old_fact_id, {f["id"] for f in facts})

    def test_a11_fertiliser_exception_is_not_borrowed_from_neighbouring_program_ban(self):
        records = self.records(requirement="req-a4adfb0568f1f3ef")
        self.assertEqual(2, len(records))
        exception = next(a for a in records if "by-2007-a11-2012" in a["measure_ids"])
        prohibition = next(a for a in records if a is not exception)
        self.assertEqual(["by-2007-a11-2012"], exception["measure_ids"])
        self.assertEqual("exception", self.meaning(exception))
        self.assertEqual("prohibition", self.meaning(prohibition))
        self.assertEqual(exception["source_refs"], prohibition["source_refs"])
        self.assertFalse(set(exception["measure_ids"]) & set(prohibition["measure_ids"]))

    def test_schleie_age_restriction_does_not_ban_the_entire_fish_species(self):
        a = self.by_id["cla-eurostat-789aaa57d52e9846"]
        self.assertIsNone(a["class_id"])
        self.assertEqual("management", a["animal_context"]["role"])
        self.assertEqual("prohibition", self.meaning(a))
        self.assertTrue(a["animal_context"]["conditional"])
        self.assertEqual("variant", a["animal_context"]["scope"])
        self.assertEqual("fact-v4-byh-7b5e2cad7d551ecb", a["fact_id"])
        self.assertEqual({("doc-04", 47)}, self.pages(a))
        self.assertIn("Altersstadien", a["animal_context"]["qualification"])

    def test_review_ledger_covers_every_record_and_page_without_claiming_human_release(self):
        review = read("data/animal_review.json")
        measures = [json.loads(p.read_text(encoding="utf-8"))
                    for p in (ROOT / "data/measures").glob("*.json")]
        documents = {d["id"]: d for d in read("data/documents.json")}
        self.assertEqual("1.0.0", self.index["animal_model_version"])
        self.assertEqual("machine_reviewed", review["review_status"])
        self.assertTrue(all(a["animal_context"]["review_status"] == "machine_reviewed"
                            for a in self.animals))
        reviewed_ids = [m for g in review["measure_contexts"] for m in g["measure_ids"]]
        self.assertEqual(458, len(measures))
        self.assertEqual(len(measures), len(reviewed_ids))
        self.assertEqual({m["id"] for m in measures}, set(reviewed_ids))
        limited = next(g for g in review["measure_contexts"]
                       if g["status"] == "reviewed_available_context_only")
        self.assertEqual(90, len(limited["measure_ids"]))
        self.assertTrue({m["id"] for m in measures if m.get("status") == "placeholder"}
                        <= set(limited["measure_ids"]))
        self.assertEqual(18, len(review["documents"]))
        self.assertEqual(306, sum(d["pages"] for d in review["documents"]))
        for doc in review["documents"]:
            with self.subTest(document=doc["doc_id"]):
                self.assertEqual(documents[doc["doc_id"]]["sha256"], doc["source_sha256"])
                self.assertEqual(documents[doc["doc_id"]]["page_count"], doc["pages"])
                reviewed_pages = {p for start, end in doc["text_reviewed_ranges"]
                                  for p in range(start, end + 1)}
                self.assertEqual(set(range(1, doc["pages"] + 1)), reviewed_pages)
        self.assertEqual({"animal-open-historical-camelids", "animal-open-nrw-5200"},
                         {c["id"] for c in review["open_contexts"]})


if __name__ == "__main__":
    unittest.main()
