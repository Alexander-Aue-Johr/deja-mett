# BB/BE KULAP 2014 – Erfassung der Fassung vom 14.09.2020

**Ergebnis:** Die gelieferte Richtlinie ist auf allen 24 physischen Seiten einschließlich der vier Anlagen erschlossen und anschließend vollständig in beide Richtungen geprüft. Der Patch ergänzt **14 gemeinsame Maßnahmenfassungen für Brandenburg und Berlin**. Die fachliche Formalisierung bleibt **`partial`**, weil externe Anwendungsgrundlagen und einzelne mehrdeutige Quellenstellen offenbleiben.

**Prüfdatum:** 12.12.2026. Der Dateiname mit 11.12.2026 entspricht dem Auftrag und bezeichnet nicht das tatsächliche Prüfdatum. **SCE-Auftrag:** `a549cb0667eb404fbd7ddaab1734e9c8`.

## Quelle und historische Abgrenzung

Maßgeblich ist `doc-supp-bb-kulap-2014-fassung-2020`, Datei `sources/pdf/doc-supp-bb-kulap-2014-fassung-2020.pdf`: 284.714 Bytes, 24 physische Seiten, SHA-256 `fa9d0bd4539e6a0f3eeb976c5945f6e8148d46339fc7b6bf30b7cc4c8c691263`. Anfang, Seitenfolge und Ende mit Anlage 4 sind vollständig. Das Titelblatt bleibt physische Seite 1; Seite 2 trägt die gedruckte 2.

Fassung und Inkrafttreten sind **14.09.2020**, das im Original genannte Geltungsende ist **31.12.2023**. PDF-Erstellung am 23.09.2020 und PDF-Änderung am 24.11.2020 sind davon getrennt. Es handelt sich um KULAP 2014, nicht um eine heutige Antragsöffnung. Die gemeinsame Geltung für BB/BE ist mit `region_ids=["BB","BE"]` und primärem Land BB modelliert. Bestehende Fassungen 2007/2023/2024/2026 bleiben erhalten. [Original: Titelblatt und III.1.8, phys. S. 1/20.]

## Inhalt des Patches

Die Zahlen beruhen auf eindeutigen IDs: **14 Maßnahmen**, **414 Anforderungs-/Kontextdatensätze**, **703 Fakten**, **42 Regeln**, **43 Zahlungsdatensätze**, **576 Beziehungen**, **53 Klassifikationsvorschläge** und **1.593 Quellenanker**. Vier Applicability-Gruppen ordnen gemeinsame Inhalte ausdrücklich zu. Zahlungsalternativen und Obergrenzen sind eigene Datensätze; 43 bedeutet weder 43 additive Prämien noch 43 eigenständige Maßnahmen.

| Teil | Kanonische Maßnahmencodes | Gegenstand und Zahlungen |
|---|---|---|
| B | B1a–B1e | Ökolandbau auf fünf Nutzungsarten; Grundbeträge 209/210/415/750/665 EUR/ha/Jahr. Für c–e erhöhte Einführungssätze 935/1.275/1.125 unter den ausdrücklich erfassten Zeitbedingungen. |
| C | C1a, C1b | Ackerland als extensives Grünland: 270 EUR/ha/Jahr; dauerhafte Umwandlung: 1.300 EUR/ha/Jahr. |
| D | D1–D4 | D1-Grundbindung und Zusatzbindungen; D2-Terminalternativen einschließlich Natura 2000; fünf D3-Pflegevarianten; D4-Stauhaltung: 387 EUR/ha/Jahr. |
| E | E1 | Pflege extensiver Obstbestände: 6,50 EUR je gepflegtem Baum, mit getrennt belegtem jährlichem Zahlungsbezug. |
| G | G1, G2 | Pflanzengenetische Ressourcen einschließlich kleiner Partien; acht benannte Nutztierrassen in vier Tiergruppen, GVE-Zahlungen und bedingter Zusatz für genetisches Material. |

Alle Maßnahmen-IDs folgen `bb-2014-kulap-<code>-2020` mit kleingeschriebenem Code. Die vollständigen IDs, Varianten, Fakten-/Regel-IDs, Zahlungen, Beziehungen und Quellenstellen stehen im begleitenden JSON. Teil F entfällt im Original und erzeugt keinen Datensatz. [Original: Teil II, phys. S. 6–18.]

## Wesentliche Modellierungsentscheidungen

