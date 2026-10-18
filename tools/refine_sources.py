#!/usr/bin/env python3
"""Repair reviewed source continuations and refine PDF highlights without editing PDFs.

Requires PyMuPDF for authoring only. The dashboard itself has no such dependency.
Dry-run and apply are mutually exclusive. The reviewed repair manifest contains
original text hashes; no arbitrary neighbouring requirements are automatically merged.
All positions are PDF points, top-left origin, on the original physical page.
"""
from __future__ import annotations

import argparse
import collections
import copy
import hashlib
import json
import math
from pathlib import Path
import re
import unicodedata

import fitz


VERSION = "source-refinement-v2.2"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def stable_unique(values):
    return list(dict.fromkeys(values))


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def normalized(text):
    return "".join(c for c in unicodedata.normalize("NFKD", text).casefold()
                   if c.isalnum() or c in ".,/%§€:+()[]")


def text_repairs(root, requirements, annotations, measures, report):
    manifest = read(root / "tools/source_repairs.json")
    by_id = {r["id"]: r for r in requirements}
    owners = collections.defaultdict(set)
    for m in measures:
        for rid in m["requirement_ids"]:
            owners[rid].add(m["id"])
    aliases, groups = {}, []
    for group in manifest["merge_groups"]:
        ids = group["ids"]
        if not all(rid in by_id for rid in ids):
            if ids[0] in by_id and set(ids[1:]) <= set(by_id[ids[0]].get("merged_requirement_ids", [])):
                continue
            raise ValueError(f"Repair inputs missing: {ids}")
        parts = [by_id[rid] for rid in ids]
        for part, expected in zip(parts, group["expected_sha256"]):
            if sha(part["text"]) != expected:
                raise ValueError(f"Text changed since reviewed repair: {part['id']}")
        owner_sets = {tuple(sorted(owners[rid])) for rid in ids}
        if len(owner_sets) > 1 and not group.get("allow_owner_union"):
            raise ValueError(f"Different measure assignments require review: {ids}")
        target = copy.deepcopy(parts[0])
        target["source_fragments"] = [
            {"original_requirement_id": p["id"], "text": p["text"],
             "source_refs": p.get("source_refs", []), "kind": p.get("kind")}
            for p in parts]
        target["source_refs"] = stable_unique(s for p in parts for s in p.get("source_refs", []))
        target["constraints"] = []
        known_constraints = set()
        for p in parts:
            for c in p.get("constraints", []):
                key = json.dumps(c, sort_keys=True, ensure_ascii=False)
                if key not in known_constraints:
                    known_constraints.add(key)
                    target["constraints"].append(c)
        text, segments = parts[0]["text"], []
        segments.append({"start": 0, "end": len(text), "source_refs": parts[0].get("source_refs", []),
                         "original_requirement_id": parts[0]["id"]})
        for p, mode in zip(parts[1:], group["join_modes"]):
            if mode == "dehyphenate":
                if not text.endswith("-"):
                    raise ValueError("Expected hyphenated source continuation")
                text = text[:-1]
                segments[-1]["end"] -= 1
                sep = ""
            elif mode == "concat":
                sep = ""
            elif mode == "newline":
                sep = "\n"
            else:
                sep = " "
            start = len(text) + len(sep)
            text += sep + p["text"]
            segments.append({"start": start, "end": len(text), "source_refs": p.get("source_refs", []),
                             "original_requirement_id": p["id"]})
        target.update(text=text, source_segments=segments, merged_requirement_ids=ids[1:],
                      source_repair={"method": "reviewed_continuation", "version": VERSION,
                                     "reason": group["reason"]})
        by_id[ids[0]] = target
        for rid in ids[1:]:
            aliases[rid] = ids[0]
            del by_id[rid]
        groups.append({"retained_id": ids[0], "merged_ids": ids[1:], "source_refs": target["source_refs"],
                       "before_lengths": [len(p["text"]) for p in parts], "after_length": len(text),
                       "reason": group["reason"], "owner_union_reviewed": group.get("allow_owner_union", False)})

    for m in measures:
        m["requirement_ids"] = stable_unique(aliases.get(rid, rid) for rid in m["requirement_ids"])
    # A merged shared requirement must own each of its fragments for every assigned measure.
    owner_map = collections.defaultdict(set)
    for m in measures:
        for rid in m["requirement_ids"]:
            owner_map[rid].add(m["id"])
    ann_map = {a["id"]: a for a in annotations}
    for a in annotations:
        for o in a.get("owners", []):
            old = o.get("field_id")
            if old in aliases:
                o["field_id"] = aliases[old]
            if o.get("field_id") in by_id and o.get("kind") == "requirement":
                o["label"] = by_id[o["field_id"]]["text"][:120]
        unique = {}
        for o in a.get("owners", []):
            unique[(o["measure_id"], o["field_id"], o["kind"])] = o
        a["owners"] = list(unique.values())
    for g in groups:
        r = by_id[g["retained_id"]]
        for aid in r["source_refs"]:
            a = ann_map[aid]
            keys = {(o["measure_id"], o["field_id"], o["kind"]) for o in a["owners"]}
            for mid in sorted(owner_map[r["id"]]):
                key = (mid, r["id"], "requirement")
                if key not in keys:
                    a["owners"].append({"measure_id": mid, "field_id": r["id"], "kind": "requirement",
                                        "label": r["text"][:120]})

    completions = []
    for fix in manifest.get("source_completions", []):
        r = by_id[fix["target_id"]]
        key = sha(json.dumps({k: fix[k] for k in ("doc", "page", "box", "quote")}, sort_keys=True))[:16]
        aid = "a-source-completion-" + key
        if aid in r.get("source_refs", []):
            continue
        a = {"id": aid, "doc": fix["doc"], "page": fix["page"], "boxes": [fix["box"]],
             "quote": fix["quote"], "owners": [], "locator_status": "reviewed_source_completion"}
        for mid in sorted(owner_map[r["id"]]):
            a["owners"].append({"measure_id": mid, "field_id": r["id"], "kind": "requirement",
                                "label": r["text"][:120]})
        annotations.append(a)
        ann_map[aid] = a
        original_text = r["text"]
        if "source_fragments" not in r:
            r["source_fragments"] = [{"original_requirement_id": r["id"], "text": original_text,
                                       "source_refs": list(r.get("source_refs", [])), "kind": r.get("kind")}]
        old_refs = list(r.get("source_refs", []))
        r["source_refs"] = stable_unique(old_refs + [aid])
        if fix["operation"] == "replace":
            r["text"] = fix["text"]
            r["source_segments"] = [{"start": 0, "end": len(r["text"]), "source_refs": r["source_refs"]}]
        elif fix["operation"] == "prepend":
            delta = len(fix["text"]) + 1
            segs = r.get("source_segments", [{"start": 0, "end": len(original_text), "source_refs": old_refs}])
            r["source_segments"] = [{"start": 0, "end": len(fix["text"]), "source_refs": [aid]}] + [
                {**s, "start": s["start"] + delta, "end": s["end"] + delta} for s in segs]
            r["text"] = fix["text"] + " " + original_text
        else:
            r["source_segments"] = r.get("source_segments", [{"start": 0, "end": len(original_text), "source_refs": old_refs}])
            r["source_segments"].append({"start": len(original_text) + 1,
                                          "end": len(original_text) + 1 + len(fix["text"]), "source_refs": [aid]})
            r["text"] = original_text + " " + fix["text"]
        r["source_repair"] = {**r.get("source_repair", {}), "version": VERSION,
                              "missing_source_lines_restored": True}
        for aid0 in r["source_refs"]:
            for o in ann_map[aid0]["owners"]:
                if o["field_id"] == r["id"]:
                    o["label"] = r["text"][:120]
        completions.append({"requirement_id": r["id"], "annotation_id": aid, "doc": fix["doc"],
                            "page": fix["page"], "restored_text": fix["quote"]})

    out = [by_id[r["id"]] for r in requirements if r["id"] in by_id]
    # Complete source spans also exist for unchanged records; this is the coordinate
    # system used by semantic evidence spans. The original source text is preserved.
    for r in out:
        if "source_segments" not in r:
            r["source_segments"] = [{"start": 0, "end": len(r["text"]), "source_refs": list(r.get("source_refs", []))}]
    if groups or completions or "requirements" not in report:
        report["requirements"] = {"before": len(requirements), "after": len(out), "merged_groups": len(groups),
                                  "removed_artificial_chunks": len(aliases), "groups": groups,
                                  "completed_omitted_source_lines": completions,
                                  "ea_requirement_id": "req-ae19716b07b1d99e"}
    return out


