# Auflagentexte: Werkzeugauswahl, Probelauf und getrennte Datenbefunde

Stand: **30.10.2026**, SCE-Request `4d0fb1e68eae417fac301294d697540a`.
Grundlage sind ausschließlich die exportierten aktuellen Dateien. Keine
Git-Historie, früheren Commits oder ausgelassenen Dateien wurden vorausgesetzt.
Die implementierte CLI ändert keine kanonischen Daten. Alle automatisch
ausgegebenen Fälle bleiben Verdachtsfälle; die unten ausgewiesene manuelle
Quellenstichprobe ist davon getrennt.

## 1. Analyse und gewählter Umfang

Der aktuelle Bestand enthält **761 Maßnahmenfassungen, 6.810 Anforderungen,
16.536 Fakten, 1.963 Regeln, 7.189 Klassifikationsaussagen, 26.827 Annotationen
und 200 Dokumente**. 1.025 Anforderungen sind ausdrücklich `source_context`;
5.785 sind reguläre Auflagen. 4.491 strukturierte Einträge sind `partial`, 2.319
`curated`. Diese Erfassungsstände sind keine fachlichen Richtigkeitsurteile.

Gelesene fachliche Verträge: `docs/DATENMODELL.md`,
`docs/BEZUEGE_UND_FILTER_V7.md`, `docs/KLASSIFIKATIONEN_UND_FACETTEN_V8.md`,
`docs/ERFASSUNG_UND_PRUEFUNG.md` und `docs/PDF_WORKFLOW.md`. Besonders relevant
sind vollständige Absatztexte, `source_segments`, getrennte Review-/Abdeckungs-
dimensionen, faktgebundene Ausnahmen, ausdrückliche Anwendbarkeit sowie zulässige
negative und ausnahmegebundene Klassifikationsreferenzen.

Die technische Analyse umfasste insbesondere `build_catalog`, die Validatoren
für Lifecycle, Quellen, Anwendbarkeit und Klassifikationen, `anchor_semantic_facts`,
`pdf_files`, `classification_rules`, `catalog_projection` und die produktive
AST-Auswertung in `web/js/semantics.js`.

**Implementiert** sind drei zusammengehörige Teile: reine Textheuristik,
Quellenendprüfung und PDF-Kontext, sowie eine begrenzte CLI mit kanonischem
Fakten-/Regel-/Anwendbarkeits-/Klassifikationskontext. Keine Weboberfläche, kein
generisches Plugin-System, keine neuen Abhängigkeiten im regulären Textscan.
Wiederverwendet werden `collect_runs`, `source_refs_in`, `source_path`,
`pdf_metadata`, `measure_region_ids`, `fact_applies` und `is_active`.

### Bewertung der weiteren Vorschläge

| Vorschlag | Entscheidung und Begründung anhand des Bestands |
| --- | --- |
| A: allgemeine Ausnahmen-/Regelgegenproben | Nicht implementiert. Es gibt 495 Inline-Ausnahmen an 427 Fakten, davon 213 ohne `rule_ids`; 169 davon gehören zu Fakten ohne AST-Vorkommen. Fehlende Regelverknüpfung allein würde viele bewusst lokale Ausnahmen beanstanden. `evaluateAst` arbeitet mit `true`, `false`, `null`, hat aber keine universelle produktive Abbildung eines Förderfalls auf Atomwerte. Ein zusätzlicher Solver müsste fachliche Fallannahmen und Optionen erfinden. Aufwand und Fehlalarmrisiko sind gegenüber dem Textgrenzenziel zu hoch. Alle vorhandenen Regeln und Ausnahmen werden stattdessen im Paket erhalten. |
| B: Klassifikations-/Normalisierungshinweise | Vorhandene Assertion, Hauptfakt, Modalität, Geltungsbereich, Begründung, Klassendefinition und Taxonomieparent werden gemeinsam ausgegeben. Keine Wortregel wird zum Fachurteil. Das ergänzt die Entscheidung mit geringem Aufwand und ohne neue Klassifikationslogik. |
| C: Anwendbarkeit/Vererbung | Tatsächliche Maßnahmenlinks, `direct`/`common`/`parent`, Gruppen und dokumentierte Basisrelationen werden gezeigt. Faktgeltung verwendet die produktive Funktion. Neue topologische Prüfungen würden `validate_applicability` duplizieren; fachliche Scope-Widersprüche sind ohne Originallektüre nicht sicher erkennbar. Keine Ableitung aus Taxonomieparents. |

