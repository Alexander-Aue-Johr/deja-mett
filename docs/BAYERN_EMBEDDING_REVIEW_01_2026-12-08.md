# Bayern: erster Zwischenstand der vollständigen Arbeitsqueue

23 von 3.309 Arbeitsgruppen sind vollständig geprüft. Der Zwischenstand umfasst
918 neue Paarprüfungen: 38 `supported`, 871 `rejected`, neun `unclear`.
Vier neue qualifizierte Detailzuordnungen sind integriert; 34 weitere belegte
Bezüge wurden aus den dokumentierten Gründen nicht zusätzlich kanonisiert.
Die vorherigen 7.216 Assertions bleiben unverändert, der Bestand wächst auf 7.220.
Die Urteile stammen von einem LLM; keine menschliche Freigabe wird behauptet.

## Vier Ergänzungen

| Assertion | Fakt / Maßnahme | Begrenzter Bezug und Originalstelle |
| --- | --- | --- |
| `cla-bayern-20261208-ce6a2b1ada408970` | A22/A23, Ausnahmegenehmigung als Ausschlusskriterium | CAPRI database_item MANN: Stickstoff aus tierischen Wirtschaftsdüngern; keine tatsächliche Menge und keine neue Düngepflicht. `doc-02`, physische S. 6, C 2.2. |
| `cla-bayern-20261208-27156f196bc3d6bc` | Z12, chemische Pflanzenschutzmittel | CAPRI database_item PLAP: verbotener chemischer Input, kein Verbot aller Pflanzenschutzverfahren. `doc-02`, physische S. 11, rechts oben, Z12. |
| `cla-byq-5dade79e3ba3ecb2` | G29, NC-583-Ausnahme von der Mindestpflege | JRC G21: ausschließlich Entfall der Mahd-/Abfuhr-Alternative; weder Mahdpflicht noch Mahdverbot. `doc-01`, physische S. 78, G29-Hinweise. |
| `cla-bayern-20261208-a1bb36855962b7fe` | P11, bedingte Schwefeldüngung | CAPRI REGIO FERT: erlaubter mineralischer Ergänzungsdünger bei den ausdrücklich genannten Kulturen, nachgewiesenem Bedarf und Öko-Zulassung des Mittels. `doc-01`, physische S. 75, P11-Hinweise. |

Die Assertions bewahren historische Fassung, Modalität, Bedingungen und direkte
Maßnahmenzugehörigkeit. Insbesondere wird weder tatsächlicher Düngemitteleinsatz
noch eine allgemeine Düngeerlaubnis oder Bewirtschaftungspflicht behauptet.
Die Klasse selbst und der jeweilige qualifizierte Bezug bleiben getrennt.

## Lokale Abnahme und Verifikation

- Rückgabe-ZIP und sämtliche mitgelieferten SHA256SUMS geprüft.
- Fortschritt gegen den ursprünglichen Arbeitsvorrat geprüft: exakt die ersten
  23 Gruppen, keine Teilgruppen. 920 gespeicherte Paare sind vollständig in den
  Coverage-Dateien berücksichtigt; 918 davon wurden neu geprüft. Zwei zuvor
  erfasste Paare werden nicht als neue Prüfung gezählt.
- Alle 918 geschützten Eingangsobjekte unverändert; echte Originalqueue hat den
  Import samt aktuellen Kontextfingerabdrücken und Vorentscheidungstokens akzeptiert.
- Alle vier Ergänzungen an den lokalen Original-PDF-Stellen gegengelesen; CAPRI-
  Originaltabellen und JRC G21 auf physischer S. 46 des Methodik-PDFs abgegrenzt.
- Nach Rückgabe zwölf Ablehnungen aus zwölf verschiedenen Gruppen deterministisch
  über SHA-256 von `local-audit-bayern-1` plus Paar-ID ausgewählt und fachlich
  mit Originalstellen und Klassengrenzen verglichen. Kein Widerspruch festgestellt.
  Das ist eine begrenzte Stichprobe, keine Vollprüfung sämtlicher Ablehnungen und
  kein Nachweis einer allgemeinen Trefferquote oder Manipulationsfreiheit.
- Patchvorschau enthält exakt vier Ergänzungen; bestehende Assertions und übrige
  Indexfelder strukturell identisch. Vorher-/Nachher-Dateihashes stimmen.
- Fachvalidator vor dem Patch und gegen die Vorschau ohne Fehler. Nach Integration
  `test_complete_index_validates` und
  `test_every_scheme_uses_one_canonical_statement_context` erfolgreich.
- Kein vollständiger grüner Build behauptet; bestehende Schema-, Abdeckungs- und
  Export-Assetfehler des externen Berichts wurden nicht durch Statusänderungen kaschiert.

Entscheidungen wurden zuerst importiert, danach wurde der Patch angewendet.
Die lokale Queue bleibt außerhalb von Git. Die maschinenlesbare
[Entscheidungsübersicht](audits/bayern-embedding-review-01-decisions-2026-12-08.json)
bewahrt IDs, Begründungen, Quellenbelege, Kontextbindung und die Stichproben-IDs;
sie ersetzt das vollständige lokale Austauschpaket nicht.

## Fortsetzung

3.286 Gruppen bleiben unbearbeitet. Nächste Gruppe ist Arbeitslistenposition 24:
`req-111eb903ca727ddc/fact-b822d7780d348ee4`.
Die [Fortschrittsdatei](audits/bayern-embedding-review-01-progress-2026-12-08.json)
enthält die expliziten abgeschlossenen Queries. Die Restmenge wird durch
Mengendifferenz zum Arbeitsvorrat bestimmt, nicht durch einen unkontrollierten Offset.

Die lokale Nachkontrolle bestätigt: Der Patch ändert keine Fingerabdrücke der
bearbeiteten 918 Paare. Live-Zustände: 871 `rejected`, neun `unclear`, 34
`supported_missing`, vier `recorded`; kein neuer `stale`-Fall in dieser Serie.
Unbearbeitete Arbeitsgruppen wurden nicht vollständig auf Kontextänderungen
untersucht. Für eine Fortsetzung ist ein aktueller regionaler Snapshot mit frischen
Exporten erforderlich; bestehende Fingerabdrücke nicht künstlich anpassen.

## Herkunft

Arbeitsvorrat-ZIP SHA-256:
`5d2989693c0806c00783f06bde016e1e491c83b78ed3cfad5318e658917a8364`.
Manifest im ZIP SHA-256:
`d20a4eb9263e43101bf896561e10ed47389cb4ead8d7cfc022961b1d42104ab1`.
Der lokale unkomprimierte Manifesttext hat Windows-Zeilenenden; verbindlich ist
der tatsächlich übergebene ZIP-Inhalt mit seinen eigenen Dateiprüfsummen.
Assertionsdatei vorher:
`5d68f3c53693d7a1214585e1cc9206cc08321cc20ed85c184c4c16a1b984f718`;
nachher:
`5b705260c13ca14ad53933f10f21f47f0d3511fcacc2bc36074323f5266aa9dd`.
