"""Disposable relational reading model for the browser's Query Lab.

The JSON projection contains a fixed SQL schema and bound row values. SQLite is
created lazily in a browser Worker. This module never changes canonical data;
neither database edits nor inferred relationships flow back into the catalogue.
"""
import hashlib
import json
import os
import sqlite3
from collections import defaultdict
from pathlib import Path

try:
    from .classification_context import _indexes, _origin_from_assignment, _land_use_codes
    from .classification_rules import fact_applies
    from .fact_search import build_fact_search_index
    from .subject_vocabulary import concept_token
    from .catalog_projection import measure_region_ids
except ImportError:
    from classification_context import _indexes, _origin_from_assignment, _land_use_codes
    from classification_rules import fact_applies
    from fact_search import build_fact_search_index
    from subject_vocabulary import concept_token
    from catalog_projection import measure_region_ids

VERSION = '1'
ROLES = {'topics': 'topic', 'actions': 'action', 'objects': 'object',
         'properties': 'property', 'references': 'reference',
         'materials': 'material', 'methods': 'method', 'events': 'event', 'bases': 'basis'}
MODALITIES = {'obligation': 'Vorgeschrieben', 'prohibition': 'Verboten',
              'permission': 'Ausdrücklich erlaubt', 'condition': 'Voraussetzung',
              'exception': 'Ausnahme', 'definition': 'Definition',
              'consequence': 'Folge / Berechnung', 'eligibility': 'Förderfähigkeit',
              'description': 'Beschreibend', 'exclusion': 'Ausgeschlossen',
              'eligible': 'Förderfähig', 'eligibility_exclusion': 'Von der Förderung ausgeschlossen',
              'not_excluded': 'Lediglich nicht ausgeschlossen', 'excluded': 'Von der Förderung ausgeschlossen',
              'example': 'Beispiel'}
ORIGINS = {'measure': 'Maßnahme selbst', 'direct_parent': 'Direkter Maßnahmen-Parent',
           'ancestor': 'Weitere Maßnahmen-Vorfahren', 'shared_rule': 'Gemeinsame Vorschrift',
           'linked_source': 'Anlage / Definition', 'unresolved': 'Herkunft ungeklärt'}
CONTEXT_ROLES = {'funding_object': 'Fördergegenstand', 'management': 'Bewirtschaftung',
                 'stocking_requirement': 'Besatzvoraussetzung', 'participation_requirement': 'Teilnahmevoraussetzung',
                 'eligible_land_use': 'Förderfähige Nutzungsart', 'payment_variant': 'Optionale Prämienvariante',
                 'optional_variant': 'Optionale Variante',
                 'calculation': 'Berechnung / Umrechnung', 'input_origin': 'Betriebsmittelherkunft',
                 'conservation_target': 'Naturschutzziel', 'definition': 'Definition',
                 'mention': 'Erwähnung', 'incidental': 'Beiläufige Erwähnung', 'other': 'Sonstiger Bezug'}

