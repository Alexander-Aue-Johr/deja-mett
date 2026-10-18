#!/usr/bin/env python3
"""Extract conservative typed facts and linked rules from complete requirements.

This is a deterministic, standard-library authoring tool. It never truncates or
replaces the source text. Existing extraction facets are retained; the facets
produced by this tool can be rebuilt with --apply. The resulting partial status
explicitly distinguishes a useful semantic index from an eligibility engine.
"""
from __future__ import annotations

import argparse
import collections
import copy
import hashlib
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = "2.0"
ORIGIN = "structured_v2"
NUM = r"(?:\d{1,3}(?:[.\u202f ]\d{3})+(?:,\d+)?|\d+(?:[.,]\d+)?|ein(?:e[nmrs]?)?|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn)"
WORDS = {"ein": 1, "eins": 1, "eine": 1, "einen": 1, "einem": 1, "einer": 1,
         "zwei": 2, "drei": 3, "vier": 4, "fünf": 5, "sechs": 6,
         "sieben": 7, "acht": 8, "neun": 9, "zehn": 10}
MONTHS = {"januar": 1, "februar": 2, "märz": 3, "maerz": 3, "april": 4,
          "mai": 5, "juni": 6, "juli": 7, "august": 8, "september": 9,
          "oktober": 10, "november": 11, "dezember": 12}
DATE = r"\b(?P<day>\d{1,2})\.\s*(?P<month>\d{1,2}\.?(?:\s*\d{4})?|Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember)\b\.?"
DATE_RE = re.compile(DATE, re.I)
UNIT = (r"(?:RGVE?|GVE?)\s*(?:/\s*ha|je\s+Hektar|pro\s+ha)|"
        r"(?:Streuobst)?Bäume(?:n)?\s*(?:/\s*ha|je\s+ha|pro\s+ha)|"
        r"(?:Tiere|Stück)\s*(?:/\s*ha|je\s+ha)|"
        r"%(?=\s|[),.;]|$)|(?:ha|Hektar|m²|m2|Quadratmeter|ar|Prozent(?:punkte)?|cm|mm|m|"
        r"Jahr(?:e[n]?)?|Kalenderjahr(?:e[n]?)?|Verpflichtungsjahr(?:e[n]?)?|"
        r"Monat(?:e[n]?)?|Woche[n]?|Tag(?:e[n]?)?|"
        r"Mutterschafe?(?:/-?ziegen)?|Schafe[n]?|Ziegen|Rinder[n]?|Pferde[n]?|"
        r"Tiere[n]?|Stück|Streuobstbäume[n]?|Bäume[n]?|"
        r"Hauptfruchtarten|Fruchtarten|Kulturarten|Kennarten|Kennartengruppen|"
        r"Großvieheinheiten|RGVE?|GVE?)\b")
QUANTITY_RE = re.compile(rf"(?<![\w.,])(?P<n>{NUM})\s*(?:[-–]\s*)?(?P<unit>{UNIT})", re.I)
RANGE_RE = re.compile(rf"(?<![\w.,])(?P<n>{NUM})\s*(?:bis(?:\s+(?:zu|einschließlich))?|[–−-])\s*(?P<max>{NUM})\s*(?P<unit>{UNIT})", re.I)
COMPARISON_RE = re.compile(r"nicht\s+(?:mehr|höher|größer|länger)\s+als|nicht\s+(?:weniger|kleiner)\s+als|mindestens|mind\.|Mindest\w*|maximal\w*|maxi?\.|höchstens|höchste\w*|Obergrenze\w*|bis(?:\s+zu)?|über|mehr\s+als|unter|weniger\s+als|ab|größer(?:\s+als)?|kleiner(?:\s+als)?", re.I)
ACTION_DEFS = [
    ("mowing", "Mähen", r"\bMahd\b|\bmähen\b|\bMähnutzung\b|\bMähverpflichtung\b"),
    ("biomass_removal", "Mähgut abfahren", r"Abfuhr\s+des\s+Mähgutes|Abfuhr\s+des\s+Mähguts|(?:Mähgut|Schnittgut|Aufwuchs).{0,45}(?:abzufahren|abzuführen|zu\s+entfernen)|Mähen\s+und\s+Abfahren"),
    ("mulching", "Mulchen", r"Mulch(?:en|verbot)|mulchen"),
    ("grazing", "Beweiden", r"\bBeweidung\b|\bbeweiden\b|Hüteschafhaltung"),
    ("mineral_fertilizer", "Mineraldünger ausbringen", r"Mineraldünger|mineralisch\w*\s+Düng(?:er|ung)"),
    ("fertilizer", "Düngemittel ausbringen", r"(?<!mineralischen )(?<!organischen )\bDüngung\b|\bDüngerverzicht\b|\bDüngeverzicht\b|\bDüngemittel\b"),
    ("manure", "Wirtschaftsdünger ausbringen", r"Wirtschaftsdünger|organisch\w*\s+Düng(?:er|ung)"),
    ("sewage_sludge", "Klärschlamm ausbringen", r"Klärschlamm"),
    ("pesticides", "Pflanzenschutzmittel einsetzen", r"Pflanzenschutzmittel|PSM(?:-Verzicht)?"),
    ("herbicides", "Herbizide einsetzen", r"Herbizid\w*"),
    ("tillage", "Boden bearbeiten", r"Bodenbearbeitung|\bPflügen\b|\bGrubbern\b|\bEggen\b"),
    ("rolling", "Walzen", r"\bWalzen\b"),
    ("sowing", "Aussäen", r"\bAussaat\b|\bAnsaat\b|\bEinsaat\b|\beinzusäen\b"),
    ("harvest", "Ernten", r"\bErnte\b|\bErnteverzicht\b|\babernten\b"),
    ("irrigation", "Bewässern", r"Bewässerung|Beregnung"),
    ("drainage", "Entwässern", r"Entwässerung|Drainage"),
    ("silage", "Silage bereiten oder einsetzen", r"\bSilage\b"),
    ("feeding", "Tiere zufüttern", r"Zufütterung|zugefüttert|Grundfutter|Kraftfutter"),
    ("fish_stocking", "Fische besetzen", r"Besatz\s+von\s+(?:Raub)?Fischen|Fischbesatz"),
    ("pond_draining", "Teich ablassen", r"Ablassen\s+des\s+Teiches|Ablassen\s+des\s+Teichs"),
    ("pond_filling", "Teich bespannen", r"Wiederbespannung|Beginn\s+des\s+Einstaus|wieder\s+zu\s+bespannen|permanente\s+Bespannung"),
    ("fish_harvest", "Abfischen", r"\bAbfischen\b|\bAbfischung\b"),
    ("deadwood_removal", "Totholz beseitigen", r"Beseitigung\s+von\s+(?:stehenden\s+)?Totholz|Beseitigung\s+von\s+stehende[nm]\s+Totholz"),
    ("tree_cutting", "Bäume pflegen", r"Baumpflege|Pflege\s+der\s+Bäume|Pflegeschnitt"),
    ("reporting", "Erfüllung oder Termin melden", r"Meldepflicht|schriftlich.{0,25}zu\s+melden|\bzu\s+melden\b|\banzuzeigen\b"),
    ("documentation", "Nachweise dokumentieren", r"zu\s+dokumentieren|Aufzeichnungen\s+zu\s+führen|Schlagkartei|georeferenziertes\s+Foto"),
    ("payment_application", "Zahlungsantrag stellen", r"Zahlungsantrag"),
    ("application", "Förderantrag stellen", r"Grund(?:antrag|antragstellung)|\bBeantragung\b|\bzu\s+beantragen\b"),
    ("organic_management", "Ökologisch bewirtschaften", r"ökologisch\s+bewirtschaftet|ökologische\s+Bewirtschaftung"),
    ("livestock_keeping", "Tiere halten", r"(?:Schafe|ziegen|Rinder|Tiere).{0,70}gehalten\s+werden|Viehbesatz.{0,50}einzuhalten"),
    ("management_rest", "Bewirtschaftungsruhe einhalten", r"Bewirtschaftungsruhe"),
    ("grassland_conversion", "Grünland umwandeln oder umbrechen", r"Grünlandumbruch|Umwandlung\s+von\s+Dauergrünland|Pflegeumbruch"),
]
ACTIONS = [(key, label, re.compile(pattern, re.I)) for key, label, pattern in ACTION_DEFS]


def number(raw):
    low = raw.lower().strip()
    if low in WORDS:
        return WORDS[low]
    raw = raw.replace("\u202f", "").replace(" ", "")
    if "," in raw:
        raw = raw.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"\d{1,3}(?:\.\d{3})+", raw):
        raw = raw.replace(".", "")
    value = float(raw)
    return int(value) if value.is_integer() else value


def short_id(prefix, payload):
    return prefix + hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16]


