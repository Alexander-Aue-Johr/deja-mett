#!/usr/bin/env python3
"""Isolated BY-historical audit apply, idempotence/regression checks and box previews.

Does not mutate the canonical data. Requires only the author's PyMuPDF runtime.
Run before the canonical V4 patch is applied; the immutable report records results.
"""
import collections
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import fitz

import audit_v4_by_historical as patch


def main():
    root = Path(__file__).resolve().parents[1]
    temp = Path(tempfile.mkdtemp(prefix="byh-v4-qa-"))
    shutil.copytree(root / "data", temp / "data")
    (temp / "web").mkdir()
    (temp / "web/pdf").symlink_to(root / "web/pdf", target_is_directory=True)
    audit = patch.Audit(temp)
    for fn in [patch.fix_variants, patch.audit_doc02, patch.audit_b58, patch.audit_kmu,
               patch.audit_baseline, patch.audit_doc03, patch.audit_2022_pond_editions]:
        fn(audit)
    result = audit.finish(True)  # validates all catalogue references and PDF geometry
    schema = json.loads((root / "schema/catalog.schema.json").read_text(encoding='utf-8'))

    def required(definition, item):
        for key in schema["$defs"][definition].get("required", []):
            assert key in item, (definition, item.get("id"), key)

    for rid in audit.changed:
        req = audit.rs[rid]
        required("requirement", req)
        required("review", req["review"])
        assert req["review"]["reviewer"] == "ChatGPT"
        for revision in req.get("source_revisions", []):
            required("source_revision", revision)
        for fact in req["structured"]["facts"]:
            required("fact", fact)
    for ann in audit.data["annotations"]:
        required("annotation", ann)
        assert ann["owners"] or ann.get("historical_only")

    before = hashlib.sha256((temp / "data/requirements.json").read_bytes()).hexdigest()
    run = subprocess.run([sys.executable, str(root / "tools/audit_v4_by_historical.py"),
                          "--root", str(temp), "--apply"], capture_output=True, text=True, check=True)
    assert "already_applied" in run.stdout
    assert before == hashlib.sha256((temp / "data/requirements.json").read_bytes()).hexdigest()
    for mid, value in [("by-2007-a22-2012", 1.76), ("by-2007-a23-2012", 1.4)]:
        facts = [f for rid in audit.ms[mid]["requirement_ids"]
                 for f in audit.rs[rid].get("structured", {}).get("facts", [])
                 if f["subject"]["id"] in ["stocking_density", "manure_stock_equivalent"]
                 and f.get("extraction", {}).get("method") == patch.METHOD]
        assert len(facts) == 2 and all(f["operator"] == "lte" and f["value"] == value for f in facts)
    assert "req-580623c5d0b47d79" not in audit.ms["by-2014-b38-2015"]["requirement_ids"]
    kmu = audit.rs["req-v4-byh-2015-kmu-threshold"]["structured"]["rules"][0]["body"]
    assert kmu["op"] == "all" and kmu["args"][1]["op"] == "any"
    assert not audit.ms["by-2014-b58-2022-reference"]["payments"]
    assert audit.ms["by-2014-vnp-teiche-2022-group"]["code"] is None

    out = root / "analysis/v4/by_historical/anchor_preview"
    out.mkdir(exist_ok=True)
    grouped = collections.defaultdict(list)
    for ann in audit.data["annotations"]:
        if ann["id"].startswith("audit-v4-byh-a-") and not ann.get("historical_only"):
            grouped[(ann["doc"], ann["page"])].append(ann)
    colors = [(0.03, .38, .86), (.81, .12, .24), (.53, .19, .7), (.0, .57, .48), (.92, .52, .03)]
    paths = []
    for (doc, page_number), annotations in sorted(grouped.items()):
        pdf = fitz.open(root / f"web/pdf/{doc}.pdf")
        page = pdf[page_number - 1]
        for i, ann in enumerate(annotations):
            for box in ann["boxes"]:
                page.draw_rect(fitz.Rect(box), color=colors[i % len(colors)], fill=colors[i % len(colors)],
                               fill_opacity=.14, width=.32, overlay=True)
        path = out / f"{doc}-{page_number:02}.png"
        page.get_pixmap(matrix=fitz.Matrix(1.35, 1.35)).save(path)
        paths.append(str(path.relative_to(root)))
        pdf.close()
    qa = {"method": patch.METHOD, "reviewed_at": patch.DAY, "canonical_data_mutated": False,
        "catalogue_validation_problems": [],
        "schema_required_fields": "Required fields checked for changed requirements/reviews/source revisions/facts and all annotations; this is not a separate complete JSON Schema implementation.",
        "idempotence": "Second isolated apply reports already_applied; requirements SHA-256 unchanged; original applied report retained.",
        "regressions_checked": ["A22/A23 variant limits", "B38 excludes B37-only clause", "KMU AND/OR shape", "2022 pond references do not borrow an older rate or VNP individual code"],
        "preview_pages": len(paths), "preview_paths": paths, "isolated_apply_summary": result}
    patch.write(root / "docs/audit_v4/by_historical_validation.json", qa)
    print(json.dumps({k: v for k, v in qa.items() if k != "preview_paths"}, ensure_ascii=False, indent=2))
    shutil.rmtree(temp)


if __name__ == "__main__":
    main()
