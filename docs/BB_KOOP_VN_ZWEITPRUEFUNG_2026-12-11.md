# Brandenburg: unabhängige Zweitprüfung von Koop-AUKM und Vertragsnaturschutz

**Prüfdatum:** 11.12.2026 · **SCE-Auftrag:** `da5e83da50064a669e644c37790bb250`

**Ergebnis:** Eine unbelegte Zusatzqualifikation in der Einheitenbeschreibung `branch/tree` wurde korrigiert. Bei den 63 Maßnahmen und Varianten, 536 Requirements, 649 Fakten, 12 Regeln, 70 Zahlpositionen, 43 Beziehungen und 31 Klassifikationsaussagen wurde kein weiterer konkret belegter Fehler und keine wesentliche, aus den vorliegenden Quellen belegbare Auslassung festgestellt. Externe Quellenabhängigkeiten und Auslegungsgrenzen bleiben offen. Der Status `partial` bleibt erhalten; eine menschliche oder behördliche Abnahme wird nicht behauptet.

Die zugehörige Datei `BB_KOOP_VN_ZWEITPRUEFUNG_2026-12-11.json` enthält die vollständige eindeutige Requirement-Prüfliste mit allen Fact-/Rule-IDs, Maßnahmengeltung und Quellseiten sowie gesonderte Inventare für Maßnahmen, Zahlungen, Relationen, Klassifikationen, Einheiten und sämtliche 52 Quellseiten.

## 1. Quellen und tatsächlich geprüfter Umfang

Maßgeblich sind ausschließlich die drei gelieferten Fassungen:

| Kürzel | Originalquelle | Physische Seiten |
|---|---|---:|
| Q1 | `doc-supp-bb-aukm-kooperative-massnahmen-2023`, Richtlinie vom 24.01.2023 | 13 |
| Q2 | `doc-supp-bb-vn-offenland-2024`, Verwaltungsvorschrift vom 06.06.2024 | 27 |
| Q3 | `doc-supp-bb-vn-wald-2024`, Verwaltungsvorschrift vom 29.08.2024 einschließlich beider Anlagen | 12 |

Die Dateien unter `sources/pdf/<Dokument-ID>.pdf` stimmen jeweils in SHA-256, Bytezahl, Seitenzahl und Seitengeometrie mit dem Register überein. Vollständiger Anfang, Seitenfolge und Anlagen wurden am Original überprüft. Die in Q2 genannte Kombinationstabelle ist nicht Bestandteil der 27 Seiten; die PDF enthält auch keine eingebettete Anlage. Die vollständigen Dateiidentitäten stehen im JSON-Bericht.

Alle 52 Seiten wurden vor dem Datenvergleich vollständig gelesen. Für jede Quelle wurde zuerst ein eigenes Quelleninventar erstellt. Drei getrennte Fachprüfungen kontrollierten anschließend alle Seiten ihrer jeweiligen Quelle zusätzlich visuell, einschließlich Tabellenüberschriften, Fußnoten und verbundener Tabellenzellen. Der Abgleich erfolgte in beide Richtungen: vorhandene Daten gegen Original und Original gegen vorhandene Daten. Frühere Erfassungsberichte und vorhandene Tests wurden nicht als fachliche Beweise verwendet.

Die folgenden Zahlen wurden aus eindeutigen IDs neu berechnet:

| Gegenstand | Koop 2023 | Offenland 2024 | Wald 2024 | Gesamt |
|---|---:|---:|---:|---:|
| Maßnahmen / Varianten | 1 | 54 | 8 | **63** |
| Requirements | 112 | 322 | 102 | **536** |
| Fakten | 171 | 349 | 129 | **649** |
| Regeln | 7 | 3 | 2 | **12** |
| Zahlpositionen | 1 | 55 | 14 | **70** |
| Beziehungen | 2 | 33 | 8 | **43** |
| Klassifikationsaussagen | 2 | 28 | 1 | **31** |
| Quellenanker | 184 | 380 | 143 | **707** |