Konkrete Gegenbeispiele für einen generischen Ausnahmenalarm:
`req-44afd10221c09f8b` enthält lokale Kalkungs-/Ergänzungsdüngerausnahmen zum
Mineraldüngerverzicht; `req-mv-dgl-6-6-inherits-6-3-1-2026` enthält optionale
Nachmahd. Ein erzwungener Pflichtpfad würde hier die Nutzungsoption verändern.
Die notwendigen Bedingungen in `req-mv-dgl-6-2-5-2026` dürfen nicht umgekehrt
als Förderzusage ausgewertet werden. Der bestehende quellengebundene D.1-Test
für `req-he-d-1-a-fertiliser-2026` berücksichtigt dagegen bereits sämtliche
verbundenen Kalkungsregelpfade einschließlich unbekannter Genehmigung.

Bei `req-mv-dgl-6-3-6-2026` bezeichnet `fact-mv-dgl-6-3-6-2026-tolerate`
Duldung; die gespeicherte Interpretation schließt eine aktive Durchführungspflicht
aus. `cla-54daef30abbde0f4` bindet die positive CAPRI-Kategorie ARAB an den
Verbotsfakt in `req-2eb7b4ff514c664d`; dadurch wird kein positiver Produktionsnachweis
behauptet. Die Ausnahme dieser Auflage belegt sich über den fremden Text
`req-063a3f190cc6ac28`; dessen Spanne wird im neuen Werkzeug korrekt dort aufgelöst.

`req-he-d-1-annual-use-2026` ist bei der Basis D.1 direkt und bei A–E geerbt
zugeordnet. Der Prüflauf zeigt alle fünf dokumentierten `extends`-Relationen.
Eine einheitliche Herkunft nur auf Anforderungsebene wäre hier falsch.

## 2. Kalibrierung und tatsächlicher Probelauf

Die Kalibrierung ist reproduzierbar, vor allen Auswahlfiltern und ohne
Bildschirmzeilenzählung. Nearest-rank-Quantile des aktuellen Bestands:

| Population | Anzahl | Zeichen p95 / p99 | Worttokens p95 / p99 | Heuristische Sätze p95 / p99 |
| --- | ---: | ---: | ---: | ---: |
| Reguläre Auflagen | 5.785 | 1.211 / 2.710 | 160 / 366 | 6 / 13 |
| Expliziter Quellenkontext | 1.025 | 2.156 / 5.329 | 274 / 691 | 11 / 20 |

Reguläre Auflagen erhalten beim strikten Überschreiten eines p95-Wertes einen
Längenhinweis. Alle drei Messwerte zählen als eine Familie. Bei explizitem
Quellenkontext bleiben sie reine Metriken. Frühere Reviewkennzeichnungen
beweisen keine korrekten Textgrenzen und blenden konkrete Hinweise nicht aus.

Tatsächlich ausgeführt:

```sh
python -B -m tools.review_requirements --limit 0
python -B -m tools.review_requirements
python -B -m tools.review_requirements
```

**Ergebnis: 531 Kandidaten aus 6.810 aktiven Anforderungen.** Davon 84 P1,
270 P2 und 177 P3. P3 bedeutet ausschließlich auffällige Länge. Es sind keine
531 bestätigten Fehler. Eine Stichprobe erlaubt keine Präzisionskennzahl.