# All identifiers are source-code constants. Values from the catalogue are
# inserted with parameters, including quotes, newlines and source wording.
# Each tuple: name, German label, purpose, columns, SQL constraints.
SCHEMA = [
 ('regions', 'Bundesländer', 'Region des Katalogeintrags; bundesweite Referenzen sind gesondert gekennzeichnet.',
  'id TEXT, name TEXT', 'PRIMARY KEY(id)'),
 ('periods', 'Förderperioden', 'Fachliche Förderperiode; keine automatische Geltung jeder Dokumentfassung über die ganze Periode.',
  'id TEXT, label TEXT, start_year INTEGER, end_year INTEGER', 'PRIMARY KEY(id)'),
 ('measures', 'Maßnahmenfassungen', 'Eine Zeile je vorhandener Maßnahmenfassung, keine Zusammenlegung ähnlicher Codes.',
  'id TEXT, code TEXT, title TEXT, region TEXT, period_id TEXT, edition TEXT, program TEXT, family_id TEXT, status TEXT, record_scope TEXT, extraction_status TEXT, summary TEXT, geographic_scope TEXT',
  'PRIMARY KEY(id), FOREIGN KEY(region) REFERENCES regions(id), FOREIGN KEY(period_id) REFERENCES periods(id)'),
 ('measure_regions', 'Ländergeltung je Maßnahme', 'Explizite Länder derselben Maßnahmenfassung; ohne region_ids wird die primäre region übernommen. Länderzeilen erzeugen keine weiteren Maßnahmen.',
  'measure_id TEXT, region TEXT',
  'PRIMARY KEY(measure_id,region), FOREIGN KEY(measure_id) REFERENCES measures(id), FOREIGN KEY(region) REFERENCES regions(id)'),
 ('documents', 'Originaldokumente', 'Katalogisierte PDF-Fassungen mit Prüfsumme und physischer Seitenzahl.',
  'id TEXT, title TEXT, short_title TEXT, url TEXT, sha256 TEXT, page_count INTEGER, region TEXT, publisher TEXT, original_title TEXT, edition TEXT, original_url TEXT, download_url TEXT, retrieved_at TEXT', 'PRIMARY KEY(id)'),
 ('sources', 'Fundstellen', 'Originale Quellenanker; page bezeichnet die physische PDF-Seite.',
  'id TEXT, document_id TEXT, page INTEGER, quote TEXT, locator_status TEXT',
  'PRIMARY KEY(id), FOREIGN KEY(document_id) REFERENCES documents(id)'),
 ('measure_sources', 'Maßnahmenbelege', 'Beleg des Titels, Codes oder der Zusammenfassung; kein Ersatz für einen Faktbeleg.',
  'measure_id TEXT, field TEXT, source_id TEXT',
  'PRIMARY KEY(measure_id,field,source_id), FOREIGN KEY(measure_id) REFERENCES measures(id), FOREIGN KEY(source_id) REFERENCES sources(id)'),
 ('measure_documents', 'Dokumentfassungen je Maßnahme', 'Ausdrücklich referenzierte Quellenfassung.',
  'measure_id TEXT, document_id TEXT',
  'PRIMARY KEY(measure_id,document_id), FOREIGN KEY(measure_id) REFERENCES measures(id), FOREIGN KEY(document_id) REFERENCES documents(id)'),
 ('requirements', 'Auflagen und Quellenkontexte', 'Aktive kanonische Auflage mit unverändertem Wortlaut.',
  'id TEXT, kind TEXT, text TEXT, review_status TEXT, structured_status TEXT, canonical_pointer TEXT', 'PRIMARY KEY(id)'),
 ('requirement_sources', 'Auflagenbelege', 'Fundstellen der ganzen Auflage; nicht mit dem genauen Teilfakt verwechseln.',
  'requirement_id TEXT, source_id TEXT',
  'PRIMARY KEY(requirement_id,source_id), FOREIGN KEY(requirement_id) REFERENCES requirements(id), FOREIGN KEY(source_id) REFERENCES sources(id)'),
 ('measure_requirements', 'Anwendbare Auflagen', 'Aus vorhandener Maßnahmenzuordnung abgeleitete Herkunft. Ein gemeinsamer Regelbereich ist keine tatsächliche Betriebseigenschaft.',
  'measure_id TEXT, requirement_id TEXT, origin TEXT, applicability TEXT, origin_measure_id TEXT, assignment_scope TEXT, reason TEXT',
  'PRIMARY KEY(measure_id,requirement_id), FOREIGN KEY(measure_id) REFERENCES measures(id), FOREIGN KEY(requirement_id) REFERENCES requirements(id), FOREIGN KEY(origin_measure_id) REFERENCES measures(id)'),
 ('requirement_inheritance', 'Belegte Vererbungskette', 'Ausschließlich Maßnahmenhierarchie; taxonomische Eltern werden nicht verwendet.',
  'measure_id TEXT, requirement_id TEXT, step INTEGER, ancestor_measure_id TEXT',
  'PRIMARY KEY(measure_id,requirement_id,step), FOREIGN KEY(measure_id,requirement_id) REFERENCES measure_requirements(measure_id,requirement_id), FOREIGN KEY(ancestor_measure_id) REFERENCES measures(id)'),
 ('facts', 'Einzelne Fakten', 'Ein Fakt ist durch Auflage und Fakt-ID identifiziert. indexable ist der bestehende gemeinsame Suchqualitätsentscheid, keine menschliche Freigabe.',
  'requirement_id TEXT, id TEXT, kind TEXT, modality TEXT, subject_label TEXT, dimension TEXT, original_dimension TEXT, operator TEXT, value_number REAL, value_text TEXT, minimum REAL, maximum REAL, max_value_text TEXT, unit TEXT, original_unit TEXT, mapping_status TEXT, indexable INTEGER, reason_code TEXT, reason TEXT, exception_status TEXT, quote TEXT, context TEXT, canonical_pointer TEXT',
  'PRIMARY KEY(requirement_id,id), FOREIGN KEY(requirement_id) REFERENCES requirements(id), CHECK(indexable IN (0,1))'),
 ('fact_subjects', 'Gebundene Bezüge', 'Eine Zeile je tatsächlichem Teilbezug. Kombinierte Begriffe müssen dieselbe Zeile treffen; keine Vermischung benachbarter Materialien und Tätigkeiten.',
  'requirement_id TEXT, fact_id TEXT, subject_id TEXT, member_index INTEGER, label TEXT, topic TEXT, action TEXT, object TEXT, property TEXT, reference TEXT, material TEXT, method TEXT, mapping_status TEXT',
  'PRIMARY KEY(requirement_id,fact_id,subject_id), FOREIGN KEY(requirement_id,fact_id) REFERENCES facts(requirement_id,id)'),
 ('concepts', 'Kontrollierte Begriffe', 'Rollenbezogene feste IDs und fachliche Definitionen; gleiche Zeichenfolge in verschiedenen Rollen ist nicht derselbe Begriff.',
  'role TEXT, id TEXT, label TEXT, definition TEXT, scope_note TEXT', 'PRIMARY KEY(role,id)'),
 ('concept_aliases', 'Geprüfte Benennungen', 'Synonyme und ausgewiesene Suchschreibweisen. Kein unscharfer automatischer Gleichheitsentscheid.',
  'role TEXT, concept_id TEXT, alias TEXT, kind TEXT',
  'PRIMARY KEY(role,concept_id,alias,kind), FOREIGN KEY(role,concept_id) REFERENCES concepts(role,id)'),
 ('concept_edges', 'Begriffsbeziehungen', 'Nur ausdrücklich gepflegte fachliche Oberbegriffe.',
  'role TEXT, parent_id TEXT, child_id TEXT',
  'PRIMARY KEY(role,parent_id,child_id), FOREIGN KEY(role,parent_id) REFERENCES concepts(role,id), FOREIGN KEY(role,child_id) REFERENCES concepts(role,id)'),
 ('fact_concepts', 'Begriffe je Teilbezug', 'Normalisierte Rollenzuordnung; subject_id bindet mehrere Facetten an denselben Teilbezug.',
  'requirement_id TEXT, fact_id TEXT, subject_id TEXT, role TEXT, concept_id TEXT',
  'PRIMARY KEY(requirement_id,fact_id,subject_id,role,concept_id), FOREIGN KEY(requirement_id,fact_id,subject_id) REFERENCES fact_subjects(requirement_id,fact_id,subject_id), FOREIGN KEY(role,concept_id) REFERENCES concepts(role,id)'),
 ('measure_facts', 'Faktgeltung je Maßnahme', 'Auch nicht anwendbare und ungeklärte Bezüge bleiben prüfbar. conditional bedeutet eine Quellenbedingung, keine behauptete tatsächliche Betroffenheit.',
  'measure_id TEXT, requirement_id TEXT, fact_id TEXT, origin TEXT, applicability TEXT, origin_measure_id TEXT, conditional INTEGER',
  'PRIMARY KEY(measure_id,requirement_id,fact_id), FOREIGN KEY(measure_id,requirement_id) REFERENCES measure_requirements(measure_id,requirement_id), FOREIGN KEY(requirement_id,fact_id) REFERENCES facts(requirement_id,id), FOREIGN KEY(origin_measure_id) REFERENCES measures(id)'),
 ('fact_sources', 'Teilfaktbelege', 'Explizite Fundstellen des einzelnen Faktums; die Herkunft wird nicht durch einen beliebigen anderen PDF-Beleg ersetzt.',
  'requirement_id TEXT, fact_id TEXT, source_id TEXT',
  'PRIMARY KEY(requirement_id,fact_id,source_id), FOREIGN KEY(requirement_id,fact_id) REFERENCES facts(requirement_id,id), FOREIGN KEY(source_id) REFERENCES sources(id)'),
 ('fact_values', 'Kategoriewerte', 'Aufgelistete Werte bleiben einzelne Werte desselben Fakts, ohne zusätzliche Klassenzuordnung.',
  'requirement_id TEXT, fact_id TEXT, ordinal INTEGER, value TEXT, value_type TEXT',
  'PRIMARY KEY(requirement_id,fact_id,ordinal), FOREIGN KEY(requirement_id,fact_id) REFERENCES facts(requirement_id,id)'),
 ('fact_attributes', 'Weitere Faktmerkmale', 'Quellengetreue Scope-/Zeitmerkmale, die keinen kontrollierten Begriff besitzen. Keine neue Auslegung dieser Freitexte.',
  'requirement_id TEXT, fact_id TEXT, domain TEXT, name TEXT, ordinal INTEGER, value TEXT, value_type TEXT',
  'PRIMARY KEY(requirement_id,fact_id,domain,name,ordinal), FOREIGN KEY(requirement_id,fact_id) REFERENCES facts(requirement_id,id)'),
 ('subject_qualifiers', 'Räumliche Eingrenzungen eines Bezugs', 'Bereits vorhandene strukturierte Qualifikatoren wie Messbereich und Abstand. Keine Ableitung aus Freitext.',
  'requirement_id TEXT, fact_id TEXT, subject_id TEXT, ordinal INTEGER, role TEXT, operator TEXT, value REAL, max_value REAL, unit TEXT, reference TEXT',
  'PRIMARY KEY(requirement_id,fact_id,subject_id,ordinal), FOREIGN KEY(requirement_id,fact_id,subject_id) REFERENCES fact_subjects(requirement_id,fact_id,subject_id)'),
 ('fact_terms', 'Ereignisse und Bezugsgrößen', 'Aus vorhandenen Zeit- und Scope-Feldern abgeleitete kontrollierte IDs des gemeinsamen Faktenindex.',
  'requirement_id TEXT, fact_id TEXT, role TEXT, concept_id TEXT',
  'PRIMARY KEY(requirement_id,fact_id,role,concept_id), FOREIGN KEY(requirement_id,fact_id) REFERENCES facts(requirement_id,id), FOREIGN KEY(role,concept_id) REFERENCES concepts(role,id)'),
 ('rules', 'Regeln', 'Vorhandene Regelidentität; ihre Struktur steht in rule_nodes.',
  'requirement_id TEXT, id TEXT, kind TEXT',
  'PRIMARY KEY(requirement_id,id), FOREIGN KEY(requirement_id) REFERENCES requirements(id)'),
 ('rule_nodes', 'Regelbaum', 'Pfadgebundene UND-/ODER-/Bedingungs-/Ausnahme-Knoten des vorhandenen Baums; keine neue Regellogik.',
  'requirement_id TEXT, rule_id TEXT, path TEXT, parent_path TEXT, ordinal INTEGER, branch TEXT, op TEXT, fact_id TEXT',
  'PRIMARY KEY(requirement_id,rule_id,path), FOREIGN KEY(requirement_id,rule_id) REFERENCES rules(requirement_id,id), FOREIGN KEY(requirement_id,fact_id) REFERENCES facts(requirement_id,id)'),
 ('rule_sources', 'Regelbelege', 'Quellenanker der Regel.',
  'requirement_id TEXT, rule_id TEXT, source_id TEXT',
  'PRIMARY KEY(requirement_id,rule_id,source_id), FOREIGN KEY(requirement_id,rule_id) REFERENCES rules(requirement_id,id), FOREIGN KEY(source_id) REFERENCES sources(id)'),
 ('fact_positions', 'Position im Regelbaum', 'Alternative, Bedingung, Ausnahme und Negation sind getrennt aus dem vorhandenen Index übernommen.',
  'requirement_id TEXT, fact_id TEXT, rule_id TEXT, branch TEXT, path TEXT, negated INTEGER, alternative INTEGER',
  'PRIMARY KEY(requirement_id,fact_id,rule_id,path), FOREIGN KEY(requirement_id,fact_id) REFERENCES facts(requirement_id,id), FOREIGN KEY(requirement_id,rule_id) REFERENCES rules(requirement_id,id)'),
 ('fact_links', 'Ausdrückliche Faktbeziehungen', 'Nur bestehende semantische Verknüpfungen; ein gemeinsamer Absatz ist keine Bindung.',
  'requirement_id TEXT, source_fact_id TEXT, target_fact_id TEXT, relation TEXT',
  'PRIMARY KEY(requirement_id,source_fact_id,target_fact_id,relation), FOREIGN KEY(requirement_id,source_fact_id) REFERENCES facts(requirement_id,id), FOREIGN KEY(requirement_id,target_fact_id) REFERENCES facts(requirement_id,id)'),
 ('exceptions', 'Gebundene Ausnahmen', 'Kanonische Inline-Ausnahme oder ausdrücklich gebundener Regelzweig; keine positive Hauptaussage.',
  'requirement_id TEXT, fact_id TEXT, id TEXT, label TEXT, origin TEXT, conditional INTEGER, concept_role TEXT, concept_id TEXT, exception_fact_id TEXT',
  'PRIMARY KEY(requirement_id,fact_id,id), FOREIGN KEY(requirement_id,fact_id) REFERENCES facts(requirement_id,id), FOREIGN KEY(concept_role,concept_id) REFERENCES concepts(role,id), FOREIGN KEY(requirement_id,exception_fact_id) REFERENCES facts(requirement_id,id)'),
 ('exception_subjects', 'Ausnahme gilt für Teilbezug', 'Bindung an lokale Subjekt-IDs; die Ausnahme darf nicht auf Geschwister übertragen werden.',
  'requirement_id TEXT, fact_id TEXT, exception_id TEXT, subject_id TEXT',
  'PRIMARY KEY(requirement_id,fact_id,exception_id,subject_id), FOREIGN KEY(requirement_id,fact_id,exception_id) REFERENCES exceptions(requirement_id,fact_id,id), FOREIGN KEY(requirement_id,fact_id,subject_id) REFERENCES fact_subjects(requirement_id,fact_id,subject_id)'),
 ('exception_sources', 'Ausnahmebelege', 'Quellenanker der Ausnahme; können aus anderem PDF als der Hauptaussage stammen.',
  'requirement_id TEXT, fact_id TEXT, exception_id TEXT, source_id TEXT',
  'PRIMARY KEY(requirement_id,fact_id,exception_id,source_id), FOREIGN KEY(requirement_id,fact_id,exception_id) REFERENCES exceptions(requirement_id,fact_id,id), FOREIGN KEY(source_id) REFERENCES sources(id)'),
 ('exception_conditions', 'Bedingungen einer Ausnahme', 'Explizit vorhandene Bindung an Bedingungsfakten.',
  'requirement_id TEXT, fact_id TEXT, exception_id TEXT, condition_fact_id TEXT',
  'PRIMARY KEY(requirement_id,fact_id,exception_id,condition_fact_id), FOREIGN KEY(requirement_id,fact_id,exception_id) REFERENCES exceptions(requirement_id,fact_id,id), FOREIGN KEY(requirement_id,condition_fact_id) REFERENCES facts(requirement_id,id)'),
 ('exception_rules', 'Ausnahmeregeln', 'Referenz auf vorhandene Regeln, keine kopierten Regelbäume.',
  'requirement_id TEXT, fact_id TEXT, exception_id TEXT, rule_id TEXT',
  'PRIMARY KEY(requirement_id,fact_id,exception_id,rule_id), FOREIGN KEY(requirement_id,fact_id,exception_id) REFERENCES exceptions(requirement_id,fact_id,id), FOREIGN KEY(requirement_id,rule_id) REFERENCES rules(requirement_id,id)'),
 ('payments', 'Prämienzeilen', 'Betrag, Spanne, Einheit, Bezugsgröße und Zeitraum gehören zu derselben Prämienzeile.',
  'id TEXT, measure_id TEXT, label TEXT, amount REAL, minimum REAL, maximum REAL, currency TEXT, unit TEXT, basis TEXT, period TEXT, kind TEXT, conditions TEXT',
  'PRIMARY KEY(id), FOREIGN KEY(measure_id) REFERENCES measures(id)'),
 ('payment_sources', 'Prämienbelege', 'Originalquelle der jeweiligen Prämienzeile.',
  'measure_id TEXT, payment_id TEXT, source_id TEXT',
  'PRIMARY KEY(measure_id,payment_id,source_id), FOREIGN KEY(measure_id) REFERENCES measures(id), FOREIGN KEY(payment_id) REFERENCES payments(id), FOREIGN KEY(source_id) REFERENCES sources(id)'),
 ('classes', 'Taxonomieklassen', 'Unveränderte Identität und Definition je System; gleiche Kürzel bleiben getrennt.',
  'scheme TEXT, id TEXT, code TEXT, label TEXT, definition TEXT, kind TEXT', 'PRIMARY KEY(scheme,id)'),
 ('class_edges', 'Taxonomiebeziehungen', 'Ausdrücklich gespeicherte Beziehungen mit ihrer Art, keine Präfixhierarchie.',
  'scheme TEXT, parent_id TEXT, child_id TEXT, kind TEXT',
  'PRIMARY KEY(scheme,parent_id,child_id,kind), FOREIGN KEY(scheme,parent_id) REFERENCES classes(scheme,id), FOREIGN KEY(scheme,child_id) REFERENCES classes(scheme,id)'),
 ('class_relations', 'Fachliche Taxonomiebeziehungen', 'Die ursprüngliche Richtung und Beziehungsart bleiben erhalten. Teilflächen, Produkte und Inputs sind keine automatischen Unterklassen.',
  'scheme TEXT, id TEXT, from_class_id TEXT, to_class_id TEXT, type TEXT, hierarchy_eligible INTEGER, status TEXT, source_locator TEXT, context TEXT',
  'PRIMARY KEY(scheme,id), FOREIGN KEY(scheme,from_class_id) REFERENCES classes(scheme,id), FOREIGN KEY(scheme,to_class_id) REFERENCES classes(scheme,id)'),
 ('class_relation_sources', 'Taxonomische Quellenverweise', 'Originale Quellenkennung der Taxonomiedokumentation; nicht mit einer Maßnahmen-PDF-Fundstelle gleichsetzen.',
  'scheme TEXT, relation_id TEXT, ordinal INTEGER, reference TEXT',
  'PRIMARY KEY(scheme,relation_id,ordinal), FOREIGN KEY(scheme,relation_id) REFERENCES class_relations(scheme,id)'),
 ('assertions', 'Klassifikationsaussagen', 'Eine belegte Aussage; fachliche Rolle, Bedeutung und getrennte Prüfstände bleiben an diese Aussage gebunden.',
  'id TEXT, scheme TEXT, class_id TEXT, requirement_id TEXT, fact_id TEXT, role TEXT, scope TEXT, meaning TEXT, mapping_status TEXT, evidence_kind TEXT, source_review TEXT, taxonomy_review TEXT, human_review TEXT, rationale TEXT',
  'PRIMARY KEY(id), FOREIGN KEY(scheme,class_id) REFERENCES classes(scheme,id), FOREIGN KEY(requirement_id) REFERENCES requirements(id), FOREIGN KEY(requirement_id,fact_id) REFERENCES facts(requirement_id,id)'),
 ('assertion_sources', 'Klassifikationsbelege', 'Alle Belege dieser Aussage, einschließlich mehrerer PDFs.',
  'assertion_id TEXT, source_id TEXT',
  'PRIMARY KEY(assertion_id,source_id), FOREIGN KEY(assertion_id) REFERENCES assertions(id), FOREIGN KEY(source_id) REFERENCES sources(id)'),
 ('measure_classes', 'Klassifikationsgeltung je Maßnahme', 'Bereits berechneter gemeinsamer Kontext; alle kombinierten Facetten müssen dieselbe Aussage treffen.',
  'measure_id TEXT, assertion_id TEXT, origin TEXT, applicability TEXT, origin_measure_id TEXT, conditional INTEGER, meaning TEXT, scope TEXT, role TEXT, default_visible INTEGER',
  'PRIMARY KEY(measure_id,assertion_id), FOREIGN KEY(measure_id) REFERENCES measures(id), FOREIGN KEY(assertion_id) REFERENCES assertions(id), FOREIGN KEY(origin_measure_id) REFERENCES measures(id)'),
 ('land_use_codes', 'Belegte Nutzcode-Bezüge', 'Exakte NC-Tokens aus gebundenen Belegen; Bereiche werden nicht aufgelöst. Ein erwähnter oder ausgeschlossener Code bedeutet keine Förderfähigkeit.',
  'measure_id TEXT, requirement_id TEXT, fact_id TEXT, assertion_id TEXT, code TEXT, origin TEXT, applicability TEXT, role TEXT, meaning TEXT, scope TEXT, kind TEXT',
  'FOREIGN KEY(measure_id) REFERENCES measures(id), FOREIGN KEY(requirement_id) REFERENCES requirements(id), FOREIGN KEY(requirement_id,fact_id) REFERENCES facts(requirement_id,id), FOREIGN KEY(assertion_id) REFERENCES assertions(id)'),
 ('relations', 'Maßnahmenbeziehungen', 'Belegte oder redaktionell vorgeschlagene Kombinationen und Nachfolgen behalten ihren Status. Fehlende Beziehung beweist keinen Wegfall.',
  'id TEXT, from_measure_id TEXT, to_measure_id TEXT, type TEXT, status TEXT, scope TEXT, description TEXT, edition TEXT',
  'PRIMARY KEY(id), FOREIGN KEY(from_measure_id) REFERENCES measures(id), FOREIGN KEY(to_measure_id) REFERENCES measures(id)'),
 ('relation_sources', 'Beziehungsbelege', 'Quellenanker einer Maßnahmenbeziehung.',
  'relation_id TEXT, source_id TEXT',
  'PRIMARY KEY(relation_id,source_id), FOREIGN KEY(relation_id) REFERENCES relations(id), FOREIGN KEY(source_id) REFERENCES sources(id)'),
]

