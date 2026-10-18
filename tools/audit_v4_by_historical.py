#!/usr/bin/env python3
"""Reproducible, source-reviewed corrections for BY historical documents 02–04.

Default is a dry run: writes only this audit's report and preview, never data/.
Run --apply after review; then run the project's semantic-anchor/build pipeline.
The selection manifest below was authored after reading all 106 physical pages;
it is not an automatic claim that every possible legal implication was extracted.
PDF line selections refer to native PyMuPDF reading order, not sorted columns.
"""
from __future__ import annotations

import argparse
import collections
import copy
import hashlib
import json
import re
from pathlib import Path

import fitz

from apply_revision_v3 import facets
from build_catalog import load_catalogue, validate
from refine_sources import ink_trim

ROOT = Path(__file__).resolve().parents[1]
METHOD = "pdf_source_audit_v4"
DAY = "2026-10-07"
VERSION = "4.0.0"
PDF_SHA256 = {
    "doc-02": "d1f50a66fc6313620f0297a792b15c9d06e5c160ca9f3f28c86b4f472ac956b1",
    "doc-03": "3797a89d10337b2f09a40288f022a079059cfefb26ef68399a2c6a7cdd2bfa49",
    "doc-04": "f932927e690f6615f61deada1b0024848f61e2dbbf0aca295f1a78e908a936ab",
}