| Verdachtsart innerhalb der Kandidaten | Betroffene Anforderungen |
| --- | ---: |
| Statistische Länge | 400 |
| Mehrere Listenmarker | 215 |
| Mehrere normalisierte Faktenthemen | 83 |
| Segment endet im gespeicherten Quelllauf | 41 |
| Bindewort/Artikel/Präposition am Textende | 34 |
| Mehrere abschnittsartige Nummern | 28 |
| Mögliche Folgeüberschrift am Ende | 24 |
| Ungeschlossene Klammer | 24 |

Arten überlappen. Unvollständige Verweise wurden mit Fixtures geprüft; im
aktuellen Kandidatenbestand löst dieser spezifische Detektor keinen Fall aus.

Beide Standardläufe geben **zehn Pakete, je 579.808 UTF-8-Bytes**, byteidentisch
aus, mit Ausgabe-SHA-256
`669cd41c8b24bac71b979f75a70f8ec71288b8556c3e34ddcc0027d8585a276b`.
Gemessene Laufzeiten hier: 7,305 und 7,447 Sekunden; das sind Beobachtungen dieser
Umgebung, keine Leistungszusage. Alle Quellenanker dieser zehn Pakete konnten
aus den lokalen PDFs ergänzt werden. Ein zusätzlicher expliziter Lauf mit zehn
Fall-/Gegenbeispielen war erfolgreich, einschließlich zweier langer Kontexte.
Dieser bewusst gewählte Lauf umfasst 3.731.037 Bytes und ist kein Standarddump.

Die kompakte [maschinenlesbare Prüfaufzeichnung](requirement-text-review-2026-10-30.json)
enthält Snapshot, endgültige Verteilungen, exakte Aufrufe, Testresultate und
Fallreferenzen. Der Snapshot umfasst 772 tatsächlich verwendete kanonische
Dateien mit 113.769.299 Bytes; sein Hash lautet
`5ec5f1ddbc8cdd67b642a2a9f65467342a0fdafcc0fdc84a364ad2b44f237fab`.

## 3. Separat geprüfte Datenbefunde

Die folgenden Bestätigungen beziehen sich **nur auf die beschriebene
Textgrenze**, nicht auf eine vollständige Fachabnahme der Maßnahme oder aller
zugehörigen Fakten. Die vorhandenen PDFs wurden gegen die registrierten Hashes
geprüft; die einschlägigen Texte wurden gelesen und die relevanten Ausschnitte
visuell angesehen. Kanonische Datensätze wurden nicht verändert.

### Bestätigte Textgrenzenabweichungen

| Anforderungs-ID | Amtliche/gespeicherte Fundstelle | Bestätigung |
| --- | --- | --- |
| `req-he-c-1-object-2026` | `doc-supp-he-halm2-richtlinie-2025`, Richtlinie 02.06.2025, phys. S. 10; `a-he-2026-b7fb2c9f8554d134` | Nach dem vollständigen C.1.1-Absatz steht im 559 Zeichen langen Text zusätzlich die räumlich getrennte Folgeüberschrift „C.1.2 Zuwendungsempfänger“. |
| `req-he-e-1-plot-change-2026` | Dasselbe Dokument, phys. S. 20; `a-he-2026-eb8f5bbc9ac65069` | Nach „Ein Wechsel der Fläche ist zulässig.“ wurde „E.2 Erhaltung“ übernommen. Das PDF setzt dort die neue Überschrift „E.2 Erhaltung von Streuobstbeständen“. Der Text ist nur 78 Zeichen lang. |
| `req-sh-rastplaetze-vertragsdauer-2026` | `doc-supp-sh-vns-rastplaetze-2026`, Vertragsmusterinformation 11.03.2026, phys. S. 2; `a-sh-2026-bd204228dfed6bcf` | Der 91 Zeichen lange Text endet mit „Angestrebt wird eine kontinuierliche Verlängerung der“. Im Original folgt „Verträge im Sinne eines nachhaltigen freiwilligen Naturschutzes.“ |
| `req-he-c-3-5-use-and-payment-exclusion-2026` | HALM-2-Richtlinie, phys. S. 15; `a-he-2026-5f11ea9f622231c8`, Segment `[0,321)` | Das erste Segment bricht bei „f. Eine Kombination“ ab. Der Originalsatz behandelt anschließend die Kombination von C.3.5 mit Öko-Regelungen 2 und 7 ohne Abzug, vorbehaltlich der GAP-Ausführungsverordnung. Das nächste gespeicherte Segment springt zu C.3.5.5. Außerdem steht am Gesamtende der Folgekopf C.3.6. Der fehlende Satzinhalt wurde nicht ergänzt; mögliche Erfassung an anderer Stelle ist gesondert zu prüfen. |

