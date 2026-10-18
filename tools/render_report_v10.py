#!/usr/bin/env python3
"""Render the complete V10 audit as one offline HTML file (standard library only).

Run after the data and classification audits:
    python tools/render_report_v10.py

The renderer reads, validates and explains existing evidence. It never changes
canonical data, classification decisions, PDF sources or release-test results.
Optional docs/qa/release-v10.json is incorporated on every run. The same inputs
produce byte-identical HTML; the date comes from the recorded filter audit.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import html
import json
import os
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
REPORT_FILES = {
    "data_report": "docs/audit_v10/data_review_report.json",
    "proposal": "docs/audit_v10/data_review_proposal.json",
    "filters": "docs/audit_v10/classification_filter_review.json",
    "generation": "docs/audit_v10/classification_generation.json",
}


def read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def code(value: Any) -> str:
    return f"<code>{esc(value)}</code>"


def json_block(value: Any, label: str = "JSON anzeigen") -> str:
    body = esc(json.dumps(value, ensure_ascii=False, indent=2))
    return f'<details class="json"><summary>{esc(label)}</summary><pre>{body}</pre></details>'


def badge(label: Any, tone: str = "") -> str:
    return f'<span class="badge {esc(tone)}">{esc(label)}</span>'


def collect_refs(value: Any) -> set[str]:
    refs: set[str] = set()
    if isinstance(value, dict):
        for key, child in value.items():
            if key in {"source_revisions", "previous", "history"}:
                # Historical JSON is preserved verbatim below. Its retired
                # anchors must not be presented as current PDF links.
                continue
            if key in {"source_refs", "parent_source_refs", "context_source_refs"} and isinstance(child, list):
                refs.update(x for x in child if isinstance(x, str))
            else:
                refs.update(collect_refs(child))
    elif isinstance(value, list):
        for child in value:
            refs.update(collect_refs(child))
    return refs


CSS = r"""
:root{--slate:#26343f;--slate-deep:#172631;--paper:#f4f7fa;--ink:#203645;--muted:#526a7a;--blue:#14609b;--pale:#e8f2fc;--line:#cfdae4;--white:#fff;--red:#e96568;--amber:#fff0cf;--good:#dfeef6}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:185px}body{margin:0;font:16px/1.58 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--ink);background:var(--paper)}a{color:var(--blue);text-underline-offset:3px;overflow-wrap:anywhere}a:hover{text-decoration-thickness:2px}button,input,select{font:inherit}button,select{cursor:pointer}button{background:var(--white);color:var(--blue);border:1px solid #a3bdd1;border-radius:7px;padding:7px 13px}button:hover{background:var(--pale)}button:focus-visible,a:focus-visible,summary:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #4a9bd9;outline-offset:3px}
.hero{background:linear-gradient(135deg,var(--slate-deep),#344753);color:#f8fbff;padding:36px max(24px,calc((100vw - 1220px)/2)) 32px}.wordmark{letter-spacing:.02em;font-size:22px;display:flex;align-items:baseline;gap:10px}.wordmark em{font-family:Georgia,serif;font-size:36px;font-weight:normal}.wordmark strong{color:var(--red);font-weight:900;letter-spacing:.18em}.release{display:inline-block;border:1px solid #708999;border-radius:5px;font-size:12px;padding:2px 6px;letter-spacing:.08em}.hero h1{font-size:clamp(28px,4vw,40px);line-height:1.2;max-width:900px;margin:18px 0 14px}.hero p{max-width:920px;margin:10px 0;color:#e1eaf0}.hero a{color:#cbe6ff}
.toolbar{position:sticky;top:0;z-index:5;background:#fffefef5;border-bottom:1px solid var(--line);backdrop-filter:blur(8px);padding:12px max(20px,calc((100vw - 1220px)/2))}.toolbar-inner{display:flex;gap:10px;align-items:center}.search-wrap{flex:1;display:flex;gap:10px;align-items:center}.search-wrap label{font-weight:650;white-space:nowrap}.search-wrap input{width:100%;min-width:100px;border:1px solid #9db5c7;border-radius:7px;background:#fff;padding:8px 12px;color:var(--ink)}.toolbar p{margin:4px 0;font-size:12px;color:var(--muted)}nav{display:flex;gap:5px 15px;flex-wrap:wrap;font-size:14px;margin-top:8px}nav a{text-decoration:none;font-weight:600}nav a:hover{text-decoration:underline}.count{font-variant-numeric:tabular-nums;color:var(--muted);font-weight:400}
main{max-width:1268px;margin:auto;padding:26px 24px 80px}section{margin:0 0 42px}h2{font-size:26px;line-height:1.25;margin:0 0 16px;color:#183a52}h3{font-size:19px;margin:24px 0 10px}h4{font-size:16px;margin:12px 0 8px}p{margin:10px 0 16px}ul,ol{padding-left:24px}li+li{margin-top:6px}code,pre{font-family:ui-monospace,SFMono-Regular,Consolas,"Liberation Mono",monospace;font-size:.85em}code{overflow-wrap:anywhere;background:#eff3f7;border-radius:3px;padding:1px 4px}pre{white-space:pre-wrap;overflow-wrap:anywhere;max-height:570px;overflow:auto;margin:10px 0 0;padding:16px;background:#edf2f7;border:1px solid var(--line);border-radius:7px;line-height:1.5}.hero code{background:#3e5364;color:#fff}
.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:22px 0}.metric{background:#fff;border:1px solid var(--line);border-top:4px solid var(--blue);padding:17px;border-radius:9px}.metric b{display:block;font-size:32px;color:#114d7e;line-height:1.15}.metric span{font-size:14px;color:var(--muted)}.panel{background:var(--white);border:1px solid var(--line);border-radius:10px;padding:22px;margin:16px 0}.note{border-left:4px solid #3d8bc6;background:var(--pale);padding:14px 17px;border-radius:0 7px 7px 0}.note p:last-child{margin-bottom:0}.limit{background:#fff9eb;border-color:#dca34a}.columns{display:grid;grid-template-columns:1fr 1fr;gap:18px}.columns>.panel{margin:0}.small{font-size:13px;color:var(--muted)}.lead{font-size:18px}.badge{display:inline-flex;gap:5px;align-items:center;border-radius:5px;background:var(--pale);padding:3px 7px;font-size:12px;font-weight:650;color:#255676;vertical-align:middle;margin:2px 3px 2px 0}.badge.conditional{background:var(--amber);color:#875a08}.badge.changed{background:#e4ecfc;color:#174c88}.badge.retained{background:#edf0f4;color:#495e6e}.badge.none{background:#edf0f4;color:#3e5363}.badge.new{background:#deedf8;color:#164f79}
details>summary{cursor:pointer}details>summary::marker{color:#3379ad}details.record{background:var(--white);border:1px solid var(--line);border-radius:10px;margin:11px 0;overflow:clip}details.record>summary{padding:17px 20px;line-height:1.45}details.record>summary:hover{background:#f0f6fb}details.record[open]>summary{background:#edf5fc;border-bottom:1px solid var(--line)}.summary-inner{display:inline;vertical-align:top}.record-title{font-weight:700;color:#173f5c}.record-subtitle{display:block;margin-top:5px;font-size:13px;color:var(--muted);padding-left:16px}.record-body{padding:5px 22px 22px}.record-body>h3:first-child{margin-top:18px}.source-text{white-space:pre-wrap;overflow-wrap:anywhere;border-left:3px solid #9fc2de;background:#f6f9fc;padding:13px 16px;margin:10px 0;font-size:15px}.reason{margin:12px 0;background:#edf4fa;border-radius:7px;padding:12px 15px}.reason ul{margin:0}.fact-delta{border:1px solid var(--line);border-radius:8px;padding:14px;margin:12px 0}.fact-heading{display:flex;gap:8px;align-items:flex-start;flex-wrap:wrap}.fact-heading h4{margin:0;flex:1;min-width:220px}.comparison{display:grid;grid-template-columns:1fr 1fr;gap:13px;margin:12px 0}.comparison>div{padding:12px;background:#f6f8fb;border-radius:6px;min-width:0}.comparison>div:last-child{background:#eaf3fb}.comparison h5{font-size:13px;text-transform:uppercase;letter-spacing:.04em;margin:0 0 8px;color:#435e71}.fact-subject{font-weight:650}.fact-exceptions{margin:8px 0 0;padding-left:18px;font-size:14px}.fact-exceptions code{font-size:11px}.json{margin:12px 0}.json>summary{font-size:13px;font-weight:600;color:var(--blue)}.json pre{font-size:12px}.source-list{margin:8px 0 16px;padding:0;list-style:none}.source-list>li{border-bottom:1px solid #e5ebf0;padding:9px 0}.source-list>li:last-child{border:0}.source-list details>summary{font-size:12px;color:var(--muted)}.source-list blockquote{font-size:13px;margin:7px 0 8px;padding-left:12px;border-left:2px solid var(--line);white-space:pre-wrap}.measures>summary,.id-list>summary{font-size:13px;color:var(--blue);font-weight:600}.measure-list{font-size:13px;list-style:none;padding:0;margin:8px 0}.measure-list li{padding:5px 0;border-bottom:1px solid #e9eef3}.measure-list li:last-child{border:0}.measure-list code{font-size:11px}.measure-list small{color:var(--muted);display:block}.section-controls{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:16px 0}.section-controls label{font-size:14px;font-weight:600}.section-controls select{padding:6px 10px;border:1px solid #a5bacb;border-radius:6px;background:#fff;color:var(--ink)}.section-result{color:var(--muted);font-size:13px;margin-left:auto}.empty{padding:15px;background:#fff;border:1px dashed #a9c3d9;border-radius:7px;color:var(--muted)}
.category-head{display:inline-grid;grid-template-columns:minmax(150px,1fr) 88px 88px 105px;gap:13px;align-items:center;width:calc(100% - 24px);vertical-align:top}.category-head b{font-variant-numeric:tabular-nums;font-size:21px;color:#164b74}.category-head small{display:block;font-size:11px;font-weight:400;color:var(--muted)}.category-head .category-name{font-size:15px;font-weight:650}.category-head .category-name code{font-size:14px}.category-meta{font-size:13px;color:var(--muted)}.facet{border:1px solid var(--line);border-radius:7px;margin:14px 0;padding:12px 15px}.facet h4{margin:0 0 5px}.facet-values{list-style:none;padding:0;margin:8px 0}.facet-values>li{border-top:1px solid #e1e8ef;margin:0;padding:8px 0}.facet-values>li>details>summary{display:list-item;font-size:14px}.option-count{float:right;font-weight:700;background:#e4eef9;color:#134f7c;border-radius:5px;padding:0 7px}.value-id{font-size:11px;color:var(--muted);margin:7px 0}.coverage{font-size:13px;background:#f0f5f9;padding:10px 13px;border-radius:6px;margin:14px 0}.examples{list-style:none;padding:0}.examples>li{border-left:3px solid #a7cae3;padding:5px 12px}.table-wrap{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:14px;margin:12px 0}th{text-align:left;color:#33536c;background:#edf3f8}td,th{padding:9px 11px;border:1px solid #d8e2eb;vertical-align:top}td.num{text-align:right;font-variant-numeric:tabular-nums}.links{columns:2;column-gap:30px}.links li{break-inside:avoid}footer{border-top:1px solid var(--line);padding-top:20px;color:var(--muted);font-size:13px}.backtop{position:fixed;bottom:16px;right:16px;background:#fff;border:1px solid var(--line);border-radius:8px;padding:8px 12px;box-shadow:0 2px 12px #18344718;text-decoration:none;font-size:13px}.nojs{padding:15px;background:#fff1d1;border-radius:7px}.only-js{display:none}.js .only-js{display:initial}[hidden]{display:none!important}
@media(max-width:780px){.metrics{grid-template-columns:repeat(2,1fr)}.columns,.comparison{grid-template-columns:1fr}.hero{padding:25px 20px}.toolbar{padding:9px 15px}.search-wrap label{display:none}main{padding:22px 15px 70px}.panel{padding:17px}.category-head{grid-template-columns:minmax(130px,1fr) 60px 60px 65px;gap:6px}.category-head b{font-size:18px}.category-head small{font-size:10px}.record-body{padding:4px 15px 17px}details.record>summary{padding:14px}.links{columns:1}nav{font-size:12px;gap:4px 11px}.toolbar p{font-size:11px}.section-result{margin-left:0}h2{font-size:23px}.hero h1{font-size:29px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}@media print{body{font-size:11pt;background:#fff}.toolbar,.backtop,.section-controls,.only-js{display:none!important}.hero{background:#fff;color:#173e59;padding:0}.hero p,.hero a{color:#173e59}.hero code{background:#edf3f8;color:#173e59}.hero h1{font-size:24pt}.wordmark{display:none}main{padding:12px 0}.metrics{grid-template-columns:repeat(4,1fr)}.metric b{font-size:23pt}.panel,details.record{break-inside:avoid}.source-text{background:#fff}pre{max-height:none}details.record>summary{background:#fff}a{color:inherit}.category-head{grid-template-columns:1fr 80px 80px 100px}h2{break-after:avoid}section{margin-bottom:25px}}
"""


SCRIPT = r"""
(() => {
  'use strict';
  document.documentElement.classList.add('js');
  const q = document.querySelector('#report-search');
  const cards = [...document.querySelectorAll('[data-searchable]')];
  const normalize = value => String(value).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/ß/g, 'ss');
  const indexes = new Map(cards.map(card => [card, normalize(card.textContent)]));
  const controls = {categories: document.querySelector('#scheme-filter'), decisions: document.querySelector('#decision-filter'), changes: document.querySelector('#change-filter')};
  function apply() {
    const terms = normalize(q.value.trim()).split(/\s+/).filter(Boolean);
    const visible = {changes:0,categories:0,decisions:0};
    for (const card of cards) {
      const group = card.dataset.group;
      const selector = controls[group].value;
      const matchesSelector = !selector || (group === 'changes' ? card.dataset.features.split(' ').includes(selector) : card.dataset.kind === selector);
      const matches = matchesSelector && terms.every(term => indexes.get(card).includes(term));
      card.hidden = !matches;
      if (matches) visible[group]++;
    }
    for (const [group,count] of Object.entries(visible)) {
      document.querySelector(`#${group}-count`).textContent = String(count);
      document.querySelector(`#${group}-result`).textContent = `${count} von ${document.querySelectorAll(`[data-group="${group}"]`).length} Einträgen`;
      document.querySelector(`#${group}-empty`).hidden = count > 0;
    }
    document.querySelector('#search-status').textContent = terms.length ? `Suchergebnisse: ${visible.changes} Auflagen, ${visible.categories} Kategorien, ${visible.decisions} Düngungsentscheidungen. Auch eingeklappte Texte, JSON-Werte, IDs und Quellen werden durchsucht.` : 'Alle Inhalte liegen in dieser HTML-Datei. Die Suche durchsucht auch eingeklappte Texte, JSON-Werte, IDs und Quellen.';
  }
  q.addEventListener('input', apply);
  for (const field of Object.values(controls)) field.addEventListener('change', apply);
  document.querySelector('#reset-search').addEventListener('click', () => {q.value = ''; for (const field of Object.values(controls)) field.value = ''; apply(); q.focus();});
  document.querySelector('#open-visible').addEventListener('click', () => {for (const card of cards) if (!card.hidden) card.open = true;});
  document.querySelector('#close-all').addEventListener('click', () => {for (const card of cards) {card.open = false; for (const nested of card.querySelectorAll('details')) nested.open = false;}});
  function openAnchor() {
    let id;
    try {id = decodeURIComponent(location.hash.slice(1));} catch {return;}
    const target = document.getElementById(id);
    if (!target) return;
    let parent = target;
    while (parent) {if (parent.tagName === 'DETAILS') parent.open = true; parent = parent.parentElement;}
  }
  window.addEventListener('hashchange', openAnchor);
  openAnchor();
  apply();
})();
"""


class Report:
    def __init__(self, root: Path, output: Path):
        self.root, self.output = root, output
        self.inputs = {key: read(root / value) for key, value in REPORT_FILES.items()}
        self.data = self.inputs["data_report"]
        self.proposal = self.inputs["proposal"]
        self.filters = self.inputs["filters"]
        self.generation = self.inputs["generation"]
        self.requirements = {q["id"]: q for q in read(root / "data/requirements.json")}
        self.documents = {d["id"]: d for d in read(root / "data/documents.json")}
        self.annotations = {a["id"]: a for a in read(root / "data/annotations.json")}
        self.measures = {}
        self.measure_paths = {}
        for path in sorted((root / "data/measures").glob("*.json")):
            measure = read(path)
            self.measures[measure["id"]] = measure
            self.measure_paths[measure["id"]] = path.relative_to(root).as_posix()
        self.reviewed_refs = {r["source_ref"] for r in self.proposal["source_review"]}
        self.qa_path = root / "docs/qa/release-v10.json"
        self.qa = read(self.qa_path) if self.qa_path.exists() else None
        self.independent_path = root / "docs/audit_v10/independent_index_review.json"
        self.independent = read(self.independent_path) if self.independent_path.exists() else None
        self.policy = read(root / "data/classification_filter_policy.json")
        self.validate()

    def validate(self) -> None:
        requirement_hash = sha(self.root / "data/requirements.json")
        for name, recorded in {
            "Datenbericht": self.data["requirements_sha256"],
            "Änderungsvorschlag": self.proposal["after_requirements_sha256"],
            "Klassifikationsgenerierung": self.generation["requirements_sha256"],
        }.items():
            if recorded != requirement_hash:
                raise ValueError(f"{name}: Auflagen-Hash weicht vom aktuellen Datenstand ab.")
        if self.filters["status"] != "passed" or self.filters["errors"]:
            raise ValueError("Die Klassifikationsfilterprüfung enthält offene Fehler.")
        for rel, expected in self.filters["input_sha256"].items():
            if sha(self.root / rel) != expected:
                raise ValueError(f"Filterbericht ist veraltet: {rel} hat sich geändert. Audit erneut ausführen.")
        changes = self.proposal["requirements"]
        if len(changes) != 68 or len(self.data["data_changes"]) != 68:
            raise ValueError("V10 muss genau die 68 dokumentierten Auflagenkorrekturen enthalten.")
        if {r["requirement_id"] for r in changes} != {r["requirement_id"] for r in self.data["data_changes"]}:
            raise ValueError("Änderungsvorschlag und Datenbericht enthalten verschiedene Auflagen.")
        for change in changes:
            if self.requirements[change["requirement_id"]] != change["after"]:
                raise ValueError(f"Kanonische Auflage stimmt nicht mit Nachher-Stand überein: {change['requirement_id']}")
            if change["before"]["text"] != change["after"]["text"]:
                raise ValueError("Eine Textänderung ist im V10-Bericht nicht vorgesehen.")
            for mid in change["measure_ids"]:
                if mid not in self.measures:
                    raise ValueError(f"Unbekannte Maßnahmen-ID: {mid}")
            for ref in collect_refs(change["after"]):
                self.validate_ref(ref)
        categories = self.filters["categories"]
        if len(categories) != 85 or Counter(c["scheme"] for c in categories) != {"capri": 14, "jrc": 57, "jrc_csp": 14}:
            raise ValueError("Die Inventur muss alle 14 CAPRI-, 57 JRC- und 14 JRC-CSP-Codes enthalten.")
        for category in categories:
            for count, ids in ((category["count"], category["measure_ids"]), (category["direct_count"], category["direct_measure_ids"])):
                if count != len(set(ids)) or not set(ids).issubset(self.measures):
                    raise ValueError(f"Inkonsistente Kategorie-IDs: {category['class_id']}")
            for facet in category["facets"]:
                for option in facet["options"]:
                    if option["count"] != len(set(option["measure_ids"])) or not set(option["measure_ids"]).issubset(category["measure_ids"]):
                        raise ValueError(f"Inkonsistente Facetten-IDs: {category['class_id']} / {option['value']}")
        if len(self.data["classification_decisions"]) != 28:
            raise ValueError("Es werden alle 28 Düngungsentscheidungen erwartet.")
        for decision in self.data["classification_decisions"]:
            if decision["measure_id"] not in self.measures:
                raise ValueError("Unbekannte Maßnahme in Düngungsentscheidung.")
            for ref in decision["source_refs"]:
                self.validate_ref(ref)
        for retained in self.data["retained_practice_reviews"]:
            for rid in retained["requirement_ids"]:
                for ref in self.requirements[rid]["source_refs"]:
                    self.validate_ref(ref)
        if self.qa and self.qa.get("canonical_requirements_sha256", requirement_hash) != requirement_hash:
            raise ValueError("Der abschließende QA-Bericht gehört zu einem anderen Auflagenstand.")
        if self.independent:
            if self.independent["inputs"]["requirements_sha256"] != requirement_hash or self.independent["inputs"]["current_index_sha256"] != sha(self.root / "data/classification_assertions.json"):
                raise ValueError("Die unabhängige Indexprüfung gehört zu einem anderen Datenstand.")

    def validate_ref(self, ref: str) -> None:
        if ref not in self.annotations:
            raise ValueError(f"Unbekannter PDF-Beleg: {ref}")
        a = self.annotations[ref]
        doc = self.documents[a["doc"]]
        if not 1 <= a["page"] <= doc["page_count"]:
            raise ValueError(f"Ungültige physische PDF-Seite: {ref}")
        if not (self.root / "web" / doc["url"]).exists():
            raise ValueError(f"Original-PDF fehlt: {doc['id']}")

    def href(self, rel: str) -> str:
        return Path(os.path.relpath(self.root / rel, self.output.parent)).as_posix()

    def link(self, rel: str, label: str | None = None, fragment: str = "") -> str:
        return f'<a href="{esc(self.href(rel) + fragment)}">{esc(label or Path(rel).name)}</a>'

    def measure_list(self, ids: list[str], title: str | None = None) -> str:
        items = []
        for mid in ids:
            m = self.measures[mid]
            name = f"{m.get('code') or 'ohne Code'} · {m['title']}"
            context = " · ".join(str(m.get(k, "")) for k in ("region", "program", "period_id", "edition") if m.get(k))
            items.append(f'<li>{self.link(self.measure_paths[mid], name)}<small>{esc(context)}</small>{code(mid)}</li>')
        heading = title or f"{len(ids)} Maßnahmenfassungen mit IDs anzeigen"
        return f'<details class="measures"><summary>{esc(heading)}</summary><ul class="measure-list">{"".join(items)}</ul></details>'

    def sources(self, refs: set[str] | list[str]) -> str:
        groups: dict[tuple[str, int], list[str]] = {}
        for ref in sorted(set(refs)):
            a = self.annotations[ref]
            groups.setdefault((a["doc"], a["page"]), []).append(ref)
        items = []
        for (docid, page), group in sorted(groups.items()):
            d = self.documents[docid]
            label = f"{d['original_filename']} · PDF-Seite {page}"
            detail = "".join(f'<div>{code(ref)}<blockquote>{esc(self.annotations[ref].get("quote", ""))}</blockquote></div>' for ref in group)
            items.append(f'<li>{self.link("web/" + d["url"], label, f"#page={page}")}<br><span class="small">{esc(d["title"])}</span><details><summary>{len(group)} Quellenbeleg(e) mit Originalauszug</summary>{detail}</details></li>')
        return '<ul class="source-list">' + "".join(items) + "</ul>"

    @staticmethod
    def subject_label(fact: dict) -> str:
        subject = fact.get("subject", {})
        if isinstance(subject, str):
            return subject
        if subject.get("items"):
            return " + ".join(item.get("label", item.get("id", "")) for item in subject["items"])
        return subject.get("label", subject.get("id", "ohne Gegenstand"))

    def fact_summary(self, fact: dict | None) -> str:
        if fact is None:
            return '<p class="small">Noch kein eigener strukturierter Fakt vorhanden.</p>'
        names = {"prohibition": "Verbot", "obligation": "Verpflichtung", "permission": "Erlaubnis", "exception": "Ausnahme", "definition": "Definition", "prohibited": "verboten", "required": "verpflichtend", "allowed": "erlaubt", "lte": "höchstens", "gte": "mindestens", "eq": "genau", "lt": "weniger als", "gt": "mehr als", "between": "zwischen"}
        status_names = {"documented": "Ausnahmen dokumentiert", "reviewed_none": "Geprüft: keine dokumentierte Ausnahme", "unreviewed": "Ausnahmen noch nicht abschließend geprüft"}
        pieces = [f'<div class="fact-subject">{esc(self.subject_label(fact))}</div>']
        pieces.append(badge(names.get(fact.get("modality"), fact.get("modality", fact.get("kind", "Fakt")))))
        if fact.get("operator"):
            pieces.append(badge(names.get(fact["operator"], fact["operator"])))
        for key in ("value", "min", "max", "unit", "frequency", "duration"):
            if key in fact:
                value = fact[key]
                if not isinstance(value, (str, int, float)):
                    value = json.dumps(value, ensure_ascii=False)
                pieces.append(badge(f"{key}: {value}"))
        if fact.get("conditional") is True:
            pieces.append(badge("Mit weiterer Bedingung im Quelltext", "conditional"))
        status = fact.get("exception_status", "unreviewed")
        pieces.append(f'<p class="small">{esc(status_names.get(status, status))} · {code("exception_status: " + status)}' + (' <span>(Feld in diesem Stand nicht vorhanden)</span>' if "exception_status" not in fact else "") + "</p>")
        if fact.get("exceptions"):
            exceptions = []
            for e in fact["exceptions"]:
                name = " ".join(x for x in [e.get("label", e["id"]), e.get("qualifier", "")] if x)
                conditional = badge("bedingt", "conditional") if e.get("conditional") is True else ""
                applies = ", ".join(e.get("applies_to", []))
                exceptions.append(f'<li><b>{esc(name)}</b> {conditional}<br><span class="small">Gilt für {code(applies)} · {code(e["id"])}</span></li>')
            pieces.append('<ul class="fact-exceptions">' + "".join(exceptions) + "</ul>")
        if fact.get("scope"):
            pieces.append('<p class="small">Geltungsbereich: ' + code(json.dumps(fact["scope"], ensure_ascii=False)) + "</p>")
        return "".join(pieces)

    def fact_delta(self, before: dict | None, after: dict) -> str:
        state = "Neu ergänzt" if before is None else "Überarbeitet"
        compare = '<div class="comparison"><div><h5>Vorher</h5>' + self.fact_summary(before) + '</div><div><h5>Nachher</h5>' + self.fact_summary(after) + '</div></div>'
        raw = {"before": before, "after": after}
        return f'<div class="fact-delta"><div class="fact-heading"><h4>{esc(self.subject_label(after))}</h4>{badge(state, "new" if before is None else "changed")}</div><div class="small">{code(after["id"])}</div>{compare}{json_block(raw, "Exaktes Vorher-/Nachher-JSON dieses Faktes")}</div>'

    def changes_html(self) -> str:
        cards = []
        for i, change in enumerate(self.proposal["requirements"], 1):
            before, after = change["before"], change["after"]
            previous = {f["id"]: f for f in before.get("structured", {}).get("facts", [])}
            deltas = [(previous.get(f["id"]), f) for f in after.get("structured", {}).get("facts", []) if previous.get(f["id"]) != f]
            added = sum(old is None for old, _ in deltas)
            features = ["added"] if added else []
            if any(f.get("subject", {}).get("items") for _, f in deltas if isinstance(f.get("subject"), dict)):
                features.append("compound")
            if any(f.get("conditional") or any(e.get("conditional") for e in f.get("exceptions", [])) for _, f in deltas):
                features.append("conditional")
            if any(f.get("exceptions") for _, f in deltas):
                features.append("exceptions")
            titles = " · ".join(dict.fromkeys(self.measures[mid].get("code") or mid for mid in change["measure_ids"]))
            if len(titles) > 180:
                titles = titles[:177] + "…"
            reasons = "".join(f"<li>{esc(reason)}</li>" for reason in change["reasons"])
            body = f'<h3>Originaltext der Auflage</h3><blockquote class="source-text">{esc(after["text"])}</blockquote><p class="small">Der Quelltext ist gegenüber V9 unverändert. Strukturierte Aussagen und ihr Geltungsbereich wurden geprüft.</p><div class="reason"><ul>{reasons}</ul></div>'
            body += self.measure_list(change["measure_ids"])
            body += '<h3>Quellen und physische PDF-Seiten</h3>' + self.sources(collect_refs(after))
            body += f'<h3>{len(deltas)} neue oder überarbeitete Fakten</h3><p class="small">Davon {added} neu ergänzt und {len(deltas) - added} bereits vorhandene Fakten überarbeitet. Unveränderte Fakten bleiben im vollständigen Auflagen-JSON sichtbar.</p>'
            body += "".join(self.fact_delta(old, new) for old, new in deltas)
            body += json_block({"before": before, "after": after}, "Vollständige Auflage: Vorher und Nachher, einschließlich unveränderter Fakten")
            cards.append(f'<details id="{esc(change["requirement_id"])}" class="record" data-searchable data-group="changes" data-features="{esc(" ".join(features))}"><summary><span class="record-title">{i:02d} · {esc(titles)}</span> {badge(f"{len(deltas)} Fakten")}<span class="record-subtitle">{code(change["requirement_id"])} · {len(change["measure_ids"])} Maßnahmenfassung(en)</span></summary><div class="record-body">{body}</div></details>')
        return "".join(cards)

    def category_html(self, c: dict) -> str:
        title = f'<span class="category-name">{code(c["code"])} {esc(c["label"])}<small>{esc(c["scheme_label"])}</small></span>'
        counts = "".join(f'<span><b>{c[key]}</b><small>{label}</small></span>' for key, label in [("before_direct_count", "V9 direkt"), ("direct_count", "V10 direkt"), ("count", "V10 mit Unterkategorien")])
        body = f'<p class="category-meta">{code(c["class_id"])}</p><p>{esc(c["explanation"])}</p><div class="reason">{esc(c["policy"]["reason"])}</div>'
        h = c.get("hierarchy")
        if h:
            body += '<h3>Hierarchie</h3><p>' + esc(h["note"]) + '</p><p>Enthaltene Unterkategorien: ' + ", ".join(code(x.replace("jrc:", "")) for x in h["descendants"]) + '</p>'
            body += self.measure_list(c["direct_measure_ids"], f'{c["direct_count"]} direkt zugeordnete Maßnahmenfassungen')
        body += self.measure_list(c["measure_ids"], f'Alle {c["count"]} Treffer der Kategorie mit Unterkategorien')
        if c["facets"]:
            body += '<h3>Angebotene Unterfilter und überprüfte Treffer</h3><p class="small">Jeder Wert wurde einzeln bei ausgewählter Kategorie ausgeführt. Mehrere Häkchen innerhalb eines Feldes werden mit ODER kombiniert; unterschiedliche Felder müssen im selben passenden Belegzusammenhang erfüllt sein. Werte können dieselbe Maßnahme treffen; ihre Anzahlen dürfen deshalb nicht addiert werden.</p>'
            for f in c["facets"]:
                options = []
                for o in f["options"]:
                    ids = self.measure_list(o["measure_ids"], "Konkrete Maßnahmen mit Namen und IDs")
                    options.append(f'<li><details><summary><span class="option-count">{o["count"]}</span>{esc(o["label"])}</summary><div class="value-id">{code(o["value"])}</div>{ids}</details></li>')
                body += f'<div class="facet"><h4>{esc(f["label"])}</h4><p class="small">{esc(f["reason"])}</p><ul class="facet-values">{"".join(options)}</ul></div>'
            cov = c["facet_coverage"]
            body += f'<div class="coverage"><strong>{cov["measure_count"]} von {c["count"]} Treffern</strong> besitzen mindestens einen angebotenen strukturierten Facettenwert in einem passenden Beleg. Ohne einen solchen Wert ist die Hauptklassifikation nicht automatisch falsch; allgemeine Filter und der Quelltext bleiben verfügbar.</div>'
            if cov["uncovered_measure_ids"]:
                body += self.measure_list(cov["uncovered_measure_ids"], f'{len(cov["uncovered_measure_ids"])} Treffer ohne angebotenen strukturierten Facettenwert')
            if c["narrowing_examples"]:
                examples = []
                for ex in c["narrowing_examples"]:
                    label = " UND ".join(ex["labels"])
                    examples.append(f'<li><b>{esc(label)}</b> → {ex["count"]} Treffer{self.measure_list(ex["measure_ids"], "Ergebnismenge dieses Beispiels")}</li>')
                body += '<h3>Beispiele mit höchstens zehn Treffern</h3><ul class="examples">' + "".join(examples) + "</ul>"
        elif c["code"] in {"G24", "G27"} and c["scheme"] == "jrc":
            body += '<h3>Warum hier kein neuer Unterfilter entsteht</h3>'
            if c["code"] == "G24":
                body += '<p>Alle 19 Treffer behandeln Nachsaatverbote. Die drei wiederverwendeten Quellen enthalten keine unterschiedlichen Nachsaatverfahren. Die geprüften Fußnoten regeln einen Prämienabzug von 30 Euro bei einem bereits gesetzlich geltenden Verbot. Daraus entsteht weder eine Nachsaatmethode noch eine belegte Erlaubnisausnahme. Ein Feld mit ausschließlich „Verbot“ würde keine sinnvolle Auswahl schaffen.</p>'
            else:
                body += '<p>Elf Treffer bleiben vorhanden. Im passenden strukturierten Kategoriebeleg ist keine ausreichende fachliche Differenzierung für zusätzliche Unterfilter dokumentiert. Ein fälschlicher Praxisbezug zur Erneuerung vorhandenen Grünlands wurde entfernt; die betreffenden Maßnahmen bleiben wegen ihrer eigenständigen, korrekt belegten Hauptklassifikation auffindbar. Die unveränderte Trefferzahl bedeutet daher nicht, dass der falsche Beleg behalten wurde.</p>'
            retained = [x for x in self.data["retained_practice_reviews"] if x["class_id"] == c["class_id"]]
            refs = {ref for x in retained for rid in x["requirement_ids"] for ref in self.requirements[rid]["source_refs"]}
            body += self.sources(refs)
        elif not c["facets"]:
            body += '<p class="small">Die Schwelle für neue Kategorie-Unterfilter liegt bei mehr als zehn Treffern. Bereits aktive gespeicherte Einschränkungen können weiterhin angezeigt und entfernt werden.</p>'
        body += json_block({"class_id": c["class_id"], "policy": c["policy"], "hierarchy": c["hierarchy"], "facet_coverage": c["facet_coverage"]}, "Regel für diese Kategorie und erfasste Abdeckung als JSON")
        return f'<details id="category-{esc(c["scheme"])}-{esc(c["code"])}" class="record" data-searchable data-group="categories" data-kind="{esc(c["scheme"])}"><summary><span class="category-head">{title}{counts}</span></summary><div class="record-body">{body}</div></details>'

    def decisions_html(self) -> str:
        cards = []
        for d in self.data["classification_decisions"]:
            changed = d["decision"] != "retained"
            label = "Korrigiert" if changed else "Beibehalten"
            before = ", ".join(x.replace("jrc:", "") for x in d["before"])
            after = ", ".join(x.replace("jrc:", "") for x in d["after"])
            body = f'<p class="lead">{esc(d["title"])}</p><p class="small">{esc(d["edition"])}</p><div class="comparison"><div><h5>Vorher</h5>{code(before)}</div><div><h5>Nachher</h5>{code(after)}</div></div><div class="reason">{esc(d["reason"])}</div>'
            body += self.measure_list([d["measure_id"]], "Maßnahmenfassung im kanonischen JSON")
            body += '<h3>Quellennachweise</h3>' + self.sources(d["source_refs"])
            body += json_block(d, "Klassifikationsentscheidung als JSON")
            cards.append(f'<details id="decision-{esc(d["measure_id"])}" class="record" data-searchable data-group="decisions" data-kind="{"corrected" if changed else "retained"}"><summary><span class="record-title">{code(d["code"])} · {esc(d["title"])}</span> {badge(label, "changed" if changed else "retained")}<span class="record-subtitle">{code(d["measure_id"])} · {esc(d["edition"])}</span></summary><div class="record-body">{body}</div></details>')
        return "".join(cards)

    def qa_html(self) -> str:
        if not self.qa:
            body = '<div class="note limit"><strong>Abschließende Release-Prüfung noch nicht dokumentiert.</strong><p>Die Datei <code>docs/qa/release-v10.json</code> liegt beim Erstellen dieses Berichts noch nicht vor. Die unten genannten Filterzahlen stammen aus der bereits abgeschlossenen Daten- und Filterinventur. Nach Abschluss der Release-Prüfung übernimmt ein erneuter Lauf des Berichtsgenerators deren protokollierte Ergebnisse.</p></div>'
            return body + self.independent_html()
        status = {"passed": "bestanden", "failed": "fehlgeschlagen", "pending": "noch offen", "in_progress": "Abschlussprüfung läuft noch"}.get(self.qa.get("status"), self.qa.get("status", "nicht angegeben"))
        body = '<div class="note"><strong>Dokumentierter Release-Status: ' + esc(status) + '</strong><p>Übernommen aus ' + self.link("docs/qa/release-v10.json") + '. Dieser Bericht führt die Prüfungen nicht selbst aus.</p></div>'
        tests = self.qa.get("tests", {})
        rows = []
        if isinstance(tests, dict):
            for name, result in tests.items():
                if not isinstance(result, dict):
                    continue
                values = [result.get(key, "–") for key in ("total", "passed", "failed", "skipped")]
                rows.append('<tr><td>' + esc(name) + '</td>' + "".join('<td class="num">' + esc(v) + '</td>' for v in values) + '</tr>')
        if rows:
            body += '<div class="table-wrap"><table><thead><tr><th>Prüfgruppe</th><th>Gesamt</th><th>Bestanden</th><th>Fehlgeschlagen</th><th>Übersprungen</th></tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>'
        detail = self.qa.get("checks", {}).get("detail_render", {})
        if detail.get("status") == "passed":
            body += f'<p>Die automatisierte Detailprüfung hat die tatsächlichen Ausgabefunktionen für {detail.get("rendered_measures", "–")} Maßnahmenfassungen ausgeführt, {detail.get("canonical_descriptors", "–")} kanonische JSON-Verweise und {detail.get("pdf_reference_checks", "–")} PDF-Verweise geprüft. Dabei wurden {len(detail.get("errors", []))} Fehler protokolliert. Diese Prüfung verwendet simulierte DOM-Elemente; sie ist keine Prüfung der Darstellung in einem nativen Browser.</p>'
        python_tests = tests.get("python", {}) if isinstance(tests, dict) else {}
        if isinstance(python_tests, dict) and python_tests.get("skipped") and "jsonschema" in str(python_tests.get("skip_reason", "")):
            body += '<p class="small">Die übersprungene Python-Prüfung benötigt die optionale Entwicklungsabhängigkeit <code>jsonschema</code>. Die übrigen kanonischen Daten-, Quellen- und Modellprüfungen wurden ausgeführt; der Originalgrund ist im Protokoll enthalten.</p>'
        body += '<p>Die genaue Prüfmethode, Protokolldateien und Einschränkungen stehen im folgenden Originalprotokoll. Aus Datenprüfungen und simulierten Oberflächenereignissen folgt keine eigenständige visuelle Browserprüfung.</p>'
        body += json_block(self.qa, "Vollständiges Release-Prüfprotokoll mit Grenzen und Logdateien")
        return body + self.independent_html()

    def independent_html(self) -> str:
        if not self.independent:
            return ""
        checks = self.independent.get("checks", [])
        passed = sum(c.get("status") == "passed" for c in checks)
        counts = self.independent["counts"]
        body = f'<div class="panel"><h3>Unabhängiger Gegencheck des Klassifikationsindexes</h3><p>{passed} von {len(checks)} dokumentierten Kontrollen sind bestanden. Der generierte V10-Index wurde mit dem unveränderten V9-Upload verglichen. Er enthält {counts["current_assertions"]} statt {counts["baseline_assertions"]} Zuordnungen: {counts["added"]} ergänzt, {counts["removed"]} entfernt und {counts["updated_same_id"]} unter derselben ID mit aktualisierten Quellenangaben. Änderungen derselben ID betreffen nach diesem Gegencheck ausschließlich Quellenverweise.</p><p>Geprüft wurden außerdem die Abgrenzung gemeinsamer Auflagen, die Reichweite jährlicher Mahdpflichten, G27 im Unterschied zur Grünlanderneuerung und die zwei ausdrücklich korrigierten Hauptklassifikationen.</p>'
        body += self.link("docs/audit_v10/independent_index_review.json", "Unabhängiges Originalprotokoll")
        body += json_block(self.independent, "Alle unabhängigen Kontrollen und geprüften neuen Praxisbezüge")
        return body + "</div>"

    def overview_html(self) -> str:
        s, f, g = self.data["statistics"], self.filters, self.generation
        metric_items = [(s["changed_requirements"], "Auflagen gezielt korrigiert"), (s["added_facts"], "fehlende Fakten ergänzt"), (f["category_count"], "Kategorien vollständig inventarisiert"), (f["verified_options"], "angebotene Filterwerte mit IDs geprüft")]
        metrics = '<div class="metrics">' + "".join(f'<div class="metric"><b>{number}</b><span>{esc(label)}</span></div>' for number, label in metric_items) + '</div>'
        categories = {c["class_id"]: c for c in f["categories"]}
        rows = []
        for cid, reason in [("jrc:P21X", "Vier konkrete Stoffgruppen werden im Zweig mit durchsucht."), ("jrc:F11X", "Zwei korrigierte Totalverbote; die Suche im Zweig zählt zusätzlich die spezifischen Codes."), ("jrc:F112", "Z21/G26 aus 2012 gehören nach Quellenprüfung zum allgemeinen Düngeverbot F11X."), ("jrc:F113", "Dieselben zwei Totalverbote werden nicht länger zusätzlich als spezifisch organisches Verbot gespeichert."), ("jrc:G24", "Nachsaatverbote bleiben auffindbar; keine belegten unterschiedlichen Verfahren."), ("jrc:G27", "Ein unpassender Einzelbeleg wurde entfernt; gültige unabhängige Hauptklassifikationen erhalten die Treffer.")]:
            c = categories[cid]
            rows.append(f'<tr><td><a href="#category-jrc-{c["code"]}">{code(c["code"])}</a></td><td class="num">{c["before_direct_count"]}</td><td class="num">{c["direct_count"]}</td><td class="num">{c["count"]}</td><td>{esc(reason)}</td></tr>')
        body = '<p class="lead">V10 macht zusammengesetzte Auflagen genauer lesbar, begrenzt Unterfilter auf fachlich passende Eigenschaften und öffnet echte JRC-Kategorieäste einschließlich ihrer Unterkategorien.</p>' + metrics
        body += f'<div class="columns"><div class="panel"><h3>Was an den Daten geändert wurde</h3><p>{s["changed_facts"]} Fakten wurden ergänzt oder überarbeitet: {s["added_facts"]} sind neu und {s["changed_facts"] - s["added_facts"]} bestanden bereits. Darunter befinden sich {s["grouped_facts"]} Gruppenfakten mit gleichrangigen Gegenständen. {s["documented_exception_entries"]} Ausnahmeangaben sind ausdrücklich dokumentiert; {s["conditional_exception_entries"]} davon tragen einen Hinweis auf weitere Bedingungen.</p><p>Die korrigierten Auflagen sind mit {s["measure_editions_referencing_changed_requirements"]} Maßnahmenfassungen verknüpft. Originaltexte, bisherige Fakt-IDs und PDF-Quellsegmente bleiben erhalten. Jede einzelne Änderung lässt sich unten im Vorher-/Nachher-Vergleich prüfen.</p></div><div class="panel"><h3>Was beim Filtern geändert wurde</h3><p>Die Inventur umfasst {f["measures"]} sichtbare Maßnahmenfassungen und alle {f["category_count"]} Kategorien. {f["large_categories"]} Kategorien haben mehr als zehn Treffer; {f["large_with_facets"]} bieten fachlich begründete Unterfilter. Bei diesen {f["large_with_small_group_example"]} Kategorien ist jeweils mindestens ein belegter Auswahlweg mit höchstens zehn Treffern dokumentiert.</p><p>Checkboxen erlauben mehrere Werte: ODER innerhalb desselben Feldes, UND zwischen Feldern. Die bisher vorhandenen allgemeinen Filter bleiben bestehen. Bereits gespeicherte Einschränkungen bleiben auch unterhalb der Anzeigeschwelle entfernbar.</p></div></div>'
        body += '<h3>Die wichtigsten Zahlen vor und nach der Korrektur</h3><div class="table-wrap"><table><thead><tr><th>JRC-Code</th><th>V9 direkt</th><th>V10 direkt</th><th>V10 mit Unterkategorien</th><th>Einordnung</th></tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>'
        body += '<div class="note"><strong>Hierarchie ist ein Suchmodus, keine Umklassifizierung.</strong><p>„Mit Unterkategorien“ zählt die konkreten Codes des ausgewählten offiziellen JRC-Zweigs mit. „Nur direkte Zuordnung“ verwendet ausschließlich den ausgewählten Code. Ein spezifisches Mineraldüngerverbot F112 wird durch die erweiterte Suche nicht als vollständiges Düngeverbot F11X gespeichert.</p></div>'
        body += '<h3>Die auffälligsten inhaltlichen Korrekturen</h3><ul><li><strong>P22:</strong> Mineralische und organische Dünger sind als zwei Gegenstände desselben Verbots gespeichert. Festmist von Huf- und Klauentieren bleibt die Ausnahme am organischen Zweig; Kalkung ist als bedingte Ausnahme sichtbar.</li><li><strong>Erlaubnis und Verbot:</strong> Eine im Nebensatz erlaubte Einzelpflanzenbehandlung macht Düngung oder flächigen Pflanzenschutz nicht ebenfalls erlaubt. Solche Vermischungen wurden in den geprüften Belegen getrennt.</li><li><strong>Varianten und Zeiten:</strong> Regeln für ausdrücklich genannte späte Schnittvarianten, bestimmte Verpflichtungsjahre oder das Aussaatjahr erhalten ihren passenden Geltungsbereich.</li><li><strong>F112/F11X:</strong> Z21 und G26 aus 2012 wurden korrigiert. Andere Fassungen behalten ihre spezifischen Codes, wenn Quellen Ausnahmen, zugelassene Beweidung oder eine eigenständig geförderte zusätzliche Leistung belegen.</li><li><strong>OANI:</strong> Der Kategorie-Unterfilter bietet Tierarten und konkrete Tätigkeiten. Allgemeine Modalität, Termine und Regelstruktur werden nicht zusätzlich in dieses Kategorienmenü kopiert.</li></ul>'
        body += f'<div class="note limit"><strong>Umfang der Prüfung</strong><p>Die 68 Auflagenkorrekturen stützen sich auf {s["reviewed_source_refs"]} explizit protokollierte Belege von {s["reviewed_physical_pages"]} physischen PDF-Seiten. Einschließlich der zusätzlich kontrollierten Nachsaat- und Umwandlungsfälle wurden {s["reviewed_pages_including_retained_practices"]} verschiedene Seiten herangezogen. Dies ist eine gezielte fachliche Quellenprüfung innerhalb einer vollständigen Kategorieinventur; es ist keine erneute Vollrekonstruktion sämtlicher PDFs.</p></div>'
        body += f'<p class="small">Die Klassifikationsgenerierung enthält {g["assertions"]} beleggebundene Zuordnungen insgesamt: CAPRI {g["by_scheme"]["capri"]}, JRC {g["by_scheme"]["jrc"]}, JRC-CSP {g["by_scheme"]["jrc_csp"]}. Davon verweisen {g["fact_bound_assertions"]} auf strukturierte Fakten. Die Zählung von Zuordnungen ist von der Zählung der Maßnahmen zu unterscheiden.</p>'
        return body

    def model_html(self) -> str:
        example = self.requirements["req-9020741d4d3e7da7"]["structured"]["facts"]
        fact = next(f for f in example if f["id"] == "fact-379760478b782ec7")
        compact = {
            "id": fact["id"],
            "kind": fact["kind"],
            "subject": {"id": fact["subject"]["id"], "label": fact["subject"]["label"], "items": [{"id": x["id"], "label": x["label"]} for x in fact["subject"]["items"]]},
            "operator": fact["operator"], "modality": fact["modality"],
            "exception_status": fact["exception_status"],
            "exceptions": [{k: e[k] for k in ("id", "label", "qualifier", "applies_to", "conditional") if k in e} for e in fact["exceptions"]],
        }
        body = '<h3>Ein zusammenhängender Fakt, mehrere klar benannte Teile</h3><p><code>subject.items</code> führt gleichrangige Gegenstände einer gemeinsamen Aussage. Der Operator und die Modalität gelten für diese Gruppe. <code>exceptions[].applies_to</code> verweist auf die genaue Gegenstands-ID; die Festmist-Ausnahme des organischen Zweigs wird dadurch nicht versehentlich auf mineralischen Dünger übertragen. Ein <code>qualifier</code> ergänzt etwa die Herkunft „von Huf- und Klauentieren“.</p><p><code>conditional: true</code> kennzeichnet weitere Voraussetzungen im Quelltext. Die einzelnen Bedingungen werden hier bewusst nicht als neuer Regelbaum modelliert. Wer wissen möchte, unter welchen Vorgaben die uNB beispielsweise Kalkung zulässt, liest den Originaltext. Der Marker macht solche Fälle später gezielt auffindbar.</p>'
        body += '<div class="table-wrap"><table><thead><tr><th>Ausnahmestatus</th><th>Bedeutung</th><th>Wirkung beim Filtern</th></tr></thead><tbody><tr><td><code>documented</code></td><td>Mindestens eine Ausnahme wurde ausdrücklich strukturiert und belegt.</td><td>Die konkrete dokumentierte Ausnahme kann als Wert angeboten werden, wenn sie zur Kategorie passt.</td></tr><tr><td><code>reviewed_none</code></td><td>Im geprüften, fachlich abgegrenzten Aussagezusammenhang ist keine Ausnahme dokumentiert.</td><td>Kann „Keine dokumentierten Ausnahmen“ treffen. Das ist keine Aussage über sämtliche anderen Auflagen der Maßnahme.</td></tr><tr><td><code>unreviewed</code> oder fehlendes Feld</td><td>Keine ausreichende negative Aussage über Ausnahmen.</td><td>Wird niemals allein wegen eines leeren oder fehlenden Ausnahmefelds als „keine“ eingeordnet.</td></tr></tbody></table></div>'
        body += '<h3>P22 als kompaktes Datenbeispiel</h3><p>Das Beispiel ist aus dem aktuellen Fakt übernommen. Normalisierung und Quellenfelder sind nur in dieser erklärenden Kurzansicht ausgelassen; der vollständige Vorher-/Nachher-Stand steht in der <a href="#req-9020741d4d3e7da7">Auflagenkorrektur zu P22</a>.</p>' + json_block(compact, "Kompaktes P22-Beispiel öffnen")
        body += '<h3>Warum ältere atomare Fakten trotzdem dieselben Ausnahmen finden</h3><p>Z12 und Z22 aus 2012 besitzen bereits zwei getrennte Düngerverbote. Ihre IDs bleiben erhalten. Zwei ausdrücklich geprüfte Beleggruppen verknüpfen genau diese gleichrangigen Verbote über <code>facet_fact_ids</code>. Ausnahmen werden deshalb im gleichen fachlichen Aussagezusammenhang ausgewertet. Es werden keine beliebigen Ausnahmen aus einer ganzen Maßnahme gesammelt.</p><p>Ein solcher Verbund erfüllt „Keine dokumentierten Ausnahmen“ nur dann, wenn alle betroffenen Haupt- und Verbundfakten ausdrücklich <code>reviewed_none</code> tragen. Die älteren Z12/Z22-Fassungen mit Festmist-Ausnahme fallen folglich nicht in die Gruppe „keine“.</p>'
        body += json_block(self.proposal["classification_fact_bundles"], "Die zwei ausdrücklich geprüften alten Beleggruppen")
        body += '<h3>Regeln für die neuen Unterfilter</h3><ol><li>Erst die gewählte Kategorie und andere aktive Filter zählen. Eigene Kategorie-Unterfilter werden für die Anzeigeschwelle ausgelassen, damit sie während der Verfeinerung nicht verschwinden.</li><li>Neue Kategorie-Unterfilter erscheinen erst bei mindestens elf Treffern. Bei kleineren Mengen bleibt der Hierarchieschalter verfügbar; bereits gespeicherte Einschränkungen können weiterhin entfernt werden.</li><li>Nur fachlich passende und im betreffenden Belegkontext tatsächlich strukturierte Eigenschaften erzeugen Werte. Eine Lücke im Datenmodell ist kein erfundener fachlicher Unterschied.</li><li>Mehrere Werte eines Feldes gelten alternativ. Zwischen Feldern müssen alle gewählten Eigenschaften im selben passenden Klassifikationsbeleg oder seiner ausdrücklich geprüften Beleggruppe zutreffen.</li><li>Die Einträge sind dynamisch und berücksichtigen andere aktive Felder. Der eigene Filter blockiert seine noch möglichen Alternativen nicht.</li></ol>'
        body += '<h3>Offizielle JRC-Hierarchie</h3><p>Die Kanten beruhen auf der veröffentlichten Taxonomie. Gemeinsame Zeichenpräfixe reichen nicht als Verwandtschaftsnachweis. Zwischenknoten ohne bisherigen auswählbaren Katalogeintrag dienen nur der Traversierung; es wurden keine zusätzlichen JRC-Praxiscodes erfunden.</p><p>Primärquelle: <a href="https://publications.jrc.ec.europa.eu/repository/bitstream/JRC133862/JRC133862_01.pdf#page=18" rel="noreferrer">JRC133862, A classification scheme based on farming practices, 2024</a>, DOI 10.2760/33560. Pflanzenschutz: physische PDF-Seite 18; Düngung: physische PDF-Seite 20. Der Link ist ein optionaler externer Quellenverweis; die Bedienung dieses Berichts benötigt keine Verbindung.</p>'
        body += '<h3>Grenzen und bewusst offene Stellen</h3><ul>' + "".join(f'<li>{esc(item)}</li>' for item in self.data["limits"]) + '</ul>'
        body += f'<p>Bei {self.filters["large_with_small_group_example"]} größeren Kategorien existiert jeweils mindestens eine dokumentierte Auswahl mit höchstens zehn Treffern. Das bedeutet nicht, dass jede beliebige Teilmenge oder jeder verbleibende Treffer schon auf diese Größe verfeinert werden kann. Die Kategorienliste weist deshalb zusätzlich die Treffer ohne angebotenen strukturierten Facettenwert aus.</p>'
        body += '<p>Ein Klassifikationsbezug beschreibt die dokumentierte Praxis einschließlich ihrer Modalität; eine gefundene Praxis ist nicht automatisch eine verpflichtend durchzuführende Tätigkeit. Nachsaatverbote bleiben beim Thema Nachsaat auffindbar. Die vorhandenen Quellenfassungen werden nicht allein aufgrund gleichlautender Titel zusammengeführt.</p>'
        return body

    def evidence_html(self) -> str:
        links = [(value, {"data_report": "Datenkorrekturen und 28 Klassifikationsentscheidungen", "proposal": "Exakte Vorher-/Nachher-Daten aller 68 Auflagen", "filters": "Alle 85 Kategorien, Filterwerte und Ergebnis-IDs", "generation": "Klassifikationsgenerierung und entfernte / ergänzte Belege"}[key]) for key, value in REPORT_FILES.items()]
        links += [("docs/audit_v10/classification_filter_review.md", "Kategorieinventur in kompakter Textform"), ("docs/audit_v10/data_review_report.md", "Fachlicher Datenbericht in Textform"), ("data/classification_filter_policy.json", "Maschinenlesbare Hierarchie und Filterregeln"), ("data/requirements.json", "Aktuelle vollständige Auflagendaten"), ("data/documents.json", "Verzeichnis der Original-PDFs"), ("tools/render_report_v10.py", "Reproduzierbarer Generator dieses Berichts")]
        if self.independent:
            links.append(("docs/audit_v10/independent_index_review.json", "Unabhängige fachliche und technische Indexprüfung"))
        body = '<ul class="links">' + "".join('<li>' + self.link(path, label) + '</li>' for path, label in links) + '</ul>'
        body += '<p class="small">Alle PDF-Seitenangaben sind physische Seiten ab 1, wie im PDF-Viewer; gedruckte Seitenzahlen im Dokument können davon abweichen. Relative PDF- und JSON-Links funktionieren innerhalb des entpackten Projektordners. Die Berichtssuche und alle Tabellen funktionieren ohne Netzverbindung und ohne Server.</p>'
        body += '<h3>Reproduktion</h3><p>Im Projektordner ausführen; der Generator liest nur bereits protokollierte Prüfungen:</p><pre>python tools/render_report_v10.py</pre><p>Nach einer erneuten Daten- oder Filtergenerierung zuerst die Inventur aktualisieren:</p><pre>python tools/render_data_review_v10.py\nnode tools/audit_classification_filters_v10.mjs\npython tools/render_report_v10.py</pre><p class="small">Bei verändertem Datenstand oder veralteten Prüf-Hashes bricht der Renderer ab. Eine vorhandene <code>docs/qa/release-v10.json</code> wird automatisch eingebunden. Identische Eingaben erzeugen eine identische HTML-Datei.</p>'
        hashes = {path: sha(self.root / path) for path in REPORT_FILES.values()}
        hashes.update(self.filters["input_sha256"])
        if self.qa:
            hashes["docs/qa/release-v10.json"] = sha(self.qa_path)
        if self.independent:
            hashes["docs/audit_v10/independent_index_review.json"] = sha(self.independent_path)
        body += json_block({"audit_generated_at": self.filters["generated_at"], "report_inputs_sha256": hashes, "data_scope": self.data["statistics"], "filter_scope": {k: v for k, v in self.filters.items() if k not in {"categories", "input_sha256"}}, "generation_delta": {k: self.generation[k] for k in ["assertions", "by_scheme", "reviewed_fact_bundles", "removed_assertion_ids", "added_assertion_ids", "changed_existing_assertion_ids", "corrections"]}}, "Prüfumfang, Datei-Hashes und vollständiger Änderungsnachweis der Zuordnungen")
        return body

    def render(self) -> str:
        stamp = self.filters["generated_at"].replace("T", " ").replace("Z", " UTC")
        controls = '<div class="section-controls only-js"><button id="open-visible" type="button">Sichtbare Einträge öffnen</button> <button id="close-all" type="button">Alle Einträge schließen</button></div>'
        summary = self.overview_html()
        changes = self.changes_html()
        categories = "".join(self.category_html(c) for c in self.filters["categories"])
        decisions = self.decisions_html()
        controls_changes = '<div class="section-controls"><label for="change-filter">Schwerpunkt</label><select id="change-filter"><option value="">Alle Korrekturen</option><option value="added">Mit neu ergänzten Fakten</option><option value="compound">Mit mehreren Gegenständen</option><option value="exceptions">Mit dokumentierten Ausnahmen</option><option value="conditional">Mit bedingten Fakten / Ausnahmen</option></select><span id="changes-result" class="section-result">68 von 68 Einträgen</span></div>'
        controls_categories = '<div class="section-controls"><label for="scheme-filter">Klassifikationssystem</label><select id="scheme-filter"><option value="">Alle drei Systeme</option><option value="capri">CAPRI – Modellkategorien</option><option value="jrc">JRC – Landwirtschaftliche Praktiken</option><option value="jrc_csp">JRC-CSP – Flächen- und Tierkategorien</option></select><span id="categories-result" class="section-result">85 von 85 Einträgen</span></div>'
        controls_decisions = '<div class="section-controls"><label for="decision-filter">Entscheidung</label><select id="decision-filter"><option value="">Alle Entscheidungen</option><option value="corrected">Korrigiert</option><option value="retained">Beibehalten</option></select><span id="decisions-result" class="section-result">28 von 28 Einträgen</span></div>'
        return f'''<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>Deja METT · V10 · Änderungen und Quellenprüfung</title><style>{CSS}</style></head>
<body id="top"><header class="hero"><div class="wordmark"><em>Deja</em><strong>METT</strong><span class="release">V10</span></div><h1>Präzisere Fakten.<br>Nachvollziehbare Kategorien und Filter.</h1><p>Änderungsbericht mit sämtlichen Korrekturen, Originaltexten, PDF-Seiten und konkreten Ergebnislisten. Alle Inhalte sind direkt in dieser Datei enthalten.</p><p class="small">Stand der protokollierten Filterprüfung: {esc(stamp)} · Vorgänger: V9 · Projektversion: 10.0.0</p></header>
<div class="toolbar"><div class="toolbar-inner"><div class="search-wrap"><label for="report-search">Bericht durchsuchen</label><input id="report-search" type="search" placeholder="z. B. P22, Festmist, req-…, F112 oder ein PDF-Dateiname" aria-describedby="search-status" autocomplete="off"></div><button id="reset-search" type="button">Zurücksetzen</button></div><p id="search-status" role="status" aria-live="polite">Die Suche durchsucht auch eingeklappte Texte, JSON-Werte, IDs und Quellen.</p><nav aria-label="Berichtsabschnitte"><a href="#overview">Überblick</a><a href="#changes">Auflagen <span class="count" id="changes-count">68</span></a><a href="#categories">Kategorien <span class="count" id="categories-count">85</span></a><a href="#decisions">Düngung <span class="count" id="decisions-count">28</span></a><a href="#model">Datenmodell und Grenzen</a><a href="#qa">Prüfprotokoll</a><a href="#evidence">Dateien und Reproduktion</a></nav></div>
<main><noscript><p class="nojs">Alle Inhalte sind ohne JavaScript lesbar. Für die globale Suche und die Auswahlmenüs JavaScript aktivieren; alternativ die Suchfunktion des Browsers verwenden.</p></noscript><section id="overview"><h2>Was sich in V10 verbessert</h2>{summary}</section>{controls}
<section id="changes"><h2>68 Auflagenkorrekturen · vollständig nachvollziehbar</h2><p>Jeder Eintrag enthält den unveränderten Originaltext, die Korrekturbegründung, betroffene Maßnahmenfassungen, PDF-Belege und einen exakten Vorher-/Nachher-Vergleich. Die Kurzansicht hebt geänderte Fakten hervor; unveränderte Inhalte bleiben im vollständigen JSON erhalten.</p>{controls_changes}<p class="empty" id="changes-empty" hidden>Keine Auflagenkorrektur passt zu dieser Suche und Auswahl.</p>{changes}</section>
<section id="categories"><h2>Alle 85 Kategorien · Bestand und wirkliche Filterwirkung</h2><p>Die Zahlen sind mit zurückgesetzten allgemeinen Filtern ermittelt. „V9 direkt“ und „V10 direkt“ verwenden ausschließlich den ausgewählten Code; „V10 mit Unterkategorien“ ist der neue JRC-Standard. Bei CAPRI und JRC-CSP wird keine zusätzliche Hierarchie behauptet. Unterfilter werden erst bei mehr als zehn Kategorie-Treffern und bei fachlich geeigneten, unterscheidenden Daten angeboten.</p><p>Die Werte sind keine bloßen Häufigkeiten von Schlagwörtern: Jeder angebotene Wert wurde durch die gemeinsame Filterlogik ausgewertet, und seine konkreten Maßnahmen-IDs wurden geprüft. Die dokumentierten Zahlen beziehen sich auf diesen Datenstand; zusätzliche Filter in der Anwendung können sie weiter verkleinern.</p>{controls_categories}<p class="empty" id="categories-empty" hidden>Keine Kategorie passt zu dieser Suche und Auswahl.</p>{categories}</section>
<section id="decisions"><h2>28 Entscheidungen zu F112 und F11X</h2><p>Diese Liste umfasst sämtliche Maßnahmenfassungen, die im Ausgangsstand direkt F112 oder F11X zugeordnet waren. Zwei Hauptzuordnungen wurden geändert; 26 bleiben mit individueller Begründung erhalten. Der hier gemeinte Code für Mineraldüngerverzicht ist <strong>F112</strong>; P-Codes gehören zum Pflanzenschutz.</p><div class="note"><p>„Jegliche Düngung“ darf nicht isoliert von Ausnahmen, erlaubter Beweidung, Zeiträumen oder der Trennung zwischen Flächenvoraussetzung und zusätzlich geförderter Leistung bewertet werden. Genau diese Unterschiede sind je Fassung unten dokumentiert.</p></div>{controls_decisions}<p class="empty" id="decisions-empty" hidden>Keine Klassifikationsentscheidung passt zu dieser Suche und Auswahl.</p>{decisions}</section>
<section id="model"><h2>Datenmodell, Filterlogik und fachliche Grenzen</h2><div class="panel">{self.model_html()}</div></section>
<section id="qa"><h2>Dokumentierte Prüfungen</h2>{self.qa_html()}<div class="panel"><h3>In diesem Bericht nachprüfbare Filterinventur</h3><p>{self.filters["category_count"]} Kategorien, {self.filters["facet_group_count"]} angebotene Facettengruppen und {self.filters["verified_options"]} einzeln geprüfte Werte; {len(self.filters["errors"])} protokollierte Abweichungen zwischen erwarteten und tatsächlich gefilterten Maßnahmen-IDs. Die Ausgangsliste umfasst {self.filters["measures"]} sichtbare Maßnahmenfassungen. Das Projekt enthält insgesamt {len(self.measures)} gespeicherte Datensätze; ausgeblendete Datensätze werden in den sichtbaren Ergebniszahlen nicht mitgezählt.</p><p>Der Berichtsgenerator prüft zusätzlich konsistente Daten-Hashes, die vollständigen 68/85/28 Eintragsmengen, die Nachher-Stände der Auflagen, sämtliche referenzierten Maßnahmen-IDs und gültige physische PDF-Seiten. Diese Kontrollen ersetzen weder eine vollständige fachliche Neuprüfung aller Quellen noch eine visuelle Browserprüfung.</p></div></section>
<section id="evidence"><h2>Dateien, Quellen und Reproduktion</h2><div class="panel">{self.evidence_html()}</div></section><footer>Deja METT · V10 · Der vollständige Bericht funktioniert offline. Original-PDFs und weitere JSON-Dateien sind über relative Links im entpackten Projekt erreichbar.</footer></main><a class="backtop" href="#top">Nach oben ↑</a><script>{SCRIPT}</script></body></html>'''


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Projektverzeichnis")
    parser.add_argument("--output", type=Path, help="Zieldatei; Standard: docs/AENDERUNGEN_V10.html")
    args = parser.parse_args()
    root = args.root.resolve()
    output = (args.output or root / "docs/AENDERUNGEN_V10.html").resolve()
    report = Report(root, output)
    content = report.render()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(content, encoding="utf-8")
    print(json.dumps({"report": str(output), "bytes": output.stat().st_size, "requirements": 68, "categories": 85, "classification_decisions": 28, "release_qa": report.qa.get("status", "not_recorded") if report.qa else "not_recorded", "sha256": sha(output)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
