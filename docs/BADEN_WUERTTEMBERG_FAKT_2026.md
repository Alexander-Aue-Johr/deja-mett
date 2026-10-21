# Baden-Württemberg: FAKT II, Antragsjahr 2026

Stand: 21. Oktober 2026.

## Erfasster Umfang

Baden-Württemberg wurde wegen seiner zusammenhängenden amtlichen Quellenbasis
ausgewählt: Maßnahmenabschnitte, aktuelle Fördersätze, Nutzcodeliste,
Kombinationsmatrix und ergänzende Fachblätter sind öffentlich zugänglich.
Ausgangspunkt ist die [amtliche FAKT-II-Unterlagenseite](https://foerderung.landwirtschaft-bw.de/,Lde/1963212).

Erfasst sind **63 Datensätze**: 41 Grund- und Teilmaßnahmenpositionen einschließlich
der getrennten G1.1/G1.2 und der C3-Sammelposition sowie 22 ausdrücklich bezeichnete
C3-Rassevarianten. C3 ist ein Programmgruppen-Datensatz; es gibt **62 Blattmaßnahmen**.
Die aktuelle Erfassung umfasst **485 Auflagen, 880 strukturierte Fakten,
51 Regeln, 79 Prämienpositionen und 439 Klassifikationsaussagen**. Die Aussagen
verteilen sich auf CAPRI (121), JRC (155), JRC-CSP (117) und Eurostat-Tierkategorien
(46). Aussagen, projizierte Belege und eindeutige Klassen sind verschiedene
Zählgrößen; gemeinsame Auflagen werden nicht als zahlreiche kanonische Kopien gespeichert.

Maßgeblich ist die GA-Fassung vom **1. Juni 2026**, ergänzt um ausdrücklich
anwendbare Fachinformationen. Die Förderperiode 2023–2027, das Antragsjahr 2026,
das tatsächliche Dokumentdatum und das individuelle Bewilligungsjahr bleiben
unterschieden. Andere baden-württembergische Programme und historische Fassungen
sind damit noch nicht vollständig erfasst.

## Originalquellen und tatsächliche Prüfung

Die elf unveränderten Original-PDFs umfassen insgesamt 211 physische Seiten.
Die Quellenlektüre deckt die folgenden **127 physischen Seiten** ab. Sie belegt
die Erfassung der FAKT-II-Abschnitte, keine Vollprüfung sämtlicher anderer Programme
im umfangreichen Gemeinsamen Antrag und keine vollständige Formalisierung aller
administrativen Rechtsfolgen.

| Originalquelle | Tatsächliche Fassung | Gelesene physische Seiten |
|---|---|---|
| FAKT-II-Broschüre | 20.10.2025, für Antragsjahr 2026 | 1–47 |
| Erläuterungen und Ausfüllhinweise zum Gemeinsamen Antrag 2026 | 01.06.2026 | 1–5, 11, 50–80 |
| Übersicht der Maßnahmen und FAKT-Codes | 17.10.2025, Fördersätze 2026 | 1–2 |
| Nutzcodeliste für den FAKT-II-Förderantrag | 20.02.2026 | 1 |
| FAKT-II-Kombinationstabelle | 24.10.2025, für 2026 verlinkt | 1 |
| Häufige Fragen zu G-Maßnahmen | 21.12.2023, weiterhin amtlich verlinkt | 1–2 |
| Zweinutzungshühner: nicht abschließende Rassenliste | 11.09.2026 | 1–2 |
| Saatgutmischungen und Qualitätsvorgaben | März 2026 | 1–23 von 40 |
| Infoblatt FFH-Mähwiesen | Dezember 2024, für 2026 verlinkt | 1–2 |
| Nachweis der Kennarten bei ÖR 5 und FAKT II B3.2 | 31.03.2026 | 1–2 |
| Kennarten des artenreichen Grünlands | März 2025, für 2026 verlinkt | 1–8 |

Tabellen, Spalten und Fußnoten wurden zusätzlich an Seitenbildern geprüft, darunter
die Nutzcode- und Kombinationsmatrix sowie die Tierwohl-Flächen- und Gewichtstabellen.
Originaltitel, Herausgeber, Ausgabe, Original-/Downloadadresse, Abrufdatum,
SHA-256 und Seitengeometrie stehen in [documents.json](../data/documents.json).
Der jeweilige Prüfbereich steht in [classification_review.json](../data/classification_review.json).
Jeder verwendete Absatz besitzt eine Fundstelle mit physischer Seite und PDF-Rechtecken.
Gleichlautende Sätze auf derselben Seite behalten unterschiedliche Positionsanker.

## Fachliche Entscheidungen

- **A2/Heumilch:** Milcherzeugung und Silageverzicht sind belegt. Daraus entstehen
  keine unbelegten konkreten Tierarten. RGV-Vorgaben bleiben Besatzgrößen.
- **B1.2:** Das Stickstoffdüngeverbot enthält die ausdrückliche Ausnahme für
  Ausscheidungen weidender Tiere. Es ist keine allgemeine Erlaubnis zum Ausbringen
  anderer Wirtschaftsdünger. Umbruchlose Erneuerung wird als Bodenbearbeitungsregel
  erfasst, nicht als Grünlandumwandlung.
- **Nutzcodes:** Führende Nullen bleiben erhalten, etwa `020` und `049`.
  Schafweide-Codes sind zulässige Nutzungsoptionen. Sie erzeugen kein verpflichtendes
  Tierhaltungslabel. NC925 bleibt eine Biotop-Nutzungsoption; sein Tabellenwortlaut
  allein belegt keine pauschale Grünlandklasse. Die sieben E15-Optionen besitzen
  jeweils ihren eigenen Tabellenzeilenbeleg und sind als Alternative verbunden.
- **C3:** Nur die belegten gemeinsamen Erhaltungs- und Berechnungsregeln werden
  vom tatsächlichen Maßnahmen-Parent übernommen. Ein Rassen-Untercode erhält
  keine Tierarten anderer Untercodes. Bei C3.3.4 und C3.3.6 bestätigt die
  Maßnahmenübersicht die Zuchteberprämie; die abweichende Bezeichnung „Zuchtsau“
  im GA-Zahlungssatz bleibt im Originaltext sichtbar.
  Die Pferdeabbildung auf JRC-CSP OANI ist ausdrücklich eine qualifizierte
  Ableitung aus dokumentierten Equidenfällen der v3-Codequelle, keine vollständige
  Definition dieser Restklasse.
- **D2:** Einführungs-, Beibehaltungs- und Kombinationssätze bleiben getrennte
  Zahlungsvarianten. Die Matrix nennt bei ÖR-4-Kombination für Grünland 380 bzw.
  190 Euro/ha. Ausgenommene Aquakultur/Bienenhaltung wird nicht als Fördergegenstand
  klassifiziert. Nutzcodebereiche werden nicht in ungenannte Einzelcodes zerlegt.
- **E/F:** Schädlingsbezogene Insektizidbeschränkungen sind keine pauschalen
  Insektizidverbote. E12 betrifft Fungizidverzicht bis EC49. E14/E15 erhalten
  keine unbelegte gemeinsame Ackerlandklasse. F4 belegt Strip-Till;
  Direktsaat ist ausdrücklich ausgeschlossen.
- **G:** Gewichts-, Alters- und Haltungsvarianten bleiben an eigene Bedingungen
  gebunden. G3.3 verlangt 90 Tage **oder** 1,5 kg. G6 hat nach aktueller GA
  mindestens 25 kg durchschnittliches Ausstallgewicht, keine fortgeschriebene
  historische 35-kg-Obergrenze. Beträge je 100 Tiere bleiben in dieser Einheit.
  Erst-/Folgeantrag und Jahresdurchschnittsbestand gelten nur für die ausdrücklich
  genannten G-Gruppen.

Allgemeine Vorschriften, Anlagen, eigene Aussagen und tatsächliche Maßnahmen-Parents
verwenden den bestehenden gemeinsamen Kontextvertrag. Standortvoraussetzungen,
FIONA-Kulissen und Genehmigungen beschreiben keine behaupteten Eigenschaften eines
konkreten Betriebs. Die fachliche Zuordnung ist maschinell überprüft; eine
menschliche Freigabe wird nicht behauptet.

## Drei eng begrenzte offene Originalfragen

| Maßnahme | Gesicherter Teil | Noch zu klären |
|---|---|---|
| E14 | Biomassemischung, Bewirtschaftung und Prämie | GA S.67 nennt das Ende nach der Ernte im vierten Folgejahr; GA S.51 nennt drei Jahre für neue Bewilligungen 2026. Die Anwendung des Spezialhinweises benötigt amtliche Klarstellung. |
| F3 | Precision-Farming-Anforderungen und Prämie | GA S.69 nennt „20.01.2026“ für Unterlagen nach Ablauf des Antragsjahres. Es wird weder eigenmächtig 2027 eingesetzt noch eine Ausschlussfrist behauptet. |
| G2.2 | Die ausdrücklich angegebenen Gewichtsintervalle und Platzanforderungen | GA S.71 ordnet den Grenzpunkt genau 120 kg mit „unter“/„über“ nicht eindeutig zu. Die Regel der Einstiegsstufe wird nicht übertragen. |

Diese Fragen stehen mit ihren konkreten Quellen unter **Quellenergänzungen & offene
Fragen**. Sie entwerten die übrigen belegten Angaben der Maßnahmen nicht. Neun
weitere Programmabschnitte des GA-Dokuments sind nur als Importvormerkung verzeichnet;
sie erscheinen nicht als neue Maßnahmen in Suche, Matrix oder CSV.

## Anwendung und Übertragung

Bundeslandauswahl, Maßnahmenkarten, Detailansichten, Quellenaktionen und relationale
Abbildung verwenden denselben kanonischen Bestand. Das SQL-Labor baut beim ersten
Aufruf eine lokale, lesbare SQLite-Abbildung und erneuert sie bei geänderten Quelldaten.
Es schreibt keine Änderungen in die kanonischen Dateien zurück.

Die neuen PDFs werden im SCE-Patch als verifizierte Downloadoperationen geliefert.
Das bereits vorhandene `download_source_pdfs.py` berücksichtigt sie ebenfalls
automatisch anhand der Dokumentmetadaten. `python download_source_pdfs.py --check`
prüft ihre lokale Verfügbarkeit und Prüfsummen ohne Download oder Überschreiben.

Die dauerhaften BW-Regressionen stehen in
[test_bw_fakt_2026.py](../tests/test_bw_fakt_2026.py); der reguläre Katalogbau prüft
Schema, Quellen, Anwendbarkeit und Klassifikationskontext einschließlich PDF-Hashes.

## Ausgeführte Abnahme

- Katalogbau mit Schema-, Quellen-, Kontext- und PDF-Prüfsummenvalidierung:
  bestanden; alle 50 aktuell katalogisierten PDFs vorhanden und geprüft.
- Python: 409 Tests aus allen 34 Testdateien bestanden, keine übersprungenen
  Tests. Die Dateien liefen in getrennten Prozessen mit vollständigen
  Abschlussmeldungen, einschließlich der HTTP-/TLS-Servertests.
- JavaScript: 529 Tests bestanden, keine übersprungenen Tests.
- Tatsächlicher Chromium-Browser: acht BW-Prüfgruppen und 16 Abfragelabor-
  Prüfgruppen bestanden. Dazu gehören sämtliche BW-Ergebnis-IDs, eigene und
  geerbte Labels, Quellenwechsel, PDF-/JSON-Aktionen, Nutzcode `020`, SQLite-
  Aufbau und Cache, Schreibschutz, Tastatur sowie das schmale Layout.

Die Browserprüfung erfolgte unter Linux mit Chromium. Eine zusätzliche native
Windows-/VS-Code-Abnahme und eine vollständige manuelle GPU-/3D-Rundprüfung
wurden für diese Erweiterung nicht wiederholt. Vorhandene Modelle, lokale Tasks
und Serverkonfigurationen sind unverändert; ihre relevanten Regressionstests
bleiben Bestandteil der bestandenen Suiten.
