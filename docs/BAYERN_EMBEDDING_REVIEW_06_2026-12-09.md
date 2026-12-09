# Bayern: großer Auftrag 06, geprüfter Teilstand

921 neue Paarentscheidungen aus den ersten 26 der 325 zugewiesenen Auswahlen
wurden importiert: 32 `supported`, 882 `rejected`, sieben `unclear`.
Keines dieser Paare hatte zuvor eine Entscheidung. Zwölf neue qualifizierte
Assertions sind integriert; der Bestand wächst von 7.224 auf 7.236.
Keine bestehende Assertion wurde geändert oder entfernt. Alle fachlichen Urteile
sind LLM-Prüfungen ohne menschliche Freigabe.

## Neue Zuordnungen

| Gegenstand | Klassen | Neue Assertions |
| --- | --- | ---: |
| G11-Ackerfläche als Berechnungsbasis, ohne abgezogene Landschaftselemente | CAPRI LandUseAgg ARAB | 1 |
| Lockfutter/Mineralien als Ausnahme vom Zufütterungsverbot G31/D31 | JRC A1X | 1 |
| O10-Förderausschluss bestimmter FFH-Acker-/Dauerkulturflächen | CAPRI LandUseAgg CROP, JRC O1X | 2 |
| Bedingter Förderausschluss bei Doppelzahlung | CAPRI REGIO SUBS | 1 |
| A37: erlaubte Einzelpflanzenbehandlung als Ausnahme | JRC P23 | 1 |
| Almen/Alpen: flächiges Chemie-PSM-Verbot mit Einzelpflanzen-Ausnahme | JRC P23, CAPRI database_item PLAP | 2 |
| Historische ZE1–ZE4-Fördersätze | CAPRI database_item PRMR | 1 |
| Nichtauszahlung der N11/N12-Düngeverzichtszuschläge im H11-Brachejahr | JRC F1X | 1 |
| Förderfähiges B40-Grünland; baumbestandene Unterform nur bedingt | CAPRI LandUseAgg GRAS, LandUse GRATC | 2 |

Neun Ergänzungen stammen aus exportierten Embedding-Kandidaten, drei aus der
zusätzlichen Quellenprüfung innerhalb bearbeiteter Gruppen. Diese drei werden
nicht als Retrieval-Erfolg gezählt. Alle Ziele sind bayerisch. Ausnahmen,
Förderausschlüsse, Zahlungsgegenstände und Flächenalternativen bleiben eng
qualifiziert; daraus werden keine zusätzlichen unbedingten Praxispflichten.

## Tatsächlicher Umfang und offene Arbeit

837 Prüfungen lagen über den Scoregrenzen, 64 waren niedrigere Embedding-Treffer,
20 lexikalische Auditfälle. Die 84 Auditfälle entsprechen 9,12 Prozent;
der verfügbare neue Stichprobenvorrat wurde nicht durch alte Prüfungen aufgefüllt.
Alle 32 belegten Kandidaten lagen im priorisierten Embedding-Weg.

26 Prioritätsauswahlen sind abgeschlossen, davon 16 Originalgruppen vollständig.
Kumulativ sind es 74 historische Vollgruppen und 38 Prioritätsabschlüsse.
Der große Auftrag wurde nicht vollständig abgearbeitet: 299 zugewiesene Auswahlen
mit 12.101 noch nicht geprüften Paaren wurden nicht begonnen. Zusätzlich bleiben
182 neue Deferred-Paare in den berührten Gruppen offen.
Die Eingangsmenge zerfällt exakt in 13.207 = 921 beurteilt + 12.283 offen + drei
exakte, bereits im Katalog erfasste Paare, die der Helfer nicht erneut exportiert.
Diese drei besaßen keine frühere Queueentscheidung; Katalogbestand und
Queue-Prüfhistorie sind unterschiedliche Angaben.