Die 54 Offenlandvarianten verteilen sich auf 28 Förderfamilien. Gemeinsame Anforderungen sind einmal gespeichert und ausdrücklich zugeordnet: 536 Assignments ergeben 5.195 eindeutige Maßnahme–Requirement-Verbindungen. Die tatsächliche SQL-Projektion enthält daraus 5.564 Maßnahme–Fakt-Verbindungen. Sollgeltung aus dem Original, Assignments und Rückverweise der Maßnahmen stimmen überein; es wurden keine fremden Maßnahmen in diese Zuordnungen einbezogen.

## 2. Bestätigter Befund BB2-F01 und minimale Korrektur

**Betroffene Stelle:** `data/vocabularies.json` → `filter_vocabulary.units`, Eintrag mit `id = branch/tree`, ausschließlich Feld `scope_note`.

Die bisherige Notiz lautete:

> Die Mindeststärke und weitere Bedingungen stehen im Fakt; keine Zusammenfassung beliebiger Äste.

Die Quelle nennt als Erschwerniskriterium der Kopfweidenpflege jedoch nur:

> Astanzahl pro Baum ≥ 20

Eine Mindeststärke oder ein Mindestdurchmesser der Äste wird dort nicht genannt. Die weiteren Kriterien betreffen die Zahl der zu pflegenden Bäume je Standort und Jahr, die Pflegehistorie und Spezialtechnik. Eine Durchmesserschwelle aus der Entsorgung von Pflegematerial darf nicht auf die Astzählung übertragen werden. [Q2, physische S. 26, Abschnitt 8.3.9.1; Entsorgung gesondert auf S. 23–24.]

Die neue Notiz lautet:

> Die ausdrücklich belegten Zählbedingungen stehen im Fakt; für das Erschwerniskriterium der Kopfweidenpflege ist keine Mindeststärke der Äste angegeben.

Der einzige direkt verwendende Fakt ist bereits korrekt modelliert:

- Requirement: `req-bb-vno-2024-b9-difficulty-criteria`
- Fakt: `fact-bb-vno-2024-b9-difficulty-criteria-1`
- Beleg: `a-bb-vno-2024-b9-difficulty-criteria-s1-p26`
- Aussage: Astanzahl je Baum, `operator = gte`, `value = 20`, `unit = branch/tree`, bedingtes Erschwerniskriterium.

Die Korrektur wurde unabhängig am Seitenbild, am Fakt und an sämtlichen Verwendungen der Einheit bestätigt. Einheit-ID, Label, Definition, Zahlenwert, Geltung und Quellenanker bleiben unverändert. Der Bytevergleich bestätigt genau eine geänderte Zeile und ein geändertes JSON-Feld.

## 3. Fachlich bestätigte Abgrenzungen

### Kooperative AUKM

Die 300 EUR/ha/Jahr sind als durchschnittliche Obergrenze über das räumlich abgegrenzte Kooperationsgebiet einschließlich Management- und Transaktionskosten erfasst. Der tatsächliche Betrag wird jährlich aus Zusatzkosten und Einkommensverlusten kalkuliert. Die Zahlposition hat deshalb `amount = null`, `amount_max = 300` und `kind = calculated_ceiling`. Auch die SQL-Projektion erhält diese Trennung. Die Bagatellgrenze von 250 EUR je Kooperative und Jahr, die Anerkennung der Kooperative, das Management, das bestätigte Fachkonzept und der abgestimmte Jahresnutzungsplan sind belegt. [Q1, S. 4, 7–10.]

Projektgebietsbezogene AUKM-Exklusivität und Doppelförderung auf derselben Fläche bei gleichem Inhalt bleiben unterschiedliche Beziehungen. Schlagdokumentation wird nicht in eine Pflicht zur dokumentierten Düngung oder Pflanzenschutzanwendung umgedeutet. Flächenänderungen, Fristarten und Sanktionsbedingungen sind erhalten. Die verbundenen Stufenspannen der Matrix werden nicht in eine selbst erfundene vollständige Entscheidungsfunktion oder eine additive Strafsumme umgewandelt. [Q1, S. 3–5, 8–13.]