`req-bw-g4-1-weiteres-material-2026` hat eine gesonderte, geringere Abweichung:
`doc-supp-bw-ga-2026`, phys. S. 75, `a-bw-2026-5fb184c8ba21a4ec` enthält nach
„abwechslungsreicher Befüllung“ den Abschluss `).`, der im gespeicherten Text
fehlt. **Bestätigt ist die Interpunktionsabweichung; fehlender fachlicher Inhalt
ist damit nicht nachgewiesen.**

### Berechtigte Länge, Fehlalarmfälle und offene Entscheidungen

| Anforderung | Einordnung der Stichprobe |
| --- | --- |
| `req-a0c9b24c2d6ef33f`, 1.313 Zeichen, P2 | `doc-10`, phys. S. 7–8, Abschnitt 8.2.2; `a-99aaea13a8b1bb3b`, `a-5f7ddd767e8c413e`. Zusammengehöriges Verbot von Dauergrünlandumwandlung und Pflegeumbruch mit Genehmigungsalternativen a)/b), 0,25-ha-Ausnahme und gemeinsamen Rechtsvorbehalten. Text endet korrekt vor 8.2.3. Länge plus Liste begründet hier keine notwendige Aufteilung. |
| `req-v5-byh-2022-legal-basis`, 9.046 Zeichen, kein Kandidat | Expliziter Quellenkontext in `doc-03`, A. Rechtsgrundlagen, phys. S. 1–5. Anfang und Ende geprüft, Ende visuell vor B. Haushaltsvorbehalt bestätigt. Keine Vollprüfung aller Rechtsverweise. Reine Länge wird korrekt nicht zum Verdacht. |
| `req-he-h-2-common-nc-col-22-x-2026`, 14.523 Zeichen, P2 | Umfangreicher Nutzcode-Tabellenkontext ohne `source_context`-Rolle. Die Abdeckungsnotiz beschreibt erlaubte Optionen, keine Pflicht, sämtliche Nutzungen anzubauen. Verbleibendes Fehlalarmrisiko des Längen-/Listenfilters; keine erneute Vollabnahme der Tabelle. |
| `req-mv-dgl-6-2-gegenstand-2026`, 727 Zeichen, P2 | Der Fördergegenstand auf phys. S. 3 und der Variantenkopf 6.2 auf S. 6 haben getrennte Quellenanker. Das Ende sieht wie eine Folgeüberschrift aus, ist aber kein Nachweis eines versehentlich unmittelbar eingesammelten Folgeabsatzes. Bewusste Kontextzusammenstellung fachlich prüfen. |
| `req-sn-gl-5a-2026-management-2026`, 1.694 Zeichen, P1 | Acht Listenmarker und mehrere normalisierte Fachthemen mit getrennten Belegspannen. Sinnvoller Verdachtsfall für die Abgrenzung mehrerer Bedingungen; ob eine Aufteilung nötig ist, bleibt offen. Keine vollständige unabhängige PDF-Abnahme. |

Zwei beobachtete falsche Strukturhinweise wurden vor dem finalen Lauf behoben:
„Weidegruppe(n)“ zählt nicht als Buchstabenliste; „6.3 Form der Zuwendung:
Zuschuss“ nicht als bloßer Überschriftenrest. Beide Fälle haben eigene Tests.

## 4. Tatsächlich ausgeführte Validierung und Grenzen