- **Gemeinsame Bedingungen:** 0,3 ha beziehen sich auf die einzelne Förderfläche, 2 GVE/ha auf die betriebliche LF im tatsächlich erfassten Anwendungsbereich. Die 250-EUR-Bagatellgrenze gilt je Unternehmen/Jahr/EU-Code. Allgemeine Begünstigte sind B–E zugeordnet; G hat eigene Begünstigtenkreise. Eine gemeinsame Anforderung erweitert nicht automatisch den Scope aller Fakten. [I.3–5, phys. S. 1–4; II.G, S. 16–18.]
- **Ökolandbau:** Die erhöhten Einführungssätze für c–e gelten ab Zahlungsjahr 2021 in den ersten zwei Verpflichtungsjahren. Ein zusätzlicher Eintrittsstichtag 2021 wurde nicht erfunden. Der Kontrollkostenzuschlag von 50 EUR/ha hat einen gemeinsamen Deckel von 600 EUR je Unternehmen/Jahr über sämtliche B-Nutzungsarten. Die fünf Zahlungsprojektionen erzeugen keine fünf Deckel. [II.B1.4, phys. S. 7.]
- **Bedingte Erlaubnisse:** Zulässige Düngung, Beweidung, PSM-Ausnahmen und behördliche Terminverschiebungen bleiben an ihre konkreten Varianten und Voraussetzungen gebunden. D1-Verzicht auf mineralischen Stickstoff ist nicht pauschal ein Verbot aller Mineraldünger. D2-Zeitfenster erzeugen keine zusätzliche Pflicht zu zwei tatsächlichen Nutzungen jährlich. [II.C/D, phys. S. 8–14.]
- **Moor und Obst:** D4 nennt ein Stauziel 10 cm unter mittlerem Gelände und eine bedingte Absenkung **um** 20 cm zwischen 1. Juni und 15. Oktober; keine erfundene Messpflicht oder jährlich neue Genehmigung. E1 erhält 40–100 Bäume/ha, Schnitt im ersten oder zweiten Verpflichtungsjahr, jährliche Unterwuchspflege bis 15. Juni und Baumzahlung. Die Ersatzpflanzungsbedingung in B wurde nicht aus dem bloßen Absterben eines Gehölzes abgeleitet. [II.D4/E1/B1, phys. S. 6/14–15.]
- **Genetische Ressourcen:** G1-Förderobergrenzen von 10 ha je Sorte und 100 ha je Betrieb sind weder Parzellengrößen noch Mindestflächen. Der 296-EUR-Kleinpartienzuschlag enthält keine ausdrücklich bestimmte Bezugseinheit; er bleibt mit `not_specified` und getrenntem 400-EUR-Betriebsjahresdeckel erfasst. Eine Formel aus 2007 wurde nicht übertragen. G2-Zuchtbuch-/Rassenzugehörigkeit wird nicht in unbelegte Alters- oder Geschlechtsklassen umgedeutet. [II.G, phys. S. 16–18.]
- **Verfahren und Rechtsfolgen:** Verpflichtungsbeginn, Verlängerung, Änderung, Übertragung, höhere Gewalt und Sanktionen sind getrennt. Bei höherer Gewalt wird aus einer Ausnahme keine pauschale Zahlungs- oder Sanktionsfreiheit. Die 15 Arbeitstage der Anzeige und die kalendertägliche Kürzung beim verspäteten Zahlungsantrag bleiben unterschieden. [I.4/6/7; III.1, phys. S. 2–5/19–20.]

## Vier Anlagen vollständig berücksichtigt

**Anlage 1, phys. S. 21:** 38 Zeilen × 28 Spalten ergeben **1.064 geprüfte Zellen**. Zahlen, Striche, Dreiecke, Füllfarben, Überschriften und Legende wurden gegen das Original gelesen und unabhängig erneut geprüft. 867 Strichzellen werden durch 147 negative Faktgruppen erfasst. 576 konkrete Beziehungen enthalten 523 Unvereinbarkeiten und 53 positive Kombinationen; interne Varianten werden zusätzlich durch Fakten ohne künstliche Selbstrelation modelliert. 27 Diagonalwerte belegen nur die passende Einzelzahlung. Weiße Leerzellen und 13 gerichtete Strich/Leer-Asymmetrien werden nicht in unbelegte Erlaubnisse oder Verbote umgedeutet. Gelbe Leerzellen erlauben die bezeichnete Kombination, lassen aber den eindeutigen Betrag offen. Beträge werden nicht um später einsetzende Öko-Zuschläge ergänzt.

**Anlage 2, phys. S. 22:** Dauergrünland-/Dauerkulturdefinitionen und alle ausdrücklich genannten Nichtförderfähigkeiten sind erfasst. Die Fünfjahresdefinition wird nicht als pauschale Vorjahresnutzung für C eingesetzt.

**Anlage 3, phys. S. 23:** 27 Tierkategorien mit 44 Faktoren: 17 Kategorien jeweils mit RGV und GVE, 10 nur mit GVE. Kategorie, Altersgrenze und alternative Mastphasen bleiben erhalten; Mutterschafe haben ihren eigenen Zeilenbeleg ohne hinzugefügte Altersgrenze.

**Anlage 4, phys. S. 24:** Historische Kontakte, Anerkennung kleiner Partien, artspezifische Mindestabstände und höchstens erlaubter Besatz je 150-m²-Prüfstreifen sind erfasst. Der 40-cm-Trennstreifen für übrige Selbstbefruchter ist eine genügende Alternative, keine zusätzliche allgemeine Pflicht. Die Anlage ist keine vollständige externe Förderartenliste.

## Prüfung, Klassifikationen und Grenzen

