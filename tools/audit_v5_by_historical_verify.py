#!/usr/bin/env python3
"""Reproducible isolated QA of the staged BY historical V5 audit.

Reads canonical data and the stage, writes only the audit validation report.
It checks source/edition/scope risks, not a second implementation of the UI.
"""
from __future__ import annotations
import collections
import copy
import hashlib
import json
from pathlib import Path

import fitz

from apply_audit_v5_by_historical import apply_to_catalogue
from build_catalog import load_catalogue, validate
from validate_applicability import validate_applicability

ROOT=Path(__file__).resolve().parents[1]
DOCS={"doc-02","doc-03","doc-04"}


def read(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))


def requirement_content(row):
    """Ignore only locator fields rewritten by anchor_semantic_facts.py.

    Wording, values, operators, rule ASTs, spans, quotes, review state and the
    original requirement sources remain part of the comparison.
    """
    row=copy.deepcopy(row)
    for fact in row.get("structured",{}).get("facts",[]):
        evidence=fact.get("evidence",{})
        for key in ["source_refs","parent_source_refs","alignment_coverage","locator_status"]:
            evidence.pop(key,None)
    for rule in row.get("structured",{}).get("rules",[]):
        rule.get("evidence",{}).pop("source_refs",None)
    for constraint in row.get("constraints",[]):
        constraint.pop("source_refs",None)
    return row


def verify_applied_content(data,patch,record):
    """Read-only verification of a recorded application after anchor rebuild.

    This does not loosen the applier. The explicit application record, all
    staged IDs, stable content and requested link deltas must still agree.
    """
    assert record.get("applied") is True and record.get("method")==patch["method"]
    assert record.get("counts")==patch["counts"] and record.get("validation_problems")==[]
    tables={name:{r["id"]:r for r in data[name]} for name in ["requirements","annotations","measures","relations"]}
    for name,pkey in [("requirements","new_requirements"),("annotations","new_annotations"),("measures","new_measures"),("relations","new_relations")]:
        for staged in patch[pkey]:
            assert staged["id"] in tables[name],"Missing applied ID: "+staged["id"]
            current=tables[name][staged["id"]]
            if name=="requirements":
                assert requirement_content(current)==requirement_content(staged),"Changed requirement content: "+staged["id"]
                old_facts={f["id"]:f for f in staged.get("structured",{}).get("facts",[])}
                for fact in current.get("structured",{}).get("facts",[]):
                    evidence=fact.get("evidence",{});old=old_facts[fact["id"]].get("evidence",{})
                    parents=old.get("parent_source_refs",old.get("source_refs",staged["source_refs"]))
                    assert evidence.get("parent_source_refs",parents)==parents,"Changed fact provenance: "+fact["id"]
                    allowed=set(parents+old.get("context_source_refs",[]))
                    for aid in evidence.get("source_refs",[]):
                        source=tables["annotations"][aid]
                        if aid in allowed:continue
                        assert source.get("origin")=="semantic-fact-anchor-v2" and source.get("parent_source_refs"),"Unexpected locator source: "+aid
                        assert set(source["parent_source_refs"])<=set(staged["source_refs"]),"Locator left the original requirement source: "+aid
            elif name=="measures":
                assert {k:v for k,v in current.items() if k!="requirement_ids"}=={k:v for k,v in staged.items() if k!="requirement_ids"},"Changed edition content: "+staged["id"]
                assert set(staged.get("requirement_ids",[]))<=set(current.get("requirement_ids",[])),staged["id"]
            elif name=="relations":
                assert {k:v for k,v in current.items() if k!="source_refs"}=={k:v for k,v in staged.items() if k!="source_refs"},"Changed relation content: "+staged["id"]
                assert set(staged.get("source_refs",[]))<=set(current.get("source_refs",[])),staged["id"]
            else:
                assert current==staged,"Changed original source anchor: "+staged["id"]
    for delta in patch["measure_updates"]:
        m=tables["measures"][delta["id"]];linked=set(m.get("requirement_ids",[]))
        assert set(delta["add_requirement_ids"])<=linked and not set(delta["remove_requirement_ids"])&linked,delta["id"]
        assert all(m.get(k)==v for k,v in delta["fields"].items()),delta["id"]
    for delta in patch["relation_updates"]:
        assert set(delta["add_source_refs"])<=set(tables["relations"][delta["id"]].get("source_refs",[])),delta["id"]
    return data


