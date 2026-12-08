# Embedding-Prüfung, Runde 2

Die zweite Quellenprüfung ergänzt neun qualifizierte Detailbezüge. Bestehende
Assertions einschließlich Runde 1 bleiben unverändert. Der Bestand wächst von
7.190 auf 7.199. Es handelt sich um LLM-Urteile, nicht um menschliche Freigaben.

## Änderungen

Die folgende Tabelle nennt die neuen Assertions ohne das gemeinsame ID-Präfix
`cla-embedding-`. Genaue Quellenstellen und Geltungsgrenzen stehen jeweils im
kanonischen Datensatz und in der verlinkten Entscheidungsübersicht.

| ID-Suffix | Kontext | Klasse | Bedeutung |
| --- | --- | --- | --- |
| `68397ea2e8cc0ae5` | NI NAU/BAU 2010 | JRC Y1X | Erstaufforstung als Ausnahme zur Dauergrünlanderhaltung |
| `af1d2cb7222b9b9a` | derselbe Ausnahmefakt | CAPRI REGIO AGRI | Landwirtschaftliche Ausgangsfläche vor möglicher Aufforstung |
| `270f576fb515939f` | SH Grünlandlebensräume | JRC S1X | Vorbereitende Bodenbearbeitung zur Neuansaat im ersten Vertragsjahr |
| `38465222179204e5` | SN AL1 | CAPRI REGIO FERT | Düngemittel als verbotener Input |
| `0f42b110b7eba416` | NI BV2 | CAPRI REGIO SUBS | Förderung als Gegenstand einer bedingten Sanktionsfolge |
| `45b053a5b1f7f36b` | SH Halligprogramm | CAPRI REGIO AGRI | Landwirtschaftliche Flächen im Dauergrünland-Baustein |
| `beaa130836b8a00a` | BB FP3110 | CAPRI REGIO AGRI | Dauergrünland als Gegenstand des Bearbeitungsverbots |
| `f671b91c6b92e89a` | RP Saum-/Bandstrukturen | CAPRI REGIO AGRI | Ackerbezogene Bedingung der Kleinbetriebsregel |
| `b3aa91c0e264e6b4` | dieselbe Kleinbetriebsregel | CAPRI LandUseAgg CROP | Ausschließlich Ackeranteil der gebundenen Flächenschwelle |

Diese Bezüge erzeugen keine neuen prägenden Standardlabels. Verbot, Ausnahme,
Bedingung und erlaubte Handlung bleiben getrennt. Es werden keine tatsächlichen
Inputmengen, Zahlungen oder statistischen Flächensummen behauptet.

## Prüfumfang und offene Punkte

200 Kandidatenpaare zu 40 Fakten, je 100 JRC/CAPRI, gezielt über 14 Regionen
und unterschiedliche Modalitäten verteilt: zehn `supported`, 189 `rejected`,
ein `unclear`. Das ist keine repräsentative Qualitätsmessung der Embeddings.

Ein belegter O1X-Detailbezug zur begrenzten Öko-Ernteausnahme wurde wegen bereits
vorhandener spezifischerer Klassen bewusst nicht zusätzlich kanonisiert.
Der AN-8/SETA-Fall bleibt fachlich unklar.

Die Entscheidungen wurden vor dem Patch importiert. Durch zusätzliche
Quellenanker erweiterte sich anschließend der erzeugte Kontext von 15 Paaren
aus den Faktgruppen 21, 24 und 31. Ihre Entscheidungen bleiben gespeichert,
gelten aber als `stale` und bedürfen erneuter fachlicher Bestätigung. Keine
Fingerabdrücke wurden automatisch angepasst. Diese Nachprüfung ist in Runde 3
beauftragt, zum Zeitpunkt dieses Commits aber noch nicht abgeschlossen.

Queue nach Integration: 177 `rejected`, sechs `recorded`, ein
`supported_missing`, 15 `stale`, ein `unclear`. Drei der neun neuen Zuordnungen
gehören zu den erneut prüfbedürftigen Kontexten.

Die [Entscheidungsübersicht](audits/embedding-review-round2-decisions-2026-12-07.json)
enthält alle 200 Urteile samt IDs, Begründungen und Belegen. Sie ersetzt nicht
das vollständige lokale JSONL-Austauschpaket oder die SQLite-Queue.

## Lokale Verifikation

- Alle 200 geschützten Eingabekontexte und Fingerabdrücke unverändert geprüft.
- Exakt neun Ergänzungen; alle vorherigen Assertions und übrigen Indexfelder
  byteinhaltlich bzw. strukturell unverändert geprüft.
- Fachvalidator vor dem Patch, gegen die Vorschau und nach Integration ohne Fehler.
- Nach Integration: `test_complete_index_validates` und
  `test_every_scheme_uses_one_canonical_statement_context` erfolgreich.
- Dateiprüfsumme entspricht der Rückgabe; `git diff --check` ohne Befund.
- Dies ist eine lokale Integrationsprüfung; keine erneute vollständige
  Originalquellenprüfung aller 200 Urteile und kein vollständiger Build.

## Herkunft

Eingangspaket SHA-256:
`f7863efae9cb3bec4ee9aadf25c09e321a92cec1d7e94958fdf4f3bca2fa059c`.
Assertionsdatei vorher:
`0fdbea407a2a623abdfb27375dbab1b2e85f3c7084238165ff00b86582e26f71`;
nachher:
`1224cf6cc90aef0f3bf7ab383567f4546ef6597aa3b733baad43d1721d384c0e`.
