"""Offline Eurostat ANIMALS registry, with separately sourced semantic relations.

The XML is authoritative for codes, labels, explanatory labels and global scope.
Nothing in this module infers a parent from a code prefix. The hand-reviewed
relation tables below name every endpoint explicitly. They are a local semantic
transcription, not an official Eurostat SDMX hierarchy (the XML has no parents).
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

SCHEME = "eurostat_animals"
NAMESPACE = "eurostat:animals:"
VERSION = "ESTAT:ANIMALS(7.0)"
SOURCE_DIR = Path(__file__).with_name("eurostat_animals")
RELATIVE_SOURCE_DIR = "tools/taxonomy_sources/eurostat_animals"
XML_NS = {"s": "http://www.sdmx.org/resources/sdmxml/schemas/v2_1/structure",
          "c": "http://www.sdmx.org/resources/sdmxml/schemas/v2_1/common"}
XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"
LABELS = {"de": "Eurostat – Tierkategorien", "en": "Eurostat – Animal categories"}
SUPPORTING_SOURCES = {
    "ifs-2020.pdf": ("eurostat_ifs2020", "Integrated Farm Statistics Manual – 2020 edition"),
    "grazing-glossary.html": ("eurostat_grazing_definition", "Eurostat Glossary – Grazing livestock density index"),
    "cattle-glossary.html": ("eurostat_cattle_definition", "Eurostat Glossary – Cattle"),
    "equidae-glossary.html": ("eurostat_equidae_definition", "Eurostat Glossary – Equidae"),
}

# Each row is child parent. Order defines a readable primary parent where
# genuine multiple inheritance exists; the graph retains all relationships.
# Sources are recorded per block, not inferred from the code spelling.
SUBCLASS_BLOCKS = [
    ("ifs_bovine", "official_diagram_transcription", """
    A2500 A2000; A2400 A2000; A2900 A2000;
    A2010 A2000; A2020 A2000; A2030 A2000;
    A2110 A2010; A2210 A2010; A2120 A2020; A2220 A2020;
    A2130 A2030; A2230 A2030; A2330 A2030;
    A2300 A2000; A2300F A2300; A2300G A2300; A2300H A2300G;
    A2410 A2400
    """),
    ("ifs_sheep_goats", "official_diagram_transcription", """
    A4110 A4100; A4110K A4110; A4110KC A4110K; A4110KD A4110K;
    A4120 A4100; A4121H A4121; A4121P A4121;
    A4210 A4200; A4220 A4200; A4201 A4200;
    A4210K A4210; A4210KA A4210; A4210KB A4210; A4210F A4210
    """),
    ("ifs_pigs", "official_diagram_transcription", """
    A3100 A3000; A3200 A3000; A3110 A3100; A3120 A3100; A3130 A3100;
    A3120K A3120; A3120KA A3120K; A3120L A3120; A3120LA A3120L;
    A3131 A3130; A3132 A3130; A3132X A3132; A3132Y A3132; A3132Z A3132;
    A3133 A3130
    """),
    ("ifs_poultry", "official_diagram_transcription", """
    A5010 A5000; A5100 A5000; A5110 A5100; A5120 A5100; A5130 A5100;
    A5140 A5100; A5110O A5110; A5110OH A5110O; A5110ONH A5110O;
    A5210 A5000; A5220 A5000; A5230 A5000; A5410 A5000;
    A5240 A5000; A5300 A5000; A5900 A5000;
    A5310 A5300; A5320 A5300; A5330 A5300
    """),
    ("ifs_other", "official_diagram_transcription", """
    A6111 A6110; A6120 A6100; A6210 A6200; A6220 A6200;
    A6310 A6300; A6320 A6300; A6330 A6300; A6340 A6300; A6390 A6300;
    A6710 A6700; A6720 A6700
    """),
    ("sdmx_labels", "local_definition_interpretation", """
    A1100B A1100; A1110 A1100; A1120 A1100; A1130 A1100;
    A2000B A2000; A2000D A2000; A2000E A2000; A2000X2300F A2000;
    A2000X2410 A2000; A2010B A2010; A2010C A2010;
    A2020B A2020; A2020C A2020; A2030B A2030; A2030C A2030;
    A2020_2030 A2000; A2100_2200 A2000; A2100 A2000;
    A2110 A2100; A2110C A2110; A2120 A2100; A2130 A2100;
    A2140 A2100; A2140A A2140; A2120 A2140; A2130 A2140;
    A2200_2300 A2000; A2200 A2200_2300; A2300 A2200_2300;
    A2230_2330 A2200_2300; A2230_2330 A2030;
    A2210 A2200_2300; A2210C A2210; A2220_2230 A2200;
    A2220 A2220_2230; A2230 A2220_2230;
    A2220B A2220; A2220C A2220; A2230B A2230; A2230C A2230;
    A2330 A2300; A2420 A2400; A2421 A2420;
    A2510 A2500; A2510 A2010; A2511 A2510;
    A2511AA A2511; A2511AB A2511; A2512 A2510;
    A4121 A4100;
    A3100X3120 A3100; A3105 A3100; A3110 A3105; A3131 A3105;
    A3110_3130 A3100; A3120_3133 A3100;
    A5000X5100 A5000; A5000X5110O_5140 A5000;
    A5130O A5130; A5130ON A5130; A5130P A5130; A5130PN A5130;
    A5130M A5130; A5130OM A5130; A5130PM A5130; A5130N A5130;
    A5131 A5130; A5131P A5131;
    A5211P A5210; A5221P A5220; A5231P A5230; A5241P A5240;
    A5400 A5000; A5410 A5400;
    A6019 A6010;
    A6121 A6120; A6122 A6120; A6123 A6120; A6124 A6120;
    A6125 A6124; A6126 A6124; A6127 A6120; A6128 A6127;
    A6410 A6400; A6420 A6400; A6430 A6400; A6440 A6400; A6450 A6400;
    A6490 A6400; A6431 A6430; A6432 A6430; A6433 A6430;
    A6510 A6500; A6520 A6500;
    A6610 A6600; A6620 A6600; A6629 A6620
    """),
    ("ifs_organic", "local_definition_interpretation", """
    A2000_ORG A2000; A2300F_ORG A2300F; A2300G_ORG A2300G;
    A2410_ORG A2410; A4100_ORG A4100; A4200_ORG A4200;
    A3000_ORG A3000; A5000_ORG A5000; A5140_ORG A5140; A5110O_ORG A5110O
    """),
    ("sdmx_labels", "local_definition_interpretation", """
    A3100_ORG A3100; A4000_ORG A4000;
    A2000_ORG A0010; A4100_ORG A4000_ORG; A4200_ORG A4000_ORG;
    A2300F_ORG A2000_ORG; A2300G_ORG A2000_ORG; A2410_ORG A2000_ORG;
    A5140_ORG A5000_ORG; A5110O_ORG A5000_ORG; A3100_ORG A3000_ORG
    """),
]

# These endpoints combine a 2020 figure with the current codelist, rather than
# reproducing one directly drawn, identically defined coded connection. Keep
# the useful semantic link but mark its local adaptation and cite both sources.
SOURCE_ADAPTED_RELATIONS = {
    ("A2300", "A2000"),  # Cows bypass the figure's intersecting age branches.
    ("A2410", "A2400"),  # Current breeding females are broader than buffalo cows.
    ("A4210KA", "A4210"), ("A4210KB", "A4210"), ("A4210F", "A4210"),
    # The figure's A4210K uses AND/OR, unlike the current EN/DE AND label.
    ("A5310", "A5300"), ("A5320", "A5300"), ("A5330", "A5300"),
    # The figure names quails, pheasants and pigeons without these current codes.
}

MEMBERSHIP_BLOCKS = [
    ("sdmx_labels", "member_of", """
    A1100 A1000; A1200 A1000; A1210 A1200; A1220 A1200; A1230 A1200;
    A2000 A0020; A3000 A0020; A4100 A0020; A4200 A0020;
    A1000 A0040; A6010 A0040; A6110 A0040; A6010 A0049; A6110 A0049;
    A1000 A0010; A2000 A0010; A3000 A0010; A4000 A0010; A5000 A0010;
    A4100 A4000; A4200 A4000
    """),
    ("grazing_definition", "member_of", """
    A2500 A0011; A4100 A0011; A4200 A0011; A1000 A0011
    """),
    ("ifs_bovine", "component_of", """
    A2230 A2230_2300; A2300 A2230_2300; A2230 A2230_2330; A2330 A2230_2330
    """),
    ("sdmx_labels", "component_of", """
    A2020 A2020_2030; A2030 A2020_2030; A2100 A2100_2200; A2200 A2100_2200;
    A3110 A3110_3130; A3130 A3110_3130; A3120 A3120_3133; A3133 A3120_3133;
    A5210 A5200; A5220 A5200; A5230 A5200; A5240 A5200;
    A5240 A5240_5300; A5300 A5240_5300;
    A5210 A5200_6521; A5220 A5200_6521; A5230 A5200_6521; A6521 A5200_6521
    """),
    ("ifs_poultry", "component_of", """
    A5210 A5000X5100; A5220 A5000X5100; A5230 A5000X5100;
    A5410 A5000X5100; A5240_5300 A5000X5100
    """),
    ("ifs_other", "member_of", """
    A6110 A6100; A6100 A6000; A6200 A6000; A6300 A6000; A6400 A6000;
    A6500 A6000; A6600 A6000; A6700 A6000; A6900 A6000
    """),
]

# Families are display facets with explicit inventories. They do not establish
# scientific subsumption and are not used by the matching closure.
FAMILY_ROOTS = {
    "equidae": "A1000 A1100 A1200 A1210 A1220 A1230",
    "bovine": "A2000 A2230_2300",
    "sheep": "A4100",
    "goat": "A4200",
    "swine": "A3000",
    "poultry": "A5000 A5200 A5200_6521 A5240_5300",
    "birds": "A6500 A6521",
    "insects": "A6700 A6710R",
    "other": "A6000 A6010 A6011 A6012 A6013 A6100 A6110 A6200 A6300 A6400 A6600 A6900 A6900A",
    "aggregate": "A0000 A0010 A0010X1000 A0011 A0019 A0020 A0030 A0040 A0049 A4000 A4000_ORG",
}


def _pairs(block):
    for row in block.split(";"):
        words = row.split()
        if words:
            if len(words) != 2:
                raise ValueError("Expected explicit child parent pair: " + row)
            yield tuple(words)


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_source(source_dir):
    metadata = json.loads((source_dir / "download-metadata.json").read_text(encoding="utf-8"))
    for name, entry in metadata.items():
        path = source_dir / name
        if not path.is_file() or _sha(path) != entry["sha256"]:
            raise ValueError("Eurostat source checksum mismatch: " + name)
    root = ET.parse(source_dir / "animals.sdmx.xml").getroot()
    codelist = root.find(".//s:Codelist", XML_NS)
    if codelist is None or codelist.get("id") != "ANIMALS" or codelist.get("version") != "7.0":
        raise ValueError("Expected pinned ESTAT ANIMALS 7.0")
    if codelist.get("agencyID") != "ESTAT" or codelist.get("isFinal") != "true":
        raise ValueError("Expected final official ESTAT codelist")
    records = []
    for item in codelist.findall("s:Code", XML_NS):
        labels = {n.get(XML_LANG): n.text for n in item.findall("c:Name", XML_NS)}
        explanations = {}
        for annotation in item.findall("c:Annotations/c:Annotation", XML_NS):
            if annotation.findtext("c:AnnotationType", namespaces=XML_NS) == "EXPLAN_LABEL":
                explanations.update({n.get(XML_LANG): n.text for n in annotation.findall("c:AnnotationText", XML_NS)})
        records.append({"code": item.get("id"), "labels": labels, "explanations": explanations,
                        "urn": item.get("urn")})
    for lang in ("de", "en"):
        with (source_dir / f"animals.{lang}.tsv").open(encoding="utf-8-sig", newline="") as file:
            tsv = dict(csv.reader(file, delimiter="\t"))
        if tsv != {r["code"]: r["labels"][lang] for r in records}:
            raise ValueError("Eurostat XML/TSV language disagreement: " + lang)
    description = codelist.findtext("c:Description", namespaces=XML_NS)
    annotations = {}
    for item in codelist.findall("c:Annotations/c:Annotation", XML_NS):
        annotations[item.findtext("c:AnnotationType", namespaces=XML_NS)] = item.findtext("c:AnnotationTitle", namespaces=XML_NS)
    return records, description, annotations, metadata


def _evidence(metadata):
    def record(key, filename, locator, excerpt, **extra):
        return {"id": key, "source_id": "eurostat_animals_7" if filename == "animals.sdmx.xml" else SUPPORTING_SOURCES[filename][0],
                "source_file": RELATIVE_SOURCE_DIR + "/" + filename,
                "url": metadata[filename]["url"], "sha256": metadata[filename]["sha256"],
                "locator": locator, "excerpt": excerpt, "origin": "official_source",
                "review_status": "assistant_source_checked", **extra}
    evidence = {
        "sdmx_labels": record("sdmx_labels", "animals.sdmx.xml", "Codelist ANIMALS 7.0 / Code / Name and EXPLAN_LABEL",
                              "All relation endpoints are explicit code IDs; semantic inclusions are local interpretations of the official labels, never code-prefix rules."),
        "grazing_definition": record("grazing_definition", "grazing-glossary.html", "Definition paragraph; oldid=656327",
                                     "The grazing livestock density index measures the stock of grazing animals (cattle, sheep, goats and equidae).",
                                     qualification="The linked cattle definition identifies Bos taurus. No blanket membership of all A2000 bovines or deer is inferred."),
        "cattle_definition": record("cattle_definition", "cattle-glossary.html", "Definition paragraph; oldid=656256",
                                    "Cattle refers to domestic animals of the species Bos taurus; cattle and water buffalo together are called bovines."),
        "equidae_definition": record("equidae_definition", "equidae-glossary.html", "Definition paragraph; oldid=656290",
                                     "Equidae are animals of the horse family, such as horses, asses, mules or hinnies."),
    }
    for key, printed, physical, figure, summary in [
        ("ifs_bovine", [163,164,165,166], [165,166,167,168], "Figure 30; §§3.1.4.1.1–12",
         "Bovine categories cross species, age, sex and production. All cows includes females that have calved below age two. Figure-only A2320 is absent from ANIMALS 7.0 and is not imported."),
        ("ifs_sheep_goats", [167,168,169], [169,170,171], "Figure 31; §§3.1.4.2.1–8",
         "Sheep and goat branches; breeding females, mating and lamb categories. A4110K explicitly includes females that have lambed and cull ewes; continued breeding or current pregnancy is not required. A4210K's manual uses mated and/or already kidded; current English/German labels use and, a recorded definition discrepancy."),
        ("ifs_pigs", [169,170,171], [171,172,173], "Figure 32; §§3.1.4.3.1–4",
         "Domestic and wild swine are separate. Breeding sows require female sex, breeding purpose and 50 kg or more; weights are not inferred from a generic sow mention."),
        ("ifs_poultry", [171,172,173,174,175,176], [173,174,175,176,177,178], "Figure 33; §§3.1.4.4.1–9",
         "Poultry species, sex and production categories coexist with statistical aggregates. Free-living conservation birds are not poultry."),
        ("ifs_other", [177,178,179,180], [179,180,181,182], "Figures 34–35; §§3.1.4.5–6",
         "Rabbits are placed in the source's rodents grouping; this is recorded as statistical membership, not zoological subclass. Bees and beehives differ by reporting unit. IFS-specific production restrictions remain contextual."),
        ("ifs_organic", [180,181,182], [182,183,184], "§3.1.4.7",
         "Organic livestock categories require the specified production method and explicit animal evidence. They do not imply every animal category for organic farming measures."),
    ]:
        evidence[key] = record(key, "ifs-2020.pdf", figure, summary,
                               pages_printed=printed, pages_physical=physical,
                               visual_review="Figures 30, 31, 32, 33 and 35 and the sheep/goat inclusion definitions on physical page 170 rendered and inspected on 2026-10-19" if key != "ifs_organic" else "Definition text inspected")
    return evidence


def _supporting_source_records(metadata):
    """One registry identity per original document, shared by its locators.

    Derived only from the pinned download manifest; no second manually kept
    document provenance and no separate copies for every figure or section.
    """
    return {identity: {
        "id": identity, "title": title, "agency": "Eurostat", "origin": "official_source",
        "url": metadata[filename]["url"], "file": RELATIVE_SOURCE_DIR + "/" + filename,
        "sha256": metadata[filename]["sha256"], "bytes": metadata[filename]["bytes"],
        "retrieved": metadata[filename]["retrieved_at"],
        "license": "Eurostat reuse policy / Commission Decision 2011/833/EU (attribution required)",
        "license_url": metadata["copyright.html"]["url"],
        "attribution": "Source: Eurostat. © European Union. Original source file preserved; local interpretations are separately marked.",
    } for filename, (identity, title) in SUPPORTING_SOURCES.items()}


def _dimensions(label):
    """Display-only indicators of criteria written in official definitions."""
    text = label.casefold()
    values = []
    for key, pattern in [
        ("age", r"\b(aged|years? old|months?|weeks?|days?)\b"),
        ("weight", r"\bkg\b|live weight"),
        ("sex", r"\b(male|female|cows|heifers|sows|boars|ewes|hens|cocks|gilts|bullocks)\b"),
        ("production", r"\b(dairy|milk|meat|slaughter|fattening|laying|breeding|selection|suckler|fur)\b"),
        ("reproduction", r"\b(calved|covered|mated|kidded|ram)\b"),
        ("organic", r"\borganic\b"),
        ("reporting_unit", r"\bhives\b"),
    ]:
        if re.search(pattern, text):
            values.append(key)
    return values


def build_eurostat_animals(root=None):
    source_dir = Path(root) / RELATIVE_SOURCE_DIR if root else SOURCE_DIR
    if not source_dir.is_dir():
        source_dir = SOURCE_DIR
    records, description, annotations, metadata = _load_source(source_dir)
    editorial = json.loads((source_dir / "editorial.json").read_text(encoding="utf-8"))
    evidence = _evidence(metadata)
    relations = []
    seen = set()

    def relation(child, parent, kind, evidence_id, origin="local_definition_interpretation", eligible=True):
        identity = (child, parent, kind)
        if identity in seen:
            return
        seen.add(identity)
        evidence_ids = [evidence_id]
        if kind == "subclass_of" and (child, parent) in SOURCE_ADAPTED_RELATIONS:
            origin = "local_definition_interpretation"
            evidence_ids.append("sdmx_labels")
        relations.append({"id": f"eurostat-animals:{kind}:{child}:{parent}",
                          "from": NAMESPACE + child, "to": NAMESPACE + parent, "type": kind,
                          "evidence_ids": evidence_ids,
                          "source_refs": [{"evidence_id": key, "source_id": evidence[key]["source_id"]} for key in evidence_ids],
                          "origin": origin, "hierarchy_eligible": eligible and kind == "subclass_of",
                          "review_status": "assistant_source_checked"})

    for evidence_id, origin, block in SUBCLASS_BLOCKS:
        for child, parent in _pairs(block):
            relation(child, parent, "subclass_of", evidence_id, origin)
    for evidence_id, kind, block in MEMBERSHIP_BLOCKS:
        for child, parent in _pairs(block):
            relation(child, parent, kind, evidence_id)
    for edge in relations:
        extra = "cattle_definition" if edge["from"] == NAMESPACE + "A2500" and edge["to"] == NAMESPACE + "A0011" else "equidae_definition" if edge["from"] == NAMESPACE + "A1000" and edge["to"] == NAMESPACE + "A0011" else None
        if extra:
            edge["evidence_ids"].append(extra)
            edge["source_refs"].append({"evidence_id": extra, "source_id": evidence[extra]["source_id"]})
    # These are deliberately excluded from taxonomic closure. A hive is not
    # an individual bee; same name does not collapse the two ostrich classes.
    relation("A6710R", "A6710", "reporting_unit_of", "ifs_other", eligible=False)
    relation("A5410", "A6521", "overlaps", "sdmx_labels", eligible=False)
    # The 2020 manual puts buffalo cows in A2300, while the current label says
    # breeding females (not necessarily already calved): retain the overlap,
    # not an unconditional current-version subclass relation.
    relation("A2410", "A2300", "overlaps", "ifs_bovine", eligible=False)
    relation("A4210K", "A4210KA", "overlaps", "ifs_sheep_goats", eligible=False)
    relation("A4210K", "A4210KB", "overlaps", "ifs_sheep_goats", eligible=False)
    relation("A4121", "A4120", "overlaps", "ifs_sheep_goats", eligible=False)
    for code in ("A6011", "A6012", "A6013"):
        relation(code, "A6010", "overlaps", "sdmx_labels", eligible=False)

    code_set = {r["code"] for r in records}
    for edge in relations:
        if edge["from"][len(NAMESPACE):] not in code_set or edge["to"][len(NAMESPACE):] not in code_set:
            raise ValueError("Unknown Eurostat semantic relation endpoint: " + edge["id"])
    families = {NAMESPACE + code: family for family, codes in FAMILY_ROOTS.items() for code in codes.split()}
    # Only inherit display family through genuine subclass relations, not
    # cross-cutting grazing/production groups or reporting-unit relationships.
    for _ in range(len(records)):
        changed = False
        for edge in relations:
            if edge["type"] == "subclass_of" and edge["from"] not in families and edge["to"] in families:
                families[edge["from"]] = families[edge["to"]]
                changed = True
        if not changed:
            break
    direct_parents = {}
    for edge in relations:
        if edge["type"] == "subclass_of":
            direct_parents.setdefault(edge["from"], edge)
    # Explicit species aggregates make a useful 2D branch but stay membership
    # edges, never silently relabelled as subclasses.
    primary_members = {"A1100": "A1000", "A1200": "A1000", "A1210": "A1200", "A1220": "A1200", "A1230": "A1200",
                       "A4100": "A4000", "A4200": "A4000"}
    for child, parent in primary_members.items():
        edge = next(e for e in relations if e["from"] == NAMESPACE + child and e["to"] == NAMESPACE + parent)
        direct_parents.setdefault(NAMESPACE + child, edge)
    nodes = [{"id": NAMESPACE + "root", "code": "", "label": LABELS["de"], "labels": dict(LABELS),
              "kind": "root", "parent_id": None, "order": 0, "label_origin": "local_interface_label"}]
    vocab = []
    aggregate_codes = {e["to"] for e in relations if e["type"] in {"member_of", "component_of"}}
    for order, item in enumerate(records, 1):
        code = item["code"]
        identity = NAMESPACE + code
        local = editorial.get("entries", {}).get(code, {})
        labels = {language: local.get("labels", {}).get(language, item["labels"][language]) for language in ("de", "en")}
        dimensions = _dimensions(item["explanations"].get("en") or item["labels"]["en"])
        parent = direct_parents.get(identity)
        aliases = local.get("search_aliases", [])
        definition = local.get("definition_note")
        node = {"id": identity, "code": code, "kind": "class", "order": order,
                "label": labels["de"], "labels": labels,
                "original_label": item["labels"]["en"], "original_labels": item["labels"],
                "label_origin": "local_editorial_translation" if local.get("labels") else "official_eurostat",
                "label_origins": {language: "local_editorial_translation" if language in local.get("labels", {}) else "official_eurostat" for language in ("de", "en")},
                "parent_id": parent["to"] if parent else NAMESPACE + "root",
                "edge_kind": parent["type"] if parent else "organisation",
                "source": "eurostat_animals_7", "taxonomy_version": VERSION,
                "source_urn": item["urn"], "description": item["explanations"].get("en"),
                "description_kind": "official_explanatory_label" if item["explanations"] else None,
                "description_language": "en", "original_explanations": item["explanations"],
                "animal_family": families.get(identity, "other"),
                "category_kind": "aggregate" if identity in aggregate_codes else ("qualified_category" if dimensions else "animal_category"),
                "definition_dimensions": dimensions, "aliases": [a["value"] for a in aliases],
                "search_aliases": aliases, "scope_ref": "eurostat_animals_7:scope"}
        if local.get("label_note"):
            node["label_note"] = local["label_note"]
        if definition:
            node["definition_note"] = definition
        if local.get("mapping_rule"):
            node["mapping_rule"] = local["mapping_rule"]
        if local.get("required_evidence"):
            node["required_evidence"] = local["required_evidence"]
        if local.get("model_hint"):
            node["model_hint"] = local["model_hint"]
        nodes.append(node)
        vocab.append({k: v for k, v in node.items() if k not in {"kind", "order", "parent_id", "edge_kind", "animal_family", "model_hint"}})
        vocab[-1].update(url=metadata["animals.sdmx.xml"]["url"] + "/7.0", taxonomy_source="eurostat_animals_7")

    with (source_dir / "eionet.csv").open(encoding="utf-8-sig", newline="") as file:
        mirror = list(csv.DictReader(file))
    valid_mirror = {r["Notation"] for r in mirror if r["Status"] == "valid"}
    source = {"title": "Eurostat Standard Code Lists – Live animals (ANIMALS)",
              "agency": "ESTAT", "codelist_id": "ANIMALS", "version": "7.0", "taxonomy_version": VERSION,
              "source_last_modified": annotations.get("LAST_UPDATED"), "retrieved": metadata["animals.sdmx.xml"]["retrieved_at"],
              "url": metadata["animals.sdmx.xml"]["url"], "version_url": metadata["animals.sdmx.xml"]["url"] + "/7.0",
              "file": RELATIVE_SOURCE_DIR + "/animals.sdmx.xml", "sha256": metadata["animals.sdmx.xml"]["sha256"],
              "code_count": len(records), "official_parent_count": 0,
              "license": "Eurostat reuse policy / Commission Decision 2011/833/EU (attribution required)",
              "license_url": metadata["copyright.html"]["url"], "attribution": "Source: Eurostat, Live animals (ANIMALS), version 7.0; accessed 2026-10-19. © European Union.",
              "description": description, "scope_note": editorial["scope_note"],
              "changes": "Original codes and official multilingual labels preserved. Marked local display translations, search aliases and typed semantic relations added. Eurostat is not responsible for these local additions or measure assignments.",
              "source_files": [{"file": RELATIVE_SOURCE_DIR + "/" + name, **{k: v for k, v in entry.items() if k != "headers"}} for name, entry in metadata.items()],
              "local_editorial_file": RELATIVE_SOURCE_DIR + "/editorial.json", "local_editorial_sha256": _sha(source_dir / "editorial.json"),
              "mirror_comparison": {"source": "Eionet", "released": "2023-11-23T16:03:18", "valid_codes": len(valid_mirror),
                                    "invalid_codes": len(mirror) - len(valid_mirror), "added_in_current": sorted(code_set - valid_mirror),
                                    "missing_from_current": sorted(valid_mirror - code_set)}}
    # The builder moves these four derived records into the shared source
    # registry; the published codelist record keeps only their references.
    source["supporting_sources"] = _supporting_source_records(metadata)
    source["supporting_source_ids"] = list(source["supporting_sources"])
    graph = {"schema_version": "1.0", "scheme": SCHEME, "relations": relations, "evidence": evidence,
             "relation_types": {
                 "subclass_of": {"de": "Unterklasse", "en": "Subclass"},
                 "member_of": {"de": "Gruppenzugehörigkeit", "en": "Group membership"},
                 "component_of": {"de": "Statistischer Bestandteil", "en": "Statistical component"},
                 "reporting_unit_of": {"de": "Andere Zähleinheit", "en": "Different reporting unit"},
                 "overlaps": {"de": "Überschneidung / abweichender Kontext", "en": "Overlap / distinct context"}},
             "note": "Local, source-linked graph. No hierarchy is inferred from code prefixes. Broader class searches expand only subclass_of edges. Group memberships and statistical components remain separately labelled navigable atlas relations; they do not expand subclass searches. Overlaps and reporting-unit links never imply class equivalence."}
    tree = {"scheme": SCHEME, "label": LABELS["de"], "labels": dict(LABELS), "root": NAMESPACE + "root",
            "nodes": nodes, "source": "eurostat_animals_7", "taxonomy_version": VERSION,
            "scope_note": editorial["scope_note"], "original_description": description,
            "note": "Vollständige amtliche Codeliste mit lokalen, einzeln belegten Beziehungen. Unterklassen, Sammelgruppen, statistische Bestandteile und Überschneidungen sind getrennt. Lokale Übersetzungen und Suchaliase sind keine amtliche Gleichsetzung.",
            "graph": graph, "mapping_policy": editorial["mapping_policy"], "coverage_gaps": editorial["coverage_gaps"]}
    errors = validate_eurostat_animals(tree, {"eurostat_animals_7": source, **source["supporting_sources"]})
    if errors:
        raise ValueError("\n".join(errors))
    return tree, vocab, source


def validate_eurostat_animals(tree, sources=None):
    errors = []
    nodes = tree.get("nodes", [])
    byid = {n["id"]: n for n in nodes}
    classes = [n for n in nodes if n.get("kind") == "class"]
    if len(classes) != 213:
        errors.append("ANIMALS 7.0 must contain exactly 213 original codes")
    for node in classes:
        if node["id"] != NAMESPACE + node["code"]:
            errors.append("Eurostat code identity changed: " + node["id"])
        if any(not node.get("labels", {}).get(lang) for lang in ("de", "en")):
            errors.append("Missing bilingual Eurostat label: " + node["id"])
    graph = tree.get("graph", {})
    if sources is not None:
        for evidence in graph.get("evidence", {}).values():
            source = sources.get(evidence.get("source_id"))
            if source is None:
                errors.append("Unknown Eurostat evidence source: " + str(evidence.get("source_id")))
                continue
            for evidence_key, source_key in (("source_file", "file"), ("sha256", "sha256"), ("url", "url")):
                if evidence.get(evidence_key) != source.get(source_key):
                    errors.append("Eurostat evidence/source provenance differs: " + evidence["id"] + " / " + evidence_key)
    adjacency = {}
    for relation in graph.get("relations", []):
        for endpoint in ("from", "to"):
            if relation[endpoint] not in byid:
                errors.append("Unknown Eurostat relation endpoint: " + relation[endpoint])
        for evidence_id in relation.get("evidence_ids", []):
            if evidence_id not in graph.get("evidence", {}):
                errors.append("Unknown Eurostat relation evidence: " + evidence_id)
        for ref in relation.get("source_refs", []):
            record = graph.get("evidence", {}).get(ref.get("evidence_id")) if isinstance(ref, dict) else None
            if record is None or ref.get("source_id") != record.get("source_id"):
                errors.append("Unresolved Eurostat relation source reference: " + relation["id"])
        if not relation.get("evidence_ids"):
            errors.append("Eurostat relation without evidence: " + relation["id"])
        if relation.get("hierarchy_eligible") != (relation.get("type") == "subclass_of"):
            errors.append("Eurostat hierarchy eligibility must match subclass_of: " + relation["id"])
        if relation.get("hierarchy_eligible"):
            adjacency.setdefault(relation["from"], []).append(relation["to"])
    def visit(identity, ancestors):
        if identity in ancestors:
            return True
        return any(visit(parent, ancestors | {identity}) for parent in adjacency.get(identity, []))
    if any(visit(identity, set()) for identity in adjacency):
        errors.append("Eurostat semantic hierarchy cycle")
    return errors