### Vertragsnaturschutz Offenland

Die Haupttextalternativen zwischen VN-Grundförderung, ÖR 4 und AUM bleiben Alternativen. Es werden weder alle Grundförderungen gleichzeitig verlangt noch unbelegte Gesamtprämien addiert. Die 33 direkt aus dem Haupttext belegten Beziehungen sind überprüft; sie ersetzen die fehlende Kombinationstabelle nicht. [Q2, S. 11–13, 15, 19–20.]

Mineralischer Stickstoffverzicht, vollständiger Mineraldüngerverzicht, vollständiger Düngeverzicht und Gülleverzicht sind getrennt. Das Dunganfalläquivalent von 1,4 GVE/ha/Jahr bleibt eine bedingte Nährstoffgrenze. Es erzeugt keine allgemeine Besatzdichtegrenze. Strikte Nutzungstermine, erste beziehungsweise weitere Nutzung, Teilmahd am beantragten Schlag, Mosaikmahd an der Maßnahmenfläche und örtliche Anpassungen bleiben erhalten. Die Wasserhaltung enthält keine erfundene quantitative Grundwassermesspflicht. [Q2, S. 10–16.]

Temporäre Acker-Graslandnutzung und dauerhafte Umwandlung bleiben getrennte Fördergegenstände. Bei Entsorgung, Honigbienen und Baumpflege werden die jeweils genannten Einheiten und Zeitbezüge bewahrt. Insbesondere erhalten die 30 EUR/Bienenvolk und der 4.500-EUR-Betriebsdeckel keinen unbelegten jährlichen Satzzeitraum. Streuobst-Altersstufen, Schnittintervalle, Torso, Vegetationsruhe und Sommerausnahme sind geprüft. Die überlappenden Kopfweiden-Erschwernisschwellen werden nicht eigenmächtig in disjunkte Stufen umgedeutet. [Q2, S. 17, 23–26.]

### Vertragsnaturschutz Wald

Einrichtung und Umtrieb bleiben getrennte Leistungsbestandteile. Bei A2 und D sind `unit = ha*a` und `period = once` gleichzeitig erhalten: jährliche Berechnungsbasis und einmalige Auszahlung werden nicht gleichgesetzt. Es wird keine Gesamtzahlung aus einer angenommenen Laufzeit berechnet. Die drei B-Zahlpositionen sind manuelle beziehungsweise maschinelle Bearbeitung und gesonderte Entsorgung innerhalb derselben Maßnahme. C trennt Gehölzentnahme und Folgepflege. [Q3, S. 9.]

Der zeitweilige Nutzungsverzicht D bleibt vom bedingten Fledermausbeispiel mit dauerhaftem Erhalt, 25-m-Radius und Markierung getrennt. Anlage 2 wurde vollständig geprüft; Zielarten, Lebensraumtypen, Begründungen und Beispiele werden nicht zu allgemeinen zusätzlichen Handlungspflichten. [Q3, S. 9–12.]

## 4. Einheiten, Normalisierungen und Klassifikationen

Alle 13 ergänzten Einheiten wurden einschließlich ihrer 15 direkten Faktenverwendungen und sieben direkten Zahlungsverwendungen geprüft. Alle IDs, Labels und Aliasse werden vom vorhandenen Aliasresolver ohne die untersuchten Bedeutungsvermischungen aufgelöst. Zwölf Einheiten sind quellenverträglich; bei `branch/tree` wurde ausschließlich die oben beschriebene Notiz berichtigt. EFK bleibt eine Kalkulationsart mit unbekanntem Betrag. Die Einheit `ha*a` überschreibt keine einmalige Auszahlung.

Die tatsächlichen Verbraucher `load_catalogue`, Faktenindex und relationale Projektion wurden ausgeführt beziehungsweise im Code geprüft. Der Faktenindex führt Referenzen und Kontext statt neuer Beträge. SQL erhält Werte, Modalitäten, Einheiten, Bezugsgrößen und Zeitangaben; weitere Scope-/Temporalangaben bleiben in `fact_attributes`. `applicable` bezeichnet die Geltung einer Aussage für eine Maßnahme und beweist weder eine ausgeführte Handlung noch die konkrete Anspruchserfüllung. Alle 649 Normalisierungen bleiben `partial`.

