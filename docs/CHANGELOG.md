# Deja METT – Changelog

## Rheinland-Pfalz vom 21.10.2026 zur Katalogversion 0.10

Vier landwirtschaftliche GAP-SP-Programmteile ergänzt: Umwandlung einzelner
Ackerflächen in Grünland, extensive Grünlandbewirtschaftung im Unternehmen,
biotechnische Pflanzenschutzverfahren im Weinbau sowie Saum- und Bandstrukturen
im Ackerbau. Damit sind 643 Maßnahmenfassungen aus elf Bundesländern
durchsuchbar. Zahlungsalternativen und zehn Saatmischungen bleiben innerhalb
der jeweiligen Maßnahme; alle vorhandenen Datensätze bleiben erhalten.

Acht amtliche Original-PDFs mit 96 Seiten, 92 Auflagen-/Kontextabschnitte,
270 strukturierte Fakten, 49 Regeln und 257 Quellenanker ergänzen den Bestand.
49 Klassifikationsvorschläge bleiben nicht menschlich freigegeben.
23 Kombinationsrelationen trennen Flächen- und Betriebsbezug, höhere Einzelprämie
und Bemessungsregeln. Quellenwidersprüche und das 2026 fehlende Erstantragsangebot
für diese Programme sind ausdrücklich dokumentiert.

Die Quelleneinheiten Triebe/m² und ha/Tier sind ergänzt. Fachliche Regressionen
und der erweiterte Länder-Browsertest prüfen die neue Integration.
[Quellen, Erfassung, Grenzen und Prüfstand](RHEINLAND_PFALZ_GAP_2026.md).

## Ländererweiterung vom 21.10.2026 zur Katalogversion 0.10

Niedersachsen, Sachsen und Schleswig-Holstein ergänzen den bisherigen Bestand
um 73 Datensätze. Niedersachsen umfasst 24 AUKM-Verfahren, Sachsen 44 Codes
einschließlich der tatsächlichen GLB-Varianten und EA_PSM, Schleswig-Holstein
fünf GAK-Vertragsmuster. Damit sind 619 Maßnahmenfassungen aus sieben
Bundesländern durchsuchbar; fünf vorhandene Platzhalter bleiben ausgeschlossen.

Amtliche Original-PDFs, deren Fassungen und Prüfsummen, echte Quellenrechtecke,
strukturierte Kernfakten, anwendbare gemeinsame Bestimmungen und bedingte
Klassifikationen sind ergänzt. Fristen, Prämienvarianten, Ökolandbau-Abzüge und
Bewirtschaftungsalternativen bleiben an ihren konkreten Quellen gebunden.
Laufende Verpflichtungen werden von neuen Antragsmöglichkeiten unterschieden.
Quellenwidersprüche und individuelle fachliche Festlegungen bleiben sichtbar.

Für die niedersächsische GN-4-Zahlung wird die eigenständige Einheit je Hektar
und Punkt unterstützt. Sie wird nicht in einen pauschalen Hektarsatz umgerechnet.
Fachliche Regressionen und ein Browserdurchlauf prüfen die Länderfilter,
PDF-/JSON-Verbindungen und die Aufnahme in das Abfragelabor.

[Umfang, Originalquellen und Prüfungen](BUNDESLAENDER_ERWEITERUNG_2026.md).

## Ergänzung: Zweisprachige Taxonomien und 3D-Navigation

Deutsche und englische Labels für alle 874 Taxonomieknoten ergänzt. Die
Sprachwahl DE | EN steht in den Klassifikationsfiltern und im Taxonomiefenster
bereit und wird je System gespeichert. Beide Sprachen sind durchsuchbar.