def clauses(text):
    masked = list(text)
    patterns = [r"\d+\.(?=\s*\d)", r"\d+\.(?=\s*(?:Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember))",
                r"\b(?:z\s*\.\s*B|d\s*\.\s*h|s\s*\.\s*o|i\s*\.\s*d\s*\.\s*R)\.",
                r"\b(?:mind|max|bzw|ca|ggf|Abs|Art|Nr|vgl|einschl|inkl|gem|ldw|o|g|s|u|a|d)\.",
                r"\d{1,2}\.\d{1,2}\."]
    for pattern in patterns:
        for match in re.finditer(pattern, text, re.I):
            for pos in range(*match.span()):
                if masked[pos] == ".":
                    masked[pos] = "·"
    start = 0
    for match in re.finditer(r"[;!?]|\.(?=\s|$)", "".join(masked)):
        end = match.end()
        if text[start:end].strip():
            yield (start, end, text[start:end])
        start = end
    if text[start:].strip():
        yield (start, len(text), text[start:])


def clause_at(text, position):
    for a, b, part in clauses(text):
        if a <= position < b:
            return a, b, part
    return 0, len(text), text


def clean_label(value, fallback):
    if (not value or len(value) > 105 or re.search(r"[.!?] [A-ZÄÖÜ]", value)
            or re.search(r"\b(?:muss|müssen|darf|dürfen|ist|sind|wird|werden|hat)\b", value, re.I)):
        return fallback
    return value.strip().rstrip(".")


def normalized_term(value):
    value = unicodedata.normalize("NFKD", str(value).lower()).replace("ß", "ss")
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in value if not unicodedata.combining(c))).strip()