def page_lines(page):
    result = []
    for block in page.get_text("rawdict")["blocks"]:
        for line in block.get("lines", []):
            chars = []
            for span in line["spans"]:
                for c in span["chars"]:
                    chars.append({"c": c["c"], "box": list(c["bbox"]), "size": span["size"]})
            if chars:
                result.append({"chars": chars, "dir": line["dir"]})
    return result


def intersect(a, b):
    c = [max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])]
    return c if c[0] < c[2] and c[1] < c[3] else None


def union_boxes(boxes):
    return [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]


def rect_chars(lines, box):
    result = []
    for lid, line in enumerate(lines):
        for cid, char in enumerate(line["chars"]):
            b = char["box"]
            cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
            if box[0] - .02 <= cx <= box[2] + .02 and box[1] - .02 <= cy <= box[3] + .02:
                result.append({**char, "line": lid, "index": cid, "dir": line["dir"]})
    return result


def align_quote(chars, quote):
    # The incoming rectangle can include a preceding/following line because font
    # ascenders extend well beyond the printed text. A verified literal quote is
    # used to discard those neighbouring words, not to enlarge the source region.
    text, mapping = "", []
    for i, c in enumerate(chars):
        n = normalized(c["c"])
        text += n
        mapping.extend([i] * len(n))
    target = normalized(quote)
    if target:
        offset = text.find(target)
        if offset >= 0:
            lo, hi = mapping[offset], mapping[offset + len(target) - 1]
            # Keep printed terminal punctuation, including a line-break hyphen;
            # normalization only removes it for robust text alignment.
            while hi + 1 < len(chars) and chars[hi + 1]["line"] == chars[hi]["line"] \
                    and not chars[hi + 1]["c"].isspace() and not normalized(chars[hi + 1]["c"]):
                hi += 1
            return chars[lo:hi + 1], "literal_quote_aligned"
        # Treat two common bullet representations as equivalent only at the
        # start; PDF fonts sometimes encode a bullet as the letter x.
        for prefix in ("x", "o"):
            if target.startswith(prefix) and len(target) > 20:
                offset = text.find(target[1:])
                if offset >= 0:
                    lo, hi = mapping[offset], mapping[offset + len(target) - 2]
                    return chars[lo:hi + 1], "literal_quote_without_bullet"
    return chars, "bounded_text_geometry"


