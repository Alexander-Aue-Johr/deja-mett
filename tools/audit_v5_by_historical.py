#!/usr/bin/env python3
"""V5: source-assignment audit for BY PDFs 02–04; staged, never writes data/.

Native line manifests were reviewed against the supplied immutable PDFs. The
result deliberately distinguishes complete source assignment from a complete
formalisation of every external legal rule. Use apply_audit_v5_by_historical.py
to apply the resulting deltas after all parallel source audits have completed.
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

import audit_v4_by_historical as base
from audit_v4_by_historical import F, ALL, ANY, NOT, IF, REQUIRE

ROOT = Path(__file__).resolve().parents[1]
METHOD = "pdf_assignment_audit_v5"
DAY = "2026-10-08"
VERSION = "5.0.0"
base.METHOD, base.DAY, base.VERSION = METHOD, DAY, VERSION


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class Audit(base.Audit):
    def __init__(self, root):
        super().__init__(root)
        self.scope_specs = {}
        self.new_measures = []
        self.new_relations = []
        self.visual = set()
        self.editorial = collections.defaultdict(dict)

    def page_lines(self, doc, page):
        lines=super().page_lines(doc,page)
        # In this supplied PDF only Wingdings2 uses U+0001/U+00BF for the
        # visibly printed obligation star. This is a font encoding repair,
        # not a change of the historical wording or a guessed OCR character.
        if doc=="doc-04":
            raw=self.pdfs[doc][page-1].get_text("dict")
            glyphs={c for b in raw["blocks"] for l in b.get("lines",[]) for s in l["spans"] if s.get("font")=="Wingdings2" for c in s["text"] if c in "\x01¿"}
            for line in lines:
                for c in glyphs:line["text"]=line["text"].replace(c,"*")
        return lines

    def source(self, *args):
        text, old = super().source(*args)
        new = old.replace("audit-v4-byh-a-", "audit-v5-byh-a-")
        obj = self.ann.pop(old)
        obj["id"] = new
        self.ann[new] = obj
        return text, new

    def model(self, *args, **kwargs):
        super().model(*args, **kwargs)
        req = args[0]
        for key in ["structured", "constraints"]:
            req[key] = json.loads(json.dumps(req[key], ensure_ascii=False).replace("fact-v4-byh-", "fact-v5-byh-").replace("rule-v4-byh-", "rule-v5-byh-"))

    def measures(self, doc, *, year=None, program=None, codes=None):
        result = []
        for m in self.ms.values():
            if doc not in m.get("source_documents", []) or m.get("status") == "placeholder":
                continue
            if year and year not in m.get("edition", ""):
                continue
            if program and not m.get("program", "").startswith(program):
                continue
            if codes and m.get("code") not in codes:
                continue
            result.append(m["id"])
        return sorted(result)

    def block(self, slug, owners, source, label, *, scope="common", group=None,
              facts=(), rules=(), context=False, partial=True, note=None):
        assert owners, slug
        reason = note or ("Quellenabschnitt vollständig und editionssicher zugeordnet. "
            + ("Dokument-/Verfahrenskontext; keine eigenständige Bewirtschaftungsauflage." if context else
               "Die ausdrücklich modellierten Fakten sind geprüft; externe Rechtsfolgen und Ermessensentscheidungen bleiben im vollständigen Quellenwortlaut erhalten."))
        pieces=[]
        for d,p,selections in source:
            indices=[]
            for item in selections:indices.extend([item] if isinstance(item,int) else range(item[0],item[1]+1))
            lines=self.page_lines(d,p)
            pieces.append(base.clean([lines[i]["text"] for i in dict.fromkeys(indices)]))
        joined=pieces[0]
        for piece in pieces[1:]:
            if joined.endswith("-") and re.match(r"^[a-zäöüß]",piece) and not re.match(r"^(?:und|oder|bzw)\b",piece):joined=joined[:-1]+piece
            else:joined+=" "+piece
        override=joined if joined!=" ".join(pieces) else None
        r = super().add(slug, owners, source, facts, rules, rid="req-v5-byh-" + slug,text=override,
            reason=reason, kind="administrative" if context else "general",
            status="reviewed_structured" if facts else "reviewed_context" if context else "reviewed_no_fact", partial=partial)
        if context:
            r["role"] = "source_context"
        self.scope_specs[r["id"]] = {"scope": scope, "label": label,
            "group_id": group or "byh-" + source[0][0] + "-common",
            "reason": "Geltungsbereich aus Überschrift und vollständigem Quellenabschnitt, nicht aus der Anzahl der Datensatzverwendungen abgeleitet.",
            "method": METHOD}
        return r

    def mark(self, doc, page, selections, reason):
        for v in selections:
            indices = [v] if isinstance(v, int) else range(v[0], v[1] + 1)
            for i in indices:
                self.editorial[doc, page][i] = reason


def S(doc, page, *selections):
    return (doc, page, list(selections))


def docs02(a):
    d="doc-02"; allm=a.measures(d); kul=a.measures(d,program="KULAP"); vnp=a.measures(d,program="VNP")
    # Front matter and the extension rules are materially different from a new
    # 2012–2016 undertaking and are therefore only attached to this edition.
    a.block("2012-extension-context",allm,[S(d,1,(3,8),(11,13))],"Verlängerung 2007–2011 bis 2013",context=True)
    a.block("2012-extension-duration",allm,[S(d,1,(14,18))],"Gemeinsame Verlängerungsbestimmungen",facts=[F("extension_duration","Verlängerung auslaufender Verpflichtung", "eq",2,"year",kind="duration",quote="zwei Jahre"),F("extension_last_year","Letztes Jahr der Verlängerung","eq",2013,"year",kind="date",dimension="calendar_year",quote="2013")])
    a.block("2012-extension-selection",allm,[S(d,1,(19,30))],"Gemeinsame Verlängerungsbestimmungen",facts=[F("selection","Auswahl einzelner bisher geförderter Feldstücke zur Verlängerung","permitted",modality="permission",quote="die Verlängerung entweder auf ein bzw. einzelne Feldstücke zu beschränken oder aber alle Feldstücke in die Verlängerung einzubeziehen"),F("new_fields","Zusätzliche Feldstücke bei einzelflächenbezogener Verlängerung","prohibited",modality="prohibition",quote="Zusätzliche Feldstücke können bei ihnen jedoch nicht in die Verlängerung aufgenommen werden")])
    a.block("2012-extension-kulap-area",kul,[S(d,1,(31,35))],"KULAP · Gemeinsame Verlängerungsbestimmungen",group="byh-doc02-kulap",facts=[F("area_years","Bewirtschaftungsjahre der betriebs-/betriebszweigbezogenen Verlängerung","in",[2012,2013],kind="category",modality="definition")])
    a.block("2012-transfer-summary",allm,[S(d,1,(36,41))],"Gemeinsame Verlängerungsbestimmungen",facts=[F("transfer_share","Förderunschädlich übertragbare Fläche ohne Verpflichtungsübernahme","lte",50,"percent",dimension="area_share",scope={"basis":"Verpflichtungsfläche im Jahr 2011"},quote="nicht mehr als 50 %")])
    a.block("2012-new-applications-distinction",allm,[S(d,1,(42,53))],"Abgrenzung zur Neuantragstellung 2012–2016",context=True)
    for slug,lo,hi,facts in [
      ("unchanged",69,75,[F("unchanged_obligations","Ursprüngliche Auflagen während der Verlängerung unverändert einhalten")]),
      ("breaches",76,79,[F("breach_entire_period","Abweichungen in der Verlängerung können gesamten Verpflichtungszeitraum seit 2007 betreffen",modality="consequence")]),
      ("choice",80,88,[F("extension_measure_choice","Alle auslaufenden oder nur ausgewählte Maßnahmen verlängern","permitted",modality="permission")]),
      ("appendix-choice",89,92,[F("appendix_choice","Verlängerung je Maßnahme und gegebenenfalls Feldstück mit Ja oder Nein im Antrag kennzeichnen")]),
      ("appendix-required",93,97,[F("appendix_required","Anlage zum Verlängerungsantrag beifügen; bei VNP/EA zusätzlich Zustimmung der UNB")]),
      ("fallow-codes",98,111,[F("blocking_codes","Betroffene Einzelflächen mit A02/A03 im FNN kennzeichnen oder fehlende Sperrcodes schriftlich bestätigen")])]:
        a.block("2012-"+slug,allm,[S(d,1,(lo,hi))],"Gemeinsame Antragsbestimmungen",facts=facts)
    a.block("2012-budget",allm,[S(d,2,(41,59))],"Gemeinsame Haushalts- und Fördervorbehalte",context=True,
            facts=[F("no_entitlement","Rechtsanspruch auf Förderung","prohibited",modality="definition"),F("budget","Förderung steht unter Haushaltsvorbehalt",modality="definition")])
    a.block("2012-revision",allm,[S(d,2,(60,68))],"Gemeinsame Revisionsklausel",facts=[F("revised_mandatory_baseline","Grundanforderungen ändern die freiwilligen Verpflichtungen",modality="condition"),F("end_without_repayment","Vorzeitige Beendigung ohne Rückerstattung bei geänderter Grundanforderung","permitted",modality="permission")],rules=[IF("revised_mandatory_baseline","end_without_repayment")])
    a.block("2012-area-additions",allm,[S(d,2,(76,132))],"Gemeinsame Regeln für Flächenzugänge",facts=[F("additional_area_share","Obergrenze zusätzlich einbezogener Fläche","lte",50,"percent",dimension="area_share",quote="max. 50 %"),F("small_addition","In jedem Fall zulässiger geringer Flächenzugang","lte",2,"ha",dimension="area",quote="bis zu 2 ha LF"),F("organic_restart","Ökolandbau: neuer Antrag bei Flächenzugang von mehr als 50 %","gt",50,"percent",dimension="area_share",quote="mehr als 50 %")],note="Vollständiger gemeinsamer Ausnahmeabschnitt; neue Fläche, Übernahme und neuer Ökolandbau-Antrag bleiben unterschieden. Die Zahlen sind kontextbezogen; keine pauschale Zulassung jedes Flächenzugangs.")
    a.block("2012-transfer-detail",allm,[S(d,2,(133,142)),S(d,3,(1,28))],"Gemeinsame Regeln für Betriebsübergang und Flächenabgang",facts=[F("transfer_share","Abgabe ohne Verpflichtungsübernahme innerhalb Verlängerung","lte",50,"percent",dimension="area_share",scope={"basis":"ursprünglich einbezogene Fläche 2011"},quote="nicht mehr als 50 %"),F("retirement_years","Bereits erfüllte Verpflichtungsdauer bei Tätigkeitsaufgabe ohne möglichen Nachfolger","gte",3,"year",kind="duration",quote="bereits drei Jahre")])
    a.block("2012-change",allm,[S(d,3,(29,46))],"Gemeinsame Regeln für Maßnahmenwechsel",facts=[F("new_period","Neue Verpflichtungsdauer bei zulässigem Maßnahmenwechsel","eq",5,"year",kind="duration",quote="neuer 5-jähriger Verpflichtungszeitraum")])
    a.block("2012-reallotment",allm,[S(d,3,(47,56))],"Gemeinsame Regeln bei Flurbereinigung",facts=[F("impossible_adjustment","Anpassung nach Bodenordnung unmöglich",modality="condition"),F("no_repayment","Verpflichtungsende ohne Erstattung bisheriger Zuwendungen","permitted",modality="consequence")],rules=[IF("impossible_adjustment","no_repayment")])
    a.block("2012-controls",allm,[S(d,4,(47,68))],"Gemeinsame Kontrollen und Folgen",context=True,facts=[F("controls","Verwaltungs- und anteilige Vor-Ort-Kontrollen sowie mögliche Probenahmen",modality="definition")])
    a.block("2012-notification",allm,[S(d,4,(69,74))],"Gemeinsame Mitteilungspflichten",facts=[F("changes","Förderrelevante Änderungen unverzüglich schriftlich an das AELF melden"),F("force_majeure_report","Meldung höherer Gewalt nach wiedererlangter Handlungsfähigkeit","lte",10,"working_day",kind="duration",dimension="duration",quote="innerhalb von 10 Arbeitstagen",temporal={"reference_event":"Antragsteller ist zur Meldung wieder in der Lage"})])
    a.block("2012-subsequent-management",allm,[S(d,4,(75,80))],"Gemeinsame Folgebewirtschaftung",facts=[F("resumption","Ursprüngliche Bewirtschaftung nach Verpflichtungsende bei nicht entgegenstehendem Recht","permitted",modality="permission")])
    a.block("2012-kulap-objectives",kul,[S(d,4,(81,100))],"KULAP · Programmziele",group="byh-doc02-kulap",context=True)
    a.block("2012-vnp-objectives",vnp,[S(d,10,(28,55))],"VNP/EA · Programmziele",group="byh-doc02-vnp",context=True)
    a.block("2012-arable-definition",a.measures(d,codes=["A31","A32","A33","A34","A35","A36","A37"]),[S(d,7,(1,5))],"KULAP · Quellenabschnitt Acker",scope="parent",group="byh-doc02-arable",context=True)
    a.block("2012-vnp-arable-definition",a.measures(d,codes=["G11","G12","G13","Z11","Z12","Z14","ZC1","ZC2","ZC3","ZC4"]),[S(d,10,(119,126))],"VNP/EA · Biotoptyp Acker",scope="parent",group="byh-doc02-vnp-arable",context=True)
    a.block("2012-grassland-use",a.measures(d,codes=["G21","G22","G23","G24","G25","G26","G27","G28","Z21","Z22","Z24"]+[f"ZW{i}" for i in range(1,10)]),[S(d,12,(1,3))],"VNP/EA · Biotoptyp Wiesen",scope="parent",group="byh-doc02-vnp-meadows",facts=[F("main_use","Hauptnutzung in der Vegetationsperiode","lte","11-15","date",dimension="date",quote="bis spätestens 15.11.")])
    a.block("2012-pasture-use",a.measures(d,codes=["G31","G32","Z34"]+[f"ZE{i}" for i in range(1,5)]),[S(d,13,(111,113))],"VNP/EA · Biotoptyp Weiden",scope="parent",group="byh-doc02-vnp-pastures",facts=[F("main_use","Hauptnutzung in der Vegetationsperiode","lte","11-15","date",dimension="date",quote="bis spätestens 15.11.")])
    for slug,p,lo,hi,codes,label in [
      ("arable",11,126,173,["G11","G12","G13","Z11","Z12","Z14"]+[f"ZC{i}" for i in range(1,5)],"Acker"),
      ("meadows",13,9,110,["G21","G22","G23","G24","G25","E22","E23","E24","E25","G26","G27","G28","Z21","Z22","Z24"]+[f"ZW{i}" for i in range(1,10)],"Wiesen"),
      ("pastures",13,184,206,["G31","G32","Z34"]+[f"ZE{i}" for i in range(1,5)],"Weiden"),
      ("ponds",14,46,62,["G41","G42","G43","G44","Z45"],"Teiche")]:
        a.block("2012-table-"+slug,a.measures(d,codes=codes),[S(d,p,(lo,hi))],"VNP/EA · Kombinationstabelle "+label,scope="parent",group="byh-doc02-table-"+slug,context=True,note="Vollständige Original-Kombinationstabelle als zusammengehöriger Quellenkontext. Spalten, Lebensraumbezug und Fußnoten bleiben gemeinsam erreichbar; keine neue Vererbungsbeziehung aus Kombinierbarkeit abgeleitet.")
    a.block("2012-cc-sanctions",allm,[S(d,14,(83,95))],"Gemeinsame Cross-Compliance-Folgen",context=True,facts=[F("reduction","Kürzung im Feststellungsjahr nach Schwere","between",1,"percent",max_value=5,quote="zwischen 1 und 5 %"),F("repeat_window","Zeitraum wiederholter Verstöße","eq",3,"year",kind="duration",quote="innerhalb von drei Kalenderjahren"),F("maximum_reduction","Mögliche Kürzung bei Wiederholung oder Vorsatz","lte",100,"percent",quote="bis zu 100 %")])
    a.block("2012-privacy",allm,[S(d,14,(96,107))],"Gemeinsame Veröffentlichung und Datenschutz",context=True)


def docs03(a):
    d="doc-03"; owners=a.measures(d,year="2022"); kul=a.measures(d,year="2022",program="KULAP")
    pond=a.measures(d,codes=["B58"])+a.measures(d,year="2022",program="VNP"); onlyvnp=a.measures(d,year="2022",program="VNP")
    field=[mid for mid in owners if mid not in a.measures(d,codes=["B49","B56","B59 (investiv)","B60"])]
    a.block("2022-document",owners,[S(d,1,(1,9))],"AUM-Richtlinie vom 23.12.2021",context=True)
    # One connected bibliographic section, physically spanning five pages.
    a.block("2022-legal-basis",owners,[S(d,1,(10,28)),S(d,2,(1,32)),S(d,3,(1,33)),S(d,4,(1,31)),S(d,5,(1,17))],"Gemeinsame Rechtsgrundlagen",context=True)
    a.block("2022-budget",owners,[S(d,5,(18,21))],"Gemeinsamer Haushaltsvorbehalt",context=True,facts=[F("budget","Förderung im Rahmen verfügbarer Haushaltsmittel ohne Rechtsanspruch",modality="definition")])
    a.block("2022-objectives",owners,[S(d,5,(22,30)),S(d,6,(1,6))],"Gemeinsame Förderziele",context=True)
    a.block("2022-subject",owners,[S(d,6,(7,29))],"Gegenstand und fachliche Prioritäten der Förderung",context=True)
    a.block("2022-responsibility",owners,[S(d,7,(1,8))],"Gemeinsame fachliche Zuständigkeiten",context=True,facts=[F("authority","Fördervollzug bei den Ämtern für Ernährung, Landwirtschaft und Forsten",modality="definition")])
    a.block("2022-document-structure",owners,[S(d,7,(9,38)),S(d,8,(1,26))],"Aufbau, Vorrang spezifischer Regeln und Anlagenverzeichnis",context=True)
    a.block("2022-calendar",owners,[S(d,9,(15,21))],"Gemeinsamer Bewilligungs- und Verpflichtungszeitraum",facts=[F("period_start","Grundsätzlicher Verpflichtungsbeginn","eq","01-01","date",dimension="date",quote="1. Januar"),F("period_end","Grundsätzliches Verpflichtungsende","eq","12-31","date",dimension="date",quote="31. Dezember"),F("late_application","Bei Antrag nach dem 1. Januar beginnt Bewilligungszeitraum am Antragstag",modality="definition")],note="Grundregel nach Teil I; besondere Laufzeiten und Fristen in den Teilen IV–VIII gehen vor. Keine Laufzeit aus einer älteren Ausgabe übernommen.")
    a.block("2022-criteria-explanation",owners,[S(d,9,(28,32)),S(d,10,(1,6))],"Bedeutung von Förderkriterien und Verpflichtungen",context=True)
    a.block("2022-obligations",owners,[S(d,10,(7,22))],"Gemeinsame Grundanforderungen und Einhaltungspflicht",facts=[F("baseline","Einschlägige Grundanforderungen, Mindesttätigkeiten und Dünge-/Pflanzenschutzanforderungen einhalten"),F("undertaking","Förderkriterien, Verpflichtungen und sonstige Auflagen während des Verpflichtungszeitraums einhalten")])
    a.block("2022-financing",owners,[S(d,10,(23,34))],"Gemeinsame Art der Zuwendung",context=True,facts=[F("annual_payment","Flächen- und tierbezogene Maßnahmen werden jährlich gezahlt",modality="definition"),F("investment_financing","Nichtproduktive Investitionen: Projektförderung als Zuschuss",modality="definition")],note="Gemeinsame Grundregel; die ausdrücklich abweichende Anteilfinanzierung bei B59 investiv bleibt im spezifischen Abschnitt ausgewiesen.")
    a.block("2022-payment-determination",field,[S(d,11,(1,11))],"Gemeinsame Ermittlung der jährlichen Zuwendung",facts=[F("annual_application","Jährlicher Zahlungsantrag und aktuelle InVeKoS-Daten bestimmen die Auszahlung",modality="definition"),F("measure_codes","Beantragte Maßnahmen im FNN mit Maßnahmencodes gesondert ausweisen")])
    a.block("2022-out-of-production",field,[S(d,11,(12,15))],"Gemeinsame Grundregel zu aus der Produktion genommenen Flächen",facts=[F("fallow_exclusion","Grundsätzlich keine Zuwendung für aus der Produktion genommene Flächen","prohibited",modality="prohibition")],note="Grundregel nach I.4.4; ausdrücklich benannte Ausnahmen in den spezifischen Teilen gelten vorrangig. Keine neue Aussage zu fehlenden Detailmerkblättern.")
    a.block("2022-combination-annex",owners,[S(d,11,(16,26))],"Gemeinsame Kombinationsgrundlagen",context=True)
    a.block("2022-overlap-intro",owners,[S(d,11,(27,36)),S(d,12,(1,3))],"Gemeinsame Grundsätze bei Auflagenüberschneidung",context=True)
    for slug,lo,hi,label,facts in [
      ("plans",4,9,"Fachpläne und Erhaltungsziele",[F("plans","Fachpläne und Natura-2000-Erhaltungsziele begründen keine rechtlichen Auflagenüberschneidungen",modality="definition")]),
      ("funded-overlap",10,21,"Identische öffentlich oder privat finanzierte Bewirtschaftungsbeschränkungen",[F("overlap_payment","Keine zusätzliche Förderung derselben finanzierten Pflicht","prohibited",modality="prohibition"),F("natura_active","Zusätzliche freiwillige aktive Natura-2000-Leistungen bleiben förderfähig","permitted",modality="permission")]),
      ("protected-area-overlap",22,33,"Wasserschutzgebiete und ankaufsgeförderte Flächen",[F("partial_identity","Teilidentische Bindungen in den ausdrücklich genannten Schutz-/Ankaufsfällen schließen Förderung aus","prohibited",modality="prohibition")])]:
        a.block("2022-overlap-"+slug,owners,[S(d,12,(lo,hi))],"Gemeinsame Regeln · "+label,facts=facts)
    a.block("2022-private-contracts",owners,[S(d,13,(1,3))],"Gemeinsame Regeln zu privatrechtlichen Beschränkungen",facts=[F("private","Privatrechtliche Bewirtschaftungsbeschränkungen stehen staatlicher Förderung grundsätzlich nicht entgegen","permitted",modality="permission")])
    a.block("2022-no-double-funding",owners,[S(d,13,(4,14))],"Gemeinsamer Ausschluss von Doppelförderung",facts=[F("program_exclusive","Dieselbe Fläche grundsätzlich nur über KULAP oder VNP; Tabellen-Ausnahmen vorbehalten",modality="definition"),F("same_payment","Dieselbe Maßnahme auf derselben Fläche aus einem weiteren Programm fördern","prohibited",modality="prohibition")])
    a.block("2022-nature-additions",owners,[S(d,13,(15,25))],"Gemeinsame Regeln zu zusätzlichen Naturschutzmaßnahmen",facts=[F("nonidentical_additions","Zusätzliche Naturschutzmaßnahmen ohne Teilidentität der Verpflichtungen","permitted",modality="permission")])
    a.block("2022-annexes",owners,[S(d,14,(1,5))],"Bestandteile der Richtlinie",context=True)
    a.block("2022-subsequent-management",owners,[S(d,14,(6,11))],"Gemeinsame Folgebewirtschaftung",facts=[F("subsequent","Ursprüngliche Bewirtschaftung nach Ende bei nicht entgegenstehendem Recht","permitted",modality="permission")])
    a.block("2022-change",owners,[S(d,14,(12,18))],"Gemeinsame Regeln für Maßnahmenwechsel",facts=[F("higher_extensification","Wechsel in höhere Extensivierung nur auf Antrag und mit neuem Verpflichtungszeitraum",modality="definition"),F("cross_program_change","Wechsel KULAP-Einzelflächenmaßnahme zu VNP während laufender Verpflichtung","prohibited",modality="prohibition")])
    a.block("2022-transfer",owners,[S(d,15,(1,13))],"Gemeinsame Regeln für Betriebsübergang und Flächenabgang",facts=[F("report","Abgang spätestens mit folgendem Mehrfachantrag dem AELF melden"),F("retained_repurposed","Im Betrieb verbleibende umgenutzte oder bebaute Flächen: erhaltene Zuwendung grundsätzlich zurückerstatten",modality="consequence")])
    a.block("2022-reallotment",owners,[S(d,15,(14,24))],"Gemeinsame Regeln bei Bodenneuverteilung",facts=[F("reallotment","Übertragung auf neue Grundstücke oder Besitzer bei weiterhin erfüllten Fördervoraussetzungen","permitted",modality="permission"),F("impossible_adjustment","Wenn Anpassung unmöglich: Ende ohne Erstattung bisheriger Zuwendungen","permitted",modality="consequence")])
    a.block("2022-deviations",owners,[S(d,15,(25,35))],"Gemeinsame Rechtsfolgen bei Abweichungen",context=True,facts=[F("tree_equivalence","Flächenäquivalent eines Baumes bei Streuobst-Sanktionsberechnung","eq",0.01,"ha",dimension="area",scope={"basis":"ein beantragter Streuobstbaum bei B57/H28/W07; nur Sanktionsberechnung"},quote="ein Baum mit 0,01 ha")])
    a.block("2022-sanctions",owners,[S(d,16,(1,17))],"Gemeinsame Rechtsfolgen bei nicht eingehaltenen Auflagen",context=True)
    a.block("2022-false-information",owners,[S(d,16,(18,28))],"Gemeinsame Rechtsfolgen bei falschen oder fehlenden Angaben",context=True,facts=[F("exclusion_current","Ausschluss im Feststellungsjahr und darauffolgenden Kalenderjahr von derselben Maßnahme",modality="consequence")])
    a.block("2022-force-majeure",owners,[S(d,16,(29,37)),S(d,17,(1,2))],"Gemeinsame Regeln bei höherer Gewalt",facts=[F("force_majeure","Anteilige Kürzung nur für vor Ereignis nicht entstandene Zusatzkosten oder Einkommensverluste",modality="consequence"),F("criteria_exception","Keine Kürzung oder Verwaltungssanktion bei betroffenen Förderkriterien und sonstigen Auflagen",modality="exception")])
    a.block("2022-early-exit",owners,[S(d,17,(3,13))],"Gemeinsame Folgen fehlender oder unzulässiger Zahlungsanträge",context=True)
    a.block("2022-synchronisation",owners,[S(d,17,(14,24),35)],"Gemeinsame Synchronisationsregelung",facts=[F("synchronisation","Neue gemeinsame Verpflichtung muss gesamte ursprüngliche Fläche umfassen und mindestens gleich strenge Bedingungen haben")])
    a.block("2022-revision",owners,[S(d,17,(25,34)),S(d,18,(1,2))],"Gemeinsame Revisionsklausel",facts=[F("revision_exit","Nicht akzeptierte notwendige Anpassung: Verpflichtungsende ohne Sanktion/Rückzahlung des bereits erbrachten Zeitraums","permitted",modality="permission")])
    a.block("2022-authority",owners,[S(d,18,(3,16))],"Gemeinsame Verfahrenszuständigkeit und Haushaltskommunikation",context=True)
    a.block("2022-application-documents",field,[S(d,18,(28,35))],"Gemeinsame Antragsunterlagen",facts=[F("documents","Feldstücksliste, erforderliche Bewertungsblätter, KMU-Erklärung und Beschränkungsnachweise entsprechend beantragter Maßnahme beifügen")])
    a.block("2022-processing",owners,[S(d,19,(12,30))],"Gemeinsame behördliche Antragsbearbeitung",context=True)
    a.block("2022-controls",owners,[S(d,20,(1,28))],"Gemeinsame Kontrollen",context=True,facts=[F("cc_rate","Anteil der Antragsteller für Cross-Compliance-Vor-Ort-Kontrolle","gte",1,"percent",quote="mindestens einem Prozent",scope={"basis":"alle Antragsteller; behördlicher Kontrollsatz"})])
    a.block("2022-recovery",owners,[S(d,20,(29,34)),S(d,21,(1,4))],"Gemeinsame Rückforderungen, Verzinsung und Bagatellgrenze",context=True,facts=[F("recovery_threshold","Betragsgrenze für unterbleibende Rückforderung","lte",250,"EUR",dimension="money",quote="nicht mehr als 250 Euro")])
    a.block("2022-kulap-areas",kul,[S(d,22,(11,24))],"KULAP · Gemeinsame Gebietskulissen",group="byh-doc03-kulap2022",context=True)
    a.block("2022-kulap-fallow-exception",kul,[S(d,23,(5,8))],"KULAP · Ausdrückliche B47-Ausnahme",group="byh-doc03-kulap2022",context=True)
    # Part III is a separate regime from the part V pond measures. Keep it as
    # source context, with precedence explicit, not as false pond eligibility.
    a.block("2022-vnp-section-context",onlyvnp,[S(d,24,(1,31)),S(d,25,(1,36)),S(d,26,(1,18))],"VNP · Abgrenzung zum eigenständigen Teichabschnitt V",group="byh-doc03-vnp2022",context=True,
            note="Teil III gehört zum VNP-Richtlinienkontext. Für den hier vorhandenen Teich-Gruppeneintrag gelten die gesonderten Bestimmungen in Teil V; die Mindestbetriebsfläche von 0,3 ha und die Förderung außerhalb der Teiche werden nicht als Teich-Förderkriterium oder Filterfakt übernommen.")
    b60=a.measures(d,year="2022",codes=["B60"])
    a.block("2022-b60-legal",b60,[S(d,27,(1,12))],"B60 · Rechtlicher Rahmen und Anpassung",scope="direct",group="byh-doc03-b60",context=True)
    a.block("2022-b60-deviations",b60,[S(d,28,(14,21))],"B60 · Abweichungen und Einjährigkeit",scope="direct",group="byh-doc03-b60",context=True)
    a.block("2022-b60-publication",b60,[S(d,29,(3,11))],"B60 · Veröffentlichung",scope="direct",group="byh-doc03-b60",context=True,facts=[F("publication_threshold","Einzelbeihilfe für Veröffentlichung ab 2016","gt",60000,"EUR",dimension="money",quote="über 60.000 Euro")])
    a.block("2022-b60-records",b60,[S(d,29,(12,16))],"B60 · Behördliche Aufzeichnungspflicht",scope="direct",group="byh-doc03-b60",context=True,facts=[F("retention","Aufbewahrung durch Bewilligungsstellen ab Gewährung","eq",10,"year",kind="duration",quote="zehn Jahre",scope={"actor":"Bewilligungsstellen"},temporal={"reference_event":"Gewährung der Beihilfe"})])
    a.block("2022-pond-legal",pond,[S(d,30,(1,4))],"Quellenabschnitt V · Teichwirtschaft",scope="parent",group="byh-doc03-ponds",context=True)
    for code,slug,p,lo,hi,extra in [("B49","hedges",33,19,21,[S(d,34,(27,29)),S(d,35,(1,3))]),("B56","walls",36,11,13,[S(d,37,(22,29))])]:
        mm=a.measures(d,year="2022",codes=[code]);group="byh-doc03-"+slug
        a.block("2022-"+slug+"-annex",mm,[S(d,p,(lo,hi))],code+" · Verweis auf Detailmerkblatt",scope="direct",group=group,context=True)
        a.block("2022-"+slug+"-controls",mm,extra,code+" · Behördliche Kontrollen",scope="direct",group=group,context=True,facts=[F("on_site_rate","Jährlich vor Ort kontrollierter Ausgabenanteil","gte",5,"percent",quote="mindestens fünf Prozent",scope={"basis":"Ausgaben des Kalenderjahres; behördlicher Kontrollsatz"})])
    b59=a.measures(d,year="2022",codes=["B59 (investiv)"])
    a.block("2022-b59-legal",b59,[S(d,38,(1,5))],"B59 investiv · Freistellung",scope="direct",group="byh-doc03-b59i",context=True)
    a.block("2022-b59-financing",b59,[S(d,39,(9,12))],"B59 investiv · Anteilfinanzierung",scope="direct",group="byh-doc03-b59i",context=True,facts=[F("proportional_grant","Projektförderung als Zuschuss in Anteilfinanzierung",modality="definition")])
    a.block("2022-b59-controls",b59,[S(d,41,(1,8))],"B59 investiv · Behördliche Kontrollen",scope="direct",group="byh-doc03-b59i",context=True,facts=[F("on_site_rate","Jährlicher Vor-Ort-Kontrollsatz bezogen auf Ausgaben","gte",5,"percent",quote="mindestens fünf Prozent"),F("ex_post_rate","Jährlicher Ex-post-Kontrollsatz bezogen auf gebundene ausgezahlte Ausgaben","gte",1,"percent",quote="mindestens ein Prozent")])
    a.block("2022-b59-publication",b59,[S(d,41,(9,19))],"B59 investiv · Veröffentlichung und behördliche Aufbewahrung",scope="direct",group="byh-doc03-b59i",context=True,facts=[F("publication_threshold","Einzelbeihilfe für Veröffentlichung","gt",60000,"EUR",dimension="money",quote="über 60.000 Euro"),F("retention","Aufbewahrung durch Bewilligungsstellen nach Außerkraftsetzung der Richtlinie","eq",10,"year",kind="duration",quote="zehn Jahre",temporal={"reference_event":"Außerkraftsetzung der Richtlinie"},scope={"actor":"Bewilligungsstellen"})])
    a.block("2022-validity",owners,[S(d,42,(1,4))],"Richtlinie · Zeitlicher Geltungsbereich",context=True,facts=[F("valid_from","Inkrafttreten der Richtlinie","eq","2022-01-01","date",dimension="date",quote="1. Januar 2022"),F("valid_until","Auslaufen der Richtlinie","eq","2026-12-31","date",dimension="date",quote="31. Dezember 2026")])


def docs04(a):
    d="doc-04"; allm=a.measures(d); kul=a.measures(d,program="KULAP"); vnp=a.measures(d,program="VNP")
    pond=a.measures(d,codes=["B58","H41","H42","H43","H44","H45","W20","W21","U04","U05","U06"])
    vpond=[mid for mid in pond if a.ms[mid]["program"].startswith("VNP")]
    # The first 23 physical pages explicitly identify themselves as an excerpt
    # for ponds. Attach this section to that population, not to an inferred full
    # programme edition.
    a.block("2015-pond-directive-title",pond,[S(d,1,(1,10))],"AUM-Richtlinie 2014 · Auszug zur Teichwirtschaft",context=True)
    a.block("2015-directive-objectives",pond,[S(d,1,(11,25)),S(d,2,(1,23))],"Gemeinsame Richtlinienziele im Teichauszug",context=True)
    a.block("2015-directive-budget",pond,[S(d,2,(24,27))],"Gemeinsamer Haushaltsvorbehalt",context=True,facts=[F("budget","Förderung ohne Rechtsanspruch im Rahmen verfügbarer Haushaltsmittel",modality="definition")])
    a.block("2015-directive-legal",pond,[S(d,2,(28,31)),S(d,3,(1,32)),S(d,4,(1,33)),S(d,5,(1,32)),S(d,6,(1,24))],"Gemeinsame Rechtsgrundlagen im Teichauszug",context=True)
    a.block("2015-directive-authority",pond,[S(d,6,(25,30)),S(d,7,(1,5))],"Gemeinsamer Richtlinienvollzug",context=True)
    a.block("2015-directive-outline",pond,[S(d,7,(6,36)),S(d,8,(1,30))],"Auszug, Vorrang spezifischer Regeln und Anlagenverzeichnis",context=True)
    a.block("2015-directive-general-eligibility",pond,[S(d,9,(1,15))],"Richtliniengrundregel · Vorrang des Teichabschnitts V",context=True,note="Gemeinsame Empfängerdefinition des Richtlinienauszugs als Kontext erfasst. Die Teich-Sonderregel in Teil V erlaubt Bewirtschafter unabhängig von der Teichgröße und geht vor; daher wird die allgemeine 3-ha-Grenze hier nicht als Teich-Filterkriterium erzeugt.")
    a.block("2015-directive-calendar",pond,[S(d,9,(16,21))],"Gemeinsamer Verpflichtungszeitraum",facts=[F("duration","Verpflichtungszeitraum flächenbezogener Maßnahmen","eq",5,"year",kind="duration",quote="fünf Kalenderjahre"),F("begin","Beginn des Verpflichtungszeitraums","eq","01-01","date",dimension="date",quote="1. Januar"),F("end","Ende des Verpflichtungszeitraums","eq","12-31","date",dimension="date",quote="31. Dezember")])
    a.block("2015-directive-criteria",pond,[S(d,9,(22,30)),S(d,10,(1,5))],"Förderkriterien und Verpflichtungen · Bedeutung der Kennzeichnung",context=True)
    a.block("2015-directive-baseline",pond,[S(d,10,(6,20))],"Gemeinsame Grundanforderungen",facts=[F("compliance","Einschlägige Grundanforderungen und vereinbarte Förderkriterien/Verpflichtungen während des Verpflichtungszeitraums einhalten")])
    a.block("2015-directive-funding",pond,[S(d,10,(21,30)),S(d,11,(1,14))],"Gemeinsame Art und Berechnung der Zuwendung",context=True)
    a.block("2015-directive-combinations",pond,[S(d,11,(15,25))],"Gemeinsame Kombinationsgrundlagen",context=True)
    a.block("2015-directive-overlap-intro",pond,[S(d,11,(26,33)),S(d,12,(1,3))],"Gemeinsame Grundsätze bei Auflagenüberschneidung",context=True)
    for slug,lo,hi,label in [("plans",4,9,"Naturschutzfachpläne"),("paid-overlap",10,21,"Teilidentische finanzierte Pflichten und Natura-2000-Ausnahme"),("watershed",22,29,"Wasserschutz- und Ankaufsflächen"),("private",30,32,"Private Nutzungsvereinbarungen")]:
        a.block("2015-directive-overlap-"+slug,pond,[S(d,12,(lo,hi))],"Gemeinsame Regeln · "+label,context=True)
    a.block("2015-directive-program-combination",pond,[S(d,12,(33,34)),S(d,13,(1,13))],"Gemeinsamer Ausschluss von Doppelförderung",facts=[F("no_double_funding","Dieselbe Maßnahme auf derselben Fläche aus einem weiteren Programm fördern","prohibited",modality="prohibition"),F("additional_nature","Zusätzliche naturschutzfachliche Maßnahmen ohne Teilidentität","permitted",modality="permission")])
    a.block("2015-directive-components",pond,[S(d,13,(14,21))],"Richtlinienbestandteile und Folgebewirtschaftung",context=True)
    a.block("2015-directive-change",pond,[S(d,13,(22,27))],"Gemeinsame Regeln für Maßnahmenwechsel",facts=[F("new_period","Neue Verpflichtungsdauer bei höherem Extensivierungsgrad","eq",5,"year",kind="duration",quote="neuer 5-jähriger Verpflichtungszeitraum"),F("cross_program","Wechsel zwischen KULAP und VNP innerhalb des Verpflichtungszeitraums","prohibited",modality="prohibition")])
    a.block("2015-directive-additional-area",pond,[S(d,13,(28,32)),S(d,14,(1,8),(28,33))],"Gemeinsame Regeln für Flächenzugänge",context=True)
    a.block("2015-directive-transfer",pond,[S(d,14,(9,20))],"Gemeinsame Regeln für Betriebsübergang und Flächenabgang",facts=[F("report_transfer","Flächenabgang spätestens mit folgendem Mehrfachantrag melden"),F("retained_repurposed","Im Betrieb umgenutzte/bebaute Flächen: grundsätzlich Rückzahlung",modality="consequence")])
    a.block("2015-directive-reallotment",pond,[S(d,14,(21,27)),S(d,15,(1,2))],"Gemeinsame Regeln bei Bodenneuverteilung",facts=[F("unfeasible","Unmögliche Anpassung nach Bodenordnung: Verpflichtung endet ohne Erstattung bisheriger Zuwendungen","permitted",modality="consequence")])
    a.block("2015-directive-deviations",pond,[S(d,15,(3,9))],"Gemeinsame Rechtsfolgen bei Abweichungen",context=True)
    a.block("2015-directive-sanctions",pond,[S(d,15,(10,29))],"Gemeinsame Sanktionen und falsche Angaben",context=True)
    a.block("2015-directive-force-majeure",pond,[S(d,15,(30,33)),S(d,16,(1,5))],"Gemeinsame Regeln bei höherer Gewalt",facts=[F("force_majeure","Nur vor Ereignis nicht entstandene Kosten/Einkommensverluste anteilig kürzen",modality="consequence"),F("eligibility_exception","Keine Kürzung/Verwaltungssanktion bei betroffenen Förderkriterien und sonstigen Auflagen",modality="exception")])
    a.block("2015-directive-early-exit",pond,[S(d,16,(6,16))],"Gemeinsame Folgen fehlender oder unzulässiger Zahlungsanträge",context=True)
    a.block("2015-directive-synchronisation",pond,[S(d,16,(17,29))],"Gemeinsame Synchronisationsregelung",facts=[F("new_period","Neue Verpflichtungsdauer bei Synchronisation","eq",5,"year",kind="duration",quote="neuer 5-jähriger Verpflichtungszeitraum")])
    a.block("2015-directive-revision",pond,[S(d,17,(1,11))],"Gemeinsame Revisionsklausel",facts=[F("revision_exit","Nicht akzeptierte notwendige Anpassung: Ende ohne Sanktion oder Rückzahlung erbrachter Verpflichtungszeiträume","permitted",modality="permission")])
    a.block("2015-directive-application",pond,[S(d,17,(12,29))],"Gemeinsame Antragstellung und Zuständigkeit",facts=[F("written_application","Antrag und Änderungen schriftlich mit Formblatt im jährlich festgelegten Zeitraum einreichen"),F("required_documents","Bewertungsblätter, Flächen-/Nutzungsnachweis oder Feldstücksliste und Nachweise über Beschränkungen beifügen")])
    a.block("2015-directive-annual-application",pond,[S(d,17,(30,33)),S(d,18,(1,5))],"Gemeinsamer jährlicher Zahlungsantrag",facts=[F("annual_application","Ergänzenden Zahlungsantrag während des Förderzeitraums jährlich einreichen"),F("all_farm_data","Alle bewirtschafteten/beantragten Flächen mit Maßnahmencodes und alle Tiere angeben")])
    a.block("2015-directive-processing",pond,[S(d,18,(6,23))],"Gemeinsame behördliche Antragsbearbeitung",context=True)
    a.block("2015-directive-controls",pond,[S(d,18,(24,32)),S(d,19,(1,7))],"Gemeinsame behördliche Kontrollen",context=True,facts=[F("invekos_rate","Jährlicher InVeKoS-Vor-Ort-Kontrollsatz der Antragsteller","gte",5,"percent",quote="mindestens fünf Prozent"),F("cc_rate","Jährlicher Cross-Compliance-Vor-Ort-Kontrollsatz der Antragsteller","gte",1,"percent",quote="mindestens einem Prozent")])
    a.block("2015-directive-recovery",pond,[S(d,19,(8,13))],"Gemeinsame Rückforderung, Zinsen und Kosten",context=True)
    a.block("2015-pond-directive-legal",pond,[S(d,20,(1,5))],"Quellenabschnitt V · Teichwirtschaft",scope="parent",group="byh-doc04-ponds",context=True)
    a.block("2015-pond-directive-annex",pond,[S(d,20,(21,24))],"Quellenabschnitt V · Maßgebliche Teichmerkblätter",scope="parent",group="byh-doc04-ponds",context=True)
    a.block("2015-vnp-pond-area",vpond,[S(d,20,(25,29)),S(d,21,(1,15))],"VNP · Quellenabschnitt Teiche",scope="parent",group="byh-doc04-vnp-ponds",facts=[F("minimum_field","Mindestgröße eines beantragten Teich-Feldstücks","gte",0.05,"ha",dimension="area",quote="mindestens 0,05 ha")])
    a.block("2015-pond-minimum-payment",pond,[S(d,21,(16,24))],"Quellenabschnitt V · Teichwirtschaft",scope="parent",group="byh-doc04-ponds",facts=[F("kulap_threshold","B58: Mindestzuwendung je Antragsteller und Jahr","gte",250,"EUR",dimension="money",quote="unter 250 Euro"),F("vnp_threshold","VNP-Teiche: Mindestzuwendung je Antragsteller und Jahr","gte",100,"EUR",dimension="money",quote="unter 100 Euro")])
    a.block("2015-pond-sanctions",pond,[S(d,21,(25,27))],"Quellenabschnitt V · Teichbezogene Rechtsfolgen",scope="parent",group="byh-doc04-ponds",context=True)
    a.block("2015-pond-application",pond,[S(d,21,(28,32)),S(d,22,(1,3))],"Quellenabschnitt V · Teich-Antragsunterlagen",scope="parent",group="byh-doc04-ponds",facts=[F("application_data","Name/Größe des Unternehmens, Vorhaben mit Anfang/Abschluss, Standort, Art und Höhe der Beihilfe im schriftlichen Antrag angeben")])
    a.block("2015-pond-publication",pond,[S(d,22,(4,14))],"Quellenabschnitt V · Veröffentlichung und behördliche Aufbewahrung",scope="parent",group="byh-doc04-ponds",context=True,facts=[F("publication_threshold","Veröffentlichung einer Einzelbeihilfe","gt",30000,"EUR",dimension="money",quote="über 30.000 €"),F("retention","Behördliche Aufbewahrung nach Außerkraftsetzung der Richtlinie","eq",10,"year",kind="duration",quote="10 Jahre",scope={"actor":"Bewilligungsstellen"},temporal={"reference_event":"Außerkraftsetzung der Richtlinie"})])
    a.block("2015-directive-validity",pond,[S(d,23,(1,4))],"Teich-Richtlinienauszug · Geltungsbereich",context=True,facts=[F("valid_from","Inkrafttreten","eq","2015-01-01","date",dimension="date",quote="1. Januar 2015"),F("valid_until","Ende der Geltung","eq","2019-12-31","date",dimension="date",quote="31. Dezember 2019")])
    # The following source is the complete, two-column 2015–2019 AUM leaflet.
    a.block("2015-leaflet-title",allm,[S(d,24,(0,13))],"Merkblatt 2015–2019 · Stand Dezember 2014",context=True)
    a.block("2015-leaflet-budget",allm,[S(d,24,(103,127)),S(d,25,(2,10))],"Gemeinsame Förder- und Haushaltsvorbehalte",context=True)
    a.block("2015-leaflet-categories",allm,[S(d,25,(11,28))],"Förderkriterien, Verpflichtungen und sonstige Auflagen",context=True)
    a.block("2015-leaflet-revision",allm,[S(d,25,(29,40))],"Gemeinsame Revisionsklausel",facts=[F("revision_exit","Bei nicht akzeptierter notwendiger Anpassung: Ende ohne Rückforderung der Vorjahre oder Sanktion","permitted",modality="permission")])
    a.block("2015-leaflet-overlap-intro",allm,[S(d,26,(13,28))],"Gemeinsame Grundsätze bei Auflagenüberschneidung",context=True)
    a.block("2015-leaflet-under-threshold",allm,[S(d,27,(2,8))],"Gemeinsame Regeln bei unterschrittenem Mindestförderbetrag",facts=[F("obligations_continue","Verpflichtungen trotz unterschrittener Mindestzuwendung einhalten, sofern Antrag nicht zurückgezogen"),F("previous_threshold","Auszahlung unter Mindestbetrag möglich, wenn er in einem Vorjahr erreicht wurde","permitted",modality="permission")])
    a.block("2015-leaflet-controls",allm,[S(d,27,(9,27))],"Gemeinsame Kontrollen und Sanktionen",context=True)
    a.block("2015-leaflet-notification",allm,[S(d,27,(28,33))],"Gemeinsame Mitteilungspflicht",facts=[F("changes","Förderrelevante Änderungen unverzüglich schriftlich melden"),F("force_majeure_report","Meldung höherer Gewalt nach wiedererlangter Handlungsfähigkeit","lte",15,"working_day",kind="duration",dimension="duration",quote="innerhalb von 15 Arbeitstagen",temporal={"reference_event":"Antragsteller ist zur Meldung wieder in der Lage"})])
    a.block("2015-leaflet-subsequent-management",allm,[S(d,27,(34,39))],"Gemeinsame Folgebewirtschaftung",facts=[F("resumption","Ursprüngliche Nutzung nach Ende bei nicht entgegenstehendem Recht wieder aufnehmen","permitted",modality="permission")])
    # Each row of the area table is separately assigned, with the column labels.
    for slug,lo,hi,codes,label in [
      ("watershed",84,87,["B28","B30","B39"],"Wasserschutzgebiete"),
      ("flood",88,93,["B28","B30","B39"],"Überschwemmungsgebiete"),
      ("groundwater",94,105,["B28","B30","B39"],"Gefährdete Grundwasserkörper"),
      ("retention",106,109,["B28","B30"],"Hochwasserretentionsgebiete"),
      ("watercourse",110,114,["B28","B30"],"Unmittelbar angrenzende ständig wasserführende Gewässer"),
      ("biotopes",115,121,["B28","B30"],"Kartierte besonders schützenswerte Biotope"),
      ("dolines",122,124,["B28","B30"],"Feldstücke mit Dolinen"),
      ("sensitive",125,132,["B28","B30"],"Von Wasserwirtschaftsverwaltung als sensibel eingestufte Flächen"),
      ("moor",133,135,["B29","B30"],"Moore")]:
        a.block("2015-area-table-"+slug,a.measures(d,codes=codes),[S(d,27,(66,83),(lo,hi))],"Gemeinsame Gebietskulissentabelle · "+label,group="byh-doc04-kulap-areas",context=True)
    a.block("2015-vnp-arable-context",a.measures(d,codes=["H11","H12","H13","H14","H15","N11","N12","W01","W02","W03","W04","W05","W06","W07","U01"]),[S(d,35,(52,59))],"VNP · Quellenabschnitt Biotoptyp Äcker",scope="parent",group="byh-doc04-vnp-arable",context=True)
    a.block("2015-vnp-arable-hardships",a.measures(d,codes=["W01","W02","W03","W04","W05"]),[S(d,36,(30,32))],"VNP · Quellenabschnitt Acker-Erschwernisse",scope="parent",group="byh-doc04-vnp-arable-hardships",facts=[F("fallow_year","Keine Auszahlung der Acker-Erschwernisse W01–W05 im Brachejahr","prohibited",modality="consequence")])
    a.block("2015-vnp-meadow-use",a.measures(d,codes=[f"H{i}" for i in range(20,31)]+["N21","N22","U02","U03"]+[f"W{i:02d}" for i in range(2,18)]),[S(d,36,(126,129))],"VNP · Quellenabschnitt Biotoptyp Wiesen",scope="parent",group="byh-doc04-vnp-meadows",facts=[F("main_use","Hauptnutzung in der Vegetationsperiode","lte","11-15","date",dimension="date",quote="bis spätestens 15.11.")])
    a.block("2015-vnp-pasture-use",a.measures(d,codes=["H31","H32","H33","F31","F32","F33","W18","W19"]),[S(d,39,(139,142))],"VNP · Quellenabschnitt Biotoptyp Weiden",scope="parent",group="byh-doc04-vnp-pastures",facts=[F("main_use","Hauptnutzung in der Vegetationsperiode","lte","11-15","date",dimension="date",quote="bis spätestens 15.11.")])
    for slug,p,lo,hi,codes,label in [
      ("meadows",39,8,138,[f"H{i}" for i in range(20,31)]+[f"F{i}" for i in range(22,27)]+["N21","N22","U02","U03"]+[f"W{i:02d}" for i in range(2,18)],"Wiesen"),
      ("pastures",40,14,30,["H31","F31","H32","H33","F33","W18","W19"],"Weiden")]:
        a.block("2015-vnp-combination-table-"+slug,a.measures(d,codes=codes),[S(d,p,(lo,hi))],"VNP · Original-Kombinationstabelle "+label,scope="common",group="byh-doc04-vnp-combinations",context=True,note="Zusammengehörige Tabelle mit Lebensraum-, Leistungs- und Fußnotenbezug zusätzlich als Quellenkontext zugeordnet. Tabellenzugehörigkeit begründet keine Vererbung von Auflagen.")
    a.block("2015-cc-sanctions",allm,[S(d,42,(99,116))],"Gemeinsame Cross-Compliance-Folgen",context=True,facts=[F("reduction","Kürzung im Feststellungsjahr nach Schwere","between",1,"percent",max_value=5,quote="zwischen 1 und 5 %"),F("repeat_window","Zeitraum wiederholter Verstöße","eq",3,"year",kind="duration",quote="innerhalb von 3 Kalenderjahren"),F("maximum_reduction","Mögliche Kürzung bei Wiederholung oder Vorsatz","lte",100,"percent",quote="bis zu 100 %")])
    a.block("2015-privacy-use",allm,[S(d,42,(117,131))],"Gemeinsame Datenverarbeitung",context=True)
    a.block("2015-privacy-publication",allm,[S(d,42,(132,134)),S(d,43,(2,36))],"Gemeinsame Veröffentlichung · Zeitstand Dezember 2014",context=True,note="Vollständiger historischer Veröffentlichungshinweis. Aussagen zu damals noch nicht erlassenen Rechtsakten bleiben als damaliger Quellenstand erhalten und werden nicht als heutige Rechtslage ausgegeben.")
    a.block("2015-privacy-fields",allm,[S(d,43,(37,60))],"Gemeinsame Veröffentlichung · Veröffentlichte Angaben",context=True)
    a.block("2015-privacy-anonymity",allm,[S(d,43,(61,66))],"Gemeinsame Veröffentlichung · Namensanonymisierung",context=True,facts=[F("anonymous_threshold","Anonymisierte Veröffentlichung bei EU-Agrarfonds-Gesamtbeihilfe","lte",1250,"EUR",dimension="money",quote="gleich oder niedriger als der Schwellenwert in Höhe von 1.250 €")])
    a.block("2015-privacy-legal",allm,[S(d,43,(67,79))],"Gemeinsame Veröffentlichung · Rechtsgrundlage im damaligen Druckstand",context=True)
    a.block("2015-privacy-portals",allm,[S(d,43,(80,107))],"Gemeinsame Veröffentlichung · Portale und Zugänglichkeit",context=True,facts=[F("public_duration","Dauer der öffentlichen Zugänglichkeit ab erster Veröffentlichung","eq",2,"year",kind="duration",quote="zwei Jahre",temporal={"reference_event":"erste Veröffentlichung"})])
    a.block("2015-privacy-rights",allm,[S(d,43,(108,116))],"Gemeinsame Datenschutzrechte",context=True)
    a.block("2015-sanction-matrix",allm,[S(d,45,(0,len(a.page_lines(d,45))-1))],"Gemeinsame Sanktionsmatrix · Bewertungsraster",context=True,note="Sanktionsmatrix als zusammengehöriges tabellarisches Quellenobjekt erfasst. Einzelne Bewertungsachsen und verbundene Zellen sind nur zusammen mit den Anmerkungen auf der Folgeseite auslegbar; keine automatische Bescheidberechnung oder uneingeschränkte atomare Regel behauptet.")
    a.block("2015-sanction-matrix-notes",allm,[S(d,46,(0,len(a.page_lines(d,46))-1))],"Gemeinsame Sanktionsmatrix · Vollständige Anmerkungen",context=True,note="Die vollständigen Anmerkungen einschließlich Bewertungsmaßstab, verbundener Zellen, Baseline-Verstößen und Rückforderungen bei verschiedenen Maßnahmentypen sind der Matrix zugeordnet. Die Anwendung erfordert die behördliche Einzelfallbewertung.")


def overview_ref(a, page, code, title, ranges, payments=(), *, facts=(), rules=(), group=False):
    """An edition row, not a copy of a similarly coded older complete measure."""
    d="doc-03"; is2012=page==43
    slug=re.sub(r"[^a-z0-9]+","-",code.lower()).strip("-")
    mid=f"by-{'2007' if is2012 else '2014'}-{slug}-{'2012-2016' if is2012 else '2018'}"
    if mid in a.ms:
        return a.ms[mid]
    edition="20.12.2011 · Übersicht Verpflichtungszeitraum 2012–2016" if is2012 else "10/2017 · KULAP-Maßnahmen ab 2018"
    source_text,aid=a.source("overview-"+str(page)+"-"+slug,d,page,ranges)
    old=[m for m in a.ms.values() if m.get("code")==code and m.get("region")=="BY" and m.get("source_documents")==["doc-02" if is2012 else "doc-04"]]
    previous=old[0] if len(old)==1 and not group else None
    m={"id":mid,"region":"BY","period_id":"p2007" if is2012 else "p2014",
       "edition":edition,"program":"VNP/EA" if is2012 else "KULAP","code":code,"title":title,
       "summary":title+". Nur die ausdrücklich enthaltene Übersichtsfassung ist erfasst.",
       "family_id":previous.get("family_id") if previous else "by-overview-"+slug,
       "payments":[],"classifications":[],"classification_hints":{"capri":[],"jrc_practices":[]},
       "source_documents":[d],"title_source_refs":[aid],"code_source_refs":[aid],"summary_source_refs":[aid],
       "requirement_ids":[],"status":"recorded","record_scope":"edition_reference","extraction_status":"partial",
       "quality_notes":["Nur durch die beigefügte Maßnahmenübersicht dieser Ausgabe belegt. Das zugehörige vollständige Merkblatt fehlt; Auflagen, Klassifikationen und Kombinationsdetails anderer Fassungen wurden nicht übernommen.",
                        "Die Übersicht nennt die Einheit der Prämie, aber keinen ausdrücklichen Zahlungszeitraum. Der Periodenbezug bleibt deshalb unspecified."]}
    if group:
        m["quality_notes"].append("Die Quelle benennt nur eine Codegruppe und deren gesamte Förderspanne, keine eindeutige Zuordnung zu einzelnen Codes. Keine Einzelvariante oder Einzelrate aus einer älteren Ausgabe ergänzt.")
    a.ms[mid]=m; a.new_measures.append(mid)
    a.ann[aid]["owners"]=[{"measure_id":mid,"field_id":mid+"-title","kind":"title","label":title},{"measure_id":mid,"field_id":mid+"-code","kind":"code","label":code}]
    for i,p in enumerate(payments,1):
        p=copy.deepcopy(p); selection=p.pop("lines",ranges); _,pid=a.source("overview-payment-"+mid+"-"+str(i),d,page,selection)
        pay={"id":mid+"-p"+str(i),"label":p.pop("label","Fördersatz laut Übersicht"),"amount":p.pop("amount",None),"currency":"EUR","unit":p.pop("unit","ha"),"basis":p.pop("basis","area"),"period":"unspecified","kind":p.pop("kind","base"),"conditions":p.pop("conditions","Übersichtsfassung; Zahlungszeitraum nicht ausdrücklich benannt."),"source_refs":[pid],**p}
        m["payments"].append(pay)
        a.ann[pid]["owners"]=[{"measure_id":mid,"field_id":pay["id"],"kind":"payment","label":pay["label"]}]
    a.block("overview-"+str(page)+"-"+slug,[mid],[S(d,page,*ranges)],title+" · Übersichtsfassung",scope="direct",group="byh-doc03-overview-"+str(page)+"-"+slug,facts=facts,rules=rules,context=not bool(facts),note="Vollständige zusammengehörige Tabellenangabe der eigenen Ausgabe; keine Übernahme älterer Auflagen. Aus der fehlenden Detailbeschreibung kann keine vollständige Zulässigkeitsprüfung abgeleitet werden.")
    if previous:
        relid="rel-v5-byh-"+sha(mid+previous["id"])[:16]
        rel={"id":relid,"from":mid,"to":previous["id"],"type":"same_measure","status":"inferred","scope":"unspecified","edition":"Vergleich der ausdrücklich bezeichneten Quellausgaben",
             "description":f"Inhaltlicher Zuordnungsvorschlag: Code {code}, belegter Maßnahmentitel und Fördergegenstand stimmen überein. Eigene Übersichtsausgabe mit möglicherweise abweichenden Auflagen oder Prämien; keine dokumentierte rechtliche Gleichheit oder automatische Auflagenvererbung.",
             "quality_notes":["Zuordnung anhand von Code sowie belegtem Titel und Fördergegenstand; nicht allein anhand des Codes."],"source_refs":[aid]+previous.get("title_source_refs",[])[:2],"audit":{"method":METHOD,"reviewed_at":DAY}}
        a.new_relations.append(rel)
    return m


def P(amount,*lines,label="Fördersatz laut Übersicht",**kw):
    return {"amount":amount,"lines":list(lines),"label":label,**kw}


def overviews(a):
    ref=lambda *args,**kw:overview_ref(a,*args,**kw)
    emz=lambda amount,lo,hi,label:P(amount,(lo,hi),label=label,kind="variant",conditions=label)
    ref(43,"G11","Extensive Ackernutzung für Feldbrüter und Ackerwildkräuter",[(30,42)],
        [emz(225,39,40,"Ackerlagen, EMZ bis 3500"),emz(525,41,42,"Ackerlagen, EMZ ab 3501")],
        facts=[F("excluded_crops","Mais, Zuckerrüben, Kartoffeln, Kleegras und Luzerne anbauen","prohibited",modality="prohibition"),F("undersowing","Untersaat","prohibited",modality="prohibition"),F("rest","Bewirtschaftungsruhe","between","04-15","date",max_value="06-30",dimension="date"),F("cereal","Getreideanbau",modality="condition"),F("unseeded_share","Bei Getreide: alternativ nicht bestellter Flächenanteil","between",15,"percent",max_value=25,dimension="area_share",modality="permission"),F("reduced_seed","Bei Getreide: reduzierte Ansaatdichte als Alternative","permitted",modality="permission")],rules=[IF("cereal",ANY("unseeded_share","reduced_seed"))])
    for code,title in [("G12","Brachlegung auf Acker mit Selbstbegrünung für Feldbrüter und Ackerwildkräuter"),("G13","Brachlegung auf Acker mit Selbstbegrünung in Biberlebensräumen und Pufferflächen")]:
        ref(43,code,title,[(43,52)],[emz(245,48,49,"Ackerlagen, EMZ bis 2500"),P(445,50,label="Ackerlagen, EMZ 2501–3500",kind="variant"),emz(895,51,52,"Ackerlagen, EMZ ab 3501")],facts=[F("rest","Bewirtschaftungsruhe","between","03-15","date",max_value="08-31",dimension="date")])
    for code,date,rate,lo,hi in [("G21","06-01",85,62,64),("G22","06-15",155,65,67),("E22","06-15",155,65,67),("G23","07-01",175,68,70),("E23","07-01",175,68,70),("G24","08-01",175,71,73),("E24","08-01",175,71,73),("G25","09-01",220,74,76),("E25","09-01",220,74,76)]:
        ref(43,code,"Extensive Mähnutzung – Schnittzeitpunkt ab "+date[3:]+"."+date[:2]+"."+(" (Erschwernisausgleich)" if code.startswith("E") else ""),[(57,61),(lo,hi)],[P(rate,(lo,hi))],facts=[F("mowing_date","Frühester Schnittzeitpunkt","gte",date,"date",dimension="date")])
    ref(43,"G28","Brachlegung in Biberlebensräumen",[(81,87)],[emz(250,84,85,"Wiesen, EMZ bis 3500"),emz(400,86,87,"Wiesen, EMZ ab 3501")],facts=[F("rest","Bewirtschaftungsruhe","between","03-15","date",max_value="08-01",dimension="date")])
    for code,title,lo,hi,rate in [("G31","Extensive Weidenutzung durch Schafe, Ziegen, Rinder oder Pferde",95,98,270),("G32","Extensive Weidenutzung durch Rinder im alpinen Bereich",99,102,120)]:
        ref(43,code,title,[(92,94),(lo,hi)],[P(rate,(lo,hi))],facts=[F("grazing","Extensive Weidenutzung durch die im Titel benannten Tierarten",animal_types=["cattle"] if code=="G32" else ["sheep","goat","cattle","horse"])])
    for code,lo,hi,rate,label,value,maxv in [("G41",110,112,470,"bis 25 %",0,25),("G42",113,115,550,"26–50 %",26,50),("G43",116,118,470,"ab 51 %",51,None)]:
        ref(43,code,"Ökologisch wertvolle Teiche mit Verlandungszone – Röhrichtanteil "+label,[(103,109),(lo,hi)],[P(rate,(lo,hi))],facts=[F("reed_share","Anteil der Röhrichtzone","lte" if code=="G41" else "between" if maxv else "gte",25 if code=="G41" else value,"percent",**({"max_value":maxv} if code=="G42" else {}),dimension="area_share"),F("fish_stocking","Fischbesatz nur soweit zur Erreichung der Naturschutzziele erforderlich","permitted",modality="permission")])
    ref(43,"G44","Vollständiger Nutzungsverzicht in Teichen",[(119,124)],[P(580,(119,124))],facts=[F("use","Nutzung des Teiches","prohibited",modality="prohibition")])
    for code,title,lo,hi,rate in [("Z11","Verzicht auf jegliche Düngung und chemische Pflanzenschutzmittel auf Acker",137,139,360),("Z12","Verzicht auf Mineraldünger, organische Düngemittel außer Festmist und chemische Pflanzenschutzmittel auf Acker",141,144,310),("Z21","Verzicht auf jegliche Düngung und chemische Pflanzenschutzmittel auf Wiesen",170,172,300),("G26","Verzicht auf jegliche Düngung und chemische Pflanzenschutzmittel als Einzelmaßnahme auf Wiesen",170,174,350),("Z22","Verzicht auf Mineraldünger, organische Düngemittel außer Festmist und chemische Pflanzenschutzmittel auf Wiesen",176,179,240),("Z45","Erhalt und Entwicklung von speziellen Amphibien- und Libellenlebensräumen",202,208,75)]:
        f=[F("pesticides","Chemische Pflanzenschutzmittel einsetzen","prohibited",modality="prohibition"),F("fertilizer","Düngung entsprechend dem ausdrücklich bezeichneten Verzicht beschränken")]
        if code=="Z45":f=[F("predators","Besatz von Raubfischen","prohibited",modality="prohibition"),F("water_period","Bespannung","between","03-01","date",max_value="09-15",dimension="date")]
        ref(43,code,title,[(lo,hi)],[P(rate,hi)],facts=f)
    for code,title,lo,hi in [("Z14","Erhalt von Streuobstäckern",152,154),("Z24","Erhalt von Streuobstwiesen",187,191),("G27","Erhalt von Streuobstwiesen als Einzelmaßnahme",187,191),("Z34","Erhalt von Streuobstweiden",198,201)]:
        ref(43,code,title,[(lo,hi)],[P(6,(lo,hi),unit="tree",basis="tree"),P(600,(lo,hi),kind="cap",label="Höchstbetrag je Hektar")],facts=[F("tree_density","Maximal förderfähige Streuobstbäume je Hektar","lte",100,"tree/ha",dimension="tree_density")])
    for code,title,lo,hi,minimum,maximum in [("ZC1–ZC4","Naturschonende standortspezifische Ackerbewirtschaftung – Übersichtsgruppe",146,150,25,205),("ZW1–ZW9","Naturschonende standortspezifische Wiesenbewirtschaftung – Übersichtsgruppe",181,185,40,870),("ZE1–ZE4","Naturschonende standortspezifische Weidenbewirtschaftung – Übersichtsgruppe",192,196,50,235)]:
        m=ref(43,code,title,[(lo,hi)],[P(None,(lo,hi),display_text=f"{minimum}–{maximum} €/ha · Spanne der Codegruppe; Einzelraten nicht ausgewiesen",kind="reference",label="Förderspanne der gesamten Codegruppe")],group=True)
        m["payment_information"]={"status":"range_only","amount_min":minimum,"amount_max":maximum,"currency":"EUR","unit":"ha","reason":"Einzelraten der in der Übersicht zusammengefassten Codes fehlen."}
    # KULAP 2018: all numbers and qualifiers below were separately transcribed
    # from the actual table, not cloned from the 2015 entry.
    for code,rate,alps,lo,hi in [("B20",169,80,10,14),("B21",120,55,15,19)]:
        ref(44,code,"Extensive Grünlandnutzung für Raufutterfresser – "+("bis 1,40" if code=="B20" else "bis 1,76")+" GV/ha HFF",[(6,9),(lo,hi),20],[P(rate,lo+2,label="Grünland",kind="variant"),P(alps,(lo+3,hi),label="Almen/Alpen",kind="variant")],facts=[F("max_stocking","Maximaler Viehbesatz","lte",1.4 if code=="B20" else 1.76,"gv/ha",dimension="stocking_density",scope={"area_basis":"HFF"}),F("min_stocking","Mindestviehbesatz","gte",0.3,"rgv/ha",dimension="stocking_density",scope={"area_basis":"HFF"}),F("mineral_fertilizer","Mineraldüngung","prohibited",modality="prohibition")])
    for code,rate,lo,hi in [("B22",80,23,25),("B23",55,26,28)]:
        ref(44,code,"Extensive Grünlandnutzung auf Almen und Alpen – "+("bis 1,40" if code=="B22" else "bis 1,76")+" GV/ha HFF",[(21,22),(lo,hi),29],[P(rate,(lo,hi))],facts=[F("max_stocking","Maximaler Viehbesatz","lte",1.4 if code=="B22" else 1.76,"gv/ha",dimension="stocking_density",scope={"area_basis":"HFF"}),F("min_stocking","Mindestviehbesatz","gte",0.1,"rgv/ha",dimension="stocking_density",scope={"area_basis":"HFF"}),F("land_use_code","Nutzungscode","eq","455",kind="category",modality="condition")])
    ref(44,"B30","Extensive Grünlandnutzung entlang von Gewässern und in sonstigen sensiblen Gebieten",[(30,36)],[P(350,36)],facts=[F("fertilization","Jegliche Düngung","prohibited",modality="prohibition"),F("pesticides","Chemischer Pflanzenschutz","prohibited",modality="prohibition")])
    for code,title,lo,hi,rate in [("B40","Erhalt artenreicher Grünlandbestände",37,40,250),("B41","Extensive Grünlandnutzung an Waldrändern",41,42,250),("B39","Verzicht auf Intensivfrüchte in wasserwirtschaftlich sensiblen Gebieten",87,89,250),("B44","Vielfältige Fruchtfolge mit Eiweißpflanzen (Leguminosen)",90,94,85),("B45","Vielfältige Fruchtfolge mit großkörnigen Leguminosen",95,97,120),("B46","Vielfältige Fruchtfolge mit alten Kulturarten",98,99,120),("B47","Jährlich wechselnde Blühflächen",100,103,600),("B57","Streuobst",132,133,8),("B58","Extensive Teichwirtschaft",134,135,200),("B28","Umwandlung von Acker- in Grünland entlang von Gewässern und in sonstigen sensiblen Gebieten",139,143,370),("B29","Umwandlung von Acker- in Grünland in der Gebietskulisse Moore",144,145,570)]:
        pay=P(rate,hi,unit="tree" if code=="B57" else "ha",basis="tree" if code=="B57" else "area")
        ref(44,code,title,[(lo,hi)],[pay])
    ref(44,"B50","Heumilch – Extensive Futtergewinnung",[(48,52)],[P(100,52)],facts=[F("required_combination","Nur in Verbindung mit B10, B20 oder B21",modality="condition")])
    ref(44,"B51","Mahd von Steilhangwiesen",[(53,59)],[P(450,(56,57),label="Hangneigung 30–49 %",kind="variant"),P(650,(58,59),label="Hangneigung ab 50 %",kind="variant")],facts=[F("slope","Hangneigung der ersten Fördervariante","between",30,"percent",max_value=49,dimension="slope"),F("steep_slope","Hangneigung der zweiten Fördervariante","gte",50,"percent",dimension="slope")])
    ref(44,"B52","Ständige Behirtung von anerkannten Almen und Alpen",[(60,67)],[P(30,(62,63),label="Erschlossene Almen/Alpen",kind="variant"),P(50,(64,65),label="Nicht erschlossene Almen/Alpen",kind="variant"),P(30,(66,67),label="Zuschlag für die ersten 30 ha",kind="addon")],facts=[F("first_hectares","Fläche mit Behirtungszuschlag","lte",30,"ha",dimension="area")])
    ref(44,"B34","Gewässer- und Erosionsschutzstreifen",[(68,71)],[P(920,71,conditions="Je Hektar Grünstreifen; ÖVF-Fußnote 1 beachten.")])
    for code,title,lo,hi,base_rate,comb_rate in [("B36","Winterbegrünung mit Wildsaaten",74,77,120,90),("B37","Mulchsaatverfahren bei Reihenkulturen",78,81,100,70),("B38","Streifen-/Direktsaatverfahren bei Reihenkulturen",82,86,150,120)]:
        m=ref(44,code,title,[(lo,hi)],[P(base_rate,hi-2,label="Ohne B10",kind="variant"),P(comb_rate,(hi-1,hi),label="Bei Kombination mit B10",kind="variant")])
    ref(44,"B48","Blühflächen an Waldrändern und in der Feldflur",[(104,109)],[P(600,(106,107),label="Bis EMZ 5000",kind="base"),P(15,(108,109),label="Zuschlag je weitere 100 EMZ",kind="addon",conditions="Je weitere 100 EMZ über 5000; kein pauschaler Zuschlag.")],facts=[F("base_emz","Obergrenze des EMZ-Grundbetrags","lte",5000,"EMZ",dimension="soil_quality"),F("emz_increment","EMZ-Schritt des Zuschlags","eq",100,"EMZ",dimension="soil_quality")])
    ref(44,"B55","Weinbau in Steil- und Terrassenlagen",[(126,128)],[P(v,128,label=f"Genannter Fördersatz {i} – Zuordnung nach Erschwernisstufe im Detailmerkblatt",kind="variant") for i,v in enumerate([1300,2400,3500],1)])
    ref(44,"B10","Ökologischer Landbau im Gesamtbetrieb",[(146,165)],[P(273,(148,149),label="Ackerland und Grünland",kind="variant"),P(468,(151,152),label="Gärtnerisch genutzte Flächen",kind="variant"),P(975,(154,155),label="Dauerkulturen",kind="variant"),P(350,156,(158,159),label="Neueinsteiger, Jahr 1 und 2 · Ackerland und Grünland",kind="variant"),P(915,156,(161,162),label="Neueinsteiger, Jahr 1 und 2 · Gartenbau",kind="variant"),P(1250,156,(164,165),label="Neueinsteiger, Jahr 1 und 2 · Dauerkulturen",kind="variant")],facts=[F("conversion_years","Erhöhte Neueinsteigerprämie in den ersten Verpflichtungsjahren","between",1,"year",max_value=2,kind="duration")])
    ref(44,"B11","Zuschuss für Kontrollverfahren",[(166,167)],[P(35,167)],facts=[F("maximum_area","Maximale Fläche mit Kontrollzuschuss","lte",15,"ha",dimension="area")])
    own2012=a.measures("doc-03",year="2012–2016");own2018=a.measures("doc-03",year="ab 2018")
    a.block("2012-overview-title",own2012,[S("doc-03",43,(0,2),209,210)],"VNP/EA · Übersicht 2012–2016 und Detailmerkblattverweis",context=True)
    for slug,lines,code_prefix,label in [("arable",[3,(8,11),26,125],["G1","Z1","ZC"],"Äcker"),("meadows",[(4,5),(12,16),27,126],["G2","E2","Z2","ZW"],"Wiesen"),("pastures",[6,(17,22),28,127],["G3","Z3","ZE"],"Weiden"),("ponds",[7,(23,25),29,128],["G4","Z4"],"Teiche")]:
        owners=[mid for mid in own2012 if any(a.ms[mid]["code"].startswith(p) for p in code_prefix)]
        a.block("2012-overview-goals-"+slug,owners,[S("doc-03",43,*lines)],"VNP/EA · Übersichtsziel Biotoptyp "+label,scope="parent",group="byh-doc03-2012-"+slug,context=True)
    a.block("2018-overview-title",own2018,[S("doc-03",44,(0,5),180)],"KULAP · Maßnahmenübersicht ab 2018",context=True)
    a.block("2018-b35-unused",own2018,[S("doc-03",44,(72,73))],"KULAP 2018 · B35 nicht belegt",context=True)
    a.block("2018-general-minimum",own2018,[S("doc-03",44,(169,171))],"KULAP 2018 · Gemeinsame Mindestförderung",facts=[F("minimum_payment","Mindestzuwendung je Betrieb und Jahr","gte",250,"EUR",dimension="funding_amount")])
    a.block("2018-sewage",own2018,[S("doc-03",44,172)],"KULAP 2018 · Gemeinsame Bewirtschaftungsvorgabe",facts=[F("sewage_sludge","Klärschlamm und menschliche Fäkalien auf KULAP-Flächen ausbringen","prohibited",modality="prohibition")])
    a.block("2018-large-farms",a.measures("doc-03",year="ab 2018",codes=["B10","B20","B21","B22","B23","B25","B26","B44","B45","B46","B50"]),[S("doc-03",44,(173,174))],"KULAP 2018 · Gemeinsame Kürzung großer Betriebe",facts=[F("large_farm_threshold","Betriebsfläche ab der eine Kürzung vorgesehen ist","gt",100,"ha",dimension="area",scope={"basis":"LF des Betriebs"})])
    a.block("2018-ecological-focus-area",own2018,[S("doc-03",44,(175,179))],"KULAP 2018 · Gemeinsame ÖVF-Kombinationsregeln",facts=[F("efa_general","Grundsätzlich keine Kombination mit ÖVF; gekennzeichnete Ausnahmen beachten","prohibited",modality="definition"),F("flower_efa_reduction","B47/B48: Abzug bei ÖVF-Kombination","eq",380,"EUR/ha",dimension="payment_reduction",applies_to={"measure_codes":["B47","B48"]})])
    a.block("2018-organic-min-stock",a.measures("doc-03",year="ab 2018",codes=["B10","B11"]),[S("doc-03",44,168)],"KULAP 2018 · Ökolandbau und Kontrollverfahren",scope="parent",group="byh-doc03-2018-organic",facts=[F("hff_share","Hauptfutterflächenanteil als Bedingung","gt",70,"percent",dimension="area_share",modality="condition"),F("minimum_stocking","Mindestviehbesatz bei HFF-Anteil über 70 %","gte",0.3,"gv/ha",dimension="stocking_density",scope={"area_basis":"HFF"})],rules=[IF("hff_share","minimum_stocking")])


def matrix_mirror(a):
    """Bind previously unmarked symmetric cells to the existing relation.

    A lower-triangle duplicate is still useful provenance when it is clicked.
    It must neither create another relation nor imply a parent relationship.
    """
    d,p="doc-04",44; lines=a.page_lines(d,p)
    row_ids=[99,125,151,177,204,230,767,279,305,331,357,383,409,435,461,488,514,540,566,592,618,644,670,696,722]
    col_ids=[[11],[12,13],[14,15],[16,17],[18],[19],[20],[21],[22],[23],[24],[25],[26],[27],[28],[29,30],[31],[32],[33],[34],[35],[36],[37],[38],[39]]
    codes=[["B10"],["B20","B21"],["B22","B23"],["B25","B26"],["B28"],["B29"],["B30"],["B34"],["B35"],["B36"],["B37"],["B38"],["B39"],["B40"],["B41"],["B44","B45","B46"],["B47"],["B48"],["B50"],["B51"],["B52"],["B55"],["B57"],["B58"],["B59"]]
    rowx=[sum(lines[i]["box"][k] for k in (0,2))/2 for i in row_ids]
    coly=[sum(sum(lines[i]["box"][k] for k in (1,3))/2 for i in ids)/len(ids) for ids in col_ids]
    old_boxes=[b for an in a.before["annotations"] if an["doc"]==d and an["page"]==p and an.get("owners") and not an.get("historical_only") for b in an["boxes"]]
    rels=collections.defaultdict(list)
    for rel in a.data["relations"]:
        if rel.get("matrix_symbol") and rel.get("from") and rel.get("to"):
            rels[frozenset([rel["from"],rel["to"]])].append(rel)
    found=[]; conflicts=[]
    for i,l in enumerate(lines):
        sym=l["text"].replace(" ","")
        if sym not in ["+","-","D","R","+1"]:continue
        x=(l["box"][0]+l["box"][2])/2;y=(l["box"][1]+l["box"][3])/2
        if not (145<x<468 and 35<y<620):continue
        ri=min(range(len(rowx)),key=lambda j:abs(x-rowx[j]));ci=min(range(len(coly)),key=lambda j:abs(y-coly[j]))
        if abs(x-rowx[ri])>6 or abs(y-coly[ci])>6:continue
        if any(b[0]-.8<=x<=b[2]+.8 and b[1]-2.3<=y<=b[3]+2.3 for b in old_boxes):continue
        relevant=[]
        for rc in codes[ri]:
            for cc in codes[ci]:
                mids=["by-2014-"+c.lower()+"-2015" for c in [rc,cc]]
                candidates=rels[frozenset(mids)]
                exact=[r for r in candidates if r["matrix_symbol"].replace(" ","")==sym]
                if not exact:conflicts.append({"line":i,"codes":[rc,cc],"symbol":sym,"relation_symbols":[r.get("matrix_symbol") for r in candidates]});continue
                relevant.extend(exact)
        if not relevant:continue
        _,aid=a.source("2015-matrix-mirror-"+str(i),d,p,[i]);seen=set()
        for rel in relevant:
            rel.setdefault("source_refs",[]).append(aid)
            for mid in [rel["from"],rel["to"]]:
                if (mid,rel["id"]) in seen:continue
                seen.add((mid,rel["id"]));a.ann[aid]["owners"].append({"measure_id":mid,"field_id":rel["id"],"kind":"relation","label":f"Kombination {','.join(codes[ri])} / {','.join(codes[ci])}: {sym}"})
        found.append({"line":i,"row_codes":codes[ri],"column_codes":codes[ci],"symbol":sym,"annotation_id":aid,"relation_ids":sorted({r["id"] for r in relevant})})
    assert not conflicts, conflicts[:8]
    a.matrix_report={"new_symmetric_cell_anchors":len(found),"cells":found,"symbol_conflicts":conflicts}
    # Column/row labels have their own exact source runs and point to the
    # relevant measures; no cross-program rules are inferred from headings.
    for j,cs in enumerate(codes):
        inds=col_ids[j]+[row_ids[j]]
        for i,l in enumerate(lines):
            x0,y0,x1,y1=l["box"];cx=(x0+x1)/2;cy=(y0+y1)/2
            if (88<x0<145 and abs(cy-coly[j])<15) or (145<x0<468 and y0>655 and abs(cx-rowx[j])<8):inds.append(i)
        inds=sorted(set(inds))
        a.block("2015-matrix-labels-"+"-".join(cs).lower(),a.measures(d,codes=cs),[S(d,p,*inds)],"KULAP · Zeilen- und Spaltenbezeichnung "+"/".join(cs),scope="common",group="byh-doc04-combination-matrix",context=True)
    a.block("2015-matrix-overview",a.measures(d,program="KULAP"),[S(d,p,(0,10),(747,759),760)],"KULAP 2015–2019 · Legende und gemeinsame Kombinationsregeln",context=True,note="Legende, Geltungsbereich und Fußnoten der Kombinationstabelle gesondert zugeordnet. Bereits vorhandene Beziehungen behalten ihre Bedeutung; ergänzte spiegelbildliche Zellen sind zusätzliche Belege derselben Relation, keine weiteren Kombinationskanten.")


def close_remaining_passages(a):
    a.block("2012-organic-whole-farm",a.measures("doc-02",codes=["A11"]),[S("doc-02",5,(83,88))],"Ökolandbau · Geltung im gesamten Betrieb",scope="direct",group="byh-doc02-a11",facts=[F("whole_farm","Auflagen im gesamten Betrieb einhalten, einschließlich Flächen ohne fünfjähriges Nutzungsrecht und außerhalb Bayerns")])
    a.block("2022-b49-payment-basis",a.measures("doc-03",year="2022",codes=["B49"]),[S("doc-03",34,(4,8))],"B49 · Vollständiger Fördersatz mit Konzeptkosten",scope="direct",group="byh-doc03-hedges",context=True,facts=[F("payment_rate","Einmaliger Fördersatz einschließlich Erstellung des Erneuerungskonzepts","eq",2.7,"EUR/m2",dimension="payment_rate",temporal={"aggregation":"once"})])
    for slug,lo,hi,prefix in [("arable",129,161,["Z1","ZC","G16"]),("meadows",162,191,["Z2","ZW","G26","G27"]),("pastures",192,201,["Z3","ZE"])]:
        ms=[mid for mid in a.measures("doc-03",year="2012–2016") if any(a.ms[mid]["code"].startswith(c) for c in prefix)]
        a.block("2012-overview-addon-logic-"+slug,ms,[S("doc-03",43,(lo,hi),210)],"VNP/EA 2012–2016 · Verknüpfung der Zusatzleistungen",context=True,
                note="Die gedruckten und/oder-Verknüpfungen der Zusatzleistungsgruppen bleiben mit ihren Bezeichnungen und dem Vorbehalt des fehlenden Detailmerkblatts gemeinsam zugeordnet. Daraus werden keine vollständigen Detailkombinationen oder Prämiengesamtsummen erfunden.")
    a.block("2018-overview-b60-landuse",a.measures("doc-03",year="ab 2018",codes=["B60"]),[S("doc-03",44,(43,47))],"B60 · Quellenkontext Grünland und Antragsjahr 2018",scope="direct",group="byh-doc03-b60-2018",context=True)
    a.block("2018-overview-manure-landuse",a.measures("doc-03",year="ab 2018",codes=["B25","B26"]),[S("doc-03",44,(112,125))],"B25/B26 · Quellenkontext Grünland und Acker",scope="parent",group="byh-doc03-manure-2018",context=True)
    a.block("2015-vnp-arable-table",a.measures("doc-04",codes=["H11","H12","H13","H14","H15","N11","N12","W01","W02","W03","W04","W05","W06","W07","U01"]),[S("doc-04",36,(91,125))],"VNP · Vollständige Kombinationstabelle Äcker",context=True)
    a.block("2015-vnp-hardships-label",a.measures("doc-04",codes=[f"W{i:02d}" for i in range(2,18)]),[S("doc-04",38,(24,26))],"VNP · Quellenabschnitt Wiesen-Erschwernisse",scope="parent",group="byh-doc04-vnp-hardships",context=True)
    a.block("2015-b58-leaflet-title",a.measures("doc-04",codes=["B58"]),[S("doc-04",47,(0,5))],"B58 · Eigenständiges Teichmerkblatt",scope="direct",group="byh-doc04-b58",context=True)
    a.block("2015-b58-payment-both-regions",a.measures("doc-04",codes=["B58"]),[S("doc-04",47,(137,139))],"B58 · Einheitlicher Fördersatz beider bayerischer Regionen",scope="direct",group="byh-doc04-b58",context=True,facts=[F("payment_rate","Fördersatz in beiden bayerischen Regionen","eq",200,"EUR/ha",dimension="payment_rate")])
    pond=a.measures("doc-04",codes=["B58","H41","H42","H43","H44","H45","W20","W21","U04","U05","U06"])
    a.block("2015-kmu-form-context",pond,[S("doc-04",48,(0,7),(28,34),(49,54))],"Teichmaßnahmen · KMU-Formular und Quellenangabe",scope="parent",group="byh-doc04-ponds",context=True)
    a.block("2015-kmu-independent",pond,[S("doc-04",48,(14,19))],"Teichmaßnahmen · Eigenständiges Unternehmen",scope="parent",group="byh-doc04-ponds",context=True,facts=[F("share","Beteiligung für eigenständiges Unternehmen laut Formular","lt",25,"percent",modality="condition",dimension="percentage"),F("independent","Unternehmenstyp eigenständig",modality="definition")],rules=[IF("share","independent")])
    a.block("2015-kmu-partner",pond,[S("doc-04",48,(20,23))],"Teichmaßnahmen · Partnerunternehmen",scope="parent",group="byh-doc04-ponds",context=True,facts=[F("share","Kapital- oder Stimmrechtsbeteiligung","between",25,"percent",max_value=50,modality="condition",dimension="percentage"),F("control","Beherrschender Einfluss",modality="condition"),F("partner","Unternehmenstyp Partnerunternehmen",modality="definition")],rules=[IF(ALL("share",NOT("control")),"partner")])
    a.block("2015-kmu-linked",pond,[S("doc-04",48,(24,27))],"Teichmaßnahmen · Verbundenes Unternehmen",scope="parent",group="byh-doc04-ponds",context=True,facts=[F("share","Kapital- oder Stimmrechtsbeteiligung","gt",50,"percent",modality="condition",dimension="percentage"),F("control","Beherrschender Einfluss",modality="condition"),F("linked","Unternehmenstyp verbundenes Unternehmen",modality="definition")],rules=[IF(ANY("share","control"),"linked")])
    # Explicit source-position accounting, not a blanket administrative-page
    # exclusion: the remaining entries below are isolated headings/signatures.
    heading="Reine Gliederungsüberschrift. Die zugehörigen Sachabsätze sind aktiven Quellenbelegen zugeordnet; die Überschrift ist keine eigenständige Auflage."
    manifest={
      "doc-02":{1:[(54,56),68],4:[120],5:[(81,82)],6:[1],9:[30,(96,97)],10:[79],11:[1,59],12:[4,85],13:[114,141,224],14:[33,(63,67)]},
      "doc-03":{9:[(1,5),(22,25)],14:[(19,20)],18:[(17,20)],19:[(1,2)],22:[(1,5),25],23:[(9,10)],27:[(13,14)],28:[22],30:[(5,6),(24,25),(27,28)],31:[1,6,15,18,30],32:[4],33:[(4,6),(10,11),22],34:[9,15,21],36:[(4,6),14],37:[1,4,10,18],38:[(6,7),(14,15)],40:[1,7,26,30]},
      "doc-04":{27:[(40,41),58],28:[2,94],30:[9],32:[54],34:[16],35:[(2,6),23],36:[12],37:[116],40:[2,(3,4),58,(126,128)],41:[(5,6),(35,40),(71,74),84],42:[11,19,45,63,68,81],43:[117],47:[17,26,100],48:[43]}
    }
    for doc,pages in manifest.items():
        for page,selections in pages.items():a.mark(doc,page,selections,heading)
    signature="Herausgeber, Anschrift oder Unterzeichnung der historischen Quelle; Dokumentherkunft, keine zusätzliche Maßnahmenauflage."
    a.mark("doc-02",1,[0,9,10],signature);a.mark("doc-03",42,[(5,14)],signature);a.mark("doc-04",23,[(5,15)],signature)
    gaps="Die Quelle sagt ausdrücklich, dass an dieser Gliederungsnummer keine zum Jahresende 2011 auslaufende Verpflichtung vorliegt. Kein fehlender Maßnahmeninhalt dieser Verlängerungsfassung; keine erfundene Maßnahme angelegt."
    for p,s in {6:[(2,3),(148,151)],7:[(6,7)],10:[(16,19)],11:[(60,61),(124,125)],12:[(5,6),(86,87)],13:[(115,116)]}.items():a.mark("doc-02",p,s,gaps)
    link="Gedruckte Verknüpfung zwischen Zusatzleistungsblöcken; vollständige Leistungs- und Kombinationsabschnitte derselben Seite sind zugeordnet. Keine selbstständige Auflage und kein automatisch unterstellter Parent."
    for p,s in {11:[81,105,123],12:[120,161],13:[166]}.items():a.mark("doc-02",p,s,link)
    for p,s in {36:[29,67],38:[23,36]}.items():a.mark("doc-04",p,s,link)
    # Precisely model named-code exceptions in otherwise common numeric facts.
    for rid,keys,codes in [
      ("req-v5-byh-2012-area-additions",["additional_area_share","small_addition"],["A11","A22","A23","A31"]),
      ("req-v5-byh-2012-area-additions",["organic_restart"],["A11"]),
      ("req-v5-byh-2015-pond-minimum-payment",["kulap_threshold"],["B58"]),
      ("req-v5-byh-2015-pond-minimum-payment",["vnp_threshold"],["H41","H42","H43","H44","H45","W20","W21","U04","U05","U06"])]:
        for f in a.rs[rid]["structured"]["facts"]:
            if f["subject"]["id"] in keys:f["applies_to"]={"measure_codes":codes}
        base.facets([a.rs[rid]])
    a.visual.update({("doc-02",1),("doc-02",2),("doc-02",3),("doc-02",4),("doc-03",7),("doc-03",24),("doc-03",43),("doc-03",44),("doc-04",1),("doc-04",7),("doc-04",27),("doc-04",43),("doc-04",44),("doc-04",45),("doc-04",46),("doc-04",47),("doc-04",48)})


def line_position(a,annotation):
    """Choose native reading order, preserving the PDF's two-column layout."""
    lines=a.page_lines(annotation["doc"],annotation["page"])
    indices=[]
    for i,l in enumerate(lines):
        x=(l["box"][0]+l["box"][2])/2;y=(l["box"][1]+l["box"][3])/2
        if any(b[0]-1<=x<=b[2]+1 and b[1]-3<=y<=b[3]+3 for b in annotation["boxes"]):indices.append(i)
    return min(indices) if indices else -1