JRC und CAPRI erhalten eine umschaltbare 2D-/3D-Ansicht: 18 JRC-Abschnitte (Sections) mit ihren
Klassen der Stufen 1–3 sowie zwölf getrennte CAPRI-Tabellen-/Namensraumbereiche
bilden zyklisch navigierbare Tiefenebenen. CAPRI-Gruppen werden als kompakte
Kartenraster dargestellt; gleiche Kürzel verlinken auf ihre jeweiligen
Definitionen. Maus- und Tastaturbedienung, Auswahlmarkierungen, Belegnavigation
und reduzierte Bewegung sind berücksichtigt. JRC-CSP bleibt in 2D.

[Bedienung und Pflege des Übersetzungskatalogs](TAXONOMIE_ANSICHT.md).

## Wartungsnachtrag 10.3.0 zur Katalogversion 0.10

Freigegebene JRC-CSP-Korrekturen aus 61 Vergleichszeilen für 46 Maßnahmenfassungen übernommen (90 Codes ergänzt). Sichtbare Tierartsegmente und konkrete Hüteschafhaltung in fünf Auflagen; A32-Zeit-/Nutzungsdeutungen korrigiert. Linux-/SSH-Task und HTTPS-Task mit Portabfrage, direkter TLS-Start, statische nginx-Site und Proxy-/systemd-Alternativen. Original-PDFs, Auflagentexte und CAPRI-/JRC-Kategorien erhalten. Details (Git-Historie) und [HTTPS-Einrichtung](HTTPS_LINUX.md).


Die Entwicklung des Maßnahmenkatalogs von 0.1 bis 0.10.

Die Katalogversionen 0.1 bis 0.10 entsprechen den bisherigen Projektständen V1 bis V10. Die Historie wurde aus dem gemeinsamen Arbeitsverlauf und den erhaltenen Änderungsberichten zusammengestellt. Die erste Fassung ist über den Rückblick auf den Ausgangsstand dokumentiert. Die Versionsnummer bezeichnet den Bearbeitungsstand der Daten; Förderperiode und Dokumentfassung bleiben eigene Angaben.

Die aktuelle Katalogversion ist **0.10**. Die Werte werden als Text gespeichert: `0.10` ist die zehnte Fassung dieser Reihe. Die technischen Versionsangaben früherer Projektberichte behalten ihre ursprüngliche Schreibweise.

## 0.10 – Faktsegmente und gezielte Klassifikationsfilter

Die Verbindung zwischen einem angezeigten Fakt und seinem gespeicherten JSON wird genauer. Klassifikationsfilter nutzen die vorhandenen fachlichen Unterschiede und die JRC-Hierarchie.

- Abgerundete Faktchips in einzeln bedienbare Segmente aufgeteilt. Klick öffnet den Gesamtfakt im JSON; Hover und Tastaturfokus markieren das genaue Teilfeld, etwa Subject-Label, Operator, Wert oder Einheit.
- Klassifikationskategorien einzeln auf sinnvolle Unterfilter geprüft. Zusätzliche Filter erscheinen ab elf Ausgangstreffern, wenn passende belegte Unterscheidungen vorhanden sind.
- JRC-Elternkategorien schließen standardmäßig Unterkategorien ein. Die Suche lässt sich auf direkt zugeordnete Einträge begrenzen.
- Checkboxen erlauben mehrere Werte je Unterfilter: ODER innerhalb eines Felds, UND zwischen Feldern desselben Belegzusammenhangs.
- Kleine Code-Tags für CAPRI, JRC und JRC-CSP in den Maßnahmeneinträgen ergänzt.
- Gemeinsam geregelte Gegenstände als subject.items erfasst; Ausnahmen mit ihrem Bezug gespeichert. Bedingte Ausnahmen sind mit conditional gekennzeichnet und farblich erkennbar.
- Unvollständige Fakten und einzelne Klassifikationen an den Originalbelegen korrigiert. Dokumentierte Ausnahmen, geprüfte Abschnitte ohne dokumentierte Ausnahme und ungeprüfte Angaben bleiben unterscheidbar.

**Belege und Einzelheiten**

- Änderungs- und Prüfbericht V10 (Git-Historie)
- Gezielte Fakten- und Quellenkorrekturen (Git-Historie)
- [Kategorien, Hierarchie und passende Unterfilter](../data/classification_filter_policy.json)