COLUMN_LABELS = {'id': 'Kennung', 'code': 'Code', 'title': 'Titel', 'label': 'Bezeichnung',
 'name': 'Name', 'region': 'Bundesland', 'period_id': 'Förderperiode', 'edition': 'Dokumentfassung',
 'program': 'Programm', 'family_id': 'Maßnahmenfamilie', 'status': 'Status', 'summary': 'Zusammenfassung',
 'measure_id': 'Maßnahmenfassung', 'requirement_id': 'Auflagen-ID', 'fact_id': 'Fakt-ID',
 'subject_id': 'Teilbezug-ID', 'source_id': 'Quellenanker', 'document_id': 'PDF-ID',
 'page': 'Physische PDF-Seite', 'quote': 'Quellenauszug', 'text': 'Originalwortlaut',
 'origin': 'Herkunft', 'applicability': 'Anwendbarkeit', 'origin_measure_id': 'Ursprungsmaßnahme',
 'conditional': 'Bedingter Bezug', 'kind': 'Art', 'modality': 'Aussagebedeutung',
 'topic': 'Thema', 'action': 'Tätigkeit', 'object': 'Gegenstand / Fläche', 'property': 'Eigenschaft',
 'reference': 'Bezugspunkt', 'material': 'Material', 'method': 'Verfahren', 'mapping_status': 'Begriffszuordnung',
 'role': 'Fachliche Rolle', 'concept_id': 'Begriffs-ID', 'concept_role': 'Begriffsrolle',
 'exception_id': 'Ausnahme-ID', 'exception_fact_id': 'Ausnahmefakt', 'rule_id': 'Regel-ID',
 'source_fact_id': 'Ausgangsfakt', 'target_fact_id': 'Zielfakt', 'relation': 'Beziehungsart',
 'dimension': 'Größenart', 'original_dimension': 'Ursprüngliche Größenart', 'original_unit': 'Ursprüngliche Einheit',
 'operator': 'Vergleichsoperator', 'value_number': 'Numerischer Originalwert',
 'value_text': 'Text- / Datumswert', 'minimum': 'Unterer Bereichswert', 'maximum': 'Oberer Bereichswert',
 'max_value_text': 'Text- / Datumsende', 'unit': 'Einheit', 'amount': 'Prämienbetrag', 'currency': 'Währung',
 'basis': 'Prämienbasis', 'period': 'Zahlungszeitraum', 'conditions': 'Prämienbedingungen',
 'indexable': 'Im gemeinsamen Suchindex berücksichtigt', 'reason_code': 'Suchqualitätsgrund',
 'reason': 'Begründung', 'exception_status': 'Prüfstand der Ausnahmen', 'context': 'Fachlicher Kontext',
 'canonical_pointer': 'JSON-Zeiger', 'scheme': 'Klassifikationssystem', 'class_id': 'Klassen-ID',
 'assertion_id': 'Aussage-ID', 'scope': 'Geltungsbereich', 'meaning': 'Aussagebedeutung',
 'source_review': 'Quellenprüfstand', 'taxonomy_review': 'Taxonomischer Prüfstand',
 'human_review': 'Menschliche Freigabe', 'evidence_kind': 'Evidenzart', 'rationale': 'Quellenentscheidung',
 'default_visible': 'Prägendes Standardlabel', 'start_year': 'Beginn der Förderperiode',
 'end_year': 'Ende der Förderperiode', 'definition': 'Definition', 'scope_note': 'Abgrenzung',
 'parent_id': 'Eltern-ID', 'child_id': 'Kind-ID', 'branch': 'Regelzweig', 'path': 'Regelknotenpfad',
 'parent_path': 'Pfad des Elternknotens', 'op': 'Regeloperator', 'negated': 'Negiert',
 'alternative': 'Alternativzweig', 'from_measure_id': 'Ausgangsmaßnahme', 'to_measure_id': 'Zielmaßnahme',
 'type': 'Beziehungstyp', 'description': 'Beschreibung', 'record_scope': 'Umfang des Datensatzes',
 'extraction_status': 'Erfassungsumfang', 'geographic_scope': 'Geografischer Geltungsbereich',
 'short_title': 'Kurztitel', 'url': 'Lokaler PDF-Pfad', 'sha256': 'SHA-256', 'page_count': 'Physische Seitenzahl',
 'locator_status': 'Fundstellenpräzision', 'field': 'Belegtes Feld', 'review_status': 'Auflagenprüfstand',
 'structured_status': 'Strukturierungsstand', 'assignment_scope': 'Auflagenzuordnung', 'step': 'Kettenschritt',
 'ancestor_measure_id': 'Maßnahme in der Vererbungskette', 'subject_label': 'Originalbezug',
 'member_index': 'Teilbezugposition', 'alias': 'Benennung', 'ordinal': 'Position', 'value': 'Originalwert',
 'value_type': 'Ursprünglicher Datentyp', 'domain': 'Faktbereich', 'condition_fact_id': 'Bedingungsfakt',
 'payment_id': 'Prämienzeilen-ID', 'relation_id': 'Beziehungs-ID'}