Die 31 Klassifikationsaussagen – 28 JRC und drei CAPRI – wurden gegen tatsächliche Primärdefinitionen einschließlich relevanter Eltern, Kinder und Geschwister geprüft. Grundlage sind die 76-seitige JRC-Primär-PDF `doc-supp-csp-methodology` und die exportierte Original-HTML-Tabelle des CAPRI-Manuals. Die JRC-Datei ist byteidentisch mit einem frischen amtlichen Download. Beim CAPRI-Manual wurde die verfügbare Primärquellenkopie gelesen; ein erfolgreicher aktueller Livezugriff wird nicht behauptet.

Die breite Waldreferenz Y2X und der qualifizierte Streuobstkontext L41 bleiben als solche kenntlich. In der geprüften Projektion erscheinen sie nicht als prägendes Standardlabel. Engere Wald-, Agrar- oder Ersatzklassen wurden nicht erzwungen. Sämtliche Aussagen behalten `proposed` und menschlich `not_reviewed`. Primärseiten, Nachbarklassen und Einzelbegründungen stehen je Assertion im JSON-Bericht.

Primärquellen: [JRC133862, A classification scheme based on farming practices](https://publications.jrc.ec.europa.eu/repository/bitstream/JRC133862/JRC133862_01.pdf), 2024, DOI 10.2760/33560; [CAPRI Online Manual, Annex Code lists](https://www.capri-model.org/dokuwiki_help/doku.php?id=annex_code_lists), Table 1, REGIO rows.

## 5. Technische Validierung und Ausgangsfehler

Die vollständige originale Ausgangsbasis wurde vor der Korrektur geprüft. Nach der Korrektur wurden Schema, Katalog-CLI und die tatsächliche relationale Projektion erneut geprüft. Die Gesamtprüfungen sind wegen bereits vorhandener Fehler nicht vollständig grün.

| Prüfung | Beobachtetes Ergebnis |
|---|---|
| 13 passende vorhandene Testmodule am unveränderten Ausgangsstand | 157 Tests: 154 erfolgreich, drei fehlgeschlagen, keine Ausführungsfehler |
| `python -B -m tools.build_catalog --check --verify-pdfs` | Vorher und nachher dieselben 21 Meldungen zu fehlenden Legacy-Tiermodell-Manifests beziehungsweise Assets; Exitcode 1 |
| Vollständiges vorhandenes JSON-Schema | Vorher und nachher dieselben 97 Meldungen; keine betrifft den Zielbestand |
| PDF-/Belegprüfung | Drei Originaldateien, 52 Seiten, 707 Anker, 12.179 Wort-/Positionsbelege und 661 Fakt-/Regelspannen ohne Abweichung |
| Tatsächliche SQLite-Projektion | Fremdschlüsselprüfung ohne Befund; `quick_check = ok`; alle 649 Fakten, 12 Regeln, 70 Zahlpositionen, 43 Relationen und 31 Assertions vorhanden |
| Vorher-/Nachher-Vergleich der SQL-Daten und Facetten | Identischer Produktionsfingerprint; die korrigierte erklärende Notiz verändert keine numerische oder logische Projektion |

Die drei bereits am Ausgangsstand fehlgeschlagenen Tests betreffen die Abweichung des gespeicherten `subject_model` vom Generator, 92 bestehende Nullwerte in Stringfeldern der Klassifikationsassertions sowie die pauschale Erwartung einer Text-/Layoutprüfung für alle Dokumente. Tatsächlich sind 67 andere Dokumente als `unreviewed` verzeichnet. Die drei hier geprüften Quellen tragen bereits `pdf_text_and_layout`. Die weiteren fünf Schemameldungen betreffen doppelte Hamburger Quellenreferenzen. Diese fremden Bestandsprobleme wurden nicht geändert; genaue Tests und Pfade stehen im JSON-Bericht.

Die vorhandene Heuristik für lange oder möglicherweise vermischte Auflagen wurde auf der gesamten aktiven Population kalibriert. Im Zielbestand meldete sie 13 Fälle: vier Koop-, acht Offenland- und einen Waldfall. Jeder wurde am Original beurteilt. Die Signale betreffen Normverweise, sachlich zusammengehörige Bedingungen oder korrekt erhaltene Listenfragmente; daraus ergab sich keine zusätzliche Korrektur.

## 6. Offene Quellen- und Auslegungsgrenzen

- **Offenland-Kombinationstabelle:** Die zur Fassung 06.06.2024 gehörende Anlage bleibt eine fehlende Quellenabhängigkeit. Ausschließlich davon abhängige Kombinationserlaubnisse oder -verbote bleiben offen. Eine spätere Tabelle wurde nicht als Ersatz verwendet. [Q2, S. 3, 6.]
- **Weitere externe Unterlagen:** Individuelle Anerkennungen, Fachpläne, Verträge, Genehmigungen, Kalkulationen, Karten und externe Rechtsinhalte werden nicht aus den Richtlinientexten ersetzt. Auch das in Q1 genannte externe Berechnungsmodell zur GAP ab 2023 bleibt eine gesonderte Abhängigkeit. [Q1, S. 7–9; Q2, S. 5–9; Q3, S. 4–8.]
- **Unbestimmte oder überlappende Quellränder:** Genau zehn Prozent Schonfläche, überlappende Deckungs-/Erschwernisstufen, der Satzzeitraum der Honigbienenförderung sowie die Alters-/Intervallübertragung beim Torso werden nicht selbstständig rechtlich aufgelöst. [Q2, S. 14, 23–26.]
- **Wald-Auslegung:** Allgemeine Ausschlüsse ohnehin verpflichtender Maßnahmen und Schutzgebiets-/FFH-Begründungen in Anlage 2 bleiben nebeneinander dokumentiert. Das Verhältnis der Nichtanwendungs- und Kann-Regel zur höheren Gewalt wird nicht eigenständig entschieden. [Q3, S. 4–6, 10–11.]
- **Verbrauchergrenzen:** Einige Zahlungsperioden erhalten in den SQL-Facetten derzeit ihren Rohcode als Label; daraus entsteht keine Jahresumrechnung. Vollständige Einheitendefinitionen und `scope_note` stehen im Katalog, während die SQL-Einheitenfacetten ID/Label führen. Browser- und Endnutzerverhalten wurden nicht ausgeführt; die Weboberfläche ist im Export nicht enthalten.

Eine heutige Antragsöffnung, konkrete Förderzusage oder rechtliche Anspruchserfüllung wird nicht abgeleitet. Nicht ausgeführt wurden außerdem der Import im Windows-Zielsystem, WPF, PowerShell 5.1, WebView2 sowie Clipboard-/Shellintegration. Die vollständige globale Testsuite wurde nicht gestartet; die Auswahl der 13 vorhandenen Module richtet sich nach dem Prüfumfang.

## 7. Umfang des Antwortpatches

Der Patch enthält genau eine Änderung an einem bestehenden Datenfeld sowie diese beiden neuen Prüfberichte:

- `data/vocabularies.json`: Korrektur der `scope_note` bei `branch/tree`.
- `docs/BB_KOOP_VN_ZWEITPRUEFUNG_2026-12-11.md`.
- `docs/BB_KOOP_VN_ZWEITPRUEFUNG_2026-12-11.json`.

Alle anderen 1.447 exportierten Originaldateien sind SHA-256-identisch. PDFs, Quellenanker, Maßnahmen-, Requirement-, Fakt-, Regel-, Zahlungs-, Relations- und Assertion-IDs bleiben erhalten. Es gibt keine Löschungen, neuen Laufzeitwerkzeuge, Tests, Datenbanken, Browserkataloge oder Caches im Patch. Der mitgelieferte SCE-Builder verwendet das unveränderte Request-Manifest und das angeforderte ZIP-Format mit Deflate, Stufe 6.