Vor dem Datenvergleich entstand ein Quelleninventar. Nach der Erfassung erfolgten getrennte Vollprüfungen Quelle→Daten und Daten→Quelle sowie unabhängige Gegenprüfungen aller Komponenten. Bestätigte Fehler wurden korrigiert, darunter ein falscher Mutterschaf-Zeilenbeleg, eine zu weite Ersatzpflanzungspflicht, ein ungesicherter Jahresbezug, die D2-Nutzungsfrequenz und der Flächenbezug der G1-Obergrenzen. Die endgültigen Komponenten wurden erneut geprüft.

Die 53 JRC-/CAPRI-Zuordnungen beruhen auf gelesenen Primärdefinitionen einschließlich relevanter Eltern-/Nachbarklassen und Namensräume. Sie bleiben **`proposed`**, menschlich **`not_reviewed`**. Beispielsweise bedeutet jährliche Kulturartenvielfalt keine belegte Fruchtfolge; ein betrieblicher Tierbesatz ist keine Weidetierdichte auf dem Schlag. Die historische Öko-Rechtsgrundlage bleibt trotz jüngerer JRC-Definition erhalten. Die JSON-Datei dokumentiert Quellen, Entscheidungen und verworfene Kandidaten.

| Tatsächlich ausgeführte Prüfung | Ergebnis |
|---|---|
| `python -B -m tools.build_catalog --check --verify-pdfs` | 21 unveränderte Altfehler zu fehlenden Tiermodell-Assets; **0 zusätzliche Fehler**. Der Gesamtlauf bleibt Exit 1. |
| Vollständiges Katalogschema | 97 bereits vorhandene Fehler; Vergleich über stabile Datensatz-/Fakt-IDs, keine zusätzlichen Fehler. |
| 14 vorhandene Testmodule | 161 Tests: 158 bestanden, dieselben 3 bereits im Ausgangsstand fehlgeschlagen; keine zusätzlichen Fehlschläge. |
| Neue Quellenanker gegen frisch geöffnete PDF | 1.593 Anker, 10.556 Originalwortruns, 758 Belegspannen und 87 geometrische Leerzellanker; 0 Fehler. |
| Mehrländer-/relationale Projektion | 14 gemeinsame Maßnahmen, 28 Regionsverknüpfungen, Berlin-Abfrage mit allen 14, BB/BE ohne Duplikate; SQLite-Integrität geprüft. |
| Bestehende Textheuristik | Mit 8.084 aktiven Anforderungen kalibriert; alle 414 neuen Anforderungen geprüft, 24 Verdachtsfälle am Original entschieden, kein bestätigter Vermischungs-/Abbruchfehler. |
| Erhaltungsprüfung | 1.450 Originaldateien verglichen: 1.442 byteidentisch, nur 8 erwartete JSON-Dateien geändert; sämtliche 265 PDFs unverändert. Bestehende Datensätze in erweiterten Tabellen unverändert. |

Die drei Testfehlschläge betreffen `test_complete_coverage_vocabularies_and_linked_facets_validate`, `test_schema_is_idempotent_and_validates_actual_index` und `test_current_inventory_covers_every_source_and_measure`. Sie sind keine erfolgreiche Gesamtprüfung. Browser-/Endnutzerprüfung, SCE-Desktopimport, WPF, PowerShell 5.1, Shell-/Clipboard-Integration und WebView2 wurden nicht ausgeführt.

Offen bleiben insbesondere konkrete Kulissen und Bescheide, historische externe Rechtsinhalte, die G1-Arten-/Sortenliste und Anerkennungen, G2-Erhaltungszuchtprogramme sowie die vollständige externe Natura-Grundlage. Quellenfragen betreffen den 296-EUR-Bezug, einzelne Vor-/Folgejahresformulierungen, Equiden genau 6 Monate, C1b↔Ba, D2 „vor“ gegenüber „bis“ 15. Juni und die offenen Matrixzellen. Der Patch bewahrt diese Grenzen; es gibt keine aktuelle Förderzusage und keine menschliche oder behördliche Freigabe.

## Lieferung und Einstieg

Der SCE-Patch enthält 8 Änderungen an vorhandenen kanonischen JSON-Dateien, 14 neue Maßnahmendateien und diese beiden Berichte. Keine Löschungen, zusätzlichen PDF-Dubletten, Laufkataloge, Datenbanken, Werkzeuge oder Schemaänderungen. Die einzige Vokabularergänzung ist die ausdrücklich fehlende Bezugseinheit `not_specified`.

Einstieg: `data/measures/bb-2014-kulap-*-2020.json`; vollständiger Prüfindex: `docs/BB_KULAP_2020_ERFASSUNG_2026-12-11.json`. Die JSON-Übersicht enthält die tatsächlichen IDs je Teil/Unterprogramm/Variante, Zahlungen, alle 1.064 Matrixzellen, Umrechnungsfaktoren, Quellenstellen, Prüfdeckung und offene Abhängigkeiten. Die gelieferten 24 PDF-Seiten haben keine unbearbeiteten Abschnitte; die Formalisierung bleibt aus den genannten Gründen `partial`.
