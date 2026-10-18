#!/usr/bin/env python3
"""Apply the reviewed BY historical V5 delta without overwriting other audits.

Default: validate a composed in-memory catalogue only. --apply is explicit.
After applying all audit deltas, regenerate fact anchors/canonical data and
combine the separately staged applicability proposals in the root workflow.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import json
from pathlib import Path

from build_catalog import load_catalogue, validate

ROOT=Path(__file__).resolve().parents[1]


def apply_to_catalogue(data,patch):
    data=copy.deepcopy(data)
    for name,pkey in [("requirements","new_requirements"),("annotations","new_annotations"),("measures","new_measures"),("relations","new_relations")]:
        byid={row["id"]:row for row in data[name]}
        for row in patch[pkey]:
            if row["id"] in byid:
                if byid[row["id"]]!=row:
                    # Linked common requirements and source refs may have been
                    # augmented by a later audit; content collisions remain a
                    # hard failure on fresh application. Existing rows from this
                    # exact stage are accepted when all stage fields agree.
                    if name=="measures":
                        original={k:v for k,v in byid[row["id"]].items() if k!="requirement_ids"}
                        staged={k:v for k,v in row.items() if k!="requirement_ids"}
                        assert original==staged and set(row.get("requirement_ids",[])).issubset(byid[row["id"]].get("requirement_ids",[])),row["id"]
                    else:raise ValueError("Conflicting pre-existing staged ID: "+row["id"])
                continue
            data[name].append(copy.deepcopy(row));byid[row["id"]]=data[name][-1]
    ms={m["id"]:m for m in data["measures"]}
    for delta in patch["measure_updates"]:
        m=ms[delta["id"]]
        ids=m.setdefault("requirement_ids",[])
        ids[:]=[rid for rid in ids if rid not in delta["remove_requirement_ids"]]
        for rid in delta["add_requirement_ids"]:
            if rid not in ids:ids.append(rid)
        m.update(copy.deepcopy(delta["fields"]))
    relations={r["id"]:r for r in data["relations"]}
    for delta in patch["relation_updates"]:
        r=relations[delta["id"]]
        for aid in delta["add_source_refs"]:
            if aid not in r.setdefault("source_refs",[]):r["source_refs"].append(aid)
    return data


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=ROOT);p.add_argument("--patch",type=Path)
    p.add_argument("--apply",action="store_true")
    args=p.parse_args();path=args.patch or args.root/"docs/audit_v5/by_historical_patch.json"
    patch=json.loads(path.read_text(encoding='utf-8'));before=load_catalogue(args.root)
    for doc,expected in patch["source_pdf_sha256"].items():
        assert hashlib.sha256((args.root/f"web/pdf/{doc}.pdf").read_bytes()).hexdigest()==expected,doc
    after=apply_to_catalogue(before,patch)
    # The root's complete applicability model is assembled after all parallel
    # deltas, not over a half-integrated catalogue.
    probe=copy.deepcopy(after);probe.pop("requirement_applicability",None)
    probe["release_version"]="4.0.0"
    errors=validate(probe,args.root,False)
    if errors:raise ValueError("Catalogue validation failed:\n"+"\n".join(errors[:40]))
    # Strong idempotence of the supplied stage, without creating more sources.
    assert apply_to_catalogue(after,patch)==after
    changed=[]
    if args.apply:
        for table in ["requirements","annotations","relations"]:
            if after[table]!=before[table]:
                (args.root/f"data/{table}.json").write_text(json.dumps(after[table],ensure_ascii=False,indent=2)+"\n")
                changed.append("data/"+table+".json")
        old={m["id"]:m for m in before["measures"]}
        for m in after["measures"]:
            if old.get(m["id"])!=m:
                fn="data/measures/"+m["id"]+".json"
                (args.root/fn).write_text(json.dumps(m,ensure_ascii=False,indent=2)+"\n");changed.append(fn)
    report={"method":patch["method"],"applied":args.apply,"patch":str(path.relative_to(args.root)),"counts":patch["counts"],"validation_problems":errors,"idempotence":"second in-memory apply unchanged","canonical_files_written":changed}
    if args.apply:(args.root/"docs/audit_v5/by_historical_applied.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=="__main__":main()