PARENT_GROUPS=[
 ("doc-02",["A22","A23"],"Grünlandextensivierung durch Mineraldüngerverzicht"),
 ("doc-02",["A25","A26"],"Mahd von Steilhangwiesen"),
 ("doc-02",["A41/A42","A43/A44"],"Behirtung anerkannter Almen und Alpen"),
 ("doc-02",["G12","G13"],"Brachlegung auf Acker mit Selbstbegrünung"),
 ("doc-02",["G21","G22","G23","G24","G25","E22","E23","E24","E25"],"Extensive Mähnutzung naturschutzfachlich wertvoller Lebensräume"),
 ("doc-02",["G41","G42","G43"],"Ökologisch wertvolle Teiche mit Verlandungszone"),
 ("doc-02",[f"ZC{i}" for i in range(1,5)],"Naturschonende standortspezifische Ackerbewirtschaftung"),
 ("doc-02",[f"ZW{i}" for i in range(1,10)],"Naturschonende standortspezifische Wiesenbewirtschaftung"),
 ("doc-02",[f"ZE{i}" for i in range(1,5)],"Naturschonende standortspezifische Weidenbewirtschaftung"),
 ("doc-04",["B10","B11"],"Ökologischer Landbau im Gesamtbetrieb und Kontrollverfahren"),
 ("doc-04",["B20","B21"],"Extensive Grünlandnutzung für Raufutterfresser"),
 ("doc-04",["B22","B23"],"Extensive Grünlandnutzung auf Almen und Alpen"),
 ("doc-04",["B25","B26"],"Emissionsarme Wirtschaftsdüngerausbringung"),
 ("doc-04",["B28","B29"],"Umwandlung von Acker- in Grünland"),
 ("doc-04",["B35","B36"],"Winterbegrünung"),
 ("doc-04",["B37","B38"],"Mulch-, Streifen- und Direktsaatverfahren"),
 ("doc-04",["B44","B45","B46"],"Vielfältige Fruchtfolge"),
 ("doc-04",["H12","H13","H14"],"Brachlegung auf Acker mit Selbstbegrünung"),
 ("doc-04",[f"H{i}" for i in range(21,27)]+[f"F{i}" for i in range(22,27)],"Extensive Mähnutzung naturschutzfachlich wertvoller Lebensräume"),
 ("doc-04",["H31","F31"],"Extensive Weidenutzung durch Schafe, Rinder oder Pferde"),
 ("doc-04",["H32","F32"],"Beweidung durch Rinder im alpinen Bereich"),
 ("doc-04",["H33","F33"],"Beweidung durch Ziegen"),
 ("doc-04",["H41","H42","H43","H44"],"Ökologisch wertvolle Teiche mit Verlandungszone"),
]


