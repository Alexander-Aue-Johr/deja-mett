# Bayern: großer Fortsetzungsauftrag 07

1.505 neue Paarentscheidungen aus den ersten 42 von 325 zugewiesenen Auswahlen
wurden atomar importiert: 43 `supported`, 1.457 `rejected`, fünf `unclear`.
Keines dieser Paare hatte zuvor ein Entscheidungsereignis. Der additive Patch
ergänzt 13 qualifizierte Assertions; der Bestand wächst von 7.236 auf 7.249.
Keine bestehende Assertion wurde geändert oder entfernt. Die Urteile sind
LLM-Prüfungen ohne menschliche Freigabe.

## Ergänzungen und Quellen

| Gegenstand | Klassen | Anzahl |
| --- | --- | ---: |
| Q08-Mähtechnikverbot, nur bedingter temporärer G20-Ackergrünlandzweig | CAPRI LandUseAgg ARAC | 1 |
| Z12-Düngungsverzicht mit Festmistausnahme | JRC F1X, CAPRI REGIO FERT | 2 |
| H29: genehmigte Einzelpflanzenbekämpfung als Ausnahme | JRC P23 | 1 |
| H28: erlaubte Kombination mit H27-Düngeverzicht | JRC F1X | 1 |
| H11: historischer Fördersatz 420 Euro je Hektar | CAPRI database_item PRMR | 1 |
| Rückforderung bei nicht kombinierbarer Ökoregelung | CAPRI REGIO SUBS | 1 |
| D32/G32: Düngeverzicht mit Ausnahme almeigenen Festmists | JRC F1X, CAPRI REGIO FERT | 2 |
| A36: Acker-Ausgangsfläche, nur vollständige Produktionseinstellung als SETA-Alternative | CAPRI LandUseAgg ARAC, supply_activity SETA | 2 |
| Z12: chemischer Pflanzenschutzverzicht und geregelter Inputgegenstand | JRC P21X, CAPRI database_item PLAP | 2 |

Originalstellen: doc-01 physische Seiten 76–77, 80 und 82; doc-02 Seiten 9
und 11; doc-04 Seiten 35, 37 und 38. Alle 13 Ergänzungen wurden an den Original-
PDF-Ankern gegengelesen. Fördergegenstände, Stoffbezüge und bedingte Alternativen
werden nicht zu unbedingten Bewirtschaftungspflichten oder tatsächlichen
Verbrauchs-/Zahlungsmengen aufgewertet. CAPRI-Namensräume bleiben getrennt.
Die CAPRI-Originaltabelle unterscheidet insbesondere REGIO FERT, SETA und ARAC.

Zehn Ergänzungen stammen aus exportierten priorisierten Kandidaten, drei aus
zusätzlichen Quellenfunden innerhalb bearbeiteter Queries. Diese drei zählen
nicht als weitere Retrievalerfolge. Der eine belegte Niedrigscorefall führte
zu keiner zusätzlichen Assertion.

## Auswahl und Fortschritt

| Auswahlweg | Paare | Belegt | Abgelehnt | Unklar |
| --- | ---: | ---: | ---: | ---: |
| Scorepriorität | 1.387 | 42 | 1.340 | 5 |
| Niedrigscore-Audit | 118 | 1 | 117 | 0 |

Der Auditanteil beträgt 7,84 Prozent. Alte Restpaare wurden nicht zur
Quotenerfüllung erneut verwendet; diese Stichprobe ist nicht repräsentativ.
Alle bearbeiteten Themen sind normal priorisiert.

42 Prioritätsauswahlen sind abgeschlossen, davon 27 Originalgruppen vollständig.
Kumulativ sind es 101 historische Vollgruppen und 80 Prioritätsabschlüsse.
283 zugewiesene Auswahlen bleiben unbegonnen. 170 neue Deferred-Paare und die
239 unberührten alten Restpaare bleiben ungeprüft, insgesamt 409.
3.180 neue Prioritätsauswahlen sind im gesamten Plan offen: 283 aus diesem
Auftrag und 2.897 außerhalb. Nächste Query:
`req-4803aca4b96ab0bb/fact-8a43e52d30081dd6`.
Die 11.636 gespeicherten zugewiesenen Paare ohne neues Urteil umfassen auch
Bestands-/Verfügbarkeitsfälle; sie sind keine ungeprüft bestätigte Anzahl erneut
prüfbedürftiger Paare. Die ursprüngliche Zehnerplanung bleibt historisch erhalten.

## Lokale Abnahme und Integration

- Rückgabe-ZIP auf Pfade, CRC und alle SHA256SUMS geprüft. Eingangsmanifest
  gegen das ursprüngliche Anfrage-ZIP gebunden.
- Alle 1.505 geschützten Eingangsobjekte mit dem ursprünglichen Helfer frisch
  gegen die echte lokale Queue reproduziert. Je Paar keine frühere Entscheidung;
  nur die zugelassenen Reviewfelder verändert.
- Die ersten 42 Queries, 170 neue Deferred-IDs und kumulativen Rest-/Vollmengen
  abgeglichen. Die gesamten 409 Deferred-Paare besitzen weiterhin keine Entscheidung.
- 42 Ablehnungen nach Rückgabe deterministisch ausgewählt: je eine pro Query,
  sortiert nach SHA-256 von `bayern07-local-sample` plus Paar-ID. Originalstellen
  und individuelle Gründe gegengelesen; kein Widerspruch festgestellt. Keine
  Vollprüfung aller 1.457 Ablehnungen.
- Assertion-Validator für Baseline und Vorschau erfolgreich. Alle 7.236
  Bestandsassertions strukturell identisch. Erst Entscheidungen importiert,
  danach Patch angewandt.
- Lokal bestehen `test_complete_index_validates` und
  `test_every_scheme_uses_one_canonical_statement_context`. Kein vollständiger
  Projekt-Testlauf; externe Baselinefehler werden nicht als behoben dargestellt.

Der neue Datei-Hash ist
`b58f0a6379e5d57ab1746a35d620f4ac3e5cf60fb6f0073c2c133a70deead06d`.

## Kontextänderungen und getrennte Nachprüfung

Nach dem Patch sind genau 40 der neuen Entscheidungen technisch `stale`.
Die lokal ermittelte Paarmenge stimmt mit dem externen Wirkungsbericht überein.
Es erfolgte keine automatische Wiederbestätigung. Frischer Nachprüfexport:
`var/sce-bayern-review-07-result-2026-12-09/local-recheck-40.jsonl`.
Die übrigen neuen Zustände sind 1.419 `rejected`, neun `recorded`,
32 `supported_missing` und fünf `unclear`.

Die 179 schon zuvor veralteten Entscheidungen und vier H/F-Nachbefunde bleiben
separat offen; sie wurden hier nicht erneut beurteilt. Die IDs der früheren
Nachprüfmenge sind im Fortschritt bewahrt. Sowohl die früheren 179 als auch
die neuen 40 haben eine Prüfhistorie und gehören nicht in Folgeaufträge für
ausschließlich erstmals zu prüfende Kandidaten. Historische Vollprüfung und
aktuelle Fingerprintgültigkeit sind unterschiedliche Angaben.

Versionierte Belege: [Entscheidungen](audits/bayern-embedding-review-07-decisions-2026-12-09.json),
[Fortschritt](audits/bayern-embedding-review-07-progress-2026-12-09.json),
[Ergänzungen](audits/bayern-embedding-review-07-additions-2026-12-09.json).
Vollständige Rückgabe und lokale Prüfartefakte:
`var/sce-bayern-review-07-result-2026-12-09/`.
