# Embedding-Prüfung, Runde 3

Runde 3 bestätigt die 15 durch Runde 2 veralteten Entscheidungen und ergänzt
17 qualifizierte Detailzuordnungen aus einer neuen Serie. Die 7.199 vorhandenen
Assertions bleiben unverändert; der Bestand wächst auf 7.216. Die fachliche
Prüfung stammt von einem LLM, nicht von einem menschlichen Prüfer.

## Ergebnis

| Teil | Paare | Belegt | Abgelehnt | Unklar | Neue Assertions |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nachprüfung der veralteten Kontexte | 15 | 3 | 12 | 0 | 0 |
| Zwei offene Folgefälle | 2 | 1 | 0 | 1 | 0 |
| Neue Serie: 40 Fakten, je fünf Kandidaten | 200 | 17 | 182 | 1 | 17 |
| Gesamt | 217 | 21 | 194 | 2 | 17 |

Die neue Serie ist über 14 Regionen und verschiedene Modalitäten verteilt,
jedoch keine repräsentative Stichprobe zur Qualität der Embeddings. Die drei
belegten Nachprüfungen bestätigen bereits vorhandene Assertions aus Runde 2.
Der belegte O1X-Ausnahmebezug bleibt wegen spezifischerer vorhandener Klassen
bewusst ohne zusätzliche Assertion. AN8/SETA und ein neuer E8-Fall bleiben unklar.

## Änderungen

Die Assertion-IDs beginnen mit `cla-embedding-`; in der Tabelle steht der Suffix.
Quellenstellen, Rollen und Geltungsgrenzen stehen in jeder Assertion und in der
[Entscheidungsübersicht](audits/embedding-review-round3-decisions-2026-12-08.json).

| ID-Suffix | Kontext | Klasse |
| --- | --- | --- |
| `28acf7955f24a3d1` | NW Buntbrachen, Wiederherstellung von Umfang und Lage | CAPRI REGIO AGRI |
| `d4596f89ad06c45f` | BB B1a, Obstflächen als Bedingung | CAPRI REGIO AGRI |
| `c1d3732a36eb6ac5` | NI AN1, lagegenaue Bindung der Förderfläche | CAPRI REGIO AGRI |
| `e9ce624aa649d199` | SH Entwicklungsvariante, Bearbeitungsverbot nach Ansaat | CAPRI REGIO AGRI |
| `41b627b0d544dc8c` | SN AL10, erlaubter Flächenwechsel | CAPRI REGIO AGRI |
| `1e0be53b7b8cbf45` | ST Feldvogelschutz, Pflegeausnahme | CAPRI REGIO AGRI |
| `4a3be0dc46c7a553` | BW B4, Definition chemischer Mittel | CAPRI REGIO FERT |
| `c351f0bf16d42078` | HE AGZ, genehmigte Aufforstung als Ausnahme | JRC Y1X |
| `5a914a3e4ebb2e26` | derselbe Aufforstungsausnahmefakt, Ausgangsfläche | CAPRI REGIO AGRI |
| `a14e13817037db72` | RP, Rinderkategorien als Mischbetriebsbedingung | CAPRI SupplyActivity DCOW |
| `29d8e1cd90da1c80` | dieselbe Mischbetriebsbedingung | CAPRI SupplyActivity SCOW |
| `f0a8eb70053f12d2` | SH Halligprogramm, Entwässerungsverbot | CAPRI REGIO AGRI |
| `ac1a1df353f784c0` | SL Ökolandbau, erlaubter Kulturgruppenwechsel | CAPRI LandUse NUPC |
| `f180e07319fe4a1e` | derselbe Kulturgruppenwechsel | CAPRI SupplyActivity NURS |
| `2e8b005c587b0d7f` | TH M, Streuobst-Ausnahme | CAPRI REGIO AGRI |
| `60bebe5dd74a57eb` | BW E8, Befahrungsverbot | CAPRI REGIO AGRI |
| `0366b3c4e5f8558c` | SH Umwandlung, Weidezeitausnahme | CAPRI REGIO AGRI |

Die Ergänzungen sind qualifizierte Detailreferenzen, keine neuen prägenden
Standardlabels. Insbesondere macht eine Objektkategorie aus einem Verbot keine
tatsächliche Handlung. Quellen-, Varianten-, Zeit- und Ausnahmegrenzen bleiben
erhalten. Keine vorhandene Assertion wurde geändert oder entfernt.

## Integration und offene Nachprüfung

Alle 217 Entscheidungen wurden vor dem Patch mit dem bestehenden Importverfahren
in die ursprüngliche lokale Queue übernommen; vorherige Entscheidungen bleiben
als Historie erhalten. Geschützte Eingabefelder und Fingerabdrücke sind identisch.

Nach dem Patch erweitern zusätzliche vorhandene Quellenanker erneut die Kontexte
von 25 Paaren der neuen Faktgruppen 1, 8, 19, 24 und 27. Diese Urteile bleiben
gespeichert, aber `stale`; keine automatische Wiederbestätigung. Sechs der 17
neuen Assertions gehören zu diesen erneut prüfbedürftigen Kontexten.

Live-Zustände der 217 Paare nach Integration: 175 `rejected`, 14 `recorded`,
ein `supported_missing`, zwei `unclear`, 25 `stale`. Ein neues lokales
`recheck-25.jsonl` enthält die aktuellen Kontexte mit leeren Urteilsfeldern.
Die im Runde-2-Bericht genannten 15 Nachprüfungen sind mit dieser Runde erledigt.

## Lokale Verifikation

- Rückgabe-ZIP und sämtliche mitgelieferten SHA256SUMS geprüft.
- Alle 217 geschützten Eingabekontexte und deren Fingerabdrücke geprüft.
- Dateiprüfsummen, Patchanwendbarkeit und exakt 17 Ergänzungen geprüft;
  vorhandene Assertions und übrige Indexfelder bleiben strukturell identisch.
- Fachvalidator vor dem Patch und gegen die Patchvorschau ohne Fehler.
- Nach Integration: `test_complete_index_validates` und
  `test_every_scheme_uses_one_canonical_statement_context` erfolgreich.
- Live-Queue gegen sämtliche importierten Entscheidungen geprüft; 25 veraltete
  Kontexte separat exportiert. Keine Änderung der Entscheidungen beim Export.
- Lokale Integrationsprüfung, keine erneute vollständige Originalquellenprüfung
  aller 217 Urteile und kein vollständiger Build. Der externe Bericht nennt
  weiterhin bestehende Schema-, Reviewabdeckungs- und Export-Assetfehler.

## Herkunft

Eingangspaket SHA-256:
`d2fa780a39954a279c6bf593c6903fed6f822e3039d12138aa5a661411112f22`.
Assertionsdatei vorher:
`1224cf6cc90aef0f3bf7ab383567f4546ef6597aa3b733baad43d1721d384c0e`;
nachher:
`5d68f3c53693d7a1214585e1cc9206cc08321cc20ed85c184c4c16a1b984f718`.
Die Entscheidungsübersicht enthält Gründe, Belege und Kontextfingerabdrücke;
sie ersetzt nicht die vollständigen lokalen Austauschpakete und die SQLite-Queue.