def sha(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def clean(lines):
    text = "\n".join(lines).replace("\u00a0", " ")
    text = text.replace("\u00ad\n", "").replace("\u00ad", "")
    text = re.sub(r"(?<=\w)-\n(?=\w)", "", text)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def F(key, label, op="required", value=None, unit=None, *, kind=None,
      modality="obligation", quote=None, **extra):
    if kind is None:
        kind = "date" if unit == "date" else "duration" if unit in ("year", "day", "month") else "quantity" if unit else "action"
    result = {"key": key, "kind": kind, "subject": {"id": key, "label": label},
              "operator": op, "modality": modality, **extra}
    if value is not None:
        result["value"] = value
    if unit:
        result["unit"] = unit
    if quote:
        result["quote"] = quote
    return result


def ALL(*args):
    return {"op": "all", "args": list(args)}


def ANY(*args):
    return {"op": "any", "args": list(args)}


def NOT(arg):
    return {"op": "not", "arg": arg}


def IF(condition, then):
    return {"kind": "if", "condition": condition, "then": then}


def REQUIRE(body):
    return {"kind": "require", "body": body}


class Audit:
    def __init__(self, root):
        self.root = root
        for doc, expected in PDF_SHA256.items():
            actual = hashlib.sha256((root / f"web/pdf/{doc}.pdf").read_bytes()).hexdigest()
            assert actual == expected, (doc, "Source PDF changed; reviewed line manifest no longer applies")
        self.data = load_catalogue(root)
        self.before = copy.deepcopy(self.data)
        self.rs = {r["id"]: r for r in self.data["requirements"]}
        self.ms = {m["id"]: m for m in self.data["measures"]}
        self.ann = {a["id"]: a for a in self.data["annotations"]}
        self.pdfs = {}
        self.lines = {}
        self.pix = {}
        self.changed = set()
        self.entries = []
        self.retired = {}

    def doc_measures(self, doc, *, year=None):
        return [m["id"] for m in self.ms.values() if doc in m.get("source_documents", [])
                and (not year or str(year) in m.get("edition", "")) and m.get("status") != "placeholder"]

    def owners(self, rid):
        return [m["id"] for m in self.ms.values() if rid in m.get("requirement_ids", [])]

    def page_lines(self, doc, page):
        key = (doc, page)
        if key not in self.lines:
            pdf = self.pdfs.setdefault(doc, fitz.open(self.root / f"web/pdf/{doc}.pdf"))
            p = pdf[page - 1]
            lines = []
            for b in p.get_text("dict")["blocks"]:
                for line in b.get("lines", []):
                    # Wingdings' star is extracted as U+00DD by this embedded font;
                    # its visible glyph is the (*) obligation marker, not a letter.
                    text = "".join(s["text"].replace("Ý", "*") if "Wingdings" in s.get("font", "") else s["text"] for s in line["spans"]).strip()
                    if text:
                        lines.append({"text": text, "box": list(line["bbox"])})
            # Some PDFs store line-end hyphens as a separate final text block.
            # Reattach only an actual hyphen glyph at the same baseline and x-end;
            # never guess a join merely from a lowercase next line.
            for hyphen in [v for v in lines if v["text"] == "-"]:
                candidates = [v for v in lines if v["text"] != "-" and not v["text"].endswith("-")
                    and abs(v["box"][1] - hyphen["box"][1]) < 0.8
                    and abs(v["box"][2] - hyphen["box"][0]) < 1.5]
                if len(candidates) == 1:
                    line = candidates[0]
                    line["text"] += "-"
                    line["box"][2] = max(line["box"][2], hyphen["box"][2])
            if doc == "doc-04" and page == 47:
                # This one visible line-end hyphen is not in the text layer.
                # Visually checked against the original region-I cell on p.47.
                assert lines[37]["text"].removesuffix("-") == 'im Teichgebiet „Aisch'
                if not lines[37]["text"].endswith("-"):
                    lines[37]["text"] += "-"
            self.lines[key] = lines
            self.pix[key] = p.get_pixmap(matrix=fitz.Matrix(4, 4), colorspace=fitz.csGRAY, alpha=False)
        return self.lines[key]

    def source(self, slug, doc, page, selections):
        """Use explicit line ranges; every selected rectangle remains on actual text."""
        lines = self.page_lines(doc, page)
        indices = []
        for item in selections:
            if isinstance(item, int):
                indices.append(item)
            else:
                indices.extend(range(item[0], item[1] + 1))
        assert all(0 <= i < len(lines) for i in indices), (slug, doc, page, len(lines), indices)
        selected = [lines[i] for i in dict.fromkeys(indices)]
        aid = "audit-v4-byh-a-" + sha(json.dumps([slug, doc, page, indices]))[:16]
        p = self.pdfs[doc][page - 1]
        runs = [{"text": line["text"], "box": [round(v, 3) for v in ink_trim(line["box"], self.pix[(doc, page)], 4, p.rect)]}
                for line in selected]
        text = clean([line["text"] for line in selected])
        annotation = {"id": aid, "doc": doc, "page": page, "boxes": [r["box"] for r in runs],
                      "quote": text, "text_runs": runs, "owners": [], "origin": METHOD,
                      "locator_status": "reviewed_pdf_native_lines_ink_tight",
                      "audit": {"version": VERSION, "reviewed_at": DAY, "native_line_indices": indices}}
        self.ann[aid] = annotation
        return text, aid

    def phrase_source(self, slug, doc, page, line_index, phrase):
        line = self.page_lines(doc, page)[line_index]
        p = self.pdfs[doc][page - 1]
        boxes = p.search_for(phrase, clip=fitz.Rect(line["box"]))
        assert boxes, (slug, phrase, line)
        boxes = [[round(v, 3) for v in ink_trim(list(box), self.pix[(doc, page)], 4, p.rect)] for box in boxes]
        aid = "audit-v4-byh-a-" + sha(slug + phrase)[:16]
        self.ann[aid] = {"id": aid, "doc": doc, "page": page, "boxes": boxes, "quote": phrase,
            "text_runs": [{"text": phrase, "box": b} for b in boxes], "owners": [], "origin": METHOD,
            "locator_status": "reviewed_pdf_phrase_ink_tight"}
        return aid

    def history(self, r, reason):
        if r.get("review", {}).get("method") == METHOD and r.get("review", {}).get("reason") == reason:
            return
        previous = {k: copy.deepcopy(v) for k, v in r.items() if k != "source_revisions"}
        r.setdefault("source_revisions", []).append({"version": VERSION, "reason": reason,
            "original_text": r["text"], "original_sha256": sha(r["text"]),
            "source_refs": copy.deepcopy(r.get("source_refs", [])),
            "source_segments": copy.deepcopy(r.get("source_segments", [])), "previous": previous})

    def remove_ownership(self, rid, owners=None):
        for a in self.ann.values():
            a["owners"] = [o for o in a.get("owners", [])
                if not (o.get("field_id") == rid and (owners is None or o.get("measure_id") in owners))
                and not (o.get("requirement_id") == rid and (owners is None or o.get("measure_id") in owners))]

    def bind(self, r, owners):
        self.remove_ownership(r["id"])
        owner_set = set(owners)
        for m in self.ms.values():
            ids = m.setdefault("requirement_ids", [])
            if m["id"] in owner_set and r["id"] not in ids:
                ids.append(r["id"])
            if m["id"] not in owner_set and r["id"] in ids:
                m["requirement_ids"] = [i for i in ids if i != r["id"]]
        for aid in r["source_refs"]:
            self.ann[aid].setdefault("owners", []).extend({"measure_id": mid, "field_id": r["id"],
                "kind": "requirement", "label": r["text"][:150]} for mid in owners)
            if owners:
                self.ann[aid].pop("historical_only", None)

    def model(self, r, specs, rules, reason, status="reviewed_structured", *, partial=False):
        text = r["text"]
        keys = {}
        facts = []
        for original in specs:
            f = copy.deepcopy(original)
            key = f.pop("key")
            quote = f.pop("quote", text)
            assert quote in text, (r["id"], key, quote, text)
            fid = "fact-v4-byh-" + sha(r["id"] + ":" + key)[:16]
            keys[key] = fid
            start = text.index(quote)
            f.update(id=fid, evidence={"source_refs": r["source_refs"],
                "source_span": {"start": start, "end": start + len(quote)}, "quote": quote},
                extraction={"method": METHOD, "confidence": "high"})
            facts.append(f)

        def ast(node):
            if isinstance(node, str):
                return {"op": "fact", "fact_id": keys[node]}
            result = copy.deepcopy(node)
            if "args" in result:
                result["args"] = [ast(v) for v in result["args"]]
            if "arg" in result:
                result["arg"] = ast(result["arg"])
            return result

        modeled_rules = []
        for i, rule in enumerate(rules):
            modeled = {k: ast(v) if k in ("body", "condition", "then", "exception") else v for k, v in rule.items()}
            modeled.update(id="rule-v4-byh-" + sha(r["id"] + ":" + str(i))[:16],
                evidence={"source_refs": r["source_refs"], "source_span": {"start": 0, "end": len(text)}, "quote": text})
            modeled_rules.append(modeled)
        r["constraints"] = []
        r["structured"] = {"schema_version": "2.0", "status": "partial" if partial else "curated",
            "facts": facts, "rules": modeled_rules,
            "residual_spans": [{"start": 0, "end": len(text), "reason": reason}] if partial else [],
            "coverage_note": "Am angegebenen historischen PDF-Abschnitt geprüft. Modelliert sind die ausdrücklich benannten Fakten und logischen Gruppen. Verweise auf nicht mitgelieferte Anlagen und externe Vorschriften sind keine rekonstruierte Vollregelung."}
        r["review"] = {"status": status, "method": METHOD, "reviewer": "ChatGPT",
            "reviewed_at": DAY, "reason": reason, "input_sha256": sha(text)}
        if status == "reviewed_context":
            r["role"] = "source_context"
        else:
            r.pop("role", None)
        facets([r])
        for c in r["constraints"]:
            c["origin"] = METHOD
        self.changed.add(r["id"])

    def add(self, slug, owners, sources, specs=(), rules=(), *, reason, kind="management",
            text=None, rid=None, status="reviewed_structured", partial=False):
        rid = rid or "req-v4-byh-" + slug
        fragments = [self.source(slug, *source) for source in sources]
        pieces = [part for part, aid in fragments]
        sourcerefs = [aid for part, aid in fragments]
        source_text = " ".join(pieces)
        final_text = text or source_text
        if rid in self.rs:
            r = self.rs[rid]
            self.history(r, reason)
            # Context prefixes from an earlier repair cannot describe a new source.
            for key in ("context_prefixes", "source_fragments", "source_repair", "merged_requirement_ids"):
                r.pop(key, None)
        else:
            r = {"id": rid}
            self.rs[rid] = r
        r.update(text=final_text, kind=kind, source_refs=sourcerefs)
        if text:
            r["source_segments"] = [{"start": 0, "end": len(text), "source_refs": sourcerefs}]
        else:
            segments = []
            offset = 0
            for piece, aid in fragments:
                segments.append({"start": offset, "end": offset + len(piece), "source_refs": [aid]})
                offset += len(piece) + 1
            r["source_segments"] = segments
        self.model(r, specs, rules, reason, status, partial=partial)
        self.bind(r, owners)
        self.entries.append({"requirement_id": rid, "action": "source_section_review", "owners": owners,
            "pages": [{"doc": self.ann[aid]["doc"], "page": self.ann[aid]["page"]} for aid in sourcerefs],
            "reason": reason, "facts": len(specs), "rules": len(rules)})
        return r

    def edit_model(self, rid, specs, rules, reason, *, owners=None, status="reviewed_structured", partial=False):
        r = self.rs[rid]
        self.history(r, reason)
        self.model(r, specs, rules, reason, status, partial=partial)
        self.bind(r, owners if owners is not None else self.owners(rid))
        self.entries.append({"requirement_id": rid, "action": "model_correction", "reason": reason,
            "owners": self.owners(rid), "facts": len(specs), "rules": len(rules)})
        return r

    def clone_model(self, oldrid, slug, owners, specs, rules, reason):
        rid = "req-v4-byh-" + slug
        if rid not in self.rs:
            self.rs[rid] = copy.deepcopy(self.rs[oldrid])
            self.rs[rid]["id"] = rid
            self.rs[rid]["derived_from_requirement_id"] = oldrid
            self.rs[rid].pop("source_revisions", None)
        return self.edit_model(rid, specs, rules, reason, owners=owners)

    def retire(self, rid, replacement, reason):
        if rid not in self.rs:
            return
        r = self.rs.pop(rid)
        self.retired[rid] = {"original": r, "replacement_ids": replacement, "reason": reason}
        for m in self.ms.values():
            if rid in m.get("requirement_ids", []):
                ids = []
                for item in m["requirement_ids"]:
                    ids.extend(replacement if item == rid else [item])
                m["requirement_ids"] = list(dict.fromkeys(ids))
        self.remove_ownership(rid)
        self.entries.append({"requirement_id": rid, "action": "retired_redundant_summary", "replacement_ids": replacement, "reason": reason})

    def finish(self, apply=False):
        self.data["requirements"] = list(self.rs.values())
        self.data["annotations"] = list(self.ann.values())
        self.data["measures"] = list(self.ms.values())
        # Old semantic anchors are regenerated centrally after all parallel patches.
        # Remove stale ownership for replaced facts now; leave other agents' anchors untouched.
        oldfacts = {r["id"]: {f["id"] for f in r.get("structured", {}).get("facts", [])} for r in self.before["requirements"]}
        stale = set()
        for rid in self.changed | set(self.retired):
            newids = {f["id"] for f in self.rs.get(rid, {}).get("structured", {}).get("facts", [])}
            stale.update(oldfacts.get(rid, set()) - newids)
        for a in self.data["annotations"]:
            a["owners"] = [o for o in a.get("owners", []) if o.get("field_id") not in stale]
        # Keep old geometry addressable by source_revisions, explicitly inactive.
        # The V4 viewer/schema distinguish historical_only from active annotations.
        # No fabricated requirement owner is attached merely to satisfy minItems.
        retired_annotations = []
        for annotation in self.data["annotations"]:
            if not annotation.get("owners"):
                annotation["historical_only"] = True
                if annotation["doc"] in PDF_SHA256:
                    retired_annotations.append(copy.deepcopy(annotation))
            else:
                annotation.pop("historical_only", None)
        problems = validate(self.data, self.root, verify_pdf=True)
        if problems:
            raise AssertionError("\n".join(problems))
        original_ms = {m["id"]: m for m in self.before["measures"]}
        changed_ms = [m for m in self.data["measures"] if m != original_ms.get(m["id"])]
        new_ms = [m["id"] for m in self.data["measures"] if m["id"] not in original_ms]
        report = {"version": VERSION, "method": METHOD, "reviewed_at": DAY, "applied": apply,
            "scope": ["doc-02", "doc-03", "doc-04"], "all_pdf_pages_read": 106,
            "changed_or_added_requirements": len(self.changed), "retired_requirements": len(self.retired),
            "affected_measures": len(changed_ms), "facts_in_changed_requirements": sum(len(self.rs[i]["structured"]["facts"]) for i in self.changed),
            "new_measure_ids": new_ms,
            "rules_in_changed_requirements": sum(len(self.rs[i]["structured"]["rules"]) for i in self.changed),
            "new_source_sections": len([a for a in self.ann.values() if a["id"].startswith("audit-v4-byh-a-")]),
            "validation_problems": problems, "changes": self.entries, "retired": self.retired,
            "retired_annotations": retired_annotations,
            "limitations": [
                "All 106 physical pages were read; this is not a certification of every legal implication or externally referenced annex.",
                "Only 2022-reference measures receive rules from the 2022 guideline. The 2011 and 2017 attachments remain separate source editions.",
                "Authority workflow, publication, controls and sanctions are documented in the page ledger; administrative percentages are not modeled as farming restrictions.",
                "CAPRI/JRC remain proposed mappings from earlier classification work; these PDFs do not provide authoritative taxonomy codes.",
                "The wording 'oder' in the historical illegal-work eligibility clause is preserved and labeled ambiguous rather than silently changed to 'und'."
            ]}
        write(self.root / "analysis/v4/by_historical/patch_preview_requirements.json", [self.rs[i] for i in sorted(self.changed)])
        write(self.root / "analysis/v4/by_historical/patch_preview_annotations.json", [a for a in self.ann.values() if a["id"].startswith("audit-v4-byh-a-")])
        if apply:
            write(self.root / "data/requirements.json", self.data["requirements"])
            write(self.root / "data/annotations.json", self.data["annotations"])
            for m in changed_ms:
                write(self.root / f"data/measures/{m['id']}.json", m)
        # The applied marker is committed only after all canonical writes succeed.
        # main() preserves this full report (including before values) on reruns.
        write(self.root / "docs/audit_v4/by_historical_patch.json", report)
        return {k: v for k, v in report.items() if k not in ("changes", "retired", "retired_annotations", "limitations")}


def fix_variants(a):
    for rid, slug, subject, label, unit in [
        ("req-bd048bb36fb07426", "a23-stock-limit", "stocking_density", "Maximaler Viehbesatz auf der Hauptfutterfläche", "gv/ha"),
        ("req-4edbee63852c3728", "a23-manure-equivalent", "manure_stock_equivalent", "Maximal ausgebrachter Wirtschaftsdünger als GV-Äquivalent je ha LF", "gv/ha")]:
        reason = "Doc-02 S. 6: 1,76 gilt nur für A22, 1,40 nur für A23; beide Werte sind Obergrenzen. Wirtschaftsdüngermenge und tatsächlicher Viehbesatz werden als unterschiedliche Größen geführt."
        a.clone_model(rid, slug, ["by-2007-a23-2012"], [F(subject, label, "lte", 1.4, unit, quote="1,40", scope={"measure_code": "A23"})], [], reason)
        a.edit_model(rid, [F(subject, label, "lte", 1.76, unit, quote="1,76", scope={"measure_code": "A22"})], [], reason, owners=["by-2007-a22-2012"])
    a.retire("req-5878a4185a66d597", ["req-811307a4c9a45c71", "req-bd048bb36fb07426"],
        "A22: Doppelte synthetische Mindest-/Höchstbesatz-Zusammenfassung durch die vollständigen, direkt belegten Originalauflagen ersetzt.")
    a.retire("req-11f4dd60f3f86cb1", ["req-811307a4c9a45c71", "req-v4-byh-a23-stock-limit"],
        "A23: Doppelte synthetische Mindest-/Höchstbesatz-Zusammenfassung durch die vollständigen, direkt belegten Originalauflagen ersetzt.")
    a.edit_model("req-aac889f0148c9ed6", [
        F("overall_stock_limit", "Viehbesatz A11/A31 im Durchschnitt jedes Kalenderjahres", "lte", 2, "gv/ha", aggregation="annual_average", scope={"area_basis": "agricultural_area"}),
        F("manure_equivalent_limit", "Ausgebrachter Wirtschaftsdünger als maximal mögliches Viehbesatz-Äquivalent", "lte", 2, "gv/ha", scope={"area_basis": "agricultural_area"}),
        F("below_stock_limit", "Betrieb unter 2 GV/ha LF als Voraussetzung begrenzter Düngeraufnahme", "lt", 2, "gv/ha", modality="condition"),
        F("external_organic_intake", "Begrenzte Aufnahme der ausdrücklich genannten betriebsfremden organischen Düngemittel", "permitted", modality="permission"),
        F("sewage_sludge_funded", "Bestimmte organische Dünger wie Klärschlamm auf KULAP-Flächen ausbringen", "prohibited", modality="prohibition"),
        F("actual_intake", "Betriebsfremde organische Dünger werden tatsächlich aufgenommen", "required", modality="condition"),
        F("intake_contract", "Aufnahme-/Abnahmeverträge dem AELF vorlegen"),
        F("intake_register", "Eingangsbuch für aufgenommene betriebsfremde organische Düngemittel führen")],
        [REQUIRE(ALL("overall_stock_limit", "manure_equivalent_limit", "sewage_sludge_funded")),
         IF("below_stock_limit", "external_organic_intake"), IF("actual_intake", ALL("intake_contract", "intake_register"))],
        "Doc-02 S. 5: 2,00-GV-Grenze ausdrücklich nur A11/A31, nicht alle KULAP-Maßnahmen. 'Unter 2' ist Voraussetzung einer Aufnahmeerlaubnis, keine zusätzliche strengere Besatzpflicht. Aufnahme betriebsfremder Dünger ist von verbotener Klärschlammausbringung auf Förderflächen unterschieden.",
        owners=["by-2007-a11-2012", "by-2007-a31-2012"], partial=True)
    rid = "req-d2fc4bbf727d1e9f"
    own = [mid for mid in a.owners(rid) if mid != "by-2007-a32-2012"]
    reason = "Doc-02 S. 2: Feste Enddaten der Verlängerung 2012/2013; 15.02.2014 gilt ausschließlich für A32. Keine jährlich wiederkehrenden Termine."
    a.clone_model(rid, "a32-extension-end", ["by-2007-a32-2012"], [
        F("commitment_length", "Gesamter Verpflichtungszeitraum einschließlich Verlängerung", "eq", 7, "year", quote="7 Jahre"),
        F("commitment_end", "Verpflichtungsende Winterbegrünung A32", "eq", "2014-02-15", "date", quote="15. Februar 2014", temporal={"recurrence": "once"})], [], reason)
    a.edit_model(rid, [F("commitment_length", "Gesamter Verpflichtungszeitraum einschließlich Verlängerung", "eq", 7, "year", quote="7 Jahre"),
        F("commitment_end", "Verpflichtungsende verlängerte AUM", "eq", "2013-12-31", "date", quote="31. Dezember 2013", temporal={"recurrence": "once"})], [], reason, owners=own)
    rid = "req-f8da0a8af1235b76"
    later = [mid for mid in a.owners(rid) if a.ms[mid]["code"] in ("B35", "B36", "B39")]
    ordinary = [mid for mid in a.owners(rid) if mid not in later]
    reason = "Doc-04 S. 25: Verpflichtungsende 31.12.2019 für die regulären 2015er Maßnahmen, 15.02.2020 nur für B35/B36/B39. Die abweichende Frist ist kein allgemeines Begrünungsdatum."
    beginning = F("commitment_start", "Verpflichtungsbeginn", "eq", "2015-01-01", "date", quote="01.01.2015", temporal={"recurrence": "once"})
    a.clone_model(rid, "2015-winter-commitment-end", later, [beginning, F("commitment_end", "Verpflichtungsende B35/B36/B39", "eq", "2020-02-15", "date", quote="15.02.2020", temporal={"recurrence": "once"})], [], reason)
    a.edit_model(rid, [beginning, F("commitment_end", "Reguläres Verpflichtungsende", "eq", "2019-12-31", "date", quote="31.12.2019", temporal={"recurrence": "once"})], [], reason, owners=ordinary)
    rid = "req-580623c5d0b47d79"
    a.edit_model(rid, [
        F("orchard_only", "Obstdauerkultur außerhalb von Streuobstanlagen", "required", modality="condition"),
        F("lane_width_share", "Begrünte Fahrgassenbreite als Anteil des Baumreihenabstands", "gte", 70, "percent", dimension="width_ratio"),
        F("grass_seed", "Fahrgassen und Vorgewende mit Grassamenmischung dauerhaft begrünen; Selbstbegrünung genügt nicht"),
        F("annual_mulching", "Fahrgassen und Vorgewende jährlich mulchen", temporal={"recurrence": "annual"}),
        F("bare_tree_strips", "Baumstreifen bewuchsfrei halten"),
        F("approved_herbicides", "Nur nach Richtlinien des integrierten Obstbaus zugelassene Herbizide verwenden"),
        F("new_planting", "Neuanlage von Obstdauerkultur", "required", modality="condition"),
        F("winter_spring_planting", "Neuanlage im Winter oder Frühjahr", "required", modality="condition"),
        F("immediate_greening", "Begrünung unmittelbar nach Pflanzarbeiten herstellen"),
        F("may_deadline", "Begrünung nach Winter-/Frühjahrspflanzung spätestens Ende des folgenden Mai", "lte", "05-31", "date", temporal={"recurrence": "event_relative", "event": "winter_or_spring_planting"})],
        [IF("orchard_only", ALL("lane_width_share", "grass_seed", "annual_mulching", "bare_tree_strips", "approved_herbicides")),
         IF(ALL("orchard_only", "new_planting", NOT("winter_spring_planting")), "immediate_greening"),
         IF(ALL("orchard_only", "winter_spring_planting"), "may_deadline")],
        "Doc-04 S. 32: Obstdauerkultur-Sonderregel ausdrücklich nur B37, nicht B38. 70 % bezeichnet Fahrgassenbreite relativ zum Baumreihenabstand, keinen Anteil der Förderfläche. Alle übrigen Pflichten und Pflanzzeit-Ausnahme ergänzt; externe Herbizidliste bleibt Verweis.",
        owners=["by-2014-b37-2015"], partial=True)
    # The full original already contains the permitted substitution; retire the stricter short summary.
    a.retire("req-e4db39396644ae44", ["req-9ce2cac9c8f98976"], "Doc-04 S. 32: Verkürzte Zusammenfassung ließ den zulässigen teilweisen Ersatz durch großkörnige Leguminosen aus.")
    a.edit_model("req-9ce2cac9c8f98976", [
        F("old_crop_legume_share", "Alte Kulturarten einschließlich zulässigem teilweisem Leguminosen-Ersatz", "gte", 10, "percent", quote="mind. 10,00 %", scope={"denominator": "arable_area", "aggregation": "sum_old_crops_and_permitted_substitution"}),
        F("old_crop_count", "Tatsächlich anzubauende alte Kulturarten", "gte", 1, "crop_species", quote="Eine alte Kulturart muss jedoch immer angebaut werden."),
        F("legume_substitution", "Teilweiser Ersatz durch großkörnige Leguminosen oder entsprechende Gemenge", "permitted", modality="permission", quote="Dabei kann ein Teil der alten Kulturarten durch großkörnige Leguminosen oder ein Gemenge, das großkörnige Leguminosen enthält, ersetzt werden.")],
        [REQUIRE(ALL("old_crop_legume_share", "old_crop_count"))],
        "Doc-04 S. 32: 10 % gilt mit ausdrücklich zulässigem teilweisem Ersatz; mindestens eine alte Kulturart muss tatsächlich verbleiben. Jahresbezug und Bezugsfläche sind erhalten.")


def audit_doc02(a):
    owners = a.doc_measures("doc-02")
    a.add("2012-application", owners, [("doc-02", 1, [(57, 60), (66, 67)])], [
        F("extension_application", "Eingang des Verlängerungsantrags beim AELF", "lte", "2012-02-24", "date", quote="24. Februar 2012", temporal={"recurrence": "once"}),
        F("official_written_form", "Schriftlichen Verlängerungsantrag auf amtlichem Formblatt einreichen")],
        reason="Doc-02 S. 1: Bislang nicht zugeordnete Einreichungsfrist samt Schriftform und Eingangskriterium; gilt ausschließlich für die Verlängerung 2012.", kind="eligibility")
    vnp = [mid for mid in owners if a.ms[mid]["program"] != "KULAP"]
    a.add("2012-unb-consent", vnp, [("doc-02", 1, [(61, 65)])], [
        F("unb_prior_consent", "Zustimmung der UNB vor Antragstellung einholen und als Anlage beifügen", temporal={"relation": "before", "event": "extension_application"})],
        reason="Doc-02 S. 1: Vorgelagerte Zustimmung betrifft VNP/EA-Verlängerungen, keine pauschale KULAP-Auflage.", kind="eligibility")
    a.add("2012-annual-payment", owners, [("doc-02", 1, [(112, 114)]), ("doc-02", 2, [(2, 7)])], [
        F("annual_payment_application", "Jährlichen Zahlungsantrag mit dem Mehrfachantrag stellen", temporal={"recurrence": "annual"}),
        F("full_land_animals_declaration", "Alle LF, beantragten VNP-Nutzflächen und Tiere in FNN/Viehverzeichnis angeben")],
        reason="Doc-02 S. 1/2: Seitenübergreifende Einleitung und Fortsetzung bleiben eine zusammenhängende Auflage mit zwei Quellenabschnitten.", kind="administrative")
    for mid, condition, minimum, cap, cap_unit in [
        ("by-2007-a41-a42-2012", "Bei ständigem Behirtungspersonal: mindestens 675 EUR je Alm/Alpe und höchstens 2.750 EUR je Hirte.", 675, 2750, "EUR/herder/year"),
        ("by-2007-a43-a44-2012", "Bei nicht ständigem Behirtungspersonal: mindestens 335 EUR je Alm/Alpe und höchstens 1.375 EUR je Alm/Alpe.", 335, 1375, "EUR/alpine_pasture/year")]:
        m = a.ms[mid]
        payment = m["payments"][0]
        if payment.get("conditions") != condition:
            m.setdefault("payment_revisions", []).append({"version": VERSION, "method": METHOD, "reviewed_at": DAY,
                "reason": "Doc-02 S. 9: Bedingungen der beiden Behirtungsvarianten auseinandergehalten; Fördersätze 90/45 EUR je ha bleiben unverändert.",
                "previous": copy.deepcopy(payment)})
            payment["conditions"] = condition
            a.entries.append({"measure_id": mid, "action": "payment_conditions_disambiguated", "payment_id": payment["id"],
                "minimum": minimum, "cap": cap, "cap_unit": cap_unit, "reason": "Ständiges und nichtständiges Personal haben verschiedene Unter-/Obergrenzen und Bezugsgrößen."})


def audit_b58(a):
    owners = ["by-2014-b58-2015"]
    common = "Doc-04 S. 47: Vollständigen Sammeltext in selbständig verständliche Abschnitte gegliedert, native PDF-Zeilen mit tintengenauer Höhe zugeordnet; Bedingungen getrennt von unbedingten Auflagen modelliert."
    src = lambda lo, hi: [("doc-04", 47, [(lo, hi)])]
    a.add("b58-application", owners, src(6, 16), [
        F("annual_mfa", "Jährlichen Zahlungsantrag im MFA stellen", temporal={"recurrence": "annual"}),
        F("funded_pond_code", "Einbezogene Teichflächen mit KULAP-Code in Feldstücksdruckliste/FNN angeben"),
        F("all_ponds", "Auch nicht KULAP-geförderte Teichflächen im MFA erfassen")],
        reason=common, kind="administrative")
    a.add("b58-eligibility", owners, src(18, 25), [
        F("pond_operator", "Teichbewirtschafter unabhängig von der Größe der Teichfläche", "required"),
        F("sme_declaration", "KMU-Erklärung dem Grundantrag beifügen"),
        F("company_difficulties", "Unternehmen in Schwierigkeiten", "prohibited", modality="prohibition"),
        F("open_eu_recovery", "Offene EU-Rückforderungsanordnung", "prohibited", modality="prohibition")],
        reason=common + " Dieser Abschnitt ersetzt die bisherige 5.700-Zeichen-Sammelauflage, deren übrige Inhalte separat erhalten bleiben.",
        rid="req-976e35be131d1504", kind="eligibility")
    # Two-column geography is selected in explicit logical order; no fabricated rectangle spanning columns.
    a.add("b58-regions", owners, [("doc-04", 47, [27, 29, 32, 34, (36, 38), (52, 56), 30, 40, 42, 44, 47, (49, 51)])], [
        F("region_i", "Region I", "in", ["Mittelfranken", "Unterfranken", "Schlüsselfeld", "Burgebrach", "Pommersfelden", "Frensdorf", "Hallensdorf", "Heroldsbach", "Hausen", "Hirschaid"], kind="category", modality="definition"),
        F("region_ii", "Region II", "in", ["Oberpfalz", "Niederbayern", "Oberbayern", "Schwaben", "Oberfranken ohne genannte Aischgrund-Gemeinden"], kind="category", modality="definition")],
        reason=common + " Ortsname Hallensdorf wird exakt wie gedruckt beibehalten; keine stillschweigende geographische Korrektur.", kind="scope")
    for species, label, prefix, rid, rows, values in [
        ("carp", "Karpfen", "K", "req-7ae650397e065e45", [(57, 66), (69, 70)], [(3000, 2500), (600, 500), (400, 350)]),
        ("tench", "Schleie", "S", "req-e44cbb95d034d4df", [(67, 70), (147, 154)], [(5000, 4000), (2500, 2000), (1500, 1200)])]:
        facts, rules = [], []
        for age, amounts in enumerate(values, start=1):
            for region, amount in zip(("I", "II"), amounts):
                key = f"{species}_{region}_{age}"
                facts.extend([
                    F(key + "_condition", f"{label} {prefix}{age}, getrennte Haltung, Region {region}", "required", modality="condition",
                      animal_types=[species], animal_labels=[label], scope={"stocking_region": region, "age_stage": f"{prefix}{age}", "holding": "separate_species_and_age"}),
                    F(key + "_limit", f"Besatzobergrenze {label} {prefix}{age}, Region {region}", "lte", amount, "head/ha", dimension="animal_count",
                      animal_types=[species], animal_labels=[label], quote=f"{amount:,}".replace(",", " ") + f" {prefix}{age}/ha",
                      scope={"stocking_region": region, "age_stage": f"{prefix}{age}", "holding": "separate_species_and_age"})])
                rules.append(IF(key + "_condition", key + "_limit"))
        a.add(f"b58-{species}-table", owners, [("doc-04", 47, rows)], facts, rules, rid=rid,
              reason=common + " Alle sechs Besatzwerte gegen die sichtbare Tabelle abgeglichen; Grenzwerte gelten alternativ je Region und Altersklasse bei getrennter Haltung, nicht gleichzeitig für denselben Fischbesatz.")
    a.add("b58-age-gold", owners, src(71, 75), [
        F("tench_age", "Zulässige Altersstadien Schleie", "in", ["S1", "S2", "S3"], kind="category", animal_types=["tench"], animal_labels=["Schleie"]),
        F("gold_variety_equivalence", "Goldvarietäten: Altersbegrenzung und Stückzahl nach massegleichen Karpfenstadien")],
        reason=common + " Keine nicht genannte Karpfen-Altersgrenze erfunden.")
    a.add("b58-mixed-stocking", owners, src(76, 79), [
        F("mixed_stock", "Mischbesatz Karpfen mit Schleien oder Goldvarietäten", "required", modality="condition"),
        F("prior_stock_agreement", "Besatzdichten vor Besatz mit AELF nach LfL-Anweisung abstimmen", temporal={"relation": "before", "event": "fish_stocking"})],
        [IF("mixed_stock", "prior_stock_agreement")], reason=common)
    a.add("b58-natural-spawn", owners, src(80, 83), [
        F("natural_s1_after_s3", "Zusätzliche S1 infolge natürlichen Ablaichens bei S3-Besatz", "required", modality="condition"),
        F("spawn_not_violation", "Natürliche zusätzliche S1 beim Abfischen sind kein Förderverstoß", "permitted", modality="exception")],
        [IF("natural_s1_after_s3", "spawn_not_violation")], reason=common)
    a.add("b58-other-fish", owners, src(84, 87), [
        F("other_fish", "Andere Fischarten auf natürlicher Nährtier-/Pflanzengrundlage", "required", modality="condition"),
        F("no_explicit_density_limit", "Für andere Fischarten wird keine Besatzobergrenze genannt", "permitted", modality="permission")],
        [IF("other_fish", "no_explicit_density_limit")], reason=common + " Kein numerischer Unendlich-Grenzwert; Futtervorgaben gelten weiter.")
    a.add("b58-production-cycle", owners, src(88, 93), [
        F("three_summer_cycle", "Traditioneller Umtrieb", "eq", 3, "summer", kind="duration"),
        F("annual_stock_harvest", "Jede Aufzuchtphase jährlich mit gezieltem Besatz beginnen und Abfischung beenden", temporal={"recurrence": "annual"}),
        F("drainable_pond", "Zum Zweck der Fischzucht errichteter ablassbarer Teich")],
        reason=common)
    a.add("b58-special-year", owners, src(94, 99), [
        F("special_use", "Sömmerung oder produktionstechnisch notwendige Sondernutzung", "required", modality="condition"),
        F("special_use_limit", "Zulässige Sondernutzungsjahre im fünfjährigen Zeitraum", "lte", 1, "year", modality="permission", scope={"reference_period_years": 5}),
        F("no_payment_special_year", "Förderung im betreffenden Sondernutzungsjahr", "eq", 0, "EUR/year", modality="consequence")],
        [IF("special_use", ALL("special_use_limit", "no_payment_special_year"))], reason=common)
    a.add("b58-extra-uses", owners, src(102, 106), [
        F("angling", "Zusätzliche Angelfischerei", "prohibited", modality="prohibition"),
        F("public_use", "Zusätzlicher Gemeingebrauch", "prohibited", modality="prohibition"),
        F("large_pond", "Teichfläche für Gemeingebrauch-Ausnahme", "gt", 5, "ha", modality="condition", dimension="area"),
        F("noncommercial_public_use", "Gemeingebrauch dient nicht Erwerbszwecken des Bewirtschafters", "required", modality="condition"),
        F("public_use_exception", "Nichtkommerzieller Gemeingebrauch am Teich über 5 ha", "permitted", modality="exception")],
        [IF(ALL("large_pond", "noncommercial_public_use"), "public_use_exception"),
         {"kind": "unless", "body": "public_use", "exception": ALL("large_pond", "noncommercial_public_use")}],
        reason=common + " >5 ha ist ausschließlich Voraussetzung der Gemeingebrauch-Ausnahme, keine Mindestgröße der Fördermaßnahme; Angelfischerei bleibt ausgeschlossen.")
    a.add("b58-quicklime", owners, src(108, 108), [F("spring_quicklime", "Frühjahrskalkung mit Branntkalk", "prohibited", modality="prohibition")], reason=common)
    a.add("b58-harvest-notice", owners, src(110, 112), [
        F("harvest_notice", "Abfischtermin jährlich dem AELF anzeigen", temporal={"recurrence": "annual"}),
        F("harvest_notice_lead", "Vorlauf der Anzeige vor dem Abfischen", "gte", 5, "day", temporal={"relation": "before", "event": "annual_fish_harvest"})], reason=common)
    a.add("b58-feed", owners, src(114, 128), [
        F("unprocessed_feed", "Unverarbeitete Futtermittel", "permitted", modality="permission"),
        F("prepared_feed", "Einsatz von Fertig-, Misch- oder industriell aufbereitetem Futter", "required", modality="condition"),
        F("no_animal_components", "Komponenten tierischen Ursprungs im aufbereiteten Futter", "prohibited", modality="prohibition"),
        F("regional_crops", "Aufbereitetes Futter enthält nur regionaltypische Ackerfrüchte"),
        F("feed_protein", "Rohprotein im aufbereiteten Futter", "lte", 16, "percent", dimension="feed_composition"),
        F("feed_phosphorus", "Gesamtphosphor im aufbereiteten Futter", "lte", 0.6, "percent", dimension="feed_composition"),
        F("feed_greenmeal", "Grünmehl im aufbereiteten Futter", "gte", 10, "percent", dimension="feed_composition")],
        [IF("prepared_feed", ALL("no_animal_components", "regional_crops", "feed_protein", "feed_phosphorus", "feed_greenmeal"))],
        reason=common + " Die drei Prozentwerte sind Futterbestandteile, keine Flächen- oder Bestandsanteile; alle fünf Futtereigenschaften gelten gemeinsam.")
    a.add("b58-feed-records", owners, src(129, 134), [
        F("prepared_feed_use", "Misch- oder Fertigfutter wird eingesetzt", "required", modality="condition"),
        F("feed_record_years", "Aufbewahrung von Rechnungen/Lieferscheinen und Sackanhängern", "gte", 5, "year"),
        F("feed_traceability", "Menge und Futtertyp müssen aus Unterlagen hervorgehen und zuordenbar sein")],
        [IF("prepared_feed_use", ALL("feed_record_years", "feed_traceability"))], reason=common)
    a.add("b58-feed-manufacturer", owners, src(135, 136), [F("approved_feed_manufacturer", "Nur Futtermittel von durch StMELF genehmigten Herstellern verwenden")], reason=common)
    a.add("b58-eligible-area", owners, src(140, 146), [
        F("bank_width", "Anrechenbarer Uferstreifen neben der Wasserfläche", "eq", 4, "m", modality="definition", dimension="length"),
        F("bank_agricultural", "Uferstreifen landwirtschaftlich nutzbar und genutzt", "required", modality="condition"),
        F("no_other_bank_funding", "Anrechenbarer Uferstreifen wird nicht in anderen Förderprogrammen beantragt"),
        F("nonagricultural_bank", "Nicht landwirtschaftlich genutzte Flächen als Uferstreifen anrechnen", "prohibited", modality="prohibition")],
        reason=common + " 4 m ist Breite der anrechenbaren Prämienbasis, keine verpflichtend anzulegende Breite.")


def audit_kmu(a):
    owners = [mid for mid in a.doc_measures("doc-04") if a.ms[mid]["code"] in ("B58", "H41", "H42", "H43", "H44", "H45", "W20", "W21", "U04", "U05", "U06")]
    a.add("2015-kmu-threshold", owners, [("doc-04", 48, [(8, 10), 55])], [
        F("employee_count", "Beschäftigte einschließlich anteiliger Teilzeit-/Saisonkräfte", "lt", 250, "person", modality="condition", dimension="employee_count"),
        F("annual_revenue", "Jahresumsatz", "lte", 50_000_000, "EUR/year", modality="condition", dimension="money"),
        F("balance_total", "Jahresbilanzsumme", "lte", 43_000_000, "EUR", modality="condition", dimension="money")],
        [REQUIRE(ALL("employee_count", ANY("annual_revenue", "balance_total")))],
        reason="Doc-04 S. 48: KMU-Voraussetzung lautet Beschäftigte <250 UND (Umsatz ≤50 Mio. EUR ODER Bilanz ≤43 Mio. EUR), nicht drei voneinander unabhängige Grenzen. Teilzeit/Saison anteilig.", kind="eligibility")
    a.add("2015-kmu-public-control", owners, [("doc-04", 48, [(11, 13)])], [
        F("public_capital_control", "Direkte/indirekte öffentliche Kontrolle am Kapital", "gte", 25, "percent", modality="condition"),
        F("public_vote_control", "Direkte/indirekte öffentliche Kontrolle an Stimmrechten", "gte", 25, "percent", modality="condition"),
        F("not_sme", "Unternehmen mit solcher öffentlicher Kontrolle als KMU anerkennen", "prohibited", modality="consequence")],
        [IF(ANY("public_capital_control", "public_vote_control"), "not_sme")],
        reason="Doc-04 S. 48: ≥25 % Kapital ODER Stimmrechte öffentlicher Stellen schließt die KMU-Einstufung aus.", kind="eligibility")
    a.add("2015-kmu-accounting", owners, [("doc-04", 48, [(35, 42)])], [
        F("latest_accounts", "Letzten Rechnungsabschluss als Bezugsstand verwenden"),
        F("partner_proportional", "Partnerunternehmen proportional nach höherem Beteiligungsanteil anrechnen", scope={"company_type": "partner"}),
        F("linked_full", "Verbundene Unternehmen vollständig anrechnen", scope={"company_type": "linked"}),
        F("revenue_estimate_exception", "Umsatz schätzen nur ohne gesetzliche Buchführungspflicht und ohne tatsächliche Bücher/Abschlüsse", "permitted", modality="exception")],
        reason="Doc-04 S. 48: Berechnungsbasis und Partner-/Verbundaggregation zusätzlich zur bloßen Schwellenprüfung erfasst.", kind="eligibility")
    a.add("2015-kmu-declarations", owners, [("doc-04", 48, [(44, 46)])], [
        F("not_in_difficulty", "Unternehmen befindet sich nicht in wirtschaftlichen Schwierigkeiten"),
        F("no_eu_recovery_order", "Keine EU-Rückforderungsanordnungen gegenüber dem Unternehmen"),
        F("declaration_accuracy", "Richtigkeit der Angaben bestätigen")],
        reason="Doc-04 S. 48: Drei ausdrücklich erforderliche Unternehmenserklärungen, keine ausfüllbaren Leerfelder als Auflagen übernommen.", kind="eligibility")


def audit_baseline(a):
    owners = a.owners("req-1d96b735e467552e")
    # The preceding heading plus three bullet fragments must be one complete rule.
    prefix = a.add("2015-baseline-context", owners, [("doc-04", 41, [(41, 56)])], [
        F("relevant_baseline", "Cross Compliance, Mindesttätigkeiten und fachlich verbundene Mindestanforderungen während der Verpflichtung beachten")],
        reason="Doc-04 S. 41: Unvollständige Einleitung und drei grammatische Fortsetzungen zu einem vollständigen Satz verbunden. Maßgeblich ist der direkte Zusammenhang mit der jeweiligen AUM-Verpflichtung.",
        rid="req-1d96b735e467552e", kind="baseline", partial=True)
    for rid in ("req-0e231f1eb55b0109", "req-79288eabbb742d36", "req-b2a84458ffe583c3"):
        a.retire(rid, [prefix["id"]], "Doc-04 S. 41: Satzfragmente in vollständige Baseline-Auflage integriert; keine isolierte Überschrift oder unvollständiger Aufzählungspunkt.")

    reason = "Doc-04 S. 41/42, historische Ausgabe Dezember 2014: Bisher nicht strukturierter Baseline-Abschnitt ergänzt. Gilt im in Abschnitt F genannten fachlichen Zusammenhang; externe geltende Vorschriften werden nicht aktualisiert oder hinzuerfunden."

    def base(slug, sources, specs, rules=(), *, partial=False, note=""):
        for spec in specs:
            spec.setdefault("scope", {}).update({"rule_scope": "historical_relevant_baseline", "context_requirement_id": prefix["id"]})
        return a.add(slug, owners, sources, specs, rules, reason=reason + note, kind="baseline", partial=partial)

    base("2015-idle-land-minimum", [("doc-04", 41, [(57, 70)])], [
        F("idle_land", "Fläche aus der Produktion genommen", "required", modality="condition"),
        F("mow_remove", "Aufwuchs mähen und Mähgut abfahren", temporal={"recurrence": "annual"}),
        F("shred_distribute", "Aufwuchs zerkleinern und ganzflächig verteilen", temporal={"recurrence": "annual"}),
        F("approved_deviation", "Naturschutz-/Umweltgründe und genehmigte abweichende Tätigkeit oder Zweijahresrhythmus", "required", modality="condition"),
        F("approved_second_year", "Genehmigter Tätigkeitsabstand", "lte", 2, "year", modality="exception")],
        [IF(ALL("idle_land", NOT("approved_deviation")), ANY("mow_remove", "shred_distribute")),
         IF("approved_deviation", "approved_second_year")], partial=True,
        note=" Weitere behördlich zu genehmigende Abweichungen erfordern nicht vollständig spezifizierte Einzelfallvoraussetzungen und bleiben im Text, ohne automatisch auslösbare Ausnahme.")
    base("2015-phosphate-content", [("doc-04", 41, [(75, 83)])], [
        F("organic_fertilizer_use", "Organische oder organisch-mineralische Düngemittel werden ausgebracht", "required", modality="condition"),
        F("phosphate_content", "Phosphatgehalt vor Ausbringung ermitteln und dokumentieren", temporal={"relation": "before", "event": "fertilizer_application"}),
        F("content_methods", "Zulässige Gehaltsfeststellung", "in", ["Kennzeichnung", "wissenschaftlich anerkannte Untersuchung", "empfohlenes Berechnungs-/Schätzverfahren", "Richtwerte"], kind="category")],
        [IF("organic_fertilizer_use", ALL("phosphate_content", "content_methods"))])
    base("2015-phosphate-soil-ban", [("doc-04", 41, [(85, 93)])], [
        F("flooded", "Überschwemmter Boden", "required", modality="condition"),
        F("saturated", "Wassergesättigter Boden", "required", modality="condition"),
        F("snow_depth", "Durchgängig vorhandene Schneedecke", "gt", 5, "cm", modality="condition", dimension="length"),
        F("frozen_no_thaw", "Gefrorener Boden ohne oberflächliches Auftauen im Tagesverlauf", "required", modality="condition"),
        F("apply_phosphate", "Düngemittel mit wesentlichem Phosphatgehalt ausbringen", "prohibited", modality="prohibition"),
        F("lime_low_p", "Phosphatgehalt des Kalkdüngers", "lt", 2, "percent", modality="condition", dimension="fertilizer_composition"),
        F("lime_frozen_exception", "Kalkdünger mit <2 % P2O5 auf gefrorenem Boden ausbringen", "permitted", modality="exception")],
        [IF(ANY("flooded", "saturated", "snow_depth", "frozen_no_thaw"), "apply_phosphate"),
         IF(ALL("frozen_no_thaw", "lime_low_p", NOT(ANY("flooded", "saturated", "snow_depth"))), "lime_frozen_exception")])
    base("2015-water-distance", [("doc-04", 41, [(95, 105)])], [
        F("boundary_equipment", "Streubreite entspricht Arbeitsbreite oder Gerät hat Grenzstreueinrichtung", "required", modality="condition"),
        F("ordinary_distance", "Regulärer Abstand Ausbringungsrand zur Böschungsoberkante", "gte", 3, "m", dimension="length"),
        F("boundary_distance", "Abstand bei geeigneter Grenzstreutechnik", "gte", 1, "m", dimension="length", modality="exception"),
        F("no_runoff", "Direkten Eintrag und Abschwemmen in oberirdische Gewässer vermeiden")],
        [IF("boundary_equipment", "boundary_distance"), IF(NOT("boundary_equipment"), "ordinary_distance"), REQUIRE("no_runoff")])
    # The 20 m extent defines the slope assessment; it is not a universal buffer.
    base("2015-steep-slope-phosphate", [("doc-04", 41, [(106, 132)])], [
        F("slope", "Durchschnittliche Hangneigung zum Gewässer innerhalb 20 m", "gt", 10, "percent", modality="condition", dimension="slope", scope={"assessment_distance_m": 20}),
        F("near_band", "Abstand bis 3 m zur Böschungsoberkante", "lt", 3, "m", modality="condition", dimension="length"),
        F("middle_band", "Abstandszone 3 bis 10 m", "between", 3, "m", max_value=10, modality="condition", dimension="length"),
        F("outer_band", "Abstandszone 10 bis 20 m", "between", 10, "m", max_value=20, modality="condition", dimension="length"),
        F("no_application", "Phosphatdüngemittel einschließlich Injektion im Nahbereich", "prohibited", modality="prohibition"),
        F("direct_injection", "Düngemittel mit geeigneter Technik direkt in Boden einbringen"),
        F("uncropped", "Unbestellte Ackerfläche", "required", modality="condition"),
        F("incorporate", "Düngemittel sofort einarbeiten", temporal={"relation": "immediately_after", "event": "fertilizer_application"}),
        F("row_width", "Reihenkultur mit Reihenabstand", "gte", 45, "cm", modality="condition", dimension="length"),
        F("developed_understory", "Entwickelte Untersaat vorhanden", "required", modality="condition"),
        F("crop_cover", "Ausreichende Bestandsentwicklung bei anderen Kulturen", "required", modality="condition"),
        F("mulch_direct", "Mit Mulch- oder Direktsaat bestellte Fläche", "required", modality="condition")],
        [IF(ALL("slope", "near_band"), "no_application"), IF(ALL("slope", "middle_band"), "direct_injection"),
         IF(ALL("slope", "outer_band", "uncropped"), "incorporate"),
         IF(ALL("slope", "outer_band", "row_width", NOT("developed_understory")), "incorporate"),
         IF(ALL("slope", "outer_band", NOT("uncropped"), NOT("row_width")), ANY("crop_cover", "mulch_direct"))], partial=True,
        note=" Randpunkte der im Original als '3 bis 10' und '10 bis 20' bezeichneten Zonen sind als Originalintervalle erhalten; keine erfundene Priorität bei exakt 10 m. Nicht als parzellenscharfer Vollzugsrechner freigegeben.")
    base("2015-steep-slope-manure", [("doc-04", 41, [(133, 140)]), ("doc-04", 42, [(2, 10)])], [
        F("solid_manure", "Festmist außer Geflügelkot auf stark geneigtem Acker", "required", modality="condition"),
        F("no_near_application", "Festmist innerhalb 3 m zur Böschungsoberkante ausbringen", "prohibited", modality="prohibition", scope={"distance_max_m": 3}),
        F("unplanted_band", "Unbestellte Fläche in der 3–20-m-Zone", "required", modality="condition", scope={"distance_min_m": 3, "distance_max_m": 20}),
        F("incorporate", "Festmist sofort einarbeiten"),
        F("wide_rows", "Reihenkultur in der 3–20-m-Zone mit Reihenabstand", "gte", 45, "cm", modality="condition", dimension="length"),
        F("understory", "Entwickelte Untersaat vorhanden", "required", modality="condition"),
        F("other_crops", "Andere bestellte Kulturen in der 3–20-m-Zone", "required", modality="condition"),
        F("developed_crop", "Ausreichende Bestandsentwicklung"),
        F("mulch_direct", "Fläche mit Mulch- oder Direktsaat bestellt")],
        [IF("solid_manure", "no_near_application"), IF(ALL("solid_manure", "unplanted_band"), "incorporate"),
         IF(ALL("solid_manure", "wide_rows", NOT("understory")), "incorporate"),
         IF(ALL("solid_manure", "other_crops"), ANY("developed_crop", "mulch_direct"))],
        note=" Die am Seitenwechsel unterbrochene Festmist-Regel wird mit beiden PDF-Abschnitten als ein zusammenhängender Quellentext erhalten.")
    base("2015-soil-analysis", [("doc-04", 42, [(12, 18)])], [
        F("phosphate_application", "Phosphatausbringung auf der Fläche", "gt", 30, "kg_P2O5/ha/year", modality="condition", dimension="nutrient_application"),
        F("plot_size", "Schlaggröße für Pflicht zur Bodenuntersuchung", "gte", 1, "ha", modality="condition", dimension="area"),
        F("determine_need", "Düngebedarf der Kultur feststellen"),
        F("sample_interval", "Höchster Abstand zwischen repräsentativen Bodenuntersuchungen", "lte", 6, "year"),
        F("approved_lab", "Phosphatgehalt durch zugelassenes Labor bestimmen")],
        [IF("phosphate_application", "determine_need"), IF(ALL("phosphate_application", "plot_size"), ALL("sample_interval", "approved_lab"))])
    base("2015-nutrient-balance", [("doc-04", 42, [(20, 44)])], [
        F("balance_deadline", "Nährstoffvergleich für das im Vorjahr geendete Düngejahr", "lte", "03-31", "date", temporal={"recurrence": "annual", "reference_period": "previous_fertilizer_year"}),
        F("balance_n_p", "Stickstoff-/Phosphatbilanz als Flächenbilanz oder aggregierte Einzelschlagbilanz erstellen und aufzeichnen"),
        F("special_crops", "Nur Zierpflanzen, Baumschulen, Rebschulen, Baumobst oder noch nicht ertragende Wein-/Obstdauerkulturen", "required", modality="condition"),
        F("exclusive_grazing", "Ausschließliche Weidehaltung", "required", modality="condition"),
        F("grazing_n", "Wirtschaftsdünger-Stickstoff bei ausschließlicher Weidehaltung", "lte", 100, "kg_N/ha/year", modality="condition", dimension="nutrient_application"),
        F("no_extra_n", "Keine zusätzliche Stickstoffdüngung", "required", modality="condition"),
        F("low_n", "Auf keinem Schlag Gesamtstickstoff über Schwelle", "lte", 50, "kg_N/ha/year", modality="condition", dimension="nutrient_application"),
        F("low_p", "Auf keinem Schlag Phosphat über Schwelle", "lte", 30, "kg_P2O5/ha/year", modality="condition", dimension="nutrient_application"),
        F("small_farm", "LF abzüglich ausdrücklich ausgenommener Flächen", "lt", 10, "ha", modality="condition", dimension="area"),
        F("special_crop_area", "Gemüse-, Hopfen- und Erdbeerfläche", "lte", 1, "ha", modality="condition", dimension="area"),
        F("manure_n", "Jährlicher Stickstoffanfall tierischer Wirtschaftsdünger im Betrieb", "lte", 500, "kg_N/year", modality="condition", dimension="nutrient_application"),
        F("exempt_balance", "Ausnahme vom Nährstoffvergleich", "permitted", modality="exception")],
        [{"kind": "unless", "body": ALL("balance_deadline", "balance_n_p"),
          "exception": ANY("special_crops", ALL("exclusive_grazing", "grazing_n", "no_extra_n"), ALL("low_n", "low_p"), ALL("small_farm", "special_crop_area", "manure_n"))},
         IF(ANY("special_crops", ALL("exclusive_grazing", "grazing_n", "no_extra_n"), ALL("low_n", "low_p"), ALL("small_farm", "special_crop_area", "manure_n")), "exempt_balance")],
        note=" Ausnahmen sind als Alternativen mit jeweils gemeinsam notwendigen Bedingungen modelliert; keine 10-ha-Obergrenze für die Förderung.")
    base("2015-fertilizer-equipment", [("doc-04", 42, [(46, 62)])], [
        F("recognized_technology", "Ausbringungsgeräte entsprechen allgemein anerkannten Regeln der Technik"),
        F("excluded_equipment", "Aufgeführte ungeeignete Ausbringungsgeräte", "in", ["Festmiststreuer ohne gesteuerte Mistzufuhr", "Gülle-/Jauchewagen mit freiem Auslauf", "nach oben strahlende zentrale Prallverteiler", "offene senkrechte Schleuderscheibe für unverdünnte Gülle", "Drehstrahlregner für unverdünnte Gülle"], kind="category", modality="condition"),
        F("ban_start", "Beginn des Geräteverbots", "eq", "2010-01-01", "date", modality="definition", temporal={"recurrence": "once"}),
        F("old_commissioning", "Inbetriebnahme für Übergangsregel", "lte", "2006-01-14", "date", modality="condition", temporal={"recurrence": "once"}),
        F("old_use_deadline", "Ende der belegten Übergangsnutzung", "lte", "2015-12-31", "date", modality="exception", temporal={"recurrence": "once"}),
        F("equipment_ban", "Mit aufgeführten Geräten Stoffe aufbringen", "prohibited", modality="prohibition"),
        F("commissioning_proof", "Rechtzeitige Inbetriebnahme geeignet belegen")],
        [IF(ALL("excluded_equipment", NOT("old_commissioning")), "equipment_ban"),
         IF(ALL("excluded_equipment", "old_commissioning"), ALL("old_use_deadline", "commissioning_proof"))])
    base("2015-record-retention", [("doc-04", 42, [(64, 67)])], [
        F("old_records", "Aufzeichnung aus Düngejahr bis einschließlich 2005", "lte", 2005, "calendar_year", modality="condition"),
        F("old_retention", "Aufbewahrung älterer Aufzeichnungen nach Ablauf des Düngejahrs", "gte", 9, "year"),
        F("new_records", "Aufzeichnung aus Düngejahr ab 2006", "gte", 2006, "calendar_year", modality="condition"),
        F("new_retention", "Aufbewahrung von Aufzeichnungen ab 2006 nach Ablauf des Düngejahrs", "gte", 7, "year")],
        [IF("old_records", "old_retention"), IF("new_records", "new_retention")])
    base("2015-psm-competence", [("doc-04", 42, [(69, 80)])], [
        F("competence_certificate", "Anwender benötigt Sachkundenachweis der zuständigen Behörde"),
        F("legacy_qualified", "Bereits bei Inkrafttreten am 14.02.2012 nach alten Regeln sachkundig", "required", modality="condition"),
        F("legacy_evidence_valid", "Alte Befähigungsnachweise im Übergangszeitraum anerkennen", "lte", "2015-11-26", "date", modality="exception", temporal={"recurrence": "once"})],
        [IF("legacy_qualified", "legacy_evidence_valid")])
    base("2015-psm-inspection", [("doc-04", 42, [(82, 98)])], [
        F("valid_inspection_sticker", "Benutzte Pflanzenschutz-Spritz-/Sprühgeräte regelmäßig prüfen und gültige Plakette führen"),
        F("inspection_interval", "Prüfturnus nach Geräteverordnung 2013", "lte", 3, "year"),
        F("existing_sticker", "Bei Inkrafttreten der neuen Verordnung schon Prüfplakette vorhanden", "required", modality="condition"),
        F("transition_extension", "Übergangsaufschub nach aufgedrucktem Kalenderhalbjahr", "eq", 1, "year", modality="exception")],
        [IF("existing_sticker", "transition_extension")], note=" Das Beispiel erstes Halbjahr 2014/2015 wird nicht als wiederkehrende allgemeine Frist extrahiert.")
    a.add("2015-illegal-work", owners, [("doc-04", 43, [(118, 127)])], [
        F("lookback", "Rückblick für rechtskräftige Geldbuße", "eq", 5, "year", modality="definition"),
        F("administrative_fine", "Schwelle rechtskräftige Geldbuße nach §404 Abs.2 Nr.3 SGB III", "gte", 2500, "EUR", modality="condition", dimension="money"),
        F("prison_sentence", "Schwelle Freiheitsstrafe nach genannten SchwarzArbG-Tatbeständen", "gt", 3, "month", modality="condition"),
        F("daily_fine_units", "Schwelle Geldstrafe nach genannten SchwarzArbG-Tatbeständen", "gt", 90, "daily_fine_unit", modality="condition")],
        reason="Doc-04 S. 43: Vier ausdrücklich genannte Schwellen erfasst. Die Verknüpfung der negierten Voraussetzungen steht im Original als 'oder'; ihre rechtliche Gesamtlogik ist nicht hinreichend eindeutig für eine automatische Förderfähigkeitsentscheidung. Keine stillschweigende Änderung zu 'und'.",
        kind="eligibility", status="reviewed_ambiguous", partial=True)


def audit_doc03(a):
    four = ["by-2014-b19-2022-reference", "by-2014-b43-2022-reference", "by-2014-b62-2022-reference", "by-2014-b63-2022-reference"]
    investments = ["by-2014-b49-2022", "by-2014-b56-2022", "by-2014-b59-investiv-2022"]
    reason = "Doc-03, Richtlinie vom 23.12.2021 ab 01.01.2022: Nur ausdrücklich zu dieser Ausgabe gehörenden Datensätzen zugeordnet. Keine Übernahme in Maßnahmen der beigefügten Übersichten 2011/2017 oder in doc-04 (2015)."

    def eligibility(slug, owners, *, alm=True, extra=False):
        facts = [
            F("farm_with_homestead", "Inhaber eines landwirtschaftlichen Betriebs mit Hofstelle", "required", modality="condition"),
            F("self_managed_lf", "Selbst bewirtschaftete LF einschließlich Teichflächen", "gte", 3, "ha", modality="condition", dimension="area"),
            F("horticulture_special", "Gartenbau- oder Sonderkulturbetrieb auch unter 3 ha", "required", modality="condition"),
            F("registered_viticulture", "In Weinbaukartei erfasster Weinbaubetrieb", "required", modality="condition"),
            F("public_authority", "Öffentlich-rechtliche Gebietskörperschaft oder Teilnehmergemeinschaft", "prohibited", modality="prohibition")]
        eligible = [ALL("farm_with_homestead", "self_managed_lf"), "horticulture_special", "registered_viticulture"]
        sources = [("doc-03", 9, [(6, 14)] if alm else [(6, 11), (13, 14)])]
        if alm:
            facts.append(F("alm_cooperative", "Alm- oder Weidegenossenschaft", "required", modality="condition"))
            eligible.append("alm_cooperative")
        if extra:
            sources.append(("doc-03", 33, [(7, 9)]))
            facts.append(F("conservation_provider", "Landschaftspflegeverband, Naturparkträger oder anerkannter Naturschutzverein", "required", modality="condition"))
            eligible.append("conservation_provider")
        return a.add(slug, owners, sources, facts, [REQUIRE(ALL(ANY(*eligible), "public_authority"))], reason=reason + " Zugangsgruppen sind Alternativen; 3 ha ist keine allgemeine Mindestgröße für alle Trägergruppen.", kind="eligibility")

    eligibility("2022-kulap-eligibility", four + investments[1:])
    eligibility("2022-b49-eligibility", investments[:1], extra=True)
    eligibility("2022-b60-base-eligibility", ["by-2014-b60-2022"], alm=False)
    a.add("2022-bavaria-area", four, [("doc-03", 9, [(26, 27)])], [
        F("land_region", "Förderfläche liegt in Bayern", "eq", "BY", kind="category")], reason=reason, kind="eligibility")
    a.add("2022-one-year", four, [("doc-03", 22, [(6, 10)])], [
        F("commitment_length", "Verpflichtungszeitraum der hier zugeordneten regulären KULAP-Maßnahme", "eq", 1, "year", scope={"time_basis": "calendar_year"})],
        reason=reason + " Die im selben Absatz genannten Ausnahmen B59/B36/B39 sind nicht auf B19/B43/B62/B63 übertragen.", kind="administrative")
    a.add("2022-application", four, [("doc-03", 18, [(21, 27)])], [
        F("ibalis_application", "Grundantrag ausschließlich online über iBALIS stellen"),
        F("announced_window", "Jährlich festgelegten Antragszeitraum einhalten", temporal={"recurrence": "annual"}),
        F("leaflet_acknowledgement", "Kenntnisnahme des veröffentlichten Maßnahmenmerkblatts bestätigen")],
        reason=reason + " Es wird kein in dieser PDF nicht genanntes konkretes Tagesdatum erfunden.", kind="administrative")
    a.add("2022-annual-payment", four, [("doc-03", 19, [(3, 11)])], [
        F("annual_payment", "Jährlichen ergänzenden Zahlungsantrag im Verpflichtungszeitraum einreichen", temporal={"recurrence": "annual"}),
        F("all_fields_animals", "Alle LF, beantragten nutzbaren Flächen und Tiere mit Maßnahmencodes angeben")], reason=reason, kind="administrative")
    a.add("2022-average-stock", [four[0]], [("doc-03", 19, [(31, 34)])], [
        F("annual_average_stock", "Maßgeblicher Viehbesatz als Durchschnitt des jeweiligen Verpflichtungsjahrs", "required", aggregation="annual_average")],
        reason=reason + " Keine unbekannte konkrete B19-Besatzobergrenze aus anderen Ausgaben übernommen.")
    a.add("2022-wholefarm-access", [four[0], four[1], four[3]], [("doc-03", 14, [(27, 32), (35, 38)])], [
        F("farm_area_increase", "LF-Zugang während der Verpflichtung", "required", modality="condition"),
        F("include_access", "Zusätzliche Fläche zu ursprünglichen Bedingungen für Restlaufzeit einbeziehen und im FNN mitteilen"),
        F("access_payment", "Entsprechende Zuwendung für einbezogenen Flächenzugang", "permitted", modality="permission")],
        [IF("farm_area_increase", ALL("include_access", "access_payment"))],
        reason=reason + " Zuvor isolierte Fußnote 2 mit der eigentlichen Regel §6.4 verbunden; sie ist keine eigenständige Auflage.",
        rid="req-29b626204fe95d19")
    a.add("2022-b62-access", [four[2]], [("doc-03", 14, [(21, 26), (33, 34)])], [
        F("no_fixed_plot_exception", "B62 gehört zu Einzelflächenmaßnahmen ohne festen Feldstücksbezug; Ausnahme von der allgemeinen Flächenzugangsbeschränkung", "permitted", modality="exception")],
        reason=reason + " Fußnote 1 mit Bezugssatz verbunden. Allein der Maßnahmentitel belegt keine zusätzlichen Detailbedingungen des Herbizidverzichts.",
        rid="req-63d64d3ae3ed2226", partial=True)
    a.add("2022-wholefarm-degression", [four[0], four[1], four[3]], [("doc-03", 22, [(26, 31)])], [
        F("first_100_ha", "Kürzung für den Flächenanteil bis einschließlich 100 ha", "eq", 0, "percent", modality="definition", dimension="payment_reduction", scope={"bracket_min_ha": 0, "bracket_max_ha": 100}),
        F("second_100_ha", "Kürzung für den Flächenanteil über 100 bis 200 ha", "eq", 10, "percent", modality="definition", dimension="payment_reduction", scope={"bracket_min_exclusive_ha": 100, "bracket_max_ha": 200}),
        F("above_200_ha", "Kürzung für den Flächenanteil über 200 ha", "eq", 20, "percent", modality="definition", dimension="payment_reduction", scope={"bracket_min_exclusive_ha": 200}),
        F("weighted_average", "Durchschnittlichen Kürzungsfaktor aus Flächenstaffel auf gesamte LF errechnen")],
        reason=reason + " Staffelung als flächengewichtete Berechnung erhalten; nicht 20 % pauschal auf jeden Betrieb über 200 ha.", kind="payment_condition")
    a.add("2022-kulap-minimum", four, [("doc-03", 23, [(1, 4)])], [
        F("annual_minimum", "Mindestförderbetrag je Antragsteller und Jahr einschließlich B60/B58", "gte", 250, "EUR/year", dimension="money"),
        F("prior_minimum_reached", "Mindestbetrag bereits in einem Vorjahr derselben Verpflichtung erreicht", "required", modality="condition"),
        F("minimum_exception", "Ausnahme von erneuter Erreichung der Mindestzuwendung", "permitted", modality="exception")],
        [{"kind": "unless", "body": "annual_minimum", "exception": "prior_minimum_reached"}, IF("prior_minimum_reached", "minimum_exception")],
        reason=reason, kind="payment_condition")
    a.add("2022-greening-deductions", four, [("doc-03", 23, [(11, 22)])], [
        F("eligible_ovf_measure", "Maßnahme auf ÖVF nach zeitgleicher Anlage 3 zulässig; diese Anlage muss geprüft sein", "required", modality="condition"),
        F("ovf_factor_03", "ÖVF-Gewichtungsfaktor 0,3", "eq", 0.3, "factor", modality="condition"),
        F("ovf_factor_10", "ÖVF-Gewichtungsfaktor 1,0", "eq", 1, "factor", modality="condition"),
        F("ovf_factor_15", "ÖVF-Gewichtungsfaktor 1,5", "eq", 1.5, "factor", modality="condition"),
        F("deduct_75", "ÖVF-Abzug bei Gewichtungsfaktor 0,3", "eq", 75, "EUR/ha/year", modality="consequence", dimension="payment_reduction"),
        F("deduct_250", "ÖVF-Abzug bei Gewichtungsfaktor 1,0", "eq", 250, "EUR/ha/year", modality="consequence", dimension="payment_reduction"),
        F("deduct_380", "ÖVF-Abzug bei Gewichtungsfaktor 1,5", "eq", 380, "EUR/ha/year", modality="consequence", dimension="payment_reduction"),
        F("already_deducted", "B43–B46: 20 EUR/ha sowie B59 Flächenförderung: 510 EUR/ha bereits pauschal im Satz berücksichtigt; kein erneuter Abzug", "required", modality="definition")],
        [IF(ALL("eligible_ovf_measure", "ovf_factor_03"), "deduct_75"), IF(ALL("eligible_ovf_measure", "ovf_factor_10"), "deduct_250"), IF(ALL("eligible_ovf_measure", "ovf_factor_15"), "deduct_380")],
        reason=reason + " Die Liste zulässiger ÖVF-Maßnahmen wird auf die nicht mitgelieferte zeitgleiche Anlage 3 verwiesen; daraus werden keine neuen Kombinationszulässigkeiten errechnet. Bereits erfolgte Pauschalabzüge bleiben als solche gekennzeichnet.",
        kind="payment_condition", partial=True)

    # Split long investment source blocks at complete subsection boundaries.
    b49 = ["by-2014-b49-2022"]
    b56 = ["by-2014-b56-2022"]
    b59 = ["by-2014-b59-investiv-2022"]
    b60 = ["by-2014-b60-2022"]
    a.add("2022-b49-time", b49, [("doc-03", 33, [(12, 18)])], [
        F("renewal_periods", "Aufeinanderfolgende Erneuerungsperioden", "lte", 5, "period"),
        F("approval_period", "Bewilligungszeitraum ab Zugang des Bescheids", "eq", 5, "year", temporal={"start_event": "approval_notice_receipt"}),
        F("renewal_start", "Beginn jährlicher Erneuerungsperiode", "gte", "10-01", "date", temporal={"recurrence": "annual", "season_crosses_year": True}),
        F("renewal_end", "Ende Erneuerungsperiode: 28. bzw. 29. Februar", "lte", "02-29", "date", temporal={"recurrence": "annual", "non_leap_date": "02-28", "season_crosses_year": True}),
        F("retention", "Erhalt nach Ende der letzten Erneuerungsperiode", "gte", 5, "year", temporal={"start_event": "last_renewal_period_end"})],
        reason=reason + " Bewilligungsdauer, Arbeitsfenster und anschließende Zweckbindung getrennt. Fünf Jahre Bewilligung sind keine alternative fünfjährige Erhaltung ab Antrag.", rid="req-a7aabb36b50b5b3a")
    a.add("2022-b49-plot", b49, [("doc-03", 33, [(23, 32)])], [
        F("project_area", "Mindestgröße der Vorhabenfläche", "gte", 0.01, "ha", dimension="area"),
        F("lf_location", "Hecke/Feldgehölz auf landwirtschaftlich genutzter oder nutzbarer Fläche", "required", modality="condition"),
        F("consolidation_adjacent", "In Flurneuordnung angelegte/gesicherte Hecke unmittelbar an LF angrenzend", "required", modality="condition"),
        F("vnp_area", "Fläche in VNP-Förderkulisse", "required", modality="condition"),
        F("unb_agreement", "Zuwendung mit zuständiger uNB abstimmen"),
        F("renewal_right", "Berechtigung zur Heckenerneuerung umfasst alle Erneuerungsperioden")],
        [REQUIRE(ALL("project_area", ANY("lf_location", "consolidation_adjacent"), "renewal_right")), IF("vnp_area", "unb_agreement")], reason=reason, kind="eligibility")
    a.add("2022-b49-concept", b49, [("doc-03", 34, [(1, 3)])], [F("certified_concept", "Konzept eines zertifizierten Erstellers mit notwendigen Maßnahmen je Erneuerungsperiode")], reason=reason)
    a.add("2022-b49-application", b49, [("doc-03", 34, [(16, 20)])], [
        F("application_deadline", "Grundantrag B49", "lte", "06-30", "date", temporal={"recurrence": "annual"}),
        F("declare_hedges", "Konzeptgemäß abschnittsweise zu erneuernde Hecken/Feldgehölze im Antrag angeben"),
        F("selection", "Auswahlverfahren erfolgreich durchlaufen")], reason=reason, kind="administrative")
    a.add("2022-b49-payment-request", b49, [("doc-03", 34, [(22, 26)])], [
        F("payment_deadline", "Zahlungsantrag nach jeweiliger Erneuerungsperiode", "lte", "03-15", "date", temporal={"recurrence": "annual", "reference_event": "preceding_renewal_period"}),
        F("finished_extent", "Abschließend erneuerten Umfang der jeweiligen Periode im Zahlungsantrag melden")], reason=reason, kind="administrative")
    a.add("2022-investment-deviation", b49 + b56 + b59,
        [("doc-03", 34, [(10, 14)]), ("doc-03", 37, [(5, 9)]), ("doc-03", 40, [(2, 6)])], [
        F("payment_discrepancy", "Abweichung beantragter zu zuwendungsfähiger Zahlung", "gt", 10, "percent", modality="condition", dimension="payment_discrepancy"),
        F("article_63", "Regeln des Art.63 Durchführungsverordnung (EU)809/2014 anwenden", modality="consequence")],
        [IF("payment_discrepancy", "article_63")],
        reason=reason + " >10 % ist eine Zahlungsabweichung mit Rechtsfolgenverweis, keine zu bewirtschaftende Flächenquote. Identische 2022-Regel für drei Investitionsmaßnahmen mit drei belegten Fundstellen.", kind="administrative", partial=True)
    a.retire("req-07e985a1442a9df0", ["req-v4-byh-2022-b49-plot", "req-a7aabb36b50b5b3a"], "Redundante B49-Kurzauflage durch vollständige, getrennt belegte Flächen- und Zeitregel ersetzt.")

    a.add("2022-b56-time", b56, [("doc-03", 36, [(7, 10)])], [
        F("approval_period", "Bewilligungszeitraum ab Zugang des Bescheids", "eq", 2, "year", temporal={"start_event": "approval_notice_receipt"}),
        F("wall_retention", "Erhalt der geförderten Steinmauer ab Auszahlung", "gte", 5, "year", temporal={"start_event": "payment"})],
        reason=reason + " Bewilligungszeitraum und Zweckbindung sind verschiedene Zeitgrößen; doppelte bzw. falsch beschriftete Dauerfakten entfernt.", rid="req-7d7a8909b3ae0f99")
    a.add("2022-b56-eligibility", b56, [("doc-03", 36, [(15, 29)])], [
        F("mapped_vineyard", "Mauer innerhalb/an genutzter, durch LWG kartierter Steil- oder Terrassen-Rebfläche"),
        F("use_right", "Nutzungsrecht an anliegender Rebfläche"),
        F("restructuring_lookback", "Ausschluss bei Förderung der Mauer durch Rebumstrukturierung innerhalb Rückblick", "eq", 5, "year", modality="condition", temporal={"relation": "before", "event": "application"}),
        F("ongoing_consolidation_retention", "Ausschluss bei noch laufender Zweckbindung aus Flurneuordnungsförderung", "prohibited", modality="prohibition"),
        F("lwg_concept", "LWG-Sanierungskonzept mit notwendigem Wiederaufbauumfang")],
        reason=reason + " Fünf Jahre frühere Förderung ist eine Ausschluss-Rückschau, keine zusätzliche Pflegefrist.", kind="eligibility")
    a.add("2022-b56-minimum", b56, [("doc-03", 36, [(31, 32)])], [
        F("minimum_payment", "Mindestzuwendung je Antragsteller", "gte", 500, "EUR", dimension="money")],
        reason=reason + " 500 EUR ist die Mindestzuwendung für B56; nicht mit Mindestinvestitionsvolumen von B59 verwechselt.", kind="payment_condition")
    a.add("2022-b56-flurneuordnung", b56, [("doc-03", 37, [(2, 3)])], [
        F("consolidation_priority", "Wiederaufbauförderung im Flurneuordnungsverfahren ist vorrangig")], reason=reason, kind="payment_condition")
    a.add("2022-b56-application", b56, [("doc-03", 37, [(11, 17)])], [
        F("application_authority", "Antrag und Bewilligung bei LWG", "eq", "LWG", kind="category"),
        F("application_deadline", "B56-Grundantrag", "lte", "06-30", "date", temporal={"recurrence": "annual"}),
        F("wall_declaration", "Zu fördernde Mauern im Antrag angeben"),
        F("selection", "Auswahlverfahren erfolgreich durchlaufen")], reason=reason, kind="administrative")
    a.add("2022-b56-payment-request", b56, [("doc-03", 37, [(19, 21)])], [
        F("payment_request_deadline", "Zahlungsantrag nach Abschluss spätestens nach Bewilligung", "lte", 2, "year", temporal={"start_event": "approval"}),
        F("completion_payment", "Zahlungsantrag/Verwendungsnachweis nach Abschluss vorlegen")], reason=reason, kind="administrative")
    a.retire("req-9ba5994f1d9cf3e6", ["req-7d7a8909b3ae0f99"], "Redundante B56-Kurzauflage enthielt dieselben Zeitwerte doppelt und bezeichnete die Bewilligung zusätzlich als Verpflichtungszeitraum.")

    a.add("2022-b59-time", b59, [("doc-03", 38, [(16, 19)])], [
        F("approval_period", "Individuell festgelegter Bewilligungszeitraum", "eq", 2, "year"),
        F("retention", "Zweckbindung ab Auszahlung", "eq", 5, "year", temporal={"start_event": "payment"})],
        reason=reason + " Zwei Jahre Bewilligung werden nicht länger als zweijährige Erhaltung geführt.", rid="req-b6edd285873f5d93")
    a.add("2022-b59-kmu", b59, [("doc-03", 38, [(8, 13)])], [
        F("sme", "KMU nach Anhang I der Verordnung (EU)702/2014"),
        F("difficulty", "Unternehmen in Schwierigkeiten", "prohibited", modality="prohibition"),
        F("recovery_noncompliance", "Nichtbefolgung offener EU-Rückforderungsanordnung", "prohibited", modality="prohibition")],
        reason=reason + " Konkrete Schwellen aus der abweichend datierten 2014-KMU-Anlage werden nicht als Quellenbeleg für 2022 übernommen.", kind="eligibility")
    a.add("2022-b59-soil-water", b59, [("doc-03", 38, [(25, 34)])], [
        F("soil_water_project", "Projektziel Boden-/Wasserschutz", "required", modality="condition"),
        F("ale_assistance", "ALE eingerichtet/geförderte fachliche Projektbegleitung"),
        F("bodenstaendig_area", "Strukturelement auf genutzter/nutzbarer LF im festgelegten boden:ständig-Projektgebiet"),
        F("bodenstaendig_origin", "Element im Rahmen eines boden:ständig-Projekts entwickelt")],
        [IF("soil_water_project", ALL("ale_assistance", "bodenstaendig_area", "bodenstaendig_origin"))], reason=reason, kind="eligibility")
    a.add("2022-b59-biodiversity", b59, [("doc-03", 39, [(1, 8)])], [
        F("biodiversity_project", "Projektziel Steigerung der Artenvielfalt", "required", modality="condition"),
        F("agri_advice_concept", "Fachliche Beratung und Konzept durch Landwirtschaftsverwaltung"),
        F("lf_element", "Strukturelement auf landwirtschaftlich genutzter oder nutzbarer Fläche"),
        F("implementation_right", "Berechtigung zur Durchführung der Maßnahme")],
        [IF("biodiversity_project", ALL("agri_advice_concept", "lf_element")), REQUIRE("implementation_right")], reason=reason, kind="eligibility")
    a.add("2022-b59-costs", b59, [("doc-03", 39, [(13, 43)])], [
        F("eligible_costs", "Zuwendungsfähige Ausgaben", "in", ["notwendige Ausführung", "beauftragte fachliche Vorbereitung", "Kostenberechnung/Ausschreibung", "Bauleitung/Abnahme/Abrechnung", "Dokumentation"], kind="category", modality="definition"),
        F("excluded_costs", "Als zuwendungsfähig geltend gemachte Ausgaben", "not_in", ["Eigenleistungen", "Genehmigungsgebühren", "Geldbeschaffungskosten/Zinsen", "Umsatzsteuer", "Preisnachlässe", "von Dritten zu tragende Ausgaben", "Entwicklungs-/Unterhaltungspflege"], kind="category", modality="prohibition"),
        F("minimum_investment", "Mindestinvestitionsvolumen je Antragsteller", "gte", 500, "EUR", dimension="money"),
        F("grant_rate", "Fördersatz auf zuwendungsfähige Ausgaben", "eq", 80, "percent", modality="definition", dimension="payment_rate")],
        reason=reason + " Mindestinvestition 500 EUR wird von einer Mindestprämie unterschieden; 80 % bezieht sich nur auf zuwendungsfähige Ausgaben.", kind="payment_condition")
    a.add("2022-b59-application", b59, [("doc-03", 40, [(8, 25)])], [
        F("ale_authority", "Antrags- und Bewilligungsbehörde", "eq", "ALE", kind="category"),
        F("year_round", "Grundantrag ganzjährig mit amtlichem Formblatt möglich", "permitted", modality="permission"),
        F("application_details", "Antrag nennt KMU-Name/-Größe, Vorhaben mit Beginn/Ende, Standort, Ausgaben und benötigte öffentliche Finanzierung")], reason=reason, kind="administrative")
    a.add("2022-b59-payment-request", b59, [("doc-03", 40, [(27, 29)])], [
        F("payment_request_deadline", "Zahlungsantrag nach Abschluss spätestens nach Bewilligung", "lte", 2, "year", temporal={"start_event": "approval"}),
        F("completion_payment", "Zahlungsantrag/Verwendungsnachweis nach Abschluss vorlegen")], reason=reason, kind="administrative")
    a.add("2022-b59-early-start", b59, [("doc-03", 40, [(31, 32)])], [
        F("ale_early_consent", "ALE stimmt vorzeitigem Beginn vor Bewilligung zu", "required", modality="condition"),
        F("early_start", "Vor Bewilligung beginnen", "permitted", modality="permission"),
        F("preparation_exclusion", "Vorbereitende Antragsmaßnahmen gelten nicht als Maßnahmenbeginn", "required", modality="definition")],
        [IF("ale_early_consent", "early_start")], reason=reason, kind="administrative")

    a.add("2022-b60-eligibility", b60, [("doc-03", 27, [(15, 31)])], [
        F("sme", "KMU gemäß genannter beihilferechtlicher Definition"),
        F("active_farmer", "Aktiver Betriebsinhaber nach Art.9 Abs.1 Verordnung (EU)1307/2013"),
        F("excluded_applicants", "Zuwendungsberechtigter Antragsteller", "not_in", ["Alm-/Weidegenossenschaften", "Unternehmen in Schwierigkeiten", "Nichtbefolger einer EU-Rückforderungsanordnung"], kind="category", modality="prohibition")],
        reason=reason, rid="req-a09a92790b49d20c", kind="eligibility")
    a.add("2022-b60-time", b60, [("doc-03", 27, [(34, 35)])], [
        F("commitment_period", "Verpflichtungszeitraum Sommerweidehaltung", "eq", 1, "year", scope={"time_basis": "calendar_year"}),
        F("individual_approval", "Bewilligungszeitraum gemäß Antrag individuell festlegen")],
        reason=reason, rid="req-0c9ab274244f848d", kind="administrative")
    a.add("2022-b60-cattle", b60, [("doc-03", 28, [(5, 9)])], [
        F("animal_species", "Nur Rinder zuwendungsfähig", "in", ["cattle"], kind="category", animal_types=["cattle"], animal_labels=["Rinder"]),
        F("ownership", "Rinder im Eigentum des Antragstellers", "required", modality="condition"),
        F("contract_rearing", "Rinder durch mehrjährige Vertragsaufzucht gebunden", "required", modality="condition"),
        F("long_term_use", "Rinder langfristig zur Nutzung überlassen", "required", modality="condition"),
        F("temporary_transfer", "Vorübergehende Abgabe an andere Halter bleibt förderunschädlich", "permitted", modality="exception")],
        [REQUIRE(ALL("animal_species", ANY("ownership", "contract_rearing", "long_term_use")))], reason=reason)
    a.add("2022-b60-minimum", b60, [("doc-03", 28, [(11, 13)])], [
        F("minimum_payment", "Mindestbetrag je Antragsteller unter Anrechnung Teil II und B58", "gte", 250, "EUR", dimension="money")], reason=reason, kind="payment_condition")
    a.add("2022-b60-annual-application", b60, [("doc-03", 28, [(23, 33)]), ("doc-03", 29, [(1, 2)])], [
        F("annual_mfa", "Antrag jährlich im Mehrfachantrag stellen", temporal={"recurrence": "annual"}),
        F("application_content", "Antrag benennt KMU-Name/-Größe, Vorhabenzeitraum/-standort und benötigten Beihilfebetrag")],
        reason=reason + " Letzten Aufzählungspunkt der Folgeseite mit gleichem Quellentext verbunden.", kind="administrative")
    for rid in ("req-5329966199f69c7a", "req-f25ea74fb1a7608d"):
        a.edit_model(rid, [
            F("existing_organic_ban", "Auf der Fläche gilt bereits ganzjährig ein Gülle-/organisches Düngeverbot", "required", modality="condition"),
            F("mineral_fertilizer", "Mineraldünger ausbringen", "prohibited", modality="prohibition"),
            F("chemical_pesticide", "Chemische Pflanzenschutzmittel anwenden", "prohibited", modality="prohibition")],
            [REQUIRE(ALL("existing_organic_ban", "mineral_fertilizer", "chemical_pesticide"))],
            "Doc-03 S. 43, Übersicht 2012–2016 vom 20.12.2011: Z10/Z20 enthalten sowohl Mineraldünger- als auch chemisches Pflanzenschutzmittelverbot. Das bereits bestehende ganzjährige organische Düngeverbot ist Zugangsbedingung; keine 2022-Regel übertragen.")
    a.edit_model("req-60af4cd3ce17bd8c", [
        F("mowing_deadline", "Mahd spätestens einschließlich 15. Juni", "lte", "06-15", "date", temporal={"recurrence": "annual", "inclusive": True}),
        F("rest_end", "Bewirtschaftungsruhe mindestens bis einschließlich 15. September", "gte", "09-15", "date", temporal={"recurrence": "annual", "inclusive": True}),
        F("management_rest", "Bewirtschaftungsruhe im Anschluss an die Mahd einhalten", temporal={"end_month_day": "09-15", "end_inclusive": True})], [],
        "Doc-03 S. 43, Ausgabe 2011 für 2012–2016: 'Ruhe bis einschließlich 15.09.' bedeutet Ruhe bis zu diesem Tag beibehalten, nicht beliebig früher beenden. Doppelte Kurzauflage entfällt.")
    a.retire("req-0372665f05380729", ["req-60af4cd3ce17bd8c"], "Dieselbe G29/E29-Mahd-/Ruhe-Regel war mit doppelten und gegenläufigen Datumsoperatoren vorhanden; vollständigen Originalbeleg erhalten.")
    a.bind(a.rs["req-60af4cd3ce17bd8c"], a.owners("req-60af4cd3ce17bd8c"))


def audit_2022_pond_editions(a):
    b58 = "by-2014-b58-2022-reference"
    vnp = "by-2014-vnp-teiche-2022-group"
    common = [b58, vnp]
    for mid, program, code, title, phrase, family, scope in [
        (b58, "KULAP", "B58", "Extensive Teichwirtschaft", "Extensive Teichwirtschaft", "extensive-aquaculture", "edition_reference"),
        (vnp, "VNP", None, "Biotoptyp Teiche – allgemeine Bestimmungen 2022", "Biotoptyp Teiche (VNP)", "vnp-pond-general", "program_group")]:
        if mid in a.ms:
            raise AssertionError((mid, "New source-reference ID already exists without V4 applied marker"))
        title_ref = a.phrase_source(mid + "-title", "doc-03", 30, 1, phrase)
        code_refs = [a.phrase_source(mid + "-code", "doc-03", 30, 1, "B58")] if code else []
        m = {"id": mid, "region": "BY", "period_id": "p2014", "edition": "23.12.2021 · Richtlinie ab 01.01.2022",
            "program": program, "code": code, "title": title, "family_id": family,
            "summary": "Belegte allgemeine Bestimmungen der AUM-Richtlinie ab 2022; zeitgleiche Detailmerkblätter und Fördersätze sind in dieser PDF nicht enthalten.",
            "payments": [], "payment_information": {"status": "not_stated_in_source", "source_refs": [title_ref],
                "reason": "Die Richtlinie nennt Mindestzuwendungen, aber keinen Fördersatz für diesen Datensatz. Mindestbetrag ist keine Förderprämie."},
            "classifications": [], "classification_hints": {"capri": [], "jrc_practices": ["Teichbewirtschaftung"]},
            "source_documents": ["doc-03"], "extraction_status": "partial", "status": "partial",
            "record_scope": scope, "requirement_ids": [], "title_source_refs": [title_ref], "code_source_refs": code_refs,
            "summary_source_refs": [title_ref], "animal_source_refs": {},
            "quality_notes": ["Teilfassung aus der 2022-Richtlinie: kein aus 2015/2018 übernommener Fördersatz und keine übernommenen Bewirtschaftungsgrenzen.",
                "Die zeitgleichen referenzierten Detailmerkblätter fehlen im vorliegenden PDF-Bestand; kein Anspruch auf vollständige Maßnahmenbedingungen.",
                "Für diese neue Teilfassung wurde noch keine gesonderte CAPRI-/JRC-Zuordnung vorgenommen."]}
        if code is None:
            m["quality_notes"].append("Allgemeiner VNP-Regelungsbereich, keine einzelne codierte Maßnahme. Die Ausgabe nennt hier keine H41–H45-Einzelcodes; solche Codes werden nicht ergänzt.")
        a.ms[mid] = m
        for field, refs in [("title", [title_ref]), ("summary", [title_ref]), ("code", code_refs)]:
            for aid in refs:
                a.ann[aid]["owners"].append({"measure_id": mid, "field_id": field, "kind": field, "label": title if field != "code" else code})
        a.entries.append({"measure_id": mid, "action": "create_source_edition_reference", "record_scope": scope,
            "reason": "Doc-03 S. 30–32 belegen eine eigene 2022-Teilfassung; keine editionsfremde Zuordnung in 2015-Daten.", "payments": "not_stated"})
    reason = "Doc-03 S. 30–32, eigenständige Ausgabe ab 2022: Inhalt unmittelbar belegt; keine Teichprämien, Besatzgrenzen oder Einzelcodes aus 2015 ergänzt."
    a.add("2022-b58-beneficiary", [b58], [("doc-03", 30, [(7, 10)])], [
        F("pond_operator", "Bewirtschafter von Teichen unabhängig von der Größe der gesamten Teichfläche")], reason=reason, kind="eligibility")
    a.add("2022-vnp-pond-beneficiary", [vnp], [("doc-03", 30, [(7, 8), (12, 17)])], [
        F("pond_beneficiaries", "Zuwendungsberechtigte Teichbewirtschafter einschließlich ihrer Zusammenschlüsse", "in",
          ["Teichbewirtschafter", "Zusammenschlüsse einschließlich Jagdgenossenschaften", "anerkannte Naturschutzvereine", "Landschaftspflegeverbände", "satzungsgemäße Naturschutz-/Landschaftspflegeverbände und -vereine"], kind="category"),
        F("no_holding_size_threshold", "Berechtigung unabhängig von der Größe der gesamten Teichfläche")], reason=reason, kind="eligibility")
    a.add("2022-pond-sme", common, [("doc-03", 30, [(18, 23)])], [
        F("sme", "KMU gemäß Anhang I Verordnung (EU)1388/2014"),
        F("difficulty", "Unternehmen in Schwierigkeiten", "prohibited", modality="prohibition"),
        F("recovery_noncompliance", "Nichtbefolgung einer EU-Rückforderungsanordnung", "prohibited", modality="prohibition")], reason=reason, kind="eligibility")
    a.add("2022-pond-duration", common, [("doc-03", 30, [26])], [
        F("commitment_duration", "Bewilligungs- und Verpflichtungszeitraum", "eq", 5, "year", scope={"time_basis": "calendar_year"})], reason=reason)
    a.add("2022-pond-source-scope", common, [("doc-03", 30, [(29, 31)])], [],
        reason=reason + " Verweis auf zeitgleiches allgemeines Maßnahmenmerkblatt und zusätzlich B58-Merkblatt. Diese Anhänge sind im vorliegenden PDF nicht beigefügt; Ausgabe 2015 ist kein Ersatz.",
        status="reviewed_context", kind="source_context", partial=True)
    a.add("2022-vnp-pond-area-scope", [vnp], [("doc-03", 31, [(2, 4)])], [
        F("eligible_area_scope", "VNP-Teiche nur innerhalb der im zeitgleichen Maßnahmenmerkblatt näher bestimmten Gebietskulissen")],
        reason=reason + " Die konkreten Kulissen sind in der fehlenden zeitgleichen Anlage definiert; keine 2015-Kulissen als Vollregel übernommen.", kind="eligibility", partial=True)
    a.add("2022-pond-minimum-plot", common, [("doc-03", 31, [5])], [
        F("minimum_plot", "Mindestgröße eines beantragten Feldstücks", "gte", 0.05, "ha", dimension="area")],
        reason=reason + " 0,05 ha bezieht sich auf das Feldstück, nicht auf eine Mindestgröße des Unternehmens.", kind="eligibility")
    for mid, slug, first, last, amount, credit in [
        (b58, "b58", 7, 9, 250, "KULAP Teil II und B60 Teil IV"),
        (vnp, "vnp", 10, 12, 100, "VNP Teil III")]:
        a.add(f"2022-{slug}-pond-minimum-payment", [mid], [("doc-03", 31, [(first, last), (13, 14)])], [
            F("minimum_payment", f"Mindestzuwendung je Antragsteller/Jahr; Anrechnung {credit}", "gte", amount, "EUR/year", dimension="money"),
            F("prior_minimum", "Mindestförderbetrag in einem Vorjahr derselben Verpflichtung bereits erreicht", "required", modality="condition")],
            [{"kind": "unless", "body": "minimum_payment", "exception": "prior_minimum"}],
            reason=reason + " Mindestzuwendung bleibt Fördervoraussetzung und wird nicht als Fördersatz gespeichert.", kind="payment_condition")
    a.add("2022-pond-application", common, [("doc-03", 31, [(19, 29)])], [
        F("application_details", "Antrag enthält KMU-Name/-Größe, Vorhaben mit Beginn/Ende, Standort, Zuschussart und benötigten Beihilfebetrag")], reason=reason, kind="administrative")
    a.add("2022-pond-sanctions-reference", common, [("doc-03", 31, [(16, 17)])], [],
        reason=reason + " Ahndungsverweis auf Art.18,19,35 VO(EU)640/2014 ist geprüft, aber kein in dieser Quelle ausformulierter Sanktionstatbestand.",
        kind="source_context", status="reviewed_context", partial=True)
    a.add("2022-pond-publication", common, [("doc-03", 31, [(31, 35)]), ("doc-03", 32, [(1, 3)])], [
        F("single_aid_publication", "Schwelle für Veröffentlichung von Einzelbeihilfeinformationen", "gt", 30000, "EUR", modality="condition", dimension="administrative_publication",
          actor={"id": "grant_authority", "label": "Bewilligungsstellen"})],
        reason=reason + " Veröffentlichungspflicht der Stellen, keine Prämienobergrenze des Bewirtschafters. Seitenübergreifende Aufzählung vollständig verbunden.",
        kind="source_context", status="reviewed_context", partial=True)
    a.add("2022-pond-authority-records", common, [("doc-03", 32, [(5, 8)])], [
        F("authority_retention", "Bewilligungsstellen bewahren elektronische Listen nach Außerkraftsetzung der Richtlinie auf", "gte", 10, "year",
          actor={"id": "grant_authority", "label": "Bewilligungsstellen"}, temporal={"start_event": "guideline_expiry"})],
        reason=reason + " Der Behördenadressat ist ausdrücklich erfasst; diese Aufbewahrung ist keine zehnjährige betriebliche Bewirtschaftungsverpflichtung.",
        kind="source_context", status="reviewed_context")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    prior_path = args.root / "docs/audit_v4/by_historical_patch.json"
    if prior_path.exists():
        prior = json.loads(prior_path.read_text(encoding="utf-8"))
        if prior.get("applied") and prior.get("version") == VERSION and prior.get("method") == METHOD:
            print(json.dumps({"status": "already_applied", "version": VERSION,
                              "report": str(prior_path), "previous_values_preserved": True}, ensure_ascii=False, indent=2))
            return
    audit = Audit(args.root)
    fix_variants(audit)
    audit_doc02(audit)
    audit_b58(audit)
    audit_kmu(audit)
    audit_baseline(audit)
    audit_doc03(audit)
    audit_2022_pond_editions(audit)
    print(json.dumps(audit.finish(args.apply), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