- **53 neue Python-Tests bestanden**, keine übersprungen: 22 Text-/Bestandsfälle,
  16 Quellen-/PDF-Fälle und 15 CLI-/Kontextfälle. Enthalten sind fehlende optionale
  Abhängigkeit, fehlende/abweichende Quelle, Spalten, Bindestriche, technische
  Segmentgrenze, Fremdbelegspannen, Auswahl, Reihenfolge und Unverändertheit.
- **29 bestehende Python-Tests bestanden**: Faktenanker, Anwendbarkeit,
  Lifecycle, PDF-Dateien und Dokumentrepräsentationen.
- **Vier bestehende JavaScript-Testdateien bestanden**: HALM-D.1-Regeln,
  requirement-scope, requirement-lifecycle und classification-context.
- **Alle 980 exportierten Dateien unter `data/` und `sources/` sind byteidentisch
  zum Request geblieben**, geprüft gegen dessen ursprüngliche SHA-256-Werte.
- Die einzeln ausgeführten Validatoren für Anwendbarkeit, aktuelle Daten,
  Lifecycle, Subject-Modell, Klassifikationsaussagen/-review, Quellenverweise,
  Annotationserreichbarkeit und kompakte Fakten meldeten jeweils **null Fehler**.
- Alle **200 lokalen PDFs** bestanden die registrierten Datei-/Repräsentations-
  prüfungen. Technische Arten: 189 Originale, neun komprimierte und zwei
  rekonstruierte Arbeitsfassungen. Geometrieabgleich über 4.344 Seiten ohne
  fehlende registrierte Größen oder Abweichungen über 0,01 PDF-Punkte. Das ist
  keine fachliche Volllektüre.
- **30 gedrehte Seiten** werden von der neuen Kontextfunktion ausdrücklich
  `rotated_page_not_evaluated` gemeldet. Es wurden keine Ersatzkoordinaten
  geschätzt. Die nicht exportierten SEPL-Originalarchive wurden nicht ersetzt
  oder als erneut unabhängig gelesen ausgegeben.
- `python -B tools/build_catalog.py --check --verify-pdfs` wurde vor und nach der
  Implementierung ausgeführt: jeweils **Exit 1, dieselben 21 Ausgangsmeldungen**.
  Es fehlen die ausdrücklich als `content: omitted` verzeichneten Dateien
  `web/assets/animals/gobkit/manifest.json` und
  `web/assets/animals/quaternius/manifest.json`; daraus folgen 19 unbekannte
  Legacy-Tierassets. Keine neuen Validatorfehler, keine abgeschwächte Prüfung,
  keine Ersatzassets.

Kein vollständiger Python-/npm-Gesamttestlauf, keine Browser-, Windows- oder
WebView-Prüfung. Diese Oberflächen wurden nicht verändert. Keine vollständige
fachliche Prüfung der 531 Kandidaten, keine Präzisions-/Recall-Schätzung, keine
allgemeine Förderfähigkeitsprüfung. Keine Commits, Pushes oder Veröffentlichung.

## 5. Abschluss und Fortsetzung

Der gewählte Werkzeugumfang ist vollständig implementiert, dokumentiert und
geprüft. Es gibt keine angefangene, unvollständig ausgelieferte Zusatzfunktion.
A/B/C wurden wie oben begründet begrenzt beziehungsweise verworfen.

Offen bleiben die fachlichen Entscheidungen zu nicht geprüften Kandidaten und
gegebenenfalls gezielte Datenkorrekturen in einem eigenen Auftrag. Dafür das
Paket mit `--requirement ID` oder eine begrenzte Seite mit `--offset` erneut
erzeugen, die fünf Entscheidungskategorien verwenden und eine Korrektur separat
am jeweiligen Original prüfen. Die CLI selbst nimmt keine solche Änderung vor.
Für gedrehte/unklare Layouts die physische Originalseite visuell hinzunehmen;
für eine vollständige Gesamtvalidator-Abnahme die beiden ausgelassenen
Tierasset-Manifeste samt Assets im lokalen vollständigen Projekt verwenden.