def applicability(a):
    owners=collections.defaultdict(list)
    for m in a.ms.values():
        for rid in m.get("requirement_ids",[]):owners[rid].append(m["id"])
    assignments=[];groups={}
    for r in a.rs.values():
        refs=[a.ann[aid] for aid in r.get("source_refs",[]) if a.ann[aid]["doc"] in ["doc-02","doc-03","doc-04"]]
        if not refs or not owners[r["id"]]:continue
        spec=copy.deepcopy(a.scope_specs.get(r["id"]))
        docs={ref["doc"] for ref in refs}; doc=sorted(docs)[0]
        source_positions=[(ref["doc"],ref["page"],line_position(a,ref)) for ref in refs]
        if not spec:
            common=False; label="Gemeinsame Regel aus mehreren Quellenabschnitten"
            for d,p,i in source_positions:
                if d=="doc-02":
                    if p<=4 or (p==5 and 0<=i<83) or (p==10 and 28<=i<119) or (p==14 and i>=63):common=True
                elif d=="doc-03":
                    if p<=26:common=True
                elif d=="doc-04":
                    if p<=19 or 24<=p<=27 or (p==35 and 0<=i<52) or (p==41 and i>=35) or p in [42,43,45,46]:common=True
            ms=[a.ms[mid] for mid in owners[r["id"]]]; codes={m.get("code") for m in ms}
            if common:
                programs={m["program"] for m in ms};label=(next(iter(programs))+" · " if len(programs)==1 else "KULAP und VNP · ")+"Gemeinsame Bestimmungen"
                spec={"scope":"common","group_id":"byh-"+doc+"-common-"+("kulap" if programs=={"KULAP"} else "vnp" if all(p.startswith("VNP") for p in programs) else "aum"),"label":label,
                      "reason":"Quelle liegt ausdrücklich in den gemeinsamen Richtlinien-/Programmteilen, nicht in einer unmittelbaren Maßnahmenbeschreibung. Der Inhaltstyp kind bleibt davon unabhängig."}
            elif len(ms)==1:
                spec={"scope":"direct","group_id":"byh-direct-"+ms[0]["id"],"label":ms[0]["title"],"reason":"Die Quelle steht in der Beschreibung dieser Maßnahme beziehungsweise ihrer eigenen belegten Teilfassung; keine allgemeine Richtliniengrundregel."}
            else:
                found=next(((cs,label) for d,cs,label in PARENT_GROUPS if d==doc and codes.issubset(set(cs))),None)
                if found:
                    cs,label=found;spec={"scope":"parent","group_id":"byh-source-parent-"+doc+"-"+sha(label)[:12],"label":"Quellenabschnitt · "+label,"reason":"Die Varianten stehen unter einer gemeinsamen unmittelbaren Maßnahmenüberschrift im PDF. Das ist ein Quellen-Parent, keine aus Kombinierbarkeit abgeleitete Maßnahmevererbung."}
                elif ((doc=="doc-03" and all(30<=p<=32 for d,p,i in source_positions)) or (doc=="doc-04" and all(20<=p<=22 or 40<=p<=41 for d,p,i in source_positions))):
                    spec={"scope":"parent","group_id":"byh-source-parent-"+doc+"-ponds","label":"Quellenabschnitt · Teichwirtschaft","reason":"Gemeinsamer unmittelbarer Teich-Abschnitt der belegten Ausgabe; Sonderbestimmungen werden nicht auf andere Biotoptypen übertragen."}
                else:
                    spec={"scope":"common","group_id":"byh-shared-"+doc+"-"+sha("|".join(sorted(str(c) for c in codes)))[:12],"label":"Gemeinsame Auflage mehrerer ausdrücklich zugeordneter Maßnahmen","reason":"Die vorhandene Quellenzuordnung betrifft verschiedene Maßnahmen/Leistungszweige. Ein einziger unmittelbarer Parent ist aus diesem Abschnitt nicht belastbar ableitbar; deshalb gesonderte gemeinsame Liste, keine geerbte Einzelauflage."}
        group_type="source_parent" if spec["scope"]=="parent" else "shared_source" if spec["scope"]=="common" else "measure"
        gid=spec["group_id"];refsids=r.get("source_refs",[])
        g=groups.setdefault(gid,{"id":gid,"kind":group_type,"label":spec["label"],"measure_ids":[],"source_refs":[],"method":METHOD})
        g["measure_ids"]=sorted(set(g["measure_ids"]+owners[r["id"]]));g["source_refs"]=sorted(set(g["source_refs"]+refsids))
        assignments.append({"requirement_id":r["id"],"measure_ids":sorted(owners[r["id"]]),"scope":spec["scope"],"group_id":gid,"label":spec["label"],"source_refs":refsids,"reason":spec["reason"],"method":METHOD,"reviewed_at":DAY,"source_positions":[{"doc":d,"page":p,"native_line":i} for d,p,i in source_positions]})
    return {"method":METHOD,"groups":list(groups.values()),"assignments":assignments}