### Nachtrag zur Katalogversion 0.10

Versionskennzeichnung, Entwicklungshistorie und zusätzliche Werkzeuge zur Datenpflege.

- Alle Maßnahmendatensätze erhalten das Textfeld version mit dem Wert 0.10. Der Wert beschreibt ihren gespeicherten Katalogstand.
- Eine eigene Changelog-Seite fasst die bisherigen zehn Projektstände zusammen und verweist auf die erhaltenen Detailberichte.
- Ein schaltbarer Entwicklermodus ergänzt Filter für Maßnahmenversion, gespeicherte Subject-Kennungen wie plot_area und den Abdeckungshinweis coverage_note.
- Mehrfach-Faktlisten auf doppelte Aussagen geprüft und nachgewiesene Dubletten zusammengeführt. Die Subject-Auswahl orientiert sich an den bereits verwendeten strukturierten Begriffen. Ursprüngliche Fakten bleiben mit ihrer Nachfolger-ID in der Datenhistorie erhalten; unterschiedliche fachliche Aussagen bleiben getrennt.

**Belege und Einzelheiten**

- [Gespeicherte Versionshistorie](../data/changelog.json)
- [Lesbare Versionshistorie und Bedienhinweise](CHANGELOG.md)
- Prüfung mehrfacher Fakten und begründete Zusammenführungen (Git-Historie)

## 0.9 – Abgleich von Tierfiltern und Klassifikationen

Abweichende Trefferlisten wurden mit den Quellen verglichen und entweder korrigiert oder einzeln begründet.

- Tierart Ziege ODER Schaf und JRC-CSP SHGT gegeneinander geprüft. Fehlende belegte Tierattribute und Klassifikationen ergänzt, sodass beide Abfragen dieselben 19 Maßnahmenfassungen finden.
- Den Vergleich auf alle vorhandenen CAPRI- und JRC-CSP-Kategorien ausgeweitet und die betroffenen Maßnahmen mit ihren Quellenstellen dokumentiert.
- Fehlende Zuordnungen eigener historischer Übersichtsfassungen und belegter Flächen- oder Tierarten ergänzt.
- Einzelne Fakten, Belege und Geltungsbereiche korrigiert, darunter Mahd ODER Hüteschafhaltung sowie die maßnahmenspezifische Streuobst-Sanktionsdefinition.
- Begründete Unterschiede zwischen einer Tiernennung in einer Auflage und einem positiv belegten Fördergegenstand erhalten, etwa bei einem ausdrücklichen Beweidungsverbot.

**Belege und Einzelheiten**

- Änderungen V9 (Git-Historie)
- Vergleichslisten und Einzelfallbegründungen (Git-Historie)

## 0.8 – Drei Klassifikationssysteme und CSV-Export

JRC-CSP ergänzt CAPRI und JRC. Beleggebundene Klassifikationsbezüge erschließen einzelne Auflagen; die gefilterte Auswahl lässt sich tabellarisch exportieren.

- Die Bereiche als CAPRI – Modellkategorien, JRC – Landwirtschaftliche Praktiken und JRC-CSP – Flächen- und Tierkategorien benannt.
- Die beigefügte JRC-CSP-Codeliste mit ihren 14 unveränderten Codes und Quellenangaben eingebunden.
- Klassifikationsbezüge mit Fakten und Regeln verknüpft. Eine verbotene Tätigkeit bleibt unter ihrem Praxiscode auffindbar und behält ihre Bedeutung als Verbot.
- Zusätzliche Klassifikationsfilter aus vorhandenen belegten Eigenschaften ergänzt; mehrere Einschränkungen müssen innerhalb desselben Belegzusammenhangs passen.
- Hauptzuordnungen und facettierte Auflagenbezüge mit eigener PDF- und JSON-Navigation in der Detailansicht getrennt gezeigt.
- CSV-Export der gesamten gefilterten Maßnahmenauswahl auf Maßnahmen- und Kombinationsseite ergänzt: eine Zeile je Maßnahme, kurze Felder und drei eigene Code-Spalten.