def ink_trim(box, pix, scale, page_rect):
    # Use the actual raster ink to remove font ascent/descent whitespace. Only
    # shrink within the selected glyph rectangle; never infer source extent from
    # neighbouring ink or paint another PDF region. The PDF is not modified.
    x0 = max(0, int(math.floor((box[0] - page_rect.x0) * scale)))
    x1 = min(pix.width, int(math.ceil((box[2] - page_rect.x0) * scale)))
    y0 = max(0, int(math.floor((box[1] - page_rect.y0) * scale)))
    y1 = min(pix.height, int(math.ceil((box[3] - page_rect.y0) * scale)))
    if x1 <= x0 or y1 <= y0:
        return box
    buf = pix.samples_mv
    rows = []
    for y in range(y0, y1):
        row = buf[y * pix.stride + x0:y * pix.stride + x1]
        if any(v < 205 for v in row):
            rows.append(y)
    if not rows:
        return box
    tight = [box[0], max(box[1], rows[0] / scale + page_rect.y0),
             box[2], min(box[3], (rows[-1] + 1) / scale + page_rect.y0)]
    if tight[3] - tight[1] < .8:
        return box
    return tight


def runs_from_chars(chars, original, pix, scale, page_rect, ink_cache):
    groups = []
    for c in chars:
        if c["c"].isspace() or c["c"] in "\u00ad\u200b":
            continue
        if not groups:
            groups.append([c])
            continue
        prev = groups[-1][-1]
        horizontal = abs(c["dir"][1]) < .05
        gap = c["box"][0] - prev["box"][2]
        if c["line"] != prev["line"] or (horizontal and gap > max(10, c["size"] * 2.0)):
            groups.append([c])
        else:
            groups[-1].append(c)
    runs = []
    for group in groups:
        box = intersect(union_boxes([c["box"] for c in group]), original)
        if not box:
            continue
        # Reconstruct spaces from actual within-line character indices so a
        # semantic evidence span can later choose the appropriate source line.
        lo, hi, lid = group[0]["index"], group[-1]["index"], group[0]["line"]
        text = "".join(c["c"] for c in chars if c["line"] == lid and lo <= c["index"] <= hi).strip()
        key = tuple(round(v, 3) for v in box)
        if key not in ink_cache:
            ink_cache[key] = ink_trim(box, pix, scale, page_rect)
        box = [round(v, 3) for v in ink_cache[key]]
        runs.append({"text": text, "box": box})
    return runs