def stage(a):
    before_r={r["id"]:r for r in a.before["requirements"]};before_a={r["id"]:r for r in a.before["annotations"]};before_m={r["id"]:r for r in a.before["measures"]};before_rel={r["id"]:r for r in a.before["relations"]}
    new_r=[r for rid,r in a.rs.items() if rid not in before_r]
    new_a=[an for aid,an in a.ann.items() if aid not in before_a]
    updates=[]
    for mid,m in a.ms.items():
        if mid not in before_m:continue
        old=before_m[mid];add=[rid for rid in m.get("requirement_ids",[]) if rid not in old.get("requirement_ids",[])];rem=[rid for rid in old.get("requirement_ids",[]) if rid not in m.get("requirement_ids",[])]
        fields={k:v for k,v in m.items() if k!="requirement_ids" and old.get(k)!=v}
        if add or rem or fields:updates.append({"id":mid,"add_requirement_ids":add,"remove_requirement_ids":rem,"fields":fields})
    changed_rel=[{"id":r["id"],"add_source_refs":[s for s in r["source_refs"] if s not in before_rel[r["id"]].get("source_refs",[])]} for r in a.data["relations"] if r!=before_rel[r["id"]]]
    return {"version":VERSION,"method":METHOD,"reviewed_at":DAY,"scope":["doc-02","doc-03","doc-04"],"source_pdf_sha256":base.PDF_SHA256,
       "new_requirements":new_r,"updated_requirements":[],"new_annotations":new_a,"annotation_updates":[],"new_measures":[a.ms[mid] for mid in a.new_measures],"measure_updates":updates,"new_relations":a.new_relations,"relation_updates":changed_rel,
       "counts":{"new_requirements":len(new_r),"new_annotations":len(new_a),"new_measures":len(a.new_measures),"affected_existing_measures":len(updates),"new_relations":len(a.new_relations),"relations_with_additional_sources":len(changed_rel),"structured_facts":sum(len(r["structured"]["facts"]) for r in new_r),"structured_rules":sum(len(r["structured"]["rules"]) for r in new_r)}}