**Belege und Einzelheiten**

- Änderungen V8 (Git-Historie)
- [Klassifikationsmodell und Facetten](KLASSIFIKATIONEN_UND_FACETTEN_V8.md)
- [Ursprüngliche JRC-CSP-Codeliste](sources/jrc_csp.json)

## 0.7 – Gemeinsame Filter und verständliche Bezüge

Maßnahmen und Kombinationen verwenden dieselben erweiterten Filter. Typisierte Bezüge und sichtbare UND/ODER-Gruppen machen komplexere Suchen verständlicher.

- Die erweiterten Maßnahmenfilter auch auf der Kombinationsseite verfügbar gemacht; die gefilterte Auswahl begrenzt beide Matrixachsen.
- Neue Bedingungszeilen beginnen mit Alle Merkmale und wirken erst nach einer Auswahl.
- Deutsche kontrollierte Anzeigebegriffe ergänzt und echte Synonyme wie buffalo und water_buffalo zusammengeführt. Fachlich unterschiedliche Untergruppen bleiben erhalten.
- Bedeutung, Merkmal und weitere vorangehende Auswahlen begrenzen die nachfolgenden Angebote auf tatsächlich passende Fakten.
- Subject-Bezüge nach Themen gruppiert und unter subject.normalized um eindeutig benannte Rollen wie Tätigkeit, Gegenstand und Messbereich ergänzt. Der genaue Originalbezug bleibt erreichbar.
- Anklickbare UND/ODER-Verbinder mit sichtbarer Gruppierung und Vorrang von UND eingeführt; Jahresdaten und gespeicherte Filterlinks bleiben lesbar.

**Belege und Einzelheiten**

- Änderungen V7 (Git-Historie)
- [Subject-Rollen, Begriffe und Filterlogik](BEZUEGE_UND_FILTER_V7.md)

## 0.6 – Schnellere Quellenansicht und bereinigte Alteinträge

Wiederholte Quellenaufrufe verwenden vorhandene Ansichten weiter. Mehrteilige Belege pulsieren gemeinsam; überholte Zusammenfassungen bleiben als nachvollziehbare Datenhistorie erhalten.

- Identische PDF-Aufrufe teilen laufende Ladeanforderungen und behalten gerenderte Seiten, Markierungen und Zoom. Weitere Seitenmarkierungen entstehen beim Blättern.
- Die Hervorhebung auf alle Rechtecke einer logischen Quelle ausgeweitet, einschließlich Einleitung, Haupttext und Seitenfortsetzung.
- Wiederholte JSON-Aufrufe behalten den geöffneten Baum und teilen identische Ladeanforderungen.
- Nachgewiesene ältere Zusammenfassungen und Sammelauflagen durch quellentreue Nachfolger abgelöst. Archivierte Originaleinträge sind über Datenhistorie weiter zugänglich.
- Vermischte Variantenauflagen und einzelne fehlerhafte Mengen-, Zeit- oder Flächenbezüge korrigiert; bestehende Auflagenpositionen und Quellen bleiben nachvollziehbar.

**Belege und Einzelheiten**

- Änderungen V6 (Git-Historie)
- Quellentreue und Ablösung älterer Einträge (Git-Historie)
- Analyse wiederholter PDF-Aufrufe (Git-Historie)

## 0.5 – Eigene, geerbte und gemeinsame Auflagen

Der Geltungsbereich einer Auflage wird ausdrücklich gespeichert und in getrennten Listen gezeigt. Der Windows-Starttask erhält eine robustere Interpreterauswahl.