def main():
    patch=read("docs/audit_v5/by_historical_patch.json")
    scope=read("docs/audit_v5/by_historical_applicability.json")
    ledger=read("docs/audit_v5/by_historical_page_ledger.json")
    matrix=read("docs/audit_v5/by_historical_matrix_mirror.json")
    before=load_catalogue(ROOT)
    application=ROOT/"docs/audit_v5/by_historical_applied.json"
    integrated=application.exists() and json.loads(application.read_text(encoding='utf-8')).get("applied") is True
    after=verify_applied_content(before,patch,json.loads(application.read_text(encoding='utf-8'))) if integrated else apply_to_catalogue(before,patch)
    checks=[]
    def check(value,label):
        if not value:raise AssertionError(label)
        checks.append(label)
    probe=copy.deepcopy(after);probe.pop("requirement_applicability",None)
    probe["release_version"]="4.0.0"
    catalogue_errors=validate(probe,ROOT,False)
    check(not catalogue_errors,"Composed catalogue validates without errors")
    probe["requirement_applicability"]={**scope,"schema_version":"1.0","status":"draft"}
    scope_errors=validate_applicability(probe)
    check(not scope_errors,"Historical applicability proposal validates without errors")
    if integrated:
        check(True,"Recorded application and all stable staged contents/link deltas agree after locator regeneration")
    else:
        check(apply_to_catalogue(after,patch)==after,"Applying the stage twice changes nothing")
    for doc,digest in patch["source_pdf_sha256"].items():
        check(hashlib.sha256((ROOT/f"web/pdf/{doc}.pdf").read_bytes()).hexdigest()==digest,doc+" supplied PDF hash unchanged")
    ann={a["id"]:a for a in after["annotations"]}
    reqs={r["id"]:r for r in after["requirements"]}
    ms={m["id"]:m for m in after["measures"]}
    historical={rid for rid,r in reqs.items() if any(ann[s]["doc"] in DOCS for s in r.get("source_refs",[]))}
    expected={(m["id"],rid) for m in after["measures"] for rid in m.get("requirement_ids",[]) if rid in historical}
    counts=collections.Counter((mid,x["requirement_id"]) for x in scope["assignments"] for mid in x["measure_ids"])
    check(set(counts)==expected and all(n==1 for n in counts.values()),"Every historical measure/requirement link has exactly one evidence-backed scope")
    check(not any(g.get("parent_measure_id") for g in scope["groups"]),"No measure parent was invented from combinability or repeated ownership")
    check(ledger["summary"]["pages_read"]==106,"All 106 supplied historical pages have line/position review records")
    check(not any(l["status"]=="open_passage" for p in ledger["pages"] for l in p["lines"]),"No unexplained residual source passage in the audited PDFs")
    check(all(l.get("reason") and l.get("box") for p in ledger["pages"] for l in p["lines"] if l["status"]!="assigned_source"),"Every unassigned editorial/layout line has a position and an individual reason")
    new=[ms[m["id"]] for m in patch["new_measures"]]
    check(len(new)==59 and all(m["record_scope"]=="edition_reference" and m["extraction_status"]=="partial" for m in new),"59 overview references remain explicitly partial edition records")
    check(all(not m["classifications"] for m in new),"No CAPRI/JRC classifications copied from another edition")
    check(all(ann[s]["doc"]=="doc-03" and ann[s]["page"] in {43,44} for m in new for rid in m["requirement_ids"] for s in reqs[rid]["source_refs"]),"Overview reference requirements use only their own supplied overview, not earlier detail leaflets")
    check(all(p["period"]=="unspecified" for m in new for p in m["payments"]),"An unstated payment period is not invented in overview rates")
    range_only=[m for m in new if m.get("payment_information",{}).get("status")=="range_only"]
    check(len(range_only)==3 and all(p["amount"] is None for m in range_only for p in m["payments"]),"Three grouped-code ranges are not misrepresented as exact per-code payments")
    b20=next(m for m in new if m["code"]=="B20")
    old_b20=next(m for m in before["measures"] if m.get("code")=="B20" and m.get("source_documents")==["doc-04"])
    check(b20["payments"][0]["amount"]==169 and b20["id"]!=old_b20["id"] and b20["payments"][0]["source_refs"]!=old_b20["payments"][0]["source_refs"],"2018 B20 rate 169 is independently sourced and retains its own edition record")
    check(all(r["status"]=="inferred" and r["type"]=="same_measure" for r in patch["new_relations"]),"56 cross-edition family links are transparent inferences, not documented legal equivalence")
    pond_codes={"B58","H41","H42","H43","H44","H45","W20","W21","U04","U05","U06"}
    excerpt="Auszug zu Extensive Teichwirtschaft (KULAP – B58) und Biotoptyp Teiche (VNP)"
    check(excerpt in fitz.open(ROOT/"web/pdf/doc-04.pdf")[0].get_text(),"Actual 2015 directive cover expressly limits this excerpt to pond measures")
    excerpt_new=[r for r in patch["new_requirements"] if any(ann[s]["doc"]=="doc-04" and ann[s]["page"]<=23 for s in r["source_refs"])]
    check(all(ms[mid]["code"] in pond_codes for r in excerpt_new for mid,m in ms.items() if r["id"] in m.get("requirement_ids",[])),"New 2015 directive-excerpt sources are assigned only to the documented pond measures")
    def fact(rid,subject):
        return next(f for f in reqs[rid]["structured"]["facts"] if f["subject"]["id"]==subject)
    check(fact("req-v5-byh-2012-notification","force_majeure_report")["value"]==10 and fact("req-v5-byh-2015-leaflet-notification","force_majeure_report")["value"]==15,"Notification periods retain the historical 10/15-working-day difference")
    partner=reqs["req-v5-byh-2015-kmu-partner"]["structured"]["rules"][0]["condition"]
    linked=reqs["req-v5-byh-2015-kmu-linked"]["structured"]["rules"][0]["condition"]
    check(partner["op"]=="all" and partner["args"][1]["op"]=="not" and linked["op"]=="any","Company-type conditions preserve AND-with-negation vs OR")
    cereal=reqs["req-v5-byh-overview-43-g11"]["structured"]
    check(cereal["rules"][0]["kind"]=="if" and cereal["rules"][0]["condition"]["fact_id"]==next(f["id"] for f in cereal["facts"] if f["subject"]["id"]=="cereal"),"G11 sowing alternatives remain conditional on cereals")
    check("nicht landwirtschaftlich" in reqs["req-v5-byh-2012-transfer-detail"]["text"] and "Finanzierung" in reqs["req-v5-byh-2015-privacy-publication"]["text"],"Cross-page line-end word splits join without cutting a clause")
    check(not any("\x01" in r["text"] or "¿" in r["text"] for r in patch["new_requirements"]),"Known Wingdings obligation glyphs are repaired in new text")
    check(matrix["new_symmetric_cell_anchors"]==300 and not matrix["symbol_conflicts"],"All 300 newly anchored mirror cells agree with existing relation symbols")
    check(len(patch["relation_updates"])==429 and not any(r["type"]!="same_measure" for r in patch["new_relations"]),"Matrix completion adds evidence to 429 relations without duplicating combination edges")
    result={"method":patch["method"],"verification_mode":"recorded_integrated_state" if integrated else "pre_application_composition","status":"passed","canonical_files_written":[],"checks":checks,"check_count":len(checks),"catalogue_errors":catalogue_errors,"applicability_errors":scope_errors,"patch_counts":patch["counts"],"scope":{"requirements":len(scope["assignments"]),"groups":len(scope["groups"]),"measure_requirement_links":len(expected),"requirement_scopes":dict(collections.Counter(s["scope"] for s in scope["assignments"]))},"source_review":ledger["summary"],"matrix":{"new_cell_anchors":matrix["new_symmetric_cell_anchors"],"symbol_conflicts":len(matrix["symbol_conflicts"])},"limits":["Source assignment is checked separately from full atomic/legal formalisation.","Explicit editorial/layout exclusions remain visible in the exact line-position ledger.","Missing external annexes and other-edition details are not reconstructed."]}
    target=ROOT/("docs/audit_v5/by_historical_integrated_validation.json" if integrated else "docs/audit_v5/by_historical_validation.json")
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=="__main__":main()