def value_key(value):
    """Python numeric equality intentionally treats 3 and 3.0 identically."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return ("number", float(value))
    return (type(value).__name__, json.dumps(value, ensure_ascii=False, sort_keys=True))


def numeric_key(item):
    return (item.get("dimension", item.get("kind")), item.get("operator"),
            value_key(item.get("value")), value_key(item.get("max_value")), item.get("unit"))


def compatible_details(left, right):
    """Missing metadata may be refined; conflicting metadata may not merge."""
    if isinstance(left, dict) and isinstance(right, dict):
        return all(compatible_details(left[key], right[key]) for key in left.keys() & right.keys())
    if isinstance(left, list) and isinstance(right, list):
        return set(map(str, left)) == set(map(str, right))
    return left == right


def concept_family(fact):
    label = normalized_term(fact.get("subject", {}).get("label", ""))
    aliases = {
        "besatzdichte": "stocking_density",
        "viehbesatz": "stocking_density",
        "maximaler viehbesatz je ha hff": "stocking_density_hff",
        "mindestbesatz raufutterfresser je ha hff": "stocking_density_hff",
        "hohenlage uber nn": "elevation",
        "streifenbreite": "width", "breite": "width", "lange breite": "length_width",
        "flachengrosse": "area", "forderfahige flache": "eligible_area",
        "bewirtschaftungseinheit": "management_unit_area",
        "massnahmenflache": "measure_area", "mindestgrosse massnahmenflache": "measure_area",
        "mindestgrosse einer massnahmenflache": "measure_area",
        "flachen oder bestandsanteil": "generic_share",
        "getreideanteil an der ackerflache": "cereal_share", "getreideanteil": "cereal_share",
        "anteil einer hauptfruchtart an der ackerflache": "main_crop_share", "anteil einer hauptfruchtart": "main_crop_share",
        "hauptfruchtarten": "crop_species_count",
        "verpflichtungszeitraum": "commitment_period",
        "reihenabstand": "row_spacing", "stammhohe": "trunk_height", "stammumfang": "trunk_circumference",
        "kronendurchmesser": "crown_diameter",
        "schnittzeitpunkt": "mowing_date", "erster schnittzeitpunkt": "first_mowing_date",
        "aussaat": "sowing_date", "einsaat": "sowing_date",
        "bewirtschaftungsruhe": "management_rest",
        "unterschreitung des flachenumfangs": "area_shortfall_share",
    }
    return aliases.get(label, label)


def same_numeric_meaning(prior, pattern, text):
    if numeric_key(prior) != numeric_key(pattern):
        return False
    if prior.get("kind") != pattern.get("kind") or prior.get("modality") != pattern.get("modality"):
        return False
    if prior.get("predicate_role") != pattern.get("predicate_role"):
        return False
    a = prior["evidence"]["source_span"]
    b = pattern["evidence"]["source_span"]
    if not (a["start"] <= b["start"] < b["end"] <= a["end"]):
        return False
    for key in ("scope", "temporal", "applies_to", "aggregation", "animal_types", "animal_labels", "logic_group"):
        if key in prior and key in pattern and not compatible_details(prior[key], pattern[key]):
            return False
    old_concept, new_concept = concept_family(prior), concept_family(pattern)
    if old_concept != new_concept:
        # Only these explicitly generic terms may be refined. Different
        # concrete subjects such as a reporting date versus a mowing date stay
        # separate even when their date is identical.
        if old_concept == "generic_share":
            if pattern.get("dimension") != "percentage":
                return False
        elif old_concept == "stocking_density" and new_concept == "stocking_density_hff":
            pass
        elif old_concept == "length_width" and new_concept == "width":
            pass
        else:
            return False
    # An old clause-wide source with two equal values could refer to either
    # role. Only merge when that exact numeric/date occurrence is unique.
    segment = text[a["start"]:a["end"]]
    if prior.get("kind") == "date":
        occurrences = sum(date_value(m) == prior.get("value") for m in DATE_RE.finditer(segment))
    else:
        occurrences = 0
        for m in QUANTITY_RE.finditer(segment):
            if m.group("n")[-1].isalpha() and m.end("n") == m.start("unit"):
                continue
            try:
                _, unit = unit_type(m.group("unit"))
                if number(m.group("n")) == prior.get("value") and unit == prior.get("unit"):
                    occurrences += 1
            except ValueError:
                pass
    return occurrences == 1


def unit_type(raw):
    unit = re.sub(r"\s+", "", raw.lower())
    if unit.startswith(("rgv", "gv")):
        if re.search(r"/ha|jehektar|proha", unit):
            return "stocking_density", "rgv/ha" if unit.startswith("rgv") else "gv/ha"
        return "animal_equivalent", "rgv" if unit.startswith("rgv") else "gv"
    if unit in ("ha", "hektar", "m²", "m2", "quadratmeter", "ar"):
        return "area", {"hektar": "ha", "m²": "m2", "quadratmeter": "m2"}.get(unit, unit)
    if unit in ("%", "prozent", "prozentpunkte"):
        return "percentage", "percent"
    if unit in ("m", "cm", "mm"):
        return "length", unit
    if re.search(r"jahr", unit):
        return "duration", "year"
    if unit.startswith("monat"):
        return "duration", "month"
    if unit.startswith("woche"):
        return "duration", "week"
    if unit.startswith("tag"):
        return "duration", "day"
    if re.search(r"bäum", unit):
        return "count", "tree/ha" if re.search(r"/ha|jeha|proha", unit) else "tree"
    if re.search(r"fruchtart|kulturart|kennart", unit):
        return "count", "count"
    return "animal_count", "head/ha" if "/ha" in unit or "jeha" in unit else "head"


def comparison(before, after, fallback="eq"):
    prefix = before[-120:]
    matches = list(COMPARISON_RE.finditer(prefix))
    if matches:
        nearest = matches[-1]
        # A comparison applies to its immediately following value, not to a
        # later number in the same long sentence (e.g. >5 crops, then 5 groups).
        bridge = prefix[nearest.end():]
        if re.search(r"\d|\b(?:zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn)\b", bridge, re.I):
            matches = []
        else:
            word = nearest.group().lower()
    if matches:
        if word.startswith(("nicht mehr", "nicht höher", "nicht größer", "nicht länger", "max", "höchst", "obergrenze", "bis")):
            return "lte"
        if word.startswith(("nicht weniger", "nicht kleiner", "mind", "ab")):
            return "gte"
        if word.startswith(("über", "mehr", "größer")):
            return "gt"
        if word.startswith(("unter", "weniger", "kleiner")):
            return "lt"
    if re.search(r"nicht\s+überschr(?:eit|itt)|nicht\s+überst(?:eig|ieg)|begrenzt|beschränkt|eingeschränkt|höchstens|(?:oder|und)\s+weniger", after[:70], re.I):
        return "lte"
    if re.search(r"nicht\s+unterschr(?:eit|itt)|mindestens|(?:oder|und)\s+mehr", after[:70], re.I):
        return "gte"
    return fallback


def species(text):
    types, labels = [], []
    for pattern, typ, label in [
        (r"Mutterschaf", "sheep", "Mutterschaf"),
        (r"Mutterzieg|Mutterschafe?\s*/\s*-?zieg", "goat", "Mutterziege"),
        (r"Schaf|schaf", "sheep", "Schaf"), (r"Zieg|zieg", "goat", "Ziege"),
        (r"Rinder|Rindvieh|Kälber|Kühe", "cattle", "Rind"),
        (r"Pferd", "horse", "Pferd"), (r"Wasserbüffel", "water_buffalo", "Wasserbüffel"),
        (r"Karpfen", "carp", "Karpfen"), (r"Schleie", "tench", "Schleie"),
        (r"\bFisch", "fish", "Fisch"), (r"Schwein", "pig", "Schwein"),
    ]:
        if re.search(pattern, text):
            if typ not in types:
                types.append(typ)
            if label not in labels:
                labels.append(label)
    return types, labels


def relevant_subject(dimension, unit, text, pos, rawunit=""):
    groups = {
        "length": [("trunk_height", "Stammhöhe", r"Stammhöhe"), ("trunk_circumference", "Stammumfang", r"Stammumfang"),
                   ("crown_diameter", "Kronendurchmesser", r"Kronendurchmesser"), ("row_spacing", "Reihenabstand", r"Reihenabstand"),
                   ("elevation", "Höhenlage über NN", r"Höhenlage|ü\.\s*NN"), ("width", "Streifenbreite", r"Streifenbreite|breite[nr]?\s+(?:Grün|Blüh|Schon)?streifen"),
                   ("cultivation_depth", "Bearbeitungstiefe", r"tief|Tiefe|Grubbern|Pflügen"), ("distance", "Abstand", r"\bAbstand\b"),
                   ("width", "Breite", r"\bBreite\b|\bbreit"), ("height", "Höhe", r"\bHöhe\b")],
        "area": [("management_unit_area", "Bewirtschaftungseinheit", r"Bewirtschaftungseinheit"), ("measure_area", "Maßnahmenfläche", r"Maßnahmenfläche"),
                 ("plot_area", "Feldstückgröße", r"Feldstück|Schlaggröße|Mindestschlaggröße"), ("farm_area", "Betriebsfläche", r"Betriebsgröße|selbst\s+bewirtschaft|Hofstelle"),
                 ("eligible_area", "Förderfähige Fläche", r"förderfähig\w*\s+Fläche|Förderfläche|förderfähiger\s+Fläche"),
                 ("pond_area", "Teichfläche", r"Teichfläche")],
        "percentage": [("unmown_area_share", "Ungemähter Flächenanteil", r"nicht\s+gemäht|ungemäht"),
                       ("grass_strip_share", "Altgrasanteil", r"Altgras"), ("cereal_share", "Getreideanteil", r"Getreideanteil|Getreide"),
                       ("legume_share", "Leguminosenanteil", r"Leguminosen"), ("main_crop_share", "Anteil einer Hauptfruchtart", r"Hauptfruchtart"),
                       ("fodder_area_share", "Hauptfutterflächenanteil", r"Hauptfutterfläche|HFF"), ("reed_share", "Röhrichtanteil", r"Röhricht"),
                       ("siltation_share", "Verlandungsanteil", r"Verlandung"), ("canopy_cover", "Beschirmungsgrad", r"Beschirmungsgrad|Beschirmung"),
                       ("slope", "Hangneigung", r"Steigung|Hangneigung|Neigung"), ("organic_conversion_share", "Umstellungsflächenanteil", r"Umstellungsflächen"),
                       ("unseeded_area_share", "Nicht bestellter Flächenanteil", r"nicht\s+bestellt"), ("area_shortfall_share", "Unterschreitung des Flächenumfangs", r"unterschritten")],
        "duration": [("commitment_period", "Verpflichtungszeitraum", r"Verpflichtungszeitraum|Verpflichtungsjahr|Bewilligungszeitraum"),
                     ("retention_period", "Erhaltungsdauer", r"Zweckbindungsfrist|Erhaltung|zu\s+erhalten|beizubehalten"),
                     ("notification_lead_time", "Vorlauf der Meldung", r"vorher|vor\s+dem|vor\s+Beginn"),
                     ("refilling_delay", "Frist zur Wiederbespannung", r"Einstau|bespann|Ablassen"),
                     ("prior_management_period", "Dauer vorheriger Bewirtschaftung", r"Vorjahren|Vorjahr|vorangegangen")],
    }
    if dimension == "stocking_density":
        return {"id": "stocking_density", "label": "Besatzdichte"}
    if dimension == "animal_equivalent":
        return {"id": "livestock_equivalents", "label": "Großvieheinheiten"}
    if dimension == "animal_count":
        _, labels = species(rawunit)
        return {"id": "animal_count", "label": "/".join(labels[:2]) if labels else "Tierzahl"}
    if dimension == "count":
        if unit.startswith("tree"):
            return {"id": "tree_count", "label": "Baumbestand"}
        if "kennartengruppen" in rawunit.lower():
            return {"id": "indicator_species_groups", "label": "Kennartengruppen"}
        if "kennart" in rawunit.lower():
            return {"id": "indicator_species", "label": "Kennarten"}
        return {"id": "crop_species_count", "label": "Hauptfruchtarten"}
    hits = []
    for key, label, pattern in groups.get(dimension, []):
        for match in re.finditer(pattern, text, re.I):
            distance = min(abs(pos-match.start()), abs(pos-match.end()))
            if match.end() <= pos:
                distance *= .7
            hits.append((distance, key, label))
    if hits:
        _, key, label = min(hits)
        return {"id": key, "label": label}
    return {"id": dimension, "label": {"area": "Flächengröße", "percentage": "Flächen- oder Bestandsanteil", "length": "Längenmaß", "duration": "Dauer"}.get(dimension, dimension)}


def date_subject(clause, pos):
    if re.search(r"Nutzungsverbot|Nutzungsverzicht", clause[:pos], re.I):
        return {"id": "usage_date", "label": "Nutzungszeitpunkt"}
    hits = []
    patterns = [
        ("mowing_date", "Schnittzeitpunkt", r"Schnittzeitpunkt|Schnitt|Mahd|mähen|Mähnutzung"),
        ("management_rest", "Bewirtschaftungsruhe", r"Bewirtschaftungsruhe"),
        ("sowing_date", "Aussaat", r"Aussaat|Einsaat|Ansaat"),
        ("reporting_date", "Meldetermin", r"melden|anzuzeigen|Meldung|einzureichen|Rechnungsbeleg"),
        ("application_date", "Antragsfrist", r"beantragen|Beantragung|Antragstellung|Kontrollvertrag"),
        ("organic_livestock_compliance", "Öko-Vorgaben zur Tierhaltung einhalten", r"Tierhaltung"),
        ("grazing_period", "Beweidungszeitraum", r"Beweidung|Hauptweidezeit|Besatzdichte"),
        ("tillage_date", "Bodenbearbeitung", r"Bodenbearbeitung|Grubbern|Pflügen|Einarbeitung|Mulchen|Bearbeitung"),
        ("pond_filling_date", "Einstau oder Bespannung", r"Einstau|Bespannung"),
        ("cover_retention_date", "Begrünung beibehalten", r"Begrünung|Folgefrucht|beibehalten|beizubehalten"),
        ("commitment_date", "Verpflichtungsbeginn oder -ende", r"Verpflichtungszeitraum|Verpflichtungsbeginn|endet|Ende"),
        ("management_date", "Bewirtschaftungszeitpunkt", r"Bewirtschaftung|Nutzung|Nutzungs|Vegetationsperiode"),
    ]
    for key, label, pattern in patterns:
        for match in re.finditer(pattern, clause, re.I):
            dist = min(abs(pos-match.start()), abs(pos-match.end()))
            if match.end() < pos:
                dist *= .8
            hits.append((dist, key, label))
    if not hits:
        return None
    _, key, label = min(hits)
    return {"id": key, "label": label}


def date_value(match):
    day = int(match.group("day"))
    raw = match.group("month").strip().strip(".")
    year = None
    if raw.lower() in MONTHS:
        month = MONTHS[raw.lower()]
    else:
        nums = re.findall(r"\d+", raw)
        month = int(nums[0])
        if len(nums) > 1:
            year = int(nums[1])
    if not 1 <= day <= 31 or not 1 <= month <= 12:
        return None
    return f"{year:04d}-{month:02d}-{day:02d}" if year else f"{month:02d}-{day:02d}"


class Extractor:
    def __init__(self, requirement):
        self.req = requirement
        self.text = requirement["text"]
        self.facts = []
        self.rules = []
        self.covered = []
        self.skipped = []
        self.status = "partial"
        self.deduplicated_facts = 0

    def evidence(self, start, end):
        start, end = max(0, start), min(len(self.text), end)
        refs = self.req.get("source_refs", [])
        segments = self.req.get("source_segments", [])
        selected = []
        for segment in segments:
            span = segment.get("source_span", segment.get("span", segment))
            if span.get("start", -1) < end and span.get("end", -1) > start:
                selected.extend(segment.get("source_refs", []))
        if selected:
            refs = list(dict.fromkeys(selected))
        return {"source_refs": refs, "source_span": {"start": start, "end": end}, "quote": self.text[start:end]}

    def find_span(self, pattern, flags=re.I):
        match = re.search(pattern, self.text, flags)
        return match.span() if match else (0, len(self.text))

    def add(self, kind, subject, operator, start, end, *, method="pattern", confidence="medium", **values):
        if isinstance(subject, str):
            subject = {"id": subject, "label": subject}
        fact = {"kind": kind, "subject": subject, "operator": operator, **values}
        fact.setdefault("context", subject["label"])
        fact.setdefault("modality", "obligation")
        for existing in self.facts:
            keys = ("kind", "subject", "operator", "value", "max_value", "unit", "modality", "temporal", "applies_to")
            if all(existing.get(k) == fact.get(k) for k in keys):
                return existing
        fact["id"] = short_id("fact-", [self.req["id"], fact])
        fact["evidence"] = self.evidence(start, end)
        fact["extraction"] = {"method": method, "confidence": confidence}
        self.facts.append(fact)
        self.covered.append((start, end))
        return fact

    def rule(self, kind, start, end, **values):
        rule = {"kind": kind, **values}
        rule["id"] = short_id("rule-", [self.req["id"], rule])
        rule["evidence"] = self.evidence(start, end)
        if not any(r["id"] == rule["id"] for r in self.rules):
            self.rules.append(rule)
        return rule

    def curated_ea(self):
        """The multi-paragraph EA rule is explicitly decomposed, never guessed."""
        if not ("Erschwernisausgleich" in self.text and "Meldepflicht entfällt bei F26" in self.text
                and re.search(r"mind\.\s*2\s+der\s+5\s+Verpflichtungsjahre", self.text)):
            return False
        self.status = "curated"
        common = {"method": "curated_source_rule", "confidence": "high", "applies_to": {"measure_codes": ["F22", "F23", "F24", "F25", "F26"]}}
        habitat_facts = []
        for code, label, pattern in [
            ("C", "Nass- und Feuchtwiesen", r"Nass-\s+und\s+Feuchtwiesen\s*\(Wiesenlebensraum\s+C\)"),
            ("E", "Streuwiesen", r"Streuwiesen\s*\(Wiesenlebensraum\s+E\)"),
            ("D", "Magerrasen und Heiden", r"Magerrasen\s+und\s+Heiden\s*\(Wiesenlebensraum\s+D\)"),
        ]:
            habitat_facts.append(self.add("category", {"id": "meadow_habitat", "label": "Wiesenlebensraum"}, "eq", *self.find_span(pattern),
                                          value=code, value_label=label, modality="condition", **common))
        protection = self.add("category", {"id": "protected_biotope", "label": "Gesetzlich geschützter Biotop"}, "eq",
                              *self.find_span(r"die\s+nach\s+§\s*30.*?geschützt\s+sind"), value=True, modality="condition",
                              legal_basis=[{"law": "BNatSchG", "section": 30, "paragraph": 2}, {"law": "BayNatSchG", "article": 23, "paragraph": 1}],
                              legal_basis_logic="any", **common)
        self.add("category", {"id": "support_type", "label": "Zuwendungsart"}, "eq", *self.find_span(r"erfolgt\s+eine\s+Zuwendung.*?\(F22\s*[–-]\s*F26\)"),
                 value="EA", value_label="Erschwernisausgleich", modality="definition", **common)
        self.rule("require", 0, self.find_span(r"Dabei\s+sind")[0],
                  body={"op": "all", "args": [{"op": "any", "args": [ref(f) for f in habitat_facts]}, ref(protection)]})
        period = {"value": 5, "unit": "year"}
        mowing_span = self.find_span(r"Dabei\s+sind\s+die\s+Mahd.*?durchzuführen")
        mow = self.add("action", {"id": "mowing", "label": "Vollständig mähen"}, "required", *mowing_span,
                       temporal={"recurrence": "annual", "period": period}, scope={"area": "entire_enrolled_plot", "excluded_area_type": "old_grass_strips_or_patches"}, **common)
        removal = self.add("action", {"id": "biomass_removal", "label": "Mähgut abfahren"}, "required", *mowing_span,
                           temporal={"recurrence": "annual", "period": period}, **common)
        date = self.add("date", {"id": "mowing_removal_deadline", "label": "Frist für Mahd und Mähgutabfuhr"}, "lte", *mowing_span,
                        value="03-14", unit="date", temporal={"year_offset": 1, "recurrence": "annual", "related_action_ids": [mow["id"], removal["id"]]}, **common)
        report_span = self.find_span(r"bis\s+dahin\s*\(14\.03\.\).*?\(Meldepflicht\s+entfällt\s+bei\s+F26\)")
        report = self.add("action", {"id": "reporting", "label": "Mahd und Abfuhr melden"}, "required", *report_span,
                          recipient={"id": "AELF", "label": "Amt für Ernährung, Landwirtschaft und Forsten"},
                          communication={"form": "written"}, **common)
        report_date = self.add("date", {"id": "reporting_deadline", "label": "Meldetermin an das AELF"}, "lte", *report_span,
                               value="03-14", unit="date", temporal={"year_offset": 1, "recurrence": "annual", "related_action_ids": [report["id"]]}, **common)
        f26 = self.add("category", {"id": "measure_code", "label": "Maßnahmecode"}, "eq", *self.find_span(r"Meldepflicht\s+entfällt\s+bei\s+F26"),
                       value="F26", modality="condition", method="curated_source_rule", confidence="high")
        self.rule("unless", *report_span, body=all_of(report, report_date), exception=ref(f26))
        request_span = self.find_span(r"Auf\s+Antrag\s+kann\s+der\s+Mahderfüllungstermin.*?verschoben\s+werden")
        request = self.add("action", {"id": "deadline_extension_request", "label": "Terminverschiebung beantragen"}, "required", *request_span,
                           modality="condition", **common)
        approval = self.add("action", {"id": "deadline_extension", "label": "Mahderfüllungstermin nach hinten verschieben"}, "permitted", *request_span,
                            modality="permission", actor={"id": "uNB", "label": "Untere Naturschutzbehörde"},
                            affects_fact_ids=[date["id"]], **common)
        self.rule("if", *request_span, condition=ref(request), then=ref(approval))
        exception_span = self.find_span(r"Eine\s+Ausnahme\s+von\s+der\s+jährlichen.*?möglich")
        exceptions = self.add("frequency", {"id": "mowing_exception_years", "label": "Jahre mit Ausnahme von der jährlichen vollständigen Mahd"}, "lte", *exception_span,
                              value=3, unit="year", modality="permission", temporal={"period": period, "related_action_ids": [mow["id"]]}, **common)
        exception_year = self.add("category", {"id": "mowing_exception_year", "label": "Jahr mit zulässiger Ausnahme von der vollständigen Mahd"}, "eq", *exception_span,
                                  value=True, modality="condition", temporal={"period_reference": "affected_commitment_year"}, **common)
        min_span = self.find_span(r"Die\s+Mahd\s+muss\s+vollständig.*?in\s+mind\.\s*2\s+der\s+5\s+Verpflichtungsjahre\s+erfolgen")
        minimum = self.add("frequency", {"id": "complete_mowing_years", "label": "Jahre mit vollständiger Mahd"}, "gte", *min_span,
                           value=2, unit="year", temporal={"period": period, "related_action_ids": [mow["id"]]},
                           scope={"area": "entire_enrolled_plot", "excluded_area_type": "old_grass_strips_or_patches"}, **common)
        # The exception qualifies the whole annual performance rule. An
        # additional unconditional requirement here would cancel the exception.
        self.rule("unless", *self.find_span(r"Dabei\s+sind.*?Verpflichtungszeitraums\s+möglich"),
                  body=all_of(mow, removal, date), exception=ref(exception_year), status="partial",
                  evaluation="requires_context", unresolved_context=["authority_rescheduled_deadline"])
        self.rule("require", *exception_span, body=ref(exceptions))
        self.rule("require", *min_span, body=ref(minimum))
        payment_span = self.find_span(r"Für\s+nicht\s+gemähte.*?nicht\s+ausgezahlt")
        share = self.add("quantity", {"id": "unmown_area_share", "label": "Ungemähter Förderflächenanteil am Feldstück"}, "gt", *payment_span,
                         dimension="percentage", value=20, unit="percent", modality="condition",
                         scope={"numerator": "unmown_enrolled_area", "denominator": "entire_plot_area"}, **common)
        payment = self.add("action", {"id": "payment", "label": "Zuwendung auszahlen"}, "prohibited", *payment_span,
                           modality="consequence", temporal={"year_offset": 0, "period_reference": "affected_commitment_year"},
                           scope={"area": "unmown_enrolled_area"}, **common)
        self.rule("if", *payment_span, condition=ref(share), then=ref(payment))
        eligible = self.add("action", {"id": "payment_eligibility", "label": "Zuwendung ist möglich"}, "permitted", *self.find_span(r"nur\s+dann\s+ist\s+eine\s+Zuwendung\s+möglich"), modality="consequence", **common)
        self.rule("if", *self.find_span(r"Dabei\s+sind.*?da\s+hier"),
                  condition=ref(eligible), then={"op": "all", "args": [
                      {"op": "any", "args": [ref(exception_year), all_of(mow, removal, date)]},
                      {"op": "any", "args": [ref(f26), all_of(report, report_date)]}]},
                  implication="necessary_condition", status="partial", evaluation="requires_context",
                  unresolved_context=["authority_rescheduled_deadline", "payment_in_permitted_exception_year"])
        # The applicability and the referenced Altgras definition remain explicit
        # residuals; curated means this rule was deliberately decomposed, not a
        # claim of complete legal interpretation.
        altgrass_span = self.find_span(r"Ausnahme:\s*Altgrasstreifen/-flächen,\s*s\.\s*o\.")
        self.skipped.append({"start": altgrass_span[0], "end": altgrass_span[1], "reason": "Die Altgras-Ausnahme ist typisiert; ihre zuvor genannten Detailbedingungen bleiben ein Quellenverweis."})
        self.skipped.append({"start": request_span[0], "end": request_span[1], "reason": "Eine von der uNB verschobene Frist ist hier nicht beziffert; die notwendige Zahlungsbedingung ist deshalb als partiell gekennzeichnet."})
        return True

    def curated_nw_stocking(self):
        if not ("mindestens 0,60" in self.text and "höchstens 1,40" in self.text and "50 Tagen" in self.text and "Gesamtbetrieb" in self.text):
            return False
        self.status = "curated"
        common = {"method": "curated_source_rule", "confidence": "high", "scope": {"holding": "entire_farm", "area_basis": "permanent_grassland"}}
        annual = self.add("quantity", {"id": "annual_stocking_density", "label": "Jährlich durchschnittlicher Viehbesatz"}, "between", *self.find_span(r"Im\s+Gesamtbetrieb.*?einzuhalten"),
                          dimension="stocking_density", value=.6, max_value=1.4, unit="rgv/ha", aggregation="Jahresdurchschnitt", temporal={"recurrence": "annual"}, **common)
        daily = self.add("quantity", {"id": "stocking_density_shortfall", "label": "Unterschreitung des täglichen Mindestviehbesatzes"}, "lt", *self.find_span(r"der\s+Viehbesatz\s+von\s+mindestens.*?unterschritten\s+werden"),
                         dimension="stocking_density", value=.6, unit="rgv/ha", modality="condition", **common)
        days = self.add("duration", {"id": "stocking_shortfall_days", "label": "Tage mit Unterschreitung des Mindestviehbesatzes"}, "lte", *self.find_span(r"nicht\s+mehr\s+als\s+50\s+Tagen.*?unterschritten\s+werden"),
                        dimension="duration", value=50, unit="day", temporal={"period": {"value": 1, "unit": "year"}, "period_reference": "commitment_year"}, **common)
        self.rule("require", 0, len(self.text), body=ref(annual))
        self.rule("if", *self.find_span(r"der\s+Viehbesatz\s+von\s+mindestens.*?unterschritten\s+werden"), condition=ref(daily), then=ref(days))
        return True

    def import_legacy(self):
        for old in self.req.get("constraints", []):
            if old.get("origin") == ORIGIN:
                continue
            dimension = old.get("dimension", "quantity")
            unit = old.get("unit")
            subject = relevant_subject(dimension, unit, self.text, len(self.text)//2)
            # Preserve specific prior context as short terminology, not as prose.
            subject["label"] = clean_label(old.get("subject"), subject["label"])
            subject["id"] = re.sub(r"[^a-z0-9]+", "_", subject["label"].lower()).strip("_") or subject["id"]
            value = old.get("value")
            candidates = []
            if dimension == "date":
                candidates = [m.span() for m in DATE_RE.finditer(self.text) if date_value(m) == value]
            elif isinstance(value, (int, float)):
                for m in re.finditer(NUM, self.text, re.I):
                    try:
                        if number(m.group()) == value:
                            candidates.append(m.span())
                    except ValueError:
                        pass
            span = candidates[0] if candidates else (0, len(self.text))
            a, b, part = clause_at(self.text, span[0])
            # A prior facet is not evidence of unconditional applicability.
            modality = "obligation"
            if re.match(r"\s*(?:\[[^]]+\]\s*)?(?:Bei|Sofern|Falls|Wenn|Nur\s+wenn)\b", part, re.I):
                verb = re.search(r"\b(?:muss|müssen|darf|dürfen|kann|können|ist|sind)\b", part, re.I)
                if not verb or span[0]-a < verb.start():
                    modality = "condition"
            vals = {k: copy.deepcopy(v) for k, v in old.items() if k in ("value", "max_value", "unit", "animal_types", "animal_labels", "aggregation", "logic_group")}
            vals["dimension"] = dimension
            vals["context"] = clean_label(old.get("context"), subject["label"])
            vals["modality"] = modality
            kind = dimension if dimension in ("date", "duration", "frequency") else "quantity"
            fact = self.add(kind, subject, old["operator"], a, b, method="prior_extraction", confidence="prior", **vals)
            old["fact_id"] = fact["id"]

    def quantities(self):
        if re.search(r"Prämienkürzung|Kürzungsfaktor|Mindestförderbetrag,\s*Kürzung", self.text, re.I):
            self.skipped.append({"start": 0, "end": len(self.text), "reason": "Prämienstaffel; die Flächenschwellen sind keine allgemeine Bewirtschaftungsauflage."})
            return
        for a, b, part in clauses(self.text):
            # Rates, sanctions, equivalence tables and worked examples are not
            # minimum stocking/area requirements. They remain visible residuals.
            if re.search(r"Umrechnungsschlüssel|Umrechnungsfaktoren|Sanktionsregelungen|Höhe\s+der\s+(?:Förderung|Zuwendung)|(?:Förderung|Fördersatz|Zuwendung)\s+beträgt|Prämienkürzung|Kürzungsfaktor", part, re.I):
                self.skipped.append({"start": a, "end": b, "reason": "Prämien-, Sanktions- oder Umrechnungsregel; keine pauschale Bewirtschaftungsbedingung."})
                continue
            ranges = list(RANGE_RE.finditer(part))
            matches = [(m, True) for m in ranges]
            matches += [(m, False) for m in QUANTITY_RE.finditer(part) if not any(m.start() < r.end() and m.end() > r.start() for r in ranges)]
            for match, is_range in sorted(matches, key=lambda item: item[0].start()):
                before, after = part[:match.start()], part[match.end():]
                if re.search(r"[/€]\s*$|EUR\s*$|Art\.\s*$|§\s*$|Nr\.\s*$|Abs\.\s*$", before, re.I):
                    continue
                # Do not parse counts in explanatory examples or dates as units.
                if re.search(r"(?:zum\s+Beispiel|Beispiel:)\s*.{0,45}$", before, re.I):
                    continue
                rawunit = match.group("unit")
                # In 'einem' the final m is never the unit metre. Written-out
                # numerals require an actual separator before the unit.
                if match.group("n")[-1].isalpha() and match.end("n") == match.start("unit"):
                    continue
                dimension, unit = unit_type(rawunit)
                try:
                    value = number(match.group("n"))
                    maximum = number(match.group("max")) if is_range else None
                except ValueError:
                    continue
                # Unqualified numbers need a meaningful unit or a clear norm.
                op = "between" if is_range else comparison(before, after)
                subject = relevant_subject(dimension, unit, part, match.start(), rawunit)
                if dimension == "duration" and subject["id"] == "commitment_period" and re.search(r"\b(?:der|des)\s*$", before, re.I):
                    op = "eq"
                if op == "eq" and re.search(r"\bbei\s+biotopkartierten\s+Bäumen", after[:65], re.I):
                    self.skipped.append({"start": a+match.start(), "end": a+match.end(), "reason": "Abweichender Grenzwert für biotopkartierte Bäume; Vergleichsoperator ist im Quelltext nur geerbt."})
                    continue
                if dimension == "animal_equivalent" and "Besatz" in part:
                    # A value in GVE without an explicit denominator cannot be
                    # silently upgraded to GVE per hectare.
                    pass
                if unit == "m" and re.match(r"\s*Höhe\b", after, re.I):
                    modality = "definition"
                    subject = {"id": "measurement_height", "label": "Messhöhe des Stammumfangs"}
                else:
                    modality = "obligation"
                if re.match(r"\s*(?:\[[^]]+\]\s*)?(?:Bei|Sofern|Falls|Wenn|Nur\s+wenn)\b", part, re.I):
                    # Only the part before the finite obligation verb is a
                    # condition; later thresholds remain consequences.
                    verb = re.search(r"\b(?:muss|müssen|darf|dürfen|kann|können|ist|sind)\b", part, re.I)
                    if not verb or match.start() < verb.start():
                        modality = "condition"
                if re.search(r"nicht\s+förderfähig|ausgeschlossen", after[:100], re.I):
                    modality = "condition"
                vals = {"dimension": dimension, "value": value, "unit": unit, "modality": modality}
                if maximum is not None:
                    vals["max_value"] = maximum
                typ, labels = species(rawunit if dimension == "animal_count" else part)
                if dimension == "animal_count" and typ:
                    vals.update(animal_types=typ, animal_labels=labels)
                    if "sheep" in typ and "goat" in typ:
                        vals["aggregation"] = "Summe Schafe und Ziegen"
                        vals["logic_group"] = "combined_sheep_goat_count"
                temporal = {}
                if re.search(r"Jahresdurchschnitt|Durchschnittsbestand|jährlich\s+durchschnittlich|Durchschnitt\s+eines\s+jeden\s+Kalenderjahres", part, re.I):
                    vals["aggregation"] = "Jahresdurchschnitt"
                    temporal["recurrence"] = "annual"
                elif re.search(r"jährlich|jedem\s+Kalenderjahr|jedes\s+Jahr", part, re.I):
                    temporal["recurrence"] = "annual"
                if dimension == "duration":
                    if re.search(r"vorher|vor\s+(?:dem|Beginn)", after[:45], re.I):
                        temporal["relative_to"] = "following_action"
                        temporal["direction"] = "before"
                    elif re.search(r"nach\s+(?:dem|der)", after[:45], re.I):
                        temporal["relative_to"] = "preceding_action"
                        temporal["direction"] = "after"
                if temporal:
                    vals["temporal"] = temporal
                scope = {}
                if re.search(r"je\s+Betrieb|pro\s+Betrieb|je\s+Unternehmen", after[:65], re.I):
                    scope["holding"] = "entire_farm"
                if dimension == "stocking_density":
                    if re.search(r"HFF|Hauptfutterfläche", after[:70], re.I):
                        scope["area_basis"] = "main_fodder_area"
                    elif re.search(r"Dauergrünland", after[:60], re.I):
                        scope["area_basis"] = "permanent_grassland"
                    elif re.search(r"\bLF\b", after[:25]):
                        scope["area_basis"] = "agricultural_area"
                if scope:
                    vals["scope"] = scope
                kind = "duration" if dimension == "duration" else "quantity"
                self.add(kind, subject, op, a+match.start(), a+match.end(), **vals)

    def dates(self):
        for a, b, part in clauses(self.text):
            if re.search(r"ABl\.|Leitlinien\s+für\s+staatliche|Beschluss\s+der\s+Kommission", part, re.I):
                continue
            matches = [(m, date_value(m)) for m in DATE_RE.finditer(part)]
            matches = [(m, val) for m, val in matches if val]
            used = set()
            for idx, (match, value) in enumerate(matches):
                if idx in used:
                    continue
                subject = date_subject(part, match.start())
                if not subject:
                    continue
                before, after = part[:match.start()], part[match.end():]
                # Do not turn cited acts or digitisation cutoffs into yearly
                # mowing dates merely because that word occurs elsewhere.
                if len(value) == 10 and re.search(r"(?:vom|vom\s+)\s*$", before[-12:], re.I) and re.search(r"Verordnung|Richtlinie|Gesetz|Bekanntmachung", before, re.I):
                    continue
                temporal = {}
                if len(value) == 5:
                    temporal["recurrence"] = "annual"
                if re.search(r"Folgejahr", after[:65], re.I):
                    temporal["year_offset"] = 1
                elif re.search(r"Vorjahr", after[:50], re.I):
                    temporal["year_offset"] = -1
                op = None
                maximum = None
                end = match.end()
                if idx+1 < len(matches):
                    second, val2 = matches[idx+1]
                    connector = part[match.end():second.start()]
                    if re.fullmatch(r"\s*(?:bis(?:\s+(?:zum|einschließlich|einschl\.))?|[–−-]|und\s+dem)\s*", connector, re.I):
                        if not re.search(r"(?:vor\s+dem|nach\s+dem)\s*$", before[-25:], re.I):
                            op, maximum, end = "between", val2, second.end()
                            used.add(idx+1)
                            if len(value) == len(val2) == 5 and value > val2:
                                temporal["wraps_year"] = True
                if op is None:
                    if re.search(r"(?:spätestens(?:\s+am|\s+ab)?|bis(?:\s+spätestens)?(?:\s+zum|\s+einschließlich|\s+einschl\.)?)\s*$", before[-70:], re.I):
                        op = "lte"
                    elif re.search(r"(?:frühestens\s+nach(?:\s+dem)?|nach\s+dem)\s*$", before[-65:], re.I):
                        op = "gt"
                    elif re.search(r"(?:ab(?:\s+dem)?|frühestens(?:\s+ab)?(?:\s+dem)?)\s*$", before[-65:], re.I):
                        op = "gte"
                    elif re.search(r"vor(?:\s+dem)?\s*$", before[-30:], re.I):
                        op = "lt"
                    elif re.search(r"am\s*$", before[-20:], re.I):
                        op = "eq"
                    elif re.search(r"Schnittzeitpunkttermine", part[:match.start()], re.I):
                        op = "eq"
                    elif re.search(r"Schnittzeitpunkt|Schnitttermin|Einstau\s+spätestens", before[-70:], re.I):
                        op = "eq" if "Schnitt" in before[-70:] else "lte"
                    else:
                        continue
                vals = {"dimension": "date", "value": value, "unit": "date"}
                if maximum:
                    vals["max_value"] = maximum
                if temporal:
                    vals["temporal"] = temporal
                # Preserve explicit forbidden windows as such; a date facet is
                # an interval mentioned in the requirement, not authorisation.
                prohibited = bool(re.search(r"Nutzungsverbot|Nutzungsverzicht", part[:match.start()], re.I))
                if subject["id"] == "management_rest":
                    # A permission during a rest period is an exception's
                    # temporal context, not a prohibition of that exception.
                    exception_context = re.search(r"(?:möglich|zulässig|erlaubt)", part[match.end():], re.I) and re.search(r"Zustimmung|Problempflanzen", part, re.I)
                    if exception_context:
                        vals["modality"] = "condition"
                        temporal["relation"] = "exception_window"
                    else:
                        vals["modality"] = "prohibition"
                        prohibited = op == "between"
                        if re.search(r"bis\s+zum\s+vereinbarten\s+Schnittzeitpunkt", after, re.I):
                            temporal["end_event"] = "agreed_mowing_date"
                        if re.search(r"nach\s+der\s+Saat", before, re.I):
                            temporal["start_event"] = "sowing"
                if re.search(r"Schnittzeitpunktterminen", part, re.I):
                    vals["modality"] = "condition"
                    code_match = re.match(r"\s*\(([^)]+)\)", after)
                    if code_match:
                        codes = re.findall(r"\b[A-Z]\d{2}\b", code_match.group(1))
                        if codes:
                            vals["applies_to"] = {"measure_codes": codes}
                if prohibited:
                    vals["modality"] = "prohibition"
                    vals["predicate_role"] = "prohibited_window"
                self.add("date", subject, op, a+match.start(), a+end, **vals)

    def frequencies(self):
        for a, b, part in clauses(self.text):
            if re.search(r"Umrechnung|Höhe\s+der\s+(?:Förderung|Zuwendung)|Sanktion|Kürzung", part, re.I):
                continue
            action_hits = [(key, label) for key, label, rx in ACTIONS if rx.search(part)]
            subject = {"id": "annual_management_frequency", "label": "Bewirtschaftungshäufigkeit"}
            if action_hits:
                subject = {"id": action_hits[0][0]+"_frequency", "label": action_hits[0][1]+": Häufigkeit"}
            patterns = [
                (rf"(?P<op>mindestens|mind\.|höchstens|maximal|max\.)?\s*(?P<count>{NUM})\s*(?:mal|Mal)\s*(?:jährlich|pro\s+Jahr|je\s+Jahr)", "events"),
                (r"jährlich\s+(?:(?:mindestens|mind\.)\s+)?(?P<count>einmal|zweimal|dreimal)", "events"),
                (rf"(?:mindestens\s+)?in\s+jedem\s+(?P<count>{NUM}|zweiten|dritten)\.?\s*Jahr", "interval"),
                (rf"(?:mindestens|mind\.)\s*(?P<count>{NUM})\s+(?:der|von)\s+(?P<period>{NUM})\s+Verpflichtungsjahre", "years_in_period"),
            ]
            for pattern, mode in patterns:
                for match in re.finditer(pattern, part, re.I):
                    raw = match.group("count").lower()
                    n = {"einmal": 1, "zweimal": 2, "dreimal": 3, "zweiten": 2, "dritten": 3}.get(raw)
                    if n is None:
                        n = number(raw)
                    value, unit, op = n, "count", "gte"
                    temporal = {"period": {"value": 1, "unit": "year"}}
                    if mode == "interval":
                        value, temporal["period"]["value"] = 1, n
                    elif mode == "years_in_period":
                        unit = "year"
                        temporal["period"]["value"] = number(match.group("period"))
                    if (match.groupdict().get("op") or "").lower().startswith(("max", "höchst")):
                        op = "lte"
                    self.add("frequency", subject, op, a+match.start(), a+match.end(),
                             dimension="frequency", value=value, unit=unit, temporal=temporal)
            if re.search(r"jährlich|jedem\s+Kalenderjahr", part, re.I):
                for fact in self.facts:
                    if fact["evidence"]["source_span"]["start"] >= a and fact["evidence"]["source_span"]["end"] <= b:
                        fact.setdefault("temporal", {}).setdefault("recurrence", "annual")

    def actions(self):
        for a, b, part in clauses(self.text):
            if re.search(r"Umrechnung|Sanktionsregelungen|keine\s+Fördervoraussetzungen|Informationen\s+hierzu|Merkblatt.*veröffentlicht", part, re.I):
                continue
            for key, label, rx in ACTIONS:
                match = rx.search(part)
                if not match:
                    continue
                before, after = part[:match.start()], part[match.end():]
                local = part[max(0, match.start()-95):min(len(part), match.end()+115)]
                op, modality = None, None
                # Require a local negative scope. A distant exception or a
                # different action's negation must not invert this action.
                if (re.search(r"Verzicht\s+auf[^.;]{0,110}$|(?:keine?|ohne|weder)\s+(?:\w+\s+){0,5}$", before, re.I)
                        or re.search(r"verzicht|verbot", match.group(), re.I)
                        or re.search(r"(?:ist|sind|bleibt)\s+(?:generell\s+)?(?:nicht\s+zulässig|unzulässig|verboten)|darf\s+nicht|ist\s+zu\s+verzichten", after[:130], re.I)):
                    op, modality = "prohibited", "prohibition"
                elif re.search(r"(?:ist|sind)\s+(?:grundsätzlich\s+)?(?:zulässig|erlaubt)|kann.{0,55}(?:erfolgen|durchgeführt)|möglich", after[:100], re.I):
                    op, modality = "permitted", "permission"
                elif (re.search(r"\b(?:muss|müssen|erforderlich|verpflichtet|hat)\b", local, re.I)
                      or re.search(r"\b(?:zu\s+mähen|zu\s+beweiden|zu\s+melden|anzuzeigen|zu\s+beantragen|einzureichen|durchzuführen|einzuhalten|sicherzustellen|zu\s+erhalten|abzufahren|zu\s+bespannen)\b", local, re.I)):
                    op, modality = "required", "obligation"
                elif part.strip().lower().startswith(("verzicht", "bewirtschaftungsruhe", "reduzierte ansaat")):
                    if key == "management_rest":
                        op, modality = "required", "obligation"
                if not op:
                    continue
                # Rest periods mentioned as the background to an exception do
                # not become a permission to 'observe rest'.
                if key == "management_rest" and modality == "permission":
                    continue
                vals = {"modality": modality}
                if re.search(r"jährlich|jedem\s+Kalenderjahr", part, re.I):
                    vals["temporal"] = {"recurrence": "annual"}
                if key == "reporting":
                    if re.search(r"AELF", local):
                        vals["recipient"] = {"id": "AELF", "label": "Amt für Ernährung, Landwirtschaft und Forsten"}
                    elif re.search(r"uNB|UNB|untere\w*\s+Naturschutzbehörde", local):
                        vals["recipient"] = {"id": "uNB", "label": "Untere Naturschutzbehörde"}
                    if "schriftlich" in local:
                        vals["communication"] = {"form": "written"}
                if re.search(r"gesamten\s+Betrieb|Gesamtbetrieb", part, re.I):
                    vals["scope"] = {"holding": "entire_farm"}
                types, labels = species(local)
                if key in ("grazing", "livestock_keeping", "feeding", "fish_stocking") and types:
                    vals.update(animal_types=types, animal_labels=labels)
                self.add("action", {"id": key, "label": label}, op, a, b, **vals)

    def conditional_rules(self):
        # Build conditional rules only where both sides have typed atoms and
        # the text supplies an explicit connective. Otherwise leave residuals.
        for a, b, part in clauses(self.text):
            facts = [f for f in self.facts if f["evidence"]["source_span"]["start"] >= a and f["evidence"]["source_span"]["end"] <= b]
            if not facts:
                continue
            conditional = [f for f in facts if f.get("modality") == "condition"]
            consequences = [f for f in facts if f.get("modality") in ("obligation", "consequence", "permission")]
            if conditional and consequences and re.match(r"\s*(?:\[[^]]+\]\s*)?(?:Bei|Wenn|Sofern|Falls|Nur\s+wenn)\b", part, re.I):
                self.rule("if", a, b, condition=all_of(*conditional), then=all_of(*consequences))
            # The explicitly disjunctive common grassland use rule.
            if re.search(r"zu\s+mähen\s+oder\s+zu\s+beweiden", part, re.I):
                alternatives = [f for f in facts if f["kind"] == "action" and f["subject"]["id"] in ("mowing", "grazing")]
                if len(alternatives) == 2:
                    self.rule("require", a, b, body={"op": "any", "args": [ref(f) for f in alternatives]})
            if re.search(r"(?:mit|nach|bedarf.{0,20})\s+(?:vorheriger\s+)?Zustimmung\s+(?:der|des)\s+(?:uNB|UNB|unteren\s+Naturschutzbehörde)", part, re.I):
                permissions = [f for f in facts if f["kind"] == "action" and f["modality"] == "permission"]
                if permissions:
                    approval = self.add("category", {"id": "authority_approval", "label": "Zustimmung der unteren Naturschutzbehörde"}, "eq", a, b,
                                        value=True, modality="condition", actor={"id": "uNB", "label": "Untere Naturschutzbehörde"})
                    self.rule("if", a, b, condition=ref(approval), then=all_of(*permissions))

    def deduplicate(self):
        """Reconcile only demonstrably equivalent prior/pattern numeric facts."""
        replacements = {}
        prior = [f for f in self.facts if f["extraction"]["method"] == "prior_extraction"]
        patterns = [f for f in self.facts if f["extraction"]["method"] == "pattern"]
        for old in prior:
            candidates = [new for new in patterns if same_numeric_meaning(old, new, self.text)]
            if len(candidates) != 1:
                continue
            new = candidates[0]
            replacements[old["id"]] = new["id"]
            new["extraction"]["also_supported_by"] = "prior_extraction"
            # Preserve compatible original metadata when the refined fact did
            # not already provide it; never discard a qualification.
            for key in ("scope", "temporal", "applies_to", "aggregation", "animal_types", "animal_labels", "logic_group"):
                if key not in old:
                    continue
                if key not in new:
                    new[key] = copy.deepcopy(old[key])
                elif isinstance(old[key], dict) and isinstance(new[key], dict):
                    new[key] = {**copy.deepcopy(old[key]), **new[key]}
        if not replacements:
            return
        self.deduplicated_facts = len(replacements)
        self.facts = [f for f in self.facts if f["id"] not in replacements]
        def rewrite(node):
            if isinstance(node, list):
                for item in node:
                    rewrite(item)
            elif isinstance(node, dict):
                for key, value in list(node.items()):
                    if key == "fact_id" and value in replacements:
                        node[key] = replacements[value]
                    elif key in ("fact_ids", "related_action_ids", "affects_fact_ids") and isinstance(value, list):
                        node[key] = list(dict.fromkeys(replacements.get(v, v) for v in value))
                    else:
                        rewrite(value)
                if node.get("op") in ("all", "any"):
                    unique = []
                    seen = set()
                    for arg in node.get("args", []):
                        signature = json.dumps(arg, sort_keys=True, ensure_ascii=False)
                        if signature not in seen:
                            seen.add(signature)
                            unique.append(arg)
                    node["args"] = unique
        rewrite(self.rules)
        rewrite(self.facts)
        rewrite(self.req.get("constraints", []))
        facts_by_id = {f["id"]: f for f in self.facts}
        for facet in self.req.get("constraints", []):
            target = facts_by_id.get(facet.get("fact_id"))
            if not target or target["extraction"].get("also_supported_by") != "prior_extraction":
                continue
            for key in ("modality", "scope", "temporal", "applies_to", "predicate_role"):
                if key in target and key not in facet:
                    facet[key] = copy.deepcopy(target[key])

    def finish(self):
        self.deduplicate()
        # Keep uncovered prose explicit. Coverage is span-based and deliberately
        # not a claim that every word in a recognised clause is formalised.
        residuals = []
        for a, b, part in clauses(self.text):
            covered = any(s < b and e > a for s, e in self.covered)
            markers = re.search(r"Ausnahme|ausgenommen|sofern|soweit|falls|wenn|jedoch|abweichend|nur\s+mit|mit\s+Zustimmung|§|gemäß", part, re.I)
            if not covered:
                residuals.append({"start": a, "end": b, "reason": "Noch nicht in atomare Fakten überführt."})
            elif markers and self.status != "curated":
                residuals.append({"start": a, "end": b, "reason": "Bedingung, Ausnahme oder Verweis ist nur teilweise formalisiert."})
        for skipped in self.skipped:
            if skipped["start"] < skipped["end"]:
                residuals.append(skipped)
        # Stable ordering makes regeneration reviewable and hash-comparable.
        self.facts.sort(key=lambda f: (f["evidence"]["source_span"]["start"], f["kind"], f["id"]))
        self.req["structured"] = {
            "schema_version": VERSION,
            "status": self.status,
            "facts": self.facts,
            "rules": self.rules,
            "residual_spans": residuals,
            "coverage_note": "Atomare Teilrekonstruktion; nicht erfasste Ausnahmen und Verweise bleiben im Quellenbeleg maßgeblich. 'curated' kennzeichnet gezielt modellierte Regeln, keine rechtliche oder menschliche Freigabe.",
        }
        existing = self.req.get("constraints", [])
        linked_facts = {c["fact_id"] for c in existing if c.get("fact_id")}
        rule_by_fact = collections.defaultdict(list)
        def visit(node, ruleid):
            if not isinstance(node, dict):
                return
            if node.get("op") == "fact":
                rule_by_fact[node["fact_id"]].append(ruleid)
            for child in node.get("args", []):
                visit(child, ruleid)
            if "arg" in node:
                visit(node["arg"], ruleid)
        for rule in self.rules:
            for key in ("condition", "then", "body", "exception"):
                visit(rule.get(key), rule["id"])
        for facet in existing:
            if rule_by_fact[facet.get("fact_id")]:
                facet["condition_rule_ids"] = list(dict.fromkeys(rule_by_fact[facet["fact_id"]]))
        for fact in self.facts:
            if fact["kind"] not in ("quantity", "date", "duration", "frequency") or "value" not in fact or not fact.get("unit"):
                continue
            dim = fact.get("dimension", fact["kind"])
            # Facets are deduplicated through reconciled fact identity. Equal
            # values alone must never discard a different reporting deadline,
            # area denominator, variant or conditional role.
            if fact["id"] in linked_facts:
                continue
            facet = {"dimension": dim, "subject": fact["subject"]["label"], "operator": fact["operator"], "value": fact["value"], "unit": fact["unit"],
                     "context": fact["context"], "origin": ORIGIN, "fact_id": fact["id"], "modality": fact["modality"],
                     "source_refs": fact["evidence"]["source_refs"]}
            for k in ("max_value", "animal_types", "animal_labels", "aggregation", "logic_group", "temporal", "scope", "applies_to", "predicate_role"):
                if k in fact:
                    facet[k] = copy.deepcopy(fact[k])
            if rule_by_fact[fact["id"]]:
                facet["condition_rule_ids"] = list(dict.fromkeys(rule_by_fact[fact["id"]]))
            existing.append(facet)
            linked_facts.add(fact["id"])
        self.req["constraints"] = existing
        return self.req

    def run(self):
        self.req["constraints"] = [c for c in self.req.get("constraints", []) if c.get("origin") != ORIGIN]
        # Legacy facet links are regenerated too; never leave dangling IDs.
        for c in self.req["constraints"]:
            c.pop("fact_id", None)
        curated = self.curated_ea() or self.curated_nw_stocking()
        self.import_legacy()
        if not curated:
            if not re.search(r"Umrechnungsschlüssel|Umrechnungsfaktoren|Sanktionsregelungen", self.text, re.I):
                self.quantities()
                self.dates()
                self.actions()
                self.frequencies()
                self.conditional_rules()
        return self.finish()


def ref(fact):
    return {"op": "fact", "fact_id": fact["id"]}


def all_of(*facts):
    if len(facts) == 1:
        return ref(facts[0])
    return {"op": "all", "args": [ref(f) for f in facts]}


def transform(requirements):
    # An explicit individual review and its qualified rule graph must survive a
    # later bulk extraction. Deliberate re-review is a separate, audited step.
    return [copy.deepcopy(req) if req.get('review',{}).get('method') in
            ['individual_text_review_v3','source_context_review_v3','pdf_source_audit_v4'] or
            req.get('source_fidelity',{}).get('status') in {'source_transcription','contextual_transcription','table_transcription'} or
            req.get('structured',{}).get('status') == 'curated'
            else Extractor(copy.deepcopy(req)).run() for req in requirements]


def summary(before, after):
    facts = [f for r in after for f in r["structured"]["facts"]]
    rules = [rule for r in after for rule in r["structured"]["rules"]]
    return {
        "schema_version": VERSION,
        "method": "Deterministische konservative Musterextraktion mit gezielt modellierten komplexen Regeln; ursprüngliche Auflagen bleiben unverändert.",
        "requirements": len(after),
        "requirements_with_prior_facets": sum(any(c.get("origin") != ORIGIN for c in r.get("constraints", [])) for r in before),
        "requirements_with_facets": sum(bool(r.get("constraints")) for r in after),
        "prior_facets": sum(len([c for c in r.get("constraints", []) if c.get("origin") != ORIGIN]) for r in before),
        "generated_facets": sum(sum(c.get("origin") == ORIGIN for c in r.get("constraints", [])) for r in after),
        "requirements_with_facts": sum(bool(r["structured"]["facts"]) for r in after),
        "facts": len(facts),
        "reconciliation_rule": "Alt-/Neufakten nur bei gleicher Dimension, Einheit, Operation und Wert, kompatibler Modalität und Kontext, widerspruchsfreien Zusatzfeldern sowie eindeutiger überlappender Quellenstelle. Die präzisere Musterfassung bleibt erhalten; Facetten und AST-Verweise werden umgebogen.",
        "facet_identity": "Facetten folgen der abgeglichenen Faktidentität. Gleiche Zahlen mit unterschiedlichem Kontext bleiben getrennt, z. B. Mahdfrist und Meldetermin am selben Tag.",
        "facts_by_kind": dict(sorted(collections.Counter(f["kind"] for f in facts).items())),
        "facts_by_modality": dict(sorted(collections.Counter(f["modality"] for f in facts).items())),
        "facts_by_method": dict(sorted(collections.Counter(f["extraction"]["method"] for f in facts).items())),
        "rules": len(rules),
        "rules_by_kind": dict(sorted(collections.Counter(r["kind"] for r in rules).items())),
        "partial_rules": sum(r.get("status") == "partial" for r in rules),
        "curated_requirements": [r["id"] for r in after if r["structured"]["status"] == "curated"],
        "limits": [
            "Teilrekonstruktion statt automatischer Vollprüfung der Förderfähigkeit.",
            "Bedingungszahlen bleiben Suchfacetten; Treffer bedeuten keine allgemeine Pflicht und keine Förderzusage.",
            "Verweise, Gebietskulissen und komplexe Ausnahmen sind durch residual_spans kenntlich; Originalquellen bleiben erhalten.",
            "Prämiensätze, Sanktionslisten und GV-Umrechnungstabellen werden nicht als Mindesttierbestände interpretiert.",
            "Keine Umrechnung von Tieren in GV/RGV und keine stillschweigende Ergänzung einer Fläche bei GVE ohne Nenner.",
        ],
    }


def validate(requirements, annotations=None):
    errors = []
    all_ids = set()
    annotation_ids = None if annotations is None else {a['id'] for a in annotations}
    for req in requirements:
        obj = req["structured"]
        ids = {f["id"] for f in obj["facts"]}
        if len(ids) != len(obj["facts"]):
            errors.append(req["id"] + ": duplicate fact id")
        if ids & all_ids:
            errors.append(req["id"] + ": fact IDs are not globally unique")
        all_ids |= ids
        requirement_sources = set(req['source_refs'])
        scoped_fact_sources = set()
        for fact in obj['facts']:
            evidence = fact.get('evidence', {})
            parents = set(evidence.get('parent_source_refs', []))
            sources = set(evidence.get('source_refs', []))
            if sources <= requirement_sources or (parents and parents <= requirement_sources):
                scoped_fact_sources.update(sources)
        for item in obj["facts"] + obj["rules"]:
            ev = item["evidence"]
            span = ev["source_span"]
            if not 0 <= span["start"] < span["end"] <= len(req["text"]):
                errors.append(req["id"] + ": invalid evidence span")
            if req["text"][span["start"]:span["end"]] != ev["quote"]:
                errors.append(req["id"] + ": evidence quote differs from exact source span")
            sources = set(ev["source_refs"])
            parents = set(ev.get("parent_source_refs", []))
            contexts = set(ev.get("context_source_refs", []))
            # Aligned fact anchors are narrower than the requirement's source
            # paragraph. Their explicitly stored parents retain that scope.
            if not sources <= (requirement_sources | scoped_fact_sources) and not (parents and parents <= requirement_sources):
                errors.append(req["id"] + ": evidence references unrelated source")
            if annotation_ids is not None and not (sources | parents | contexts) <= annotation_ids:
                errors.append(req["id"] + ": evidence references unknown annotation")
        def walk(node):
            if not isinstance(node, dict):
                return
            if node.get("op") == "fact" and node.get("fact_id") not in ids:
                errors.append(req["id"] + ": rule references unknown fact")
            for child in node.get("args", []):
                walk(child)
            walk(node.get("arg"))
        for rule in obj["rules"]:
            for k in ("condition", "then", "body", "exception"):
                walk(rule.get(k))
        for facet in req.get("constraints", []):
            if facet.get("fact_id") and facet["fact_id"] not in ids:
                errors.append(req["id"] + ": dangling facet fact reference")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--dry-run", action="store_true", help="Analyse without changing canonical data (default)")
    group.add_argument("--apply", action="store_true", help="Write structured requirements and the coverage report")
    parser.add_argument("--root", type=Path, default=ROOT, help="Project directory")
    parser.add_argument("--report", type=Path, help="Write the extraction report also in dry-run mode")
    parser.add_argument("--preview", type=Path, help="Write a review-only JSON result, without changing canonical data")
    args = parser.parse_args()
    target = args.root / "data/requirements.json"
    before = json.loads(target.read_text(encoding="utf-8"))
    after = transform(before)
    annotations = json.loads((args.root / "data/annotations.json").read_text(encoding="utf-8"))
    errors = validate(after, annotations)
    if errors:
        raise SystemExit("\n".join(errors[:40]))
    report = summary(before, after)
    if args.preview:
        args.preview.parent.mkdir(parents=True, exist_ok=True)
        args.preview.write_text(json.dumps(after, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    if args.apply:
        tmp = target.with_suffix(".tmp")
        tmp.write_text(json.dumps(after, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        tmp.replace(target)
        dest = args.root / "docs/SEMANTIC_EXTRACTION.json"
        dest.write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
