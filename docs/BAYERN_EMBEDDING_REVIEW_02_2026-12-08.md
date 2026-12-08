# Bayern: zweiter Zwischenstand der vollständigen Arbeitsqueue

26 weitere vollständige Gruppen wurden geprüft: 1.040 neue Paarentscheidungen,
davon 33 `supported`, 998 `rejected`, neun `unclear`. Eine neue qualifizierte
Assertion ist integriert; 32 weitere belegte Bezüge wurden begründet nicht
zusätzlich kanonisiert. Keine bisherige Assertion wurde geändert oder entfernt.
Der Bestand wächst von 7.220 auf 7.221. Prüfursprung ist ausschließlich LLM,
keine menschliche Freigabe.

## Änderung

`cla-byq02-b50f4bf0d00db3ef` ordnet den Fakt
`fact-37f49d6d4cfdd5c9` der Klasse `jrc:Z16` zu. Nur für
`by-2007-g28-2012`: Bei einem jährlichen Bewirtschaftungsgang gilt auf der
brachgelegten Wiese in Biberlebensräumen Bewirtschaftungsruhe vom 15.03. bis
einschließlich 01.08. Der Bezug beschreibt eine bedingte allgemeine zeitliche
Arbeitsbeschränkung zum Wildtierschutz. Er verlangt weder einen jährlichen Gang
noch Mahd und überträgt keine Regeln benachbarter Maßnahmen.

Originalquelle: `sources/pdf/doc-02.pdf`, physische Seite 12, Abschnitt 2.2
„Brachlegung in Biberlebensräumen – G28“, Merkblatt 20.12.2011.
Originaldefinition: `doc-supp-csp-methodology`, physische Seiten 52–53, Z16:
allgemeine saisonale Arbeitsbeschränkung; spezifische Mahd-/Weide-/Dünge- und
Bearbeitungsregeln sind getrennt zu behandeln. Die allgemeine Ruhe dieses
Fakts ist daher nur mit ihrem engen bedingten Kontext ergänzt. Kein neues
prägendes Standardlabel und keine behauptete heutige Fördermöglichkeit.

## Lokale Abnahme

- ZIP und sämtliche mitgelieferten SHA256SUMS geprüft; Bindung an das tatsächliche
  Eingangsmanifest im Folgepaket bestätigt.
- Fortschritt gegen die ersten 26 Gruppen der Restliste geprüft. Keine Überschneidung
  mit den 23 Gruppen des ersten Zwischenstands. Alle 1.040 gespeicherten Paare sind
  vollständig durch Original-Prüfpakete und Coverage-Dateien berücksichtigt.
- Alle geschützten Eingabefelder unverändert; tatsächlicher Import gegen die
  Originalqueue hat Kontextfingerabdrücke und Vorentscheidungstokens akzeptiert.
- Die eine Ergänzung an Original-PDF und JRC-Originaldefinition gegengelesen.
- Nach Rückgabe zwölf Ablehnungen aus zwölf verschiedenen Gruppen deterministisch
  über SHA-256 von `local-audit-bayern-2` plus Paar-ID ausgewählt und mit den
  Originalstellen/Klassengrenzen verglichen. Kein Widerspruch festgestellt;
  begrenzte Stichprobe, keine Vollprüfung aller Ablehnungen oder allgemeine
  Qualitätsschätzung.
- Patchvorschau enthält exakt eine Ergänzung. Bestehende Assertions und übrige
  Indexfelder strukturell identisch; Vorher-/Nachher-Dateihashes stimmen.
- Fachvalidator vor dem Patch und gegen die Vorschau ohne Fehler. Nach Integration
  `test_complete_index_validates` und
  `test_every_scheme_uses_one_canonical_statement_context` erfolgreich.
- Kein vollständiger grüner Build behauptet; bestehende Schema-, Reviewabdeckungs-
  und Export-Assetfehler wurden nicht durch Änderungen kaschiert.

Alle 1.040 Entscheidungen wurden zuerst importiert, danach wurde der Patch
angewendet. Durch einen zusätzlichen vorhandenen Quellenanker erweitert sich
anschließend der erzeugte Kontext der G28-Gruppe: alle 40 Paare der Query
`req-0678159a0ba24fbe/fact-37f49d6d4cfdd5c9` werden `stale`. Die alten Urteile
bleiben gespeichert, ohne automatische Fingerabdruckangleichung. Die neue
Assertion gehört ebenfalls zu diesem nachprüfbedürftigen Kontext.

Live-Zustände dieser Serie: 960 `rejected`, 31 `supported_missing`, neun `unclear`,
40 `stale`. Lokal liegt `recheck-40.jsonl` mit frischem Kontext und leeren
Urteilsfeldern bereit. Kontextänderungen sämtlicher unbearbeiteter Gruppen wurden
nicht vollständig untersucht.

Die [Entscheidungsübersicht](audits/bayern-embedding-review-02-decisions-2026-12-08.json)
bewahrt Urteile, IDs, Quellenbelege, Kontextbindung und Stichproben-IDs; sie ersetzt
nicht das vollständige lokale Austauschpaket oder die Originalqueue.

## Fortsetzung

Kumulativ sind 49 Gruppen mit 1.958 Paarprüfungen bearbeitet. 3.260 Gruppen bleiben
unbearbeitet; die 40 Nachprüfungen sind davon getrennt zu behandeln. Nächste neue
Gruppe: `req-034a6794683d1812/fact-a5a89d43352e85e4`, ursprünglich Position 50.
Die [Fortschrittsdatei](audits/bayern-embedding-review-02-progress-2026-12-08.json)
bewahrt neue und kumulative abgeschlossene Queries; keine blinde Offsetfortsetzung.
Vor dem nächsten Durchlauf ist ein aktueller Snapshot mit frischen Exporten nötig.

## Herkunft

Eingangspaket ZIP SHA-256:
`90a0ea9fbb72a2fd02562e88621c66e87bab9ea8e04e9f5dde422ac981de27a5`.
Manifest im ZIP SHA-256:
`47ce4e3edaf3e1693b26eb1da06d10a4e3218fb35a9f4ffcc9cccc09e9e96a04`.
Assertionsdatei vorher:
`5b705260c13ca14ad53933f10f21f47f0d3511fcacc2bc36074323f5266aa9dd`;
nachher:
`946b25e8edc4b1f7b12ca787954eccdcaceff0cc17308566d8d0a33b8793a509`.