def coverage(a):
    annotations=collections.defaultdict(list)
    for an in a.ann.values():
        if an["doc"] in ["doc-02","doc-03","doc-04"] and an.get("owners") and not an.get("historical_only"):annotations[an["doc"],an["page"]].append(an)
    pages=[]
    # These are headings, source signatures and repeated legend text, rather
    # than unassigned agricultural requirements. Each remains position-listed.
    layout_pattern=re.compile(r"^(?:[\s\d.()–—\-•x*+]+|.*Seite \d+ von \d+|https?://\S+|www\.\S+|\(.[)] (?:Verpflichtung|Förderkriterium|Fördervoraussetzung).*|\(.*\) Überschneidungsrelevante Auflage.*|StMELF.*|Anlage \d[\d-]*)$")
    for doc in ["doc-02","doc-03","doc-04"]:
        pdf=a.pdfs.get(doc) or fitz.open(a.root/f"web/pdf/{doc}.pdf")
        for p,page in enumerate(pdf,1):
            aa=annotations[doc,p];line_rows=[];words=page.get_text("words");covered=0
            for w in words:
                x=(w[0]+w[2])/2;y=(w[1]+w[3])/2
                if any(b[0]-.8<=x<=b[2]+.8 and b[1]-2.3<=y<=b[3]+2.3 for an in aa for b in an["boxes"]):covered+=1
            for i,l in enumerate(a.page_lines(doc,p)):
                matches=[];x0,y0,x1,y1=l["box"]
                lw=[w for w in words if x0-.5<=(w[0]+w[2])/2<=x1+.5 and y0-.5<=(w[1]+w[3])/2<=y1+.5]
                uncovered=[]
                for w in lw:
                    x=(w[0]+w[2])/2;y=(w[1]+w[3])/2
                    found=[an["id"] for an in aa if any(b[0]-.8<=x<=b[2]+.8 and b[1]-2.3<=y<=b[3]+2.3 for b in an["boxes"])]
                    matches.extend(found)
                    if not found:uncovered.append(w[4])
                meaningful=[s for s in uncovered if re.search(r"[A-Za-zÄÖÜäöüß0-9]",s) and s not in ["x","o"]]
                if not uncovered:status="assigned_source";reason="Originaltext ist aktiven Quellenbelegen zugeordnet."
                elif not meaningful or layout_pattern.match(l["text"]):status="layout_or_repeated_legend";reason="Seitenzählung, wiederholter Quellennachweis, Legende oder Aufzählungszeichen; keine eigenständige Auflage."
                elif i in a.editorial[doc,p]:status="reviewed_editorial_context";reason=a.editorial[doc,p][i]
                elif matches and len(meaningful)<=1 and len(lw)>=5:status="assigned_source_boundary";reason="Sachtext ist zugeordnet; verbleibend einzelnes Wort am Rand einer Original-Textzeile. Kein neuer separater Quellensinn."
                else:status="open_passage";reason="Resttext vor Freigabe des Audits einzeln prüfen."
                line_rows.append({"native_line":i,"text":l["text"],"box":[round(v,3) for v in l["box"]],"status":status,"reason":reason,"source_refs":sorted(set(matches)),"uncovered_words":uncovered})
            pages.append({"doc":doc,"page":p,"review_method":"native_source_text_and_active_word_geometry_rechecked_v5","visually_reviewed":(doc,p) in a.visual,"word_count":len(words),"geometrically_assigned_words":covered,"line_statuses":dict(collections.Counter(v["status"] for v in line_rows)),"lines":line_rows})
    return {"version":VERSION,"method":METHOD,"pages":pages,"summary":{"pages_read":len(pages),"pages_visually_reviewed":sum(p["visually_reviewed"] for p in pages),"line_statuses":dict(collections.Counter(v["status"] for p in pages for v in p["lines"]))},"limitation":"Geometrische Wortabdeckung ist keine vollständige juristische oder atomare semantische Prüfung. Jede verbleibende Textzeile ist einzeln mit Position und Begründung aufgeführt."}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=ROOT)
    args=parser.parse_args();a=Audit(args.root)
    for f in [docs02,docs03,docs04,overviews,matrix_mirror,close_remaining_passages]:f(a)
    for m in a.ms.values():
        if m.get("source_documents")==["doc-03"] and ("2012–2016" in m.get("edition","") or "ab 2018" in m.get("edition","")):
            m["record_scope"]="edition_reference"
    out=args.root/"docs/audit_v5"
    patch=stage(a);write(out/"by_historical_patch.json",patch)
    write(out/"by_historical_applicability.json",applicability(a))
    write(out/"by_historical_matrix_mirror.json",a.matrix_report)
    cov=coverage(a);write(out/"by_historical_page_ledger.json",cov)
    openlines=[{"doc":p["doc"],"page":p["page"],**l} for p in cov["pages"] for l in p["lines"] if l["status"]=="open_passage"]
    write(args.root/"analysis/v5/by_historical/open_passages.json",openlines)
    print(json.dumps({**patch["counts"],"coverage":cov["summary"],"open_passages":len(openlines)},ensure_ascii=False,indent=2))


if __name__=="__main__":main()