- Die Reiter Diese Maßnahme, Direkter Parent und Gemeinsame Auflagen eingeführt; Herkunft und Zählung bleiben pro Bereich erkennbar.
- Jede Maßnahmen-Auflagen-Verknüpfung mit einem begründeten Geltungsbereich versehen. Eine bloße Kombinationsmöglichkeit erzeugt keine Vererbung.
- PDF-Rücksprünge öffnen auch den richtigen Auflagenreiter und führen zum konkreten Detail.
- Die gelieferten PDFs erneut auf fehlende und falsch zugeordnete Quellenstellen abgeglichen; unter anderem gemeinsame Richtlinienabschnitte und partielle historische Übersichtsfassungen ergänzt.
- Den Windows-Task von der direkten py-Voraussetzung auf START.bat und eine geprüfte Python-Suche umgestellt. Portabfrage und optionaler eigener Interpreterpfad bleiben verfügbar.

**Belege und Einzelheiten**

- Änderungen V5 (Git-Historie)
- Quellenabgleich und Geltungsbereiche (Git-Historie)

## 0.4 – Sidebarbild, Starttask und Quellenabgleich

Das bereitgestellte Deja-METT-Bild prägt die Sidebar. Ein VS-Code-Task fragt den Port ab; eine erneute Quellenprüfung ergänzt und präzisiert den Datenbestand.

- Das bereitgestellte Sidebarbild eingebunden und mit wiederholbarer Schiefertextur nach unten fortgeführt. Die doppelte Slogan-Fußzeile entfernt.
- Einen VS-Code-Starttask mit Portabfrage ergänzt.
- Die bereitgestellten PDFs auf Seitenebene mit dem Katalog abgeglichen und fehlende Teich-, Antragsteller-, Verfahrens- und allgemeine Angaben ergänzt.
- Vergleichsrichtungen, Termine, Bezugsflächen, Bedingungen und Fußnoten der Kombinationsmatrizen an ihren Quellen präzisiert.
- Mit dem Filter Betragsart Prämien, Zusatzprämien, Förderhöchstbeträge und Kürzungen unterscheidbar gemacht.
- Überholte Quellenrechtecke als historische Belege kenntlich gehalten; offene Einzelprüfungen bleiben unabhängig von der Seitensichtung sichtbar.

**Belege und Einzelheiten**

- Änderungen V4 (Git-Historie)
- PDF- und Datenprüfung V4 (Git-Historie)
- Herkunft des Sidebarbilds und der Textur (Git-Historie)

## 0.3 – Deja METT: Navigation bis zum einzelnen Detail

PDF, Dashboard und gespeichertes JSON werden miteinander verbunden. Einleitungen bleiben bei ihren Auflagen; Prüfstatus und neue Gestaltung verbessern die Orientierung.

- PDF-Markierungen führen zur zugehörigen Maßnahme und zum konkreten Dashboarddetail, das aufgeklappt, in den sichtbaren Bereich gescrollt und hervorgehoben wird.
- JSON-Knöpfe mit den tatsächlichen Dateipfaden und JSON Pointern ergänzt. Der Quellenbereich zeigt PDF und JSON unabhängig schaltbar und in verstellbaren Teilbereichen.
- Die Brotkrumennavigation mit Maßnahme, Bundesland und Förderperiode beim Scrollen sichtbar gehalten.
- Förderatlas in Deja METT umbenannt; Schiefer-, Kreide- und Emailleblautöne eingeführt und das frühere F-Zeichen entfernt.
- Zuvor faktfreie Absätze einzeln mit Fakten oder einem begründeten Prüfstatus versehen. Vollständigkeit der Strukturierung und dokumentierte Einzelprüfung bleiben getrennte Angaben.
- Einleitungen und Unterpunkte mit ihren getrennten Belegregionen zusammengeführt. Reine Überschriften erscheinen als unnummerierter Quellenkontext.
- Zeichenkodierung, verlorene Zeichen und einzelne falsch getrennte oder zugeordnete Textteile korrigiert.

**Belege und Einzelheiten**

- Änderungen V3 (Git-Historie)
- [Prüfstatus und semantische Abdeckung](PRUEFSTATUS_V3.md)
- Einleitungen, Fortsetzungen und Quellenreparaturen (Git-Historie)