Die alten 57 Restpaare bleiben unberührt; zusammen mit den neuen 182 sind
239 Deferred-Paare ungeprüft. Die vier H/F-Nachbefunde aus Bayern05 bleiben separat
offen. Insgesamt verbleiben 3.222 neue Prioritätsauswahlen: 299 aus diesem Auftrag
und 2.923 aus den übrigen neun Planteilen. Nächste neue Query:
`req-04252f96b54d58bc/fact-424db22b97f419bc` (zugewiesene Order 27).
Der Versuch lieferte mehr Arbeit als die vorherige Runde, aber keine Grundlage,
die vollständige Erledigung des Vorrats durch zehn Antworten zu versprechen.

## Lokale Abnahme und Integration

- ZIP-Pfade, CRC und alle mitgelieferten SHA256SUMS geprüft; Manifestbindung an
  das ursprüngliche Anfrage-ZIP bestätigt.
- Alle 921 Eingangsobjekte mit dem ursprünglichen Helfer frisch gegen die echte
  Queue reproduziert; sämtliche geschützten Felder identisch. Für jedes Paar
  wurde das Fehlen jeglicher vorheriger Entscheidung geprüft.
- Auswahl der ersten 26 Queries und die neue Deferred-Menge von 182 Paaren
  reproduziert; historische Vollgruppen und alte Restmengen abgeglichen.
- Alle zwölf Ergänzungen gegen Original-PDF-Anker und Kontext gelesen.
  Insbesondere bestätigt die Original-FNN-Liste 2015, Seite 12, NC451 einschließlich
  Streuobstwiesen. JRC-Originaldefinitionen und CAPRI-Namensräume abgeglichen.
- 52 Ablehnungen erst nach Rückgabe deterministisch ausgewählt: zwei je Query,
  sortiert nach SHA-256 von `bayern06-local-sample` plus Paar-ID. Originalstellen
  und Begründungen gegengelesen; kein Widerspruch festgestellt. Keine Vollprüfung
  aller 882 Ablehnungen.
- Baseline und Patchvorschau bestehen den Assertion-Validator. Vorhandene 7.224
  Assertions sind strukturell unverändert. Erst 921 Entscheidungen atomar
  importiert, danach den Patch angewandt.
- Die beiden bestehenden Tests `test_complete_index_validates` und
  `test_every_scheme_uses_one_canonical_statement_context` bestehen lokal.
  Kein vollständiger Projekt-Testlauf und keine behauptete Behebung der extern
  dokumentierten Baselinefehler.

Der neue Datei-Hash ist
`b9157e998c367c890663b4333ed4f6c93a46c5af40043f5ac3e7ee4416d09849`.

## Durch den Patch veraltete Entscheidungen

179 der 921 neuen Entscheidungen haben nach der Ergänzung von Quellenkontext
einen veralteten Fingerprint. Die Menge wurde lokal nach der Integration geprüft
und stimmt exakt mit den entsprechend markierten Paaren des externen Berichts
überein. Sie wurde nicht automatisch bestätigt oder erneut fachlich beurteilt.
Frischer Nachprüfexport: `var/sce-bayern-review-06-result-2026-12-09/local-recheck-179.jsonl`.
Diese Fälle besitzen jetzt eine Prüfhistorie und gehören nicht in künftige Aufträge,
die ausschließlich nie geprüfte Kandidaten verlangen.

Die übrigen neuen Entscheidungen stehen aktuell auf 715 `rejected`, sechs
`recorded`, 16 `supported_missing` und fünf `unclear`. Die Zustände sind technische
Queuezustände, keine menschliche Freigabe. Historische Vollprüfung ist von der
aktuellen Kontextgültigkeit getrennt zu lesen.

Versionierte Belege: [Entscheidungen](audits/bayern-embedding-review-06-decisions-2026-12-09.json),
[Fortschritt und Nachprüf-IDs](audits/bayern-embedding-review-06-progress-2026-12-09.json),
[zwölf Ergänzungen](audits/bayern-embedding-review-06-additions-2026-12-09.json).
Die vollständige externe Rückgabe und die lokalen Prüfartefakte liegen unter
`var/sce-bayern-review-06-result-2026-12-09/`.