COLUMN_LABELS.update({'from_class_id': 'Ausgangsklasse', 'to_class_id': 'Zielklasse',
                      'hierarchy_eligible': 'Ausdrücklich als Hierarchie geeignet', 'source_locator': 'Originaler Fundstellenhinweis',
                      'publisher': 'Herausgeber', 'original_title': 'Originaltitel', 'original_url': 'Offizielle Quellenadresse',
                      'download_url': 'Tatsächliche Downloadadresse', 'retrieved_at': 'Dokumentiertes Abrufdatum', 'max_value': 'Oberer Bereichswert'})


def _json(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'), sort_keys=True)


def _text(value):
    if value is None:
        return None
    return value if isinstance(value, str) else _json(value)


def _number(value):
    return value if type(value) in (int, float) else None


def _options(values, labels=None):
    labels = labels or {}
    return [{'id': v, 'label': labels.get(v, v)} for v in sorted(set(v for v in values if v))]


def _active(row):
    return row.get('lifecycle', {}).get('status') != 'superseded'


def _filter_alias_resolver(vocabulary):
    """Use the existing controlled names; never approximate an unknown value."""
    lookup = {}
    for item in vocabulary:
        for value in [item['id'], item.get('label', ''), *item.get('aliases', []), *item.get('hidden_aliases', [])]:
            token = concept_token(value)
            if not token:
                continue
            lookup[token] = item['id'] if token not in lookup or lookup[token] == item['id'] else None
    def resolve(value):
        if value is None:
            return None
        return lookup.get(concept_token(str(value))) or value
    return resolve


def build_relational_projection(data):
    """Return deterministic schema/rows; preserve statements instead of guessing."""
    rows = {entry[0]: [] for entry in SCHEMA}
    filter_vocabulary = data.get('vocabularies', {}).get('filter_vocabulary', {})
    dimension_id = _filter_alias_resolver(filter_vocabulary.get('dimensions', []))
    unit_id = _filter_alias_resolver(filter_vocabulary.get('units', []))
    columns = {name: [column.strip().split()[0] for column in definition.split(',')]
               for name, _, _, definition, _ in SCHEMA}
    def add(table_name, **record):
        rows[table_name].append([record.get(column) for column in columns[table_name]])
    def source_links(name, refs, **keys):
        for ref in dict.fromkeys(refs or []):
            add(name, **keys, source_id=ref)

    index = data.get('fact_search_index') or build_fact_search_index(data)
    indexed = {(f['requirement_id'], f['fact_id']): f for f in index['facts']}
    origins = _indexes(data)
    measures, requirements, _, assignments = origins[:4]
    annotations = {a['id']: a for a in data.get('annotations', [])}
    facts_by_key = {}
    subject_ids = {}
    nc_by_fact = {}
    all_concepts = []
    for row in data.get('regions', []):
        add('regions', **{k: row.get(k) for k in columns['regions']})
    for row in data.get('periods', []):
        add('periods', **{k: row.get(k) for k in columns['periods']})
    for row in data.get('documents', []):
        document = {**row, **row.get('provenance', {})}
        add('documents', **{k: document.get(k) for k in columns['documents']})
    for row in data.get('annotations', []):
        add('sources', id=row['id'], document_id=row.get('doc'), page=row.get('page'),
            quote=row.get('quote', row.get('text', '')), locator_status=row.get('locator_status'))
    for group, role in ROLES.items():
        for row in data.get('vocabularies', {}).get('subject_model', {}).get(group, []):
            add('concepts', role=role, id=row['id'], label=row['label'], definition=row.get('definition'), scope_note=row.get('scope_note'))
            all_concepts.append({**row, 'role': role})
            for field, kind in [('aliases', 'synonym'), ('hidden_aliases', 'search_spelling')]:
                for alias in row.get(field, []):
                    add('concept_aliases', role=role, concept_id=row['id'], alias=alias, kind=kind)
            for parent in row.get('parents', []):
                add('concept_edges', role=role, parent_id=parent, child_id=row['id'])

    for ri, requirement in enumerate(data.get('requirements', [])):
        if not _active(requirement):
            continue
        rid = requirement['id']
        add('requirements', id=rid, kind=requirement.get('kind'), text=requirement.get('text', ''),
            review_status=requirement.get('review', {}).get('status', 'unreviewed'),
            structured_status=requirement.get('structured', {}).get('status'), canonical_pointer='/' + str(ri))
        source_links('requirement_sources', requirement.get('source_refs'), requirement_id=rid)
        for fi, fact in enumerate(requirement.get('structured', {}).get('facts', [])):
            fid = fact['id']; key = (rid, fid); facts_by_key[key] = fact
            search = indexed.get(key, {})
            subject = fact.get('subject', {}); profile = subject.get('normalized', {})
            value = fact.get('value'); max_value = fact.get('max_value')
            add('facts', requirement_id=rid, id=fid, kind=fact.get('kind'), modality=fact.get('modality'),
                subject_label=subject.get('label', ''), dimension=dimension_id(fact.get('dimension') or fact.get('kind')),
                original_dimension=fact.get('dimension'), operator=fact.get('operator'),
                value_number=_number(value), value_text=value if isinstance(value, str) else None,
                minimum=_number(value) if fact.get('operator') == 'between' else None,
                maximum=_number(max_value), max_value_text=max_value if isinstance(max_value, str) else None,
                unit=unit_id(fact.get('unit')), original_unit=fact.get('unit'),
                mapping_status=search.get('mapping_status', profile.get('mapping_status', 'unresolved')),
                indexable=int(search.get('indexable') is True), reason_code=search.get('reason_code', 'missing_index'),
                reason=search.get('reason', ''), exception_status=fact.get('exception_status', 'unreviewed'),
                quote=fact.get('evidence', {}).get('quote', ''), context=fact.get('context', ''),
                canonical_pointer=f'/{ri}/structured/facts/{fi}')
            members = subject.get('items') or [subject]
            subject_ids[key] = {item.get('id') for item in members}
            for si, item in enumerate(members):
                # Common explicitly authored roles may qualify each item, but
                # sibling item roles are never merged with one another.
                model = {**profile, **item.get('normalized', {})}
                add('fact_subjects', requirement_id=rid, fact_id=fid, subject_id=item['id'], member_index=si,
                    label=item.get('label', ''), **{k: model.get(k) for k in ('topic', 'action', 'object', 'property', 'reference', 'material', 'method', 'mapping_status')})
                for role in ('topic', 'action', 'object', 'property', 'reference', 'material', 'method'):
                    if model.get(role):
                        add('fact_concepts', requirement_id=rid, fact_id=fid, subject_id=item['id'], role=role, concept_id=model[role])
                for ordinal, qualifier in enumerate(model.get('qualifiers', [])):
                    add('subject_qualifiers', requirement_id=rid, fact_id=fid, subject_id=item['id'], ordinal=ordinal,
                        **{k: qualifier.get(k) for k in ('role', 'operator', 'value', 'max_value', 'unit', 'reference')})
            fact_evidence = fact.get('evidence', {})
            source_links('fact_sources', (fact_evidence.get('source_refs') or []) +
                         (fact_evidence.get('context_source_refs') or []), requirement_id=rid, fact_id=fid)
            for vi, v in enumerate(value if isinstance(value, list) else []):
                add('fact_values', requirement_id=rid, fact_id=fid, ordinal=vi, value=_text(v), value_type=type(v).__name__)
            for domain in ('scope', 'temporal'):
                for field, values in sorted(fact.get(domain, {}).items()):
                    for vi, v in enumerate(values if isinstance(values, list) else [values]):
                        add('fact_attributes', requirement_id=rid, fact_id=fid, domain=domain,
                            name=field, ordinal=vi, value=_text(v), value_type=type(v).__name__)
            for field in ('actor', 'action', 'animal_types', 'animal_labels', 'conditional', 'aggregation',
                          'predicate_role', 'recipient', 'communication', 'method', 'value_label',
                          'logic_group', 'legal_basis', 'legal_basis_logic'):
                values = fact.get(field)
                if values is not None:
                    for vi, value in enumerate(values if isinstance(values, list) else [values]):
                        add('fact_attributes', requirement_id=rid, fact_id=fid, domain='fact', name=field,
                            ordinal=vi, value=_text(value), value_type=type(value).__name__)
            for field, role in [('events', 'event'), ('bases', 'basis')]:
                for concept in search.get(field, []):
                    add('fact_terms', requirement_id=rid, fact_id=fid, role=role, concept_id=concept)
            for position in search.get('rule_positions', []):
                add('fact_positions', requirement_id=rid, fact_id=fid, **{k: int(v) if isinstance(v, bool) else v for k, v in position.items()})
            nc_by_fact[key] = _land_use_codes({'fact_id': fid}, requirement, annotations)
        for rule in requirement.get('structured', {}).get('rules', []):
            rule_id = rule['id']
            add('rules', requirement_id=rid, id=rule_id, kind=rule.get('kind'))
            source_links('rule_sources', rule.get('evidence', {}).get('source_refs'), requirement_id=rid, rule_id=rule_id)
            def walk(node, path, parent, ordinal, branch):
                if not isinstance(node, dict):
                    return
                add('rule_nodes', requirement_id=rid, rule_id=rule_id, path=path, parent_path=parent,
                    ordinal=ordinal, branch=branch, op=node.get('op'), fact_id=node.get('fact_id'))
                if isinstance(node.get('arg'), dict):
                    walk(node['arg'], path + '/arg', path, 0, branch)
                for ni, child in enumerate(node.get('args', [])):
                    walk(child, path + '/args/' + str(ni), path, ni, branch)
            for branch in ('condition', 'then', 'body', 'exception'):
                walk(rule.get(branch), '/' + branch, None, 0, branch)
            if rule.get('args'):
                walk({'op': rule.get('kind'), 'args': rule['args']}, '/args', None, 0, 'args')

    for link in index.get('links', []):
        add('fact_links', **link)
    for exception in index.get('exceptions', []):
        rid, fid, eid = exception['requirement_id'], exception['fact_id'], exception['id']
        if (rid, fid) not in facts_by_key:
            continue
        concept = exception.get('concept') or {}
        add('exceptions', requirement_id=rid, fact_id=fid, id=eid, label=exception.get('label'),
            origin=exception.get('origin'), conditional=int(bool(exception.get('conditional'))),
            concept_role=concept.get('role'), concept_id=concept.get('id'), exception_fact_id=exception.get('exception_fact_id'))
        applies_to = exception.get('applies_to') or []
        # A root subject explicitly covers its members. An empty binding does
        # not silently become an exception to every sibling.
        root_subject = facts_by_key[(rid, fid)].get('subject', {}).get('id')
        targets = set(applies_to)
        if root_subject in targets:
            targets.update(subject_ids[(rid, fid)])
        for sid in sorted(targets & subject_ids[(rid, fid)]):
            add('exception_subjects', requirement_id=rid, fact_id=fid, exception_id=eid, subject_id=sid)
        source_links('exception_sources', exception.get('source_refs'), requirement_id=rid, fact_id=fid, exception_id=eid)
        for cid in dict.fromkeys(exception.get('condition_fact_ids', [])):
            add('exception_conditions', requirement_id=rid, fact_id=fid, exception_id=eid, condition_fact_id=cid)
        for rule_id in dict.fromkeys(exception.get('rule_ids', [])):
            add('exception_rules', requirement_id=rid, fact_id=fid, exception_id=eid, rule_id=rule_id)

    for measure in data.get('measures', []):
        mid = measure['id']
        add('measures', **{k: measure.get(k) for k in columns['measures']})
        for region in measure_region_ids(measure):
            add('measure_regions', measure_id=mid, region=region)
        for field in ('title', 'code', 'summary'):
            source_links('measure_sources', measure.get(field + '_source_refs'), measure_id=mid, field=field)
        for did in dict.fromkeys(measure.get('source_documents', [])):
            add('measure_documents', measure_id=mid, document_id=did)
        for rid in dict.fromkeys(measure.get('requirement_ids', [])):
            requirement = requirements.get(rid)
            if not requirement:
                continue
            origin = _origin_from_assignment(mid, rid, origins[0], origins[2], origins[3], origins[4])
            assignment = assignments.get((mid, rid), {})
            add('measure_requirements', measure_id=mid, requirement_id=rid, origin=origin['origin'],
                applicability=origin['applicability'], origin_measure_id=origin.get('origin_measure_id'),
                assignment_scope=assignment.get('scope', 'unresolved'), reason=assignment.get('reason', ''))
            for step, ancestor in enumerate(origin.get('inheritance_path', [])):
                add('requirement_inheritance', measure_id=mid, requirement_id=rid, step=step, ancestor_measure_id=ancestor)
            for fact in requirement.get('structured', {}).get('facts', []):
                fid = fact['id']; search = indexed.get((rid, fid), {})
                conditional = (bool(fact.get('conditional')) or fact.get('modality') in {'condition', 'exception'} or any(
                    p.get('branch') in {'condition', 'then', 'exception'} or p.get('alternative')
                    for p in search.get('rule_positions', [])))
                applicability = origin['applicability']
                evidence_documents = {annotations.get(ref, {}).get('doc') for ref in fact.get('evidence', {}).get('source_refs', [])} - {None}
                source_path = origin.get('inheritance_path') or [mid]
                allowed_documents = set.intersection(*(set(measures[owner].get('source_documents', [])) for owner in source_path))
                if evidence_documents - allowed_documents:
                    applicability = 'unresolved'
                if not fact_applies(fact, measure):
                    applicability = 'not_applicable'
                elif applicability == 'applicable' and conditional:
                    applicability = 'conditional'
                fact_origin = origin['origin'] if applicability != 'unresolved' else 'unresolved'
                add('measure_facts', measure_id=mid, requirement_id=rid, fact_id=fid,
                    origin=fact_origin, applicability=applicability, origin_measure_id=origin.get('origin_measure_id'),
                    conditional=int(conditional))
                for code in nc_by_fact.get((rid, fid), []):
                    add('land_use_codes', measure_id=mid, requirement_id=rid, fact_id=fid,
                        assertion_id=None, code=code, origin=fact_origin, applicability=applicability,
                        role='mention', meaning=fact.get('modality'), scope='fact', kind='fact')
        for payment in measure.get('payments', []):
            add('payments', **{k: payment.get(k) for k in ('id', 'label', 'amount', 'currency', 'unit', 'basis', 'period', 'kind', 'conditions')},
                measure_id=mid, minimum=payment.get('amount') if payment.get('amount_max') is not None else None,
                maximum=payment.get('amount_max'))
            source_links('payment_sources', payment.get('source_refs'), measure_id=mid, payment_id=payment['id'])

    class_options = []
    for scheme, taxonomy in data.get('taxonomies', {}).get('schemes', {}).items():
        node_ids = {n['id'] for n in taxonomy.get('nodes', [])}
        for node in taxonomy.get('nodes', []):
            label = node.get('labels', {}).get('de') or node.get('label') or node['id']
            add('classes', scheme=scheme, id=node['id'], code=node.get('code'), label=label,
                definition=node.get('description'), kind=node.get('kind'))
            if node.get('kind') == 'class':
                class_options.append({'scheme': scheme, 'id': node['id'], 'code': node.get('code'), 'label': label})
            if node.get('parent_id') in node_ids:
                add('class_edges', scheme=scheme, parent_id=node['parent_id'], child_id=node['id'], kind=node.get('edge_kind', 'declared'))
        # The display tree and semantic graph are distinct canonical models.
        # Retain graph direction exactly; e.g. component_of is not subclass_of.
        for relation in taxonomy.get('graph', {}).get('relations', []):
            add('class_relations', scheme=scheme, id=relation['id'],
                from_class_id=relation.get('from'), to_class_id=relation.get('to'),
                type=relation.get('type'), hierarchy_eligible=int(relation.get('hierarchy_eligible') is True),
                status=relation.get('evidence_status') or relation.get('review_status'),
                source_locator=relation.get('source_locator'), context=relation.get('context'))
            for ordinal, reference in enumerate(relation.get('source_refs', [])):
                add('class_relation_sources', scheme=scheme, relation_id=relation['id'], ordinal=ordinal, reference=_text(reference))
    assertion_by_id = {}
    for assertion in data.get('classification_assertions', {}).get('assertions', []):
        context = assertion.get('context', {}); review = context.get('review', {})
        aid = assertion['id']; assertion_by_id[aid] = assertion
        add('assertions', id=aid, scheme=assertion.get('scheme'), class_id=assertion.get('class_id'),
            requirement_id=assertion.get('requirement_id'), fact_id=assertion.get('fact_id'),
            **{k: context.get(k) for k in ('role', 'scope', 'meaning', 'mapping_status', 'evidence_kind')},
            source_review=review.get('source'), taxonomy_review=review.get('taxonomy'), human_review=review.get('human'),
            rationale=assertion.get('rationale'))
        source_links('assertion_sources', assertion.get('source_refs'), assertion_id=aid)
    for mid, contexts in data.get('classification_context_index', {}).get('by_measure', {}).items():
        for aid, context in contexts.items():
            assertion = assertion_by_id[aid]
            role = assertion.get('context', {}).get('role', 'other')
            add('measure_classes', measure_id=mid, assertion_id=aid, role=role,
                **{k: context.get(k) for k in ('origin', 'applicability', 'origin_measure_id', 'meaning', 'scope')},
                conditional=int(bool(context.get('conditional'))), default_visible=int(bool(context.get('default_visible'))))
            for code in context.get('land_use_codes', []):
                add('land_use_codes', measure_id=mid, requirement_id=assertion.get('requirement_id'), fact_id=assertion.get('fact_id'),
                    assertion_id=aid, code=code, role=role, kind='classification',
                    **{k: context.get(k) for k in ('origin', 'applicability', 'meaning', 'scope')})
    for relation in data.get('relations', []):
        add('relations', id=relation['id'], from_measure_id=relation.get('from'), to_measure_id=relation.get('to'),
            **{k: relation.get(k) for k in ('type', 'status', 'scope', 'description', 'edition')})
        source_links('relation_sources', relation.get('source_refs'), relation_id=relation['id'])

    # Remove duplicate relationships (not assertions), then order independently
    # of dict/JSON member ordering. No run date is included in the cache key.
    for name in rows:
        rows[name] = [json.loads(value) for value in sorted({_json(row) for row in rows[name]})]
    dictionary = [{'name': name, 'label': label, 'description': description,
                   'columns': [{'name': column, 'label': COLUMN_LABELS.get(column, column),
                                'description': COLUMN_LABELS.get(column, column)} for column in columns[name]]}
                  for name, label, description, _, _ in SCHEMA]
    ddl = [f'CREATE TABLE "{name}" ({definition}, {constraints})'
           for name, _, _, definition, constraints in SCHEMA]
    indexes = [
        ('measure_context', 'measures', 'region,period_id,program'),
        ('measure_family', 'measures', 'family_id,period_id'),
        ('measure_regions', 'measure_regions', 'region,measure_id'),
        ('facts_semantics', 'facts', 'modality,kind,indexable'),
        ('subjects_action', 'fact_subjects', 'action,material,requirement_id,fact_id'),
        ('subjects_topic', 'fact_subjects', 'topic,object,requirement_id,fact_id'),
        ('measure_fact_lookup', 'measure_facts', 'requirement_id,fact_id,applicability,measure_id'),
        ('exceptions_concept', 'exceptions', 'concept_role,concept_id'),
        ('assertions_class', 'assertions', 'scheme,class_id'),
        ('classes_measure', 'measure_classes', 'assertion_id,applicability,measure_id'),
        ('nc_lookup', 'land_use_codes', 'code,measure_id'),
        ('relations_target', 'relations', 'to_measure_id,type,status'),
        ('relations_source', 'relations', 'from_measure_id,type,status'),
    ]
    ddl += [f'CREATE INDEX "query_{name}" ON "{table}" ({keys})' for name, table, keys in indexes]
    def records(name):
        return [dict(zip(columns[name], row)) for row in rows[name]]
    fact_records = records('facts'); payment_records = records('payments')
    unit_labels = {name: v['label'] for v in filter_vocabulary.get('units', []) for name in [v['id'], *v.get('aliases', [])]}
    dimension_labels = {name: v['label'] for v in filter_vocabulary.get('dimensions', []) for name in [v['id'], *v.get('aliases', [])]}
    use_codes = defaultdict(lambda: {'count': 0, 'regions': set(), 'periods': set()})
    seen_nc_measures = set()
    for row in records('land_use_codes'):
        key = (row['code'], row['measure_id'])
        if key not in seen_nc_measures:
            use_codes[row['code']]['count'] += 1; seen_nc_measures.add(key)
        measure = measures[row['measure_id']]
        use_codes[row['code']]['regions'].update(measure_region_ids(measure))
        use_codes[row['code']]['periods'].add(measure.get('period_id'))
    assertion_records = records('assertions'); relation_records = records('relations')
    facets = {
        'regions': [{'id': r['id'], 'label': r['name']} for r in data.get('regions', []) if any(r['id'] in measure_region_ids(m) for m in measures.values())],
        'periods': [{'id': p['id'], 'label': p['label'], 'start_year': p.get('start_year'), 'end_year': p.get('end_year')} for p in data.get('periods', []) if any(m.get('period_id') == p['id'] for m in measures.values())],
        'programs': _options(m.get('program') for m in measures.values()),
        'concepts': sorted(all_concepts, key=lambda row: (row['role'], row['id'])),
        'modalities': _options((f.get('modality') for f in fact_records), MODALITIES),
        'dimensions': _options((f.get('dimension') for f in fact_records), dimension_labels),
        'units': _options((f.get('unit') for f in fact_records), unit_labels),
        'paymentUnits': _options((p.get('unit') for p in payment_records), unit_labels),
        'paymentBases': _options((p.get('basis') for p in payment_records), {'area': 'Fläche', 'animal': 'Tiere', 'tree': 'Bäume', 'length': 'Länge', 'cost': 'Kostenanteil', 'operation': 'Betrieb', 'volume': 'Volumen'}),
        'paymentKinds': _options((p.get('kind') for p in payment_records), {'base': 'Grundprämie', 'variant': 'Prämienvariante', 'addon': 'Zusatzprämie', 'deduction': 'Abzug', 'cap': 'Höchstbetrag', 'reference': 'Referenzbetrag'}),
        'paymentPeriods': _options((p.get('period') for p in payment_records), {'year': 'Jährlich', 'once': 'Einmalig', 'unspecified': 'Zeitraum nicht festgelegt'}),
        'documents': [{'id': d['id'], 'label': d.get('short_title') or d['title']} for d in data.get('documents', [])],
        'origins': _options(ORIGINS, ORIGINS),
        'roles': _options((a.get('role') for a in assertion_records), CONTEXT_ROLES),
        'meanings': _options((c.get('meaning') for c in records('measure_classes')), MODALITIES),
        'mappingStatuses': _options(['mapped', 'partial', 'unresolved'], {'mapped': 'Begrifflich zugeordnet', 'partial': 'Teilweise zugeordnet', 'unresolved': 'Begriff offen'}),
        'rulePositions': _options(['statement', 'condition', 'consequent', 'body', 'exception', 'alternative', 'negated'], {'statement': 'Eigenständige Aussage', 'condition': 'Bedingung', 'consequent': 'Bedingte Folge', 'body': 'Regelkern', 'exception': 'Ausnahme', 'alternative': 'Alternative', 'negated': 'Negiert'}),
        'classifications': sorted(class_options, key=lambda row: (row['scheme'], row['id'])),
        'landUseCodes': [{'id': code, 'label': code, 'count': values['count'], 'regions': sorted(values['regions']), 'periods': sorted(values['periods'])} for code, values in sorted(use_codes.items())],
        'relationTypes': _options((r.get('type') for r in relation_records), {'successor': 'Nachfolge', 'same_measure': 'Gleiche Maßnahmenfamilie', 'combinable': 'Kombinierbar', 'incompatible': 'Nicht kombinierbar', 'requires': 'Setzt voraus', 'extends': 'Ergänzt'}),
        'relationStatuses': _options((r.get('status') for r in relation_records),
                                     {'documented': 'Belegt', 'inferred': 'Inhaltlich abgeleitet',
                                      'unresolved': 'Offen', 'source': 'In Quelle angegeben'}),
    }
    stats = {'measures': len(rows['measures']), 'requirements': len(rows['requirements']),
             'facts': len(rows['facts']), 'indexableFacts': sum(f['indexable'] for f in fact_records),
             'excludedFacts': sum(not f['indexable'] for f in fact_records), 'concepts': len(rows['concepts']),
             'documents': len(rows['documents']), 'assertions': len(rows['assertions']),
             'tables': len(SCHEMA), 'rows': sum(len(value) for value in rows.values()),
             'coverage': index.get('coverage', {})}
    payload = {'version': VERSION, 'ddl': ddl,
               'tables': [{'name': name, 'columns': columns[name], 'rows': rows[name]} for name, *_ in SCHEMA],
               'dictionary': dictionary, 'stats': stats, 'facets': facets}
    payload['fingerprint'] = hashlib.sha256(_json(payload).encode('utf-8')).hexdigest()
    return payload


def open_projection_database(payload):
    """Use real SQLite for build integrity tests, never publish a second DB."""
    connection = sqlite3.connect(':memory:')
    connection.execute('PRAGMA foreign_keys=ON')
    # Deferral is needed because table order serves reading/discovery rather
    # than strict foreign-key insertion order (all values are still checked).
    connection.execute('BEGIN')
    connection.execute('PRAGMA defer_foreign_keys=ON')
    try:
        for sql in payload['ddl']:
            connection.execute(sql)
        for table in payload['tables']:
            columns = ','.join('"' + c + '"' for c in table['columns'])
            placeholders = ','.join('?' for _ in table['columns'])
            connection.executemany(f'INSERT INTO "{table["name"]}" ({columns}) VALUES ({placeholders})', table['rows'])
        errors = connection.execute('PRAGMA foreign_key_check').fetchall()
        if errors:
            raise ValueError('Relational projection has dangling references: ' + str(errors[:20]))
        connection.commit()
        if connection.execute('PRAGMA quick_check').fetchone()[0] != 'ok':
            raise ValueError('Relational projection failed SQLite integrity check')
        return connection
    except Exception:
        connection.close()
        raise


def write_relational_projection(root, data):
    """Atomically publish payload first and its small cache manifest last."""
    payload = build_relational_projection(data)
    connection = open_projection_database(payload)
    connection.close()
    destination = Path(root) / 'web' / 'data'
    destination.mkdir(parents=True, exist_ok=True)
    manifest = {'version': payload['version'], 'fingerprint': payload['fingerprint'],
                'url': 'query-projection.json', 'stats': payload['stats']}
    for filename, value in [('query-projection.json', payload), ('query-manifest.json', manifest)]:
        path = destination / filename
        temporary = path.with_suffix('.tmp')
        temporary.write_text(_json(value) + '\n', encoding='utf-8')
        os.replace(temporary, path)
    return payload