## 0.2 – Genauere Belege und zusammenhängende Fakten

Quellenmarkierungen werden enger am Text ausgerichtet. Zusammengehörige Auflagen bleiben vollständig, erhalten mehrere strukturierte Fakten und lassen sich neben der PDF lesen.

- Bounding Boxes enger am zugeordneten Text ausgerichtet und identische Rechtecke im Viewer gemeinsam dargestellt.
- Fortgesetzte Sätze und getrennte Wortteile zu zusammenhängenden Auflagen verbunden; mehrere Belegregionen und vollständige lange Texte bleiben erhalten.
- Eine eigene Fakten- und Regelebene für Mengen, Einheiten, Vergleiche, Termine, Zeitspannen, Tätigkeiten, Modalitäten und logische Beziehungen ergänzt.
- Strukturierte Bedeutung aus den erfassten Fakten und Regeln darstellbar gemacht; noch nicht modellierte Textanteile und teilweise Strukturierung gekennzeichnet.
- Den PDF-Viewer als rechten, verstellbaren Bereich neben dem Dashboard angeordnet und unabhängiges Scrollen ermöglicht.
- Auswahlfelder für Bundesland, Förderperiode und Programm an den tatsächlich vorhandenen Datenbestand gebunden und unpassende Folgeauswahlen zurückgesetzt.

**Belege und Einzelheiten**

- Änderungen V2 (Git-Historie)
- [Ausgangsstand und Überarbeitung der Quellen](ERFASSUNG_UND_PRUEFUNG.md)

## 0.1 – Maßnahmenkatalog mit Originalquellen

Die erste Fassung des damaligen Förderatlas erschließt die bereitgestellten Maßnahmen-PDFs aus Bayern und Nordrhein-Westfalen in einem lokal startbaren Dashboard.

- Maßnahmenübersicht mit Suche sowie Übersichten für Bundesländer und Förderperioden angelegt; noch unbefüllte Bereiche für spätere Ergänzungen vorgesehen.
- Detailseiten für Titel, Maßnahmencode, Auflagen, Prämien und Varianten sowie CAPRI- und JRC-Zuordnungen aufgebaut.
- Dashboardangaben mit Original-PDFs und markierten Fundstellen verbunden. Farbkategorien unterscheiden die Auswahl und weitere zugeordnete Maßnahmenbeziehungen.
- Kombinationsübersichten je Bundesland und Förderperiode mit Maßnahmenlinks, Regeln und belegten Prämienbezügen bereitgestellt.
- Filter für Klassifikationen, Prämienbasis und Einheiten sowie erfasste Mengen-, Tier- und Zeitbedingungen ergänzt.
- Erweiterungen, Anpassungen und weitere Förderperioden derselben Maßnahmenfamilie miteinander verknüpft.

**Belege und Einzelheiten**

- [Rückblick auf den ursprünglichen Erfassungsstand](ERFASSUNG_UND_PRUEFUNG.md)
- Fortsetzung und ausdrücklich benannte Ausgangsfunktionen (Git-Historie)

Für die erste Fassung ist kein eigener V1-Änderungsbericht erhalten. Die Zusammenfassung stützt sich auf den ursprünglichen gemeinsamen Funktionsauftrag und die im V2-Bericht dokumentierten Ausgangsfunktionen.


## Nachtrag 10.4.0 zur Katalogversion 0.10

Klassifikationschips mit drei Quellen-/Taxonomieschaltflächen, modales vollständiges Taxonomieregister, Zoomen und Pannen, zugeordnete Knoten und Auflagennavigation. Kontextuelle Trefferzahlen und alle bestätigten Kategorien, inklusive deaktivierter Nulltreffer. Getrennte Suchbereiche Alles, Code, Titel und Auflagentext. Keine Änderungen an Maßnahmenzuordnungen oder Quellenboxen. Details und Quellenunsicherheiten: AENDERUNGEN_V10_4.md (Git-Historie).