def geometry_repairs(root, annotations, report, scale):
    fitz.TOOLS.set_small_glyph_heights(True)
    groups = collections.defaultdict(list)
    for a in annotations:
        groups[(a["doc"], a["page"])].append(a)
    docs = {}
    counts = collections.Counter()
    area_before = area_after = 0.0
    exceptions, changed = [], []
    for (docid, pageno), anns in sorted(groups.items()):
        if docid not in docs:
            docs[docid] = fitz.open(root / "web/pdf" / (docid + ".pdf"))
        page = docs[docid][pageno - 1]
        lines = page_lines(page)
        pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), colorspace=fitz.csGRAY, alpha=False)
        ink_cache = {}
        for a in anns:
            if a.get("geometry_refinement", {}).get("version") == VERSION:
                counts["already_refined"] += 1
                continue
            original = copy.deepcopy(a.get("original_boxes", a["boxes"]))
            all_runs, methods, scope_search_boxes = [], [], []
            for b in original:
                chars = rect_chars(lines, b)
                chars, method = align_quote(chars, a.get("quote", ""))
                allowed_box = b
                # Some old locators cut off an already quoted final character.
                # A unique exact literal quote in a 10-point neighbourhood may
                # restore that character. This does not broaden the meaning of
                # the source annotation to an unquoted neighbouring provision.
                if method == "bounded_text_geometry" and len(normalized(a.get("quote", ""))) >= 3:
                    expanded = [max(page.rect.x0, b[0] - 10), max(page.rect.y0, b[1] - 10),
                                min(page.rect.x1, b[2] + 10), min(page.rect.y1, b[3] + 10)]
                    more = rect_chars(lines, expanded)
                    more_text = "".join(normalized(c["c"]) for c in more)
                    target = normalized(a.get("quote", ""))
                    recovered, recovered_method = align_quote(more, a.get("quote", ""))
                    visible = [c for c in recovered if normalized(c["c"])]
                    inside = sum(1 for c in visible if intersect(c["box"], b))
                    if recovered_method.startswith("literal_quote") and more_text.count(target) == 1 \
                            and visible and inside / len(visible) >= .65:
                        chars, method, allowed_box = recovered, "verified_clipped_quote_recovered", expanded
                        scope_search_boxes.append(expanded)
                methods.append(method)
                if chars:
                    all_runs.extend(runs_from_chars(chars, allowed_box, pix, scale, page.rect, ink_cache))
            unique_runs = []
            seen = set()
            for run in all_runs:
                key = (tuple(run["box"]), run["text"])
                if key not in seen:
                    seen.add(key)
                    unique_runs.append(run)
            if not unique_runs:
                counts["retained_without_selectable_text"] += 1
                exceptions.append({"id": a["id"], "doc": docid, "page": pageno,
                                   "reason": "No selectable text within original locator; original region retained.",
                                   "quote": a.get("quote", "")[:180]})
                a["geometry_refinement"] = {"version": VERSION, "status": "region_retained_no_text"}
                continue
            boxes = [x["box"] for x in unique_runs]
            a["original_boxes"] = original
            a["boxes"] = boxes
            a["text_runs"] = unique_runs
            a["locator_status"] = "refined_source_text"
            a["geometry_refinement"] = {"version": VERSION, "status": "refined",
                                         "method": stable_unique(methods),
                                         "bounds": "verified_literal_quote_near_original_region" if scope_search_boxes else "within_original_source_region",
                                         "vertical_fit": "original_pdf_raster_ink"}
            if scope_search_boxes:
                a["geometry_refinement"]["scope_search_boxes"] = scope_search_boxes
            before = sum((b[2] - b[0]) * (b[3] - b[1]) for b in original)
            after = sum((b[2] - b[0]) * (b[3] - b[1]) for b in boxes)
            area_before += before
            area_after += after
            counts["refined_annotations"] += 1
            counts["before_boxes"] += len(original)
            counts["after_boxes"] += len(boxes)
            for method in set(methods):
                counts[method] += 1
            changed.append({"id": a["id"], "before_boxes": len(original), "after_boxes": len(boxes),
                            "area_ratio": round(after / before, 4) if before else None})
        counts["pages_processed"] += 1
    for d in docs.values():
        d.close()
    geometry_report = {**dict(counts), "source_area_before_points_squared": round(area_before, 2),
                          "highlight_area_after_points_squared": round(area_after, 2),
                          "area_removed_percent": round(100 * (1 - area_after / area_before), 2) if area_before else 0,
                          "exceptions": exceptions,
                          "policy": "Existing assigned text is refined. A unique exact quote may restore clipped characters within 10 PDF points; no unquoted neighbouring provision is assigned. Shared evidence may deliberately overlap.",
                          "changes": changed}
    if changed or "geometry" not in report:
        report["geometry"] = geometry_report


def validate(requirements, annotations, measures):
    reqids = {r["id"] for r in requirements}
    annids = {a["id"] for a in annotations}
    for m in measures:
        assert set(m["requirement_ids"]) <= reqids, m["id"]
    for r in requirements:
        assert set(r.get("source_refs", [])) <= annids, r["id"]
        for s in r.get("source_segments", []):
            assert 0 <= s["start"] <= s["end"] <= len(r["text"]), r["id"]
            assert set(s["source_refs"]) <= annids, r["id"]
    for a in annotations:
        for b in a["boxes"]:
            assert len(b) == 4 and b[0] < b[2] and b[1] < b[3], a["id"]
            if a.get("original_boxes"):
                bounds = a["original_boxes"] + a.get("geometry_refinement", {}).get("scope_search_boxes", [])
                assert any(b[0] >= q[0] - .002 and b[1] >= q[1] - .002 and b[2] <= q[2] + .002 and b[3] <= q[3] + .002 for q in bounds), a["id"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--apply", action="store_true")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--phase", choices=("all", "text", "geometry"), default="all")
    parser.add_argument("--report", type=Path)
    parser.add_argument("--ink-scale", type=float, default=2)
    args = parser.parse_args()
    if not 1 <= args.ink_scale <= 4:
        parser.error("--ink-scale must be between 1 and 4")
    root = args.root.resolve()
    requirements = read(root / "data/requirements.json")
    annotations = read(root / "data/annotations.json")
    files = sorted((root / "data/measures").glob("*.json"))
    measures = [read(f) for f in files]
    report_path = args.report or root / "docs/SOURCE_REFINEMENT.json"
    report = read(report_path) if report_path.exists() else {}
    report.update(version=VERSION, mode="apply" if args.apply else "dry-run",
                  original_pdfs_modified=False,
                  source_geometry="PDF points, top-left origin, physical PDF page numbers")
    if args.phase in ("all", "text"):
        requirements = text_repairs(root, requirements, annotations, measures, report)
    if args.phase in ("all", "geometry"):
        geometry_repairs(root, annotations, report, args.ink_scale)
    validate(requirements, annotations, measures)
    if args.apply:
        if args.phase in ("all", "text"):
            write(root / "data/requirements.json", requirements)
            for path, m in zip(files, measures):
                write(path, m)
        write(root / "data/annotations.json", annotations)
        write(report_path, report)
    elif args.report:
        write(report_path, report)
    print(json.dumps({"mode": report["mode"], "phase": args.phase,
                      "requirements": len(requirements), "annotations": len(annotations),
                      "merges": report.get("requirements", {}).get("merged_groups", 0),
                      "geometry": {k: v for k, v in report.get("geometry", {}).items()
                                   if k not in ("changes", "exceptions", "policy")}}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
