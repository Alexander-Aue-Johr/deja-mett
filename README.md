# Deja METT

Lokales Dashboard für Agrarumwelt-, Klima- und Vertragsnaturschutzmaßnahmen aus
mehreren Bundesländern. Die Bundesländerübersicht zeigt den tatsächlich erfassten
Bestand. Der Katalog enthält bearbeitbare JSON-Daten,
Quellenverweise auf Original-PDFs und einen offline nutzbaren PDF-Viewer.

Die Ausgangsauswahl umfasst 18 Maßnahmen-PDFs mit zusammen 306 physischen
Seiten. Gezielt erschlossene Ergänzungsquellen stehen separat unter
**Quellenergänzungen & offene Fragen**. Der aktuelle Quellenzugang und die tatsächlich durchgeführte Prüfung
stehen in `data/classification_review.json`; der Build berechnet daraus die
Abdeckung je Dokument und Maßnahmenfassung. Gespeicherter Textauszug und neue
Original-PDF-Prüfung bleiben dabei getrennt. Der reguläre Build kontrolliert das
Vorhandensein der Originale, `--verify-pdfs` zusätzlich ihre SHA-256-Prüfsummen.

Baden-Württemberg ist mit **FAKT II, Antragsjahr 2026** erfasst: 63 Datensätze
einschließlich der C3-Sammelposition und ihrer 22 Rassevarianten. Umfang,
Originalfassungen und verbleibende Detailfragen erklärt
[Baden-Württemberg: FAKT II 2026](docs/BADEN_WUERTTEMBERG_FAKT_2026.md).

Hessen ist mit **HALM 2, Richtlinie 02.06.2025 und Quellenstand 2026** ergänzt:
30 Datensätze einschließlich der drei tatsächlichen Grundmaßnahmen C.1, D.1
und H.1 sowie ihrer zwölf Varianten. Quellen, strukturierte Nutzcodes und
konkrete Grenzen der Erfassung stehen unter
[Hessen: HALM 2](docs/HESSEN_HALM2_2026.md).

Niedersachsen ist mit **AUKM, Antragsstand 2026** ergänzt: 24 Maßnahmen,
einschließlich ausdrücklich gekennzeichneter bestehender Verpflichtungen für
2026 nicht angebotene Verfahren. Varianten und Zuschläge stehen innerhalb
der jeweiligen Maßnahme. Gemeinsame Dokumente mit Bremen und Hamburg erzeugen
keine zusätzlichen Landesbestände.
[Niedersachsen: AUKM 2026](docs/NIEDERSACHSEN_AUKM_2026.md).

Die historische **NiB-AUM-Fassung vom 01.03.2021** ist mit ihrem vollständigen
Dokumentinventar BV, AL, BS, GL, BB und NG erschlossen: 43 Einträge einschließlich
der sieben Sammelgruppen. Die Anlagen werden in ihrer zeitlich passenden
Fassung zugeordnet; individuelle Pläne und Entscheidungen bleiben als solche
offen. [NiB-AUM 2021: Quellen und Umfang](docs/NI_NIB_AUM_2021.md).

Sachsen ist mit **FRL AUK/2023, Quellenstand 2026** ergänzt: 44 Datensätze
für 18 AL-, 18 GL- und sieben GLB-Codes sowie EA_PSM. Verpflichtungsbeginn,
Auszahlungsjahr, verkürzte Laufzeiten und der geschlossene GLB-Neueinstieg
bleiben getrennt. [Sachsen: AUK 2026](docs/SACHSEN_AUK_2026.md).

Schleswig-Holstein ist mit **fünf GAK-Vertragsnaturschutzmustern** ergänzt:
Wertgrünland, Grünlandlebensräume, Umwandlung von Ackerland, Halligprogramm
und Rastplätze für wandernde Vogelarten. Grundlage sind die Kurzinfos vom
11.03.2026 und die jeweils zugeordneten Richtlinien.
[Schleswig-Holstein: Vertragsnaturschutz](docs/SCHLESWIG_HOLSTEIN_VNS_2026.md).

Die erste Ergänzungsrunde brachte **73 zusätzliche Datensätze**. Ihre Auswahl,
Erfassungsgrenzen und Prüfungen stehen im
[ersten Erweiterungsbericht](docs/BUNDESLAENDER_ERWEITERUNG_2026.md).

Brandenburg ist in der zweiten Runde mit **fünf Förderprogrammen der AUKM-Richtlinie
vom 31.03.2026** ergänzt: naturschutzorientierte Grünlandbewirtschaftung, Beweidung
und Ackernutzung, Streuobstpflege sowie großkörnige Leguminosen. Varianten und
Zuschläge bleiben innerhalb ihres Förderprogramms. Die gemeinsam geltenden
Unterlagen begründen keinen zusätzlich angelegten Berliner Bestand.
[Brandenburg: AUKM 2026](docs/BRANDENBURG_AUKM_2026.md).

Sachsen-Anhalt ist mit **acht MSUL-Bindungscodes für den Verpflichtungsbeginn 2027**
ergänzt: MS10–MS14, MS20, MS21 und MS30. Die amtlichen Merkblätter von 2026
unterscheiden neue Blühverpflichtungen von den ausschließlich angebotenen
Erweiterungen für Grünland und Obstbestände. Die dokumentierte Antragsfrist für
den Verpflichtungsbeginn 01.01.2027 ist bereits abgelaufen.
[Sachsen-Anhalt: MSUL 2027](docs/SACHSEN_ANHALT_MSUL_2027.md).

Mecklenburg-Vorpommern ist mit **sieben Verpflichtungsvarianten der extensiven und
naturschutzgerechten Dauergrünlandbewirtschaftung** ergänzt. Grundlage sind die
Richtlinie vom 14.12.2023 mit dokumentierter Berichtigung und amtliche Hinweise
zum Agrarantragsverfahren 2026. Die zwei Zuschläge, bedingte Prämienabzüge und
alternativen Bewirtschaftungsformen bleiben gesondert nachvollziehbar.
[Mecklenburg-Vorpommern: Dauergrünland](docs/MECKLENBURG_VORPOMMERN_DGL_2026.md).

Die zweite Runde ergänzte **20 Datensätze**. Nach dieser Runde waren **639
Maßnahmenfassungen aus zehn Bundesländern** durchsuchbar. Die fünf bereits
vorhandenen Platzhalter bleiben außerhalb der Suche. Alle neuen Landesbestände
sind ausdrücklich begrenzte Teilbestände; die strukturierte Erfassung und
Klassifikation bedeuten keine vollständige Prüfung der Förderfähigkeit.
[Zweiter Erweiterungsbericht](docs/BUNDESLAENDER_ERWEITERUNG_RUNDE2_2026.md).

Rheinland-Pfalz ergänzt nun **vier landwirtschaftliche GAP-SP-Programme**:
Umwandlung einzelner Ackerflächen in Grünland, extensive Grünlandbewirtschaftung
im Unternehmen, biotechnische Pflanzenschutzverfahren im Weinbau sowie Saum-
und Bandstrukturen im Ackerbau. Acht amtliche Original-PDFs mit 96 Seiten
belegen die Grundsätze, Zahlungen und ausdrücklich begrenzte gemeinsame Kontexte.
Saatmischungen, Zahlungsalternativen und Umrechnungskoeffizienten bleiben innerhalb
der jeweiligen Maßnahme. Nach dieser Ergänzung waren **643 Maßnahmenfassungen
aus elf Bundesländern** durchsuchbar; fünf alte Platzhalter bleiben außerhalb
der Suche. Das veröffentlichte Erstantragsverfahren 2026 bot diese vier Programme
nicht an; der Bestand dokumentiert datierte Grundlagen laufender Verpflichtungen.
[Rheinland-Pfalz: GAP-SP, Quellen und Erfassungsgrenzen](docs/RHEINLAND_PFALZ_GAP_2026.md).

Saarland und Thüringen ergänzen **sieben Programme**: Saarland mit EBDG (425),
extensiven Streuobstbeständen (424) und Ökolandbau (426), Thüringen mit B, ST, R
und U. Für Saarland sind SEPL 4.0 und Fachmerkblätter 2026 ausgewertet;
Quellenabweichungen bleiben sichtbar. **Thüringen dokumentiert ausdrücklich die
Erstveröffentlichung 2023. Die Änderung vom 14.05.2024 ist nicht eingearbeitet;
die Daten sind keine aktuelle Förderauskunft für 2026.** Zehn vom Nutzer
bereitgestellte PDFs sind unverändert eingebunden, einschließlich dreier
historischer Vergleichsquellen. Varianten und historische PDFs erzeugen keine
weiteren Programmdatensätze. Nach dieser Ergänzung waren **650 Maßnahmenfassungen aus 13 Bundesländern**
durchsuchbar; fünf alte Platzhalter bleiben ausgeschlossen.
[Saarland/Thüringen: Quellenstände, Erfassung und Prüfungen](docs/SAARLAND_THUERINGEN_2026.md).

Für Saarland ergänzt SEPL V4, Änderungsstand **24.06.2026**, außerdem die vier
Verfahren **421 Artenreiche Kulturlandschaft, 422 Mehrjährige Blühflächen,
423 Großkörnige Leguminosen und 427 Natura-2000-Ausgleich**. Die vorhandenen
Verfahren 424–426 bleiben erhalten. Varianten, Zahlungsalternativen und
Verpflichtungsbeginne stehen innerhalb der jeweiligen Maßnahme; gemeinsame
Bestimmungen und Klassifikationen sind ausdrücklich zugeordnet. Quellenkonflikte,
fehlende Anlagen und bedingte Geltung bleiben sichtbar. Der
[Saarland-V4-Bericht](docs/SAARLAND_SEPL_V4_2026.md) enthält Prüfinventar,
Daten-ID-Abgleich, offene Fragen und tatsächlich durchgeführte Prüfungen.

Brandenburg und Berlin sind historisch mit **zehn Maßnahmen des KULAP 2007,
Richtlinienfassung vom 20.11.2007**, ergänzt. Sieben gelten in beiden Ländern,
drei ausschließlich in Brandenburg; gemeinsame Länderzugehörigkeit erzeugt
keine zusätzlichen Maßnahmen. Varianten, alle fünf Anlagen und die ergänzende
historische Kennartenquelle sind innerhalb dieser Fassungen verknüpft.
[Brandenburg/Berlin: KULAP 2007](docs/BRANDENBURG_BERLIN_KULAP_2007.md).

Hessen ist zusätzlich mit den **sieben HIAP-Förderverfahren B1–B7 und der
eigenständigen AGZ** nach den Beihilferichtlinien vom **22.12.2007**, veröffentlicht
im **Staatsanzeiger 05/2008**, erfasst. Zahlungsvarianten, naturschutzfachliche
Sonderleistungen, Saatmischungen, Habitatlisten und das historische
Gebiets-/LVZ-Verzeichnis bleiben Bestandteile dieser acht Verfahren.
Die zeitgenössischen EU-Genehmigungsvorbehalte und Abweichungen zwischen
Regeltext und Anlagen sind erhalten; daraus folgt keine heutige Antragsmöglichkeit.
[Hessen: HIAP und AGZ 2007](docs/HESSEN_HIAP_AGZ_2007.md).

Hamburg ist mit **elf partiell erfassten Maßnahmenfassungen** ergänzt: acht
ausdrücklich für Hamburg geltende AUKM-Verfahren, Vertragsnaturschutz ab 2024
mit gebundenen Natura-2000-Zahlungsanteilen, Erschwernisausgleich Pflanzenschutz
nach der Richtlinie vom 16.01.2023 und Sommerweidehaltung von Milchkühen mit
Zahlungsstand ab 01.03.2025. Vertragsvarianten und Zuschläge bleiben innerhalb
dieser Verfahren. Das AUKM-Antragsangebot vom 11.02.2026 und dokumentierte
Quellenwidersprüche sind gesondert erhalten; daraus folgt kein heute offenes
Antragsfenster. [Hamburg: Erfassung, Quellen und Prüfgrenzen](docs/HAMBURG_ERFASSUNG_2026-10-29.md).

PDF-Quellen liegen unter `sources/pdf/`; optionale hochwertige Viewer-Fassungen
unter `sources/pdf-viewer/`. Der Katalogbau erzeugt daraus `web/pdf/` und bevorzugt
die geprüfte hochwertige Fassung, sofern vorhanden. Für SCE genügt der kleine
Quellenbestand. [PDF-Workflow und Exportregeln](docs/PDF_WORKFLOW.md).

Die SEPL-V2-/V4-PDFs liegen als durchsuchbare, technisch aufbereitete Arbeitsfassungen
vor. Die unveränderten Originale bleiben separat archiviert; Quellen-ID und
Förderfassung bleiben erhalten. [Herkunft und Prüfung](docs/SEPL_V4_ARBEITSFASSUNG.md).

## Starten

Unter Windows gibt es in VS Code den Task **„Deja METT: Windows alle lokalen
Server neu starten (Port wählen)“**. Er beendet erkannte lokale Deja-METT-Server
und startet diese Projektfassung mit Portabfrage. Andere Python-Anwendungen und
die Linux-/systemd-Dienste werden nicht angefasst. Das Task-Terminal bleibt für
den laufenden Server geöffnet.

Python 3.10 oder neuer genügt für den Betrieb. Im Projektordner:

```sh
python download_source_pdfs.py
python start.py
python start.py --port 9000 --no-browser
python start.py --check
```

`download_source_pdfs.py` lädt ausschließlich die ergänzten Quellen aus den
öffentlichen, dokumentierten Downloadadressen nach `web/pdf/`. Bereits vorhandene
identische PDFs werden anhand ihres SHA-256 übersprungen. Eine Datei mit
abweichendem Inhalt bleibt unangetastet; fehlgeschlagene oder veränderte Downloads
werden gemeldet. Das Skript benötigt keine zusätzlichen Python-Pakete und kann
wiederholt aufgerufen werden. `python download_source_pdfs.py --check` prüft nur
die vorhandenen Ergänzungsdateien. Die 18 ursprünglichen PDFs und vorhandene
Tiermodelle gehören weiterhin zum lokalen Projekt und werden nicht neu geladen.
Die zehn bereitgestellten Saarland-/Thüringen-Kopien werden mit dem Änderungspaket
geliefert. Ihre Herkunft und Edition stehen bei den Originalquellen; sie werden
nicht über angenommene öffentliche Downloadadressen ersetzt.

Die frei lizenzierten 3D-Illustrationen für CAPRI, JRC und die Tierkategorien
liegen unter `web/assets/taxonomy-models/` im Projekt. Quellen, Lizenzen und
Prüfsummen stehen in `data/taxonomy_model_assets.json`. Im Dashboardbetrieb
werden Modelle ausschließlich lokal geladen. JRC-CSP erhält keine 3D-Modelle.

Unter Windows funktioniert auch `START.bat`. In VS Code bieten die Tasks
Windows-/Linux-Starts mit Portabfrage sowie Start, Stop, Neustart, Status und
Logs eines bereits eingerichteten systemd-Benutzerdienstes. Strg+Shift+B startet
diesen Dienst neu. Der Entwicklungsport ist mit 8766 vorbelegt.

## Katalog und Quellen

Maßnahmen lassen sich nach Bundesland, Förderperiode, Programm, Prämien,
Tierarten, Mengen, Zeiten und Tätigkeiten filtern. Bedingungen können mit UND
und ODER verbunden werden. Die Kombinationsansicht verwendet dieselben Filter.
Die gefilterte Maßnahmenauswahl kann als CSV exportiert werden.

Wiederkehrende Bezüge besitzen einen gemeinsamen Begriffskatalog mit stabilen
Kennungen, Definitionen und rollenspezifischen Synonymen. Die erweiterten
Faktenfilter unterscheiden unter anderem Tätigkeit, Material, Verfahren,
Ereignis und Bezugsgröße. Ausnahmen bleiben an ihren jeweiligen Fakt gebunden.
Unter **Daten & Methodik → Begriffe & Abfrageabdeckung** stehen Definitionen und
der aktuelle Zuordnungsstand einschließlich teilweise zugeordneter Bezüge und
von der Suche ausgeschlossener Fakten. Die Originalformulierungen und Belege
bleiben erhalten. Details: [Kontrollierte Bezüge und wissenschaftliche
Abfragen](docs/BEZUEGE_UND_FILTER_V7.md).

Unter **Erkunden → Abfragelabor** werden daraus relationale Abfragen: Eine
Beispielfrage auswählen, fachliche Bausteine kombinieren und über **Warum dieser
Treffer?** die passenden PDF-/JSON-Belege öffnen. Die Begriffssuche und das
mitwachsende SQL helfen beim Einstieg. Ein eigener SQL-Modus bietet Vorschläge,
Gruppierungen und CSV-Ergebnisse. Die SQLite-Lesekopie wird beim ersten Besuch
lokal im Browser aufgebaut und bei geändertem Katalogstand erneuert. Es gibt
keinen Rückimport in die kanonischen Daten; Maßnahmenfilter und Labelauswahl
bleiben eigenständig. Details: [Abfragelabor](docs/ABFRAGELABOR.md).

CAPRI, JRC, JRC-CSP und **Eurostat – Tierkategorien** sind getrennte
Klassifikationssysteme mit einem gemeinsamen Kontextmodell pro belegter Aussage.
Die Facetten unterscheiden Herkunft, fachliche Rolle, Bedeutung, Geltungsbereich,
Regelposition, Anwendbarkeit, Evidenz und Prüfstand. Alle gewählten Facetten eines
Systems müssen zu derselben Aussage passen. Das Taxonomiefenster zeigt die
unveränderten Klassen und ihre dokumentierten Beziehungen.

**Klassifikationslabels** öffnet die kompakte Darstellungseinstellung für
Systeme, Herkunft und fachliche Kontexte. **Prägende Zuordnungen** zeigt belegte
Fördergegenstände, geregelte Bewirtschaftung und Besatzanforderungen aus der
Maßnahme oder ihrem tatsächlich anwendbaren direkten Maßnahmen-Parent.
Alternativen, Verbote und geerbte Belege bleiben gekennzeichnet. Die Auswahl wird
lokal gespeichert und ändert weder die Maßnahmenmenge noch Matrix oder CSV.
Alle vorhandenen Belege und offenen Fälle bleiben in den Details zugänglich.

Unter **Nachvollziehen → Quellenergänzungen & offene Fragen** stehen neu
erschlossene Quellen mit Fassung, PDF-/JSON-Aktionen und den gezielt geprüften
bestehenden Maßnahmen. Weitere gefundene Fassungen bleiben als **Noch nicht
importiert** vorgemerkt und erscheinen nicht in Suche, Matrix oder CSV. Offene
Fragen nennen den bereits gesicherten Teil, die genaue fehlende Grundlage und
den notwendigen nächsten Schritt.

Die Tierklassifikation enthält die vollständige amtliche Codeliste
**ANIMALS 7.0 mit 213 Codes**. Mehrere ausgewählte Tierklassen gelten als ODER;
Bedeutung, Rolle, Geltungsbereich und weitere Facetten müssen zur selben
belegten Aussage passen. **Tierhaltung & Bewirtschaftung**, **Weitere fachliche
Bezüge** und **Alle Nennungen** sind Suchsichten auf diese Aussagen. Der separate
Schalter **Nur direkte Klassenzuordnung** steuert ausschließlich die Suche nach
Unterklassen. Verbote, Ausnahmen, Nutzcodes und Berechnungstabellen bleiben
unterscheidbar. Nicht abbildbare Tiere behalten ihre Quellen ohne erfundenen Code.
Der Prüfstand jeder Maßnahmenfassung ist in ihren Klassifikationsdetails sichtbar.
Gespeicherter Quellenauszug, Original-PDF-Prüfung, taxonomische Passung und
menschliche Freigabe sind getrennte Angaben.

Die Flaggen **DE | EN** schalten die Klassenbezeichnungen in Filtern und
Taxonomiefenstern um. Die Wahl wird je Klassifikationssystem gespeichert;
die Suche findet Bezeichnungen in beiden Sprachen. Für JRC und CAPRI gibt es
zusätzlich **2D | 3D**, ebenso für die neuen Eurostat-Tierkategorien. Der wissenschaftliche Atlas verwendet echtes
Three.js mit WebGL: JRC zeigt die vollständigen Sections als räumliche
Kapitel mit ihren ursprünglichen Hierarchiestufen. CAPRI verbindet sechs
ausdrücklich redaktionelle Perspektiven über belegte Gruppenmitgliedschaften,
Flächenaggregate, Zuordnungen und Beziehungen zwischen Aktivitäten, Erzeugnissen
und Inputs. Mehrere Vorkommen derselben Definition bleiben von eigenständigen
Definitionen mit gleichem Kürzel getrennt. JRC-CSP bleibt in 2D.

Im 3D-Diagramm verschiebt Ziehen mit der linken Maustaste die Ansicht; das
Mausrad zoomt zum Mauszeiger. Alt + Ziehen oder die rechte/mittlere Maustaste
drehen die Szene. **Aktive Klasse**, **Bereich einpassen**, **Überblick** und
**Zurück** verbinden lesbare Arbeitsausschnitte mit der räumlichen Orientierung.
Pfeiltasten folgen den Klassenpfaden; bei mehreren belegten Eltern erscheint
eine Auswahl. Strg + Pfeil hoch/runter wechselt zyklisch den Bereich.
**Bedienung & Orientierung** erklärt auch die Touchgesten und den Verlauf.
Three.js 0.180.0 und die CAPRI-Quellenbelege liegen lokal im Projekt; bei
fehlendem WebGL steht die vollständige 2D-Ansicht bereit.
Der Tieratlas ergänzt sieben stabile Ansichtsbereiche und typisierte Beziehungen.
CAPRI, JRC und die Tierkategorien verwenden gemeinsame optionale
**3D-Modelle**: Pflanzen, Tiere, Geräte sowie ausdrücklich erläuterte
Symbolkombinationen für Praktiken und Kennzahlen. **3D-Modelle** und
**Animationen** lassen sich getrennt schalten; reduzierte Bewegung wird
berücksichtigt. Unter der ausgewählten Klasse stehen die Modellquellen,
Urheber, Lizenzen und Änderungen. Die vorhandenen Tiermodelle bleiben erhalten.
Alle Modelle und Three.js-Module werden lokal bei Bedarf geladen. Bilder und
Animationen illustrieren die Klassen und sind keine fachlichen Belege.
[Aufbau, Labels und Bedienung](docs/TAXONOMIE_ANSICHT.md) ·
[Aktueller Stand der Klassifikationsprüfung](docs/KLASSIFIKATIONSPRUEFUNG.md) ·
[Gemeinsames Klassifikations- und Kontextmodell](docs/KLASSIFIKATIONEN_UND_FACETTEN_V8.md) ·
[CAPRI-Quellen und fachliche Abgrenzungen](docs/sources/CAPRI_ATLAS_QUELLEN.md) ·
[Tierfilter und Zuordnungsmodell](docs/EUROSTAT_TIERKATEGORIEN.md) ·
[Eurostat-Quellen](docs/sources/EUROSTAT_ANIMALS_QUELLEN.md) ·
[Vorhandene Tierassets](docs/sources/ANIMAL_ASSETS.md) ·
[3D-Illustrationen, Download und Lizenznachweise](docs/TAXONOMIE_MODELLE.md).

PDF und JSON stehen neben der Maßnahmenseite. Angaben öffnen ihre markierte
PDF-Stelle; Faktsegmente verweisen auf das genaue JSON-Feld. Eigene, direkt
geerbte und gemeinsame Auflagen werden getrennt dargestellt.

## Daten pflegen

`data/measures/` enthält die Maßnahmenfassungen. Gemeinsame Auflagen, Fakten,
Regeln, Beziehungen, Quellenanker und Klassifikationsbezüge liegen unter
`data/`. Förderperiode und Dokumentfassung bleiben eigenständige fachliche
Merkmale. Release, Katalogschema, Kontextmodell und Taxonomiestand sind getrennt
versioniert.

```sh
python -m tools.build_catalog --verify-pdfs
python -m tools.build_taxonomies
```

Der Katalog-Build liest die kanonischen JSON-Dateien und erzeugt Browserkatalog
und JSON-Lesekopien unter `web/data/`. Diese Ausgaben werden nicht versioniert.
Alle vier Systeme werden ausschließlich in `data/classification_assertions.json`
mit einem gemeinsamen `context` gepflegt. Der Build leitet Maßnahmenherkunft,
Vererbung, Standardlabels und kompatible Klassenzusammenfassungen daraus ab.
Kanonische Maßnahmen enthalten keine parallelen `classifications` oder
`classification_hints`. `data/classification_review.json` hält den aktuellen
Quellenzugang und offene Fragen fest; die Maßnahmen- und Dokumentabdeckung
entsteht aus den tatsächlichen Referenzen beim Build.
Der Taxonomie-Build verwendet die mitgelieferten Quellentexte und Codelisten.
PDF-Zuordnungen werden an den jeweiligen Angaben über `source_refs` gepflegt.
Der Build erzeugt daraus die Rückverweise `annotations[].owners`; diese gehören
nicht in die kanonische Fundstellendatei. Er berücksichtigt dabei den
Geltungsbereich einzelner Fakten.
Identische Regelpakete von Beziehungen stehen einmal in
`data/relation_contexts.json`. `relations.json` verweist mit `context_ref` darauf;
der Build ergänzt die vollständigen Laufzeitdaten. Die JSON-Ansicht führt vom
Verweis direkt zur gemeinsam gespeicherten Regel.

Abgelöste Auflagen, alte Fakten und Quellenrevisionen stehen in den früheren
Git-Commits. Die kanonischen Dateien enthalten den aktuellen Bestand mit seinen
Quellenbelegen und Prüfstatus. Historische Förderperioden und Dokumentfassungen
bleiben eigenständige fachliche Daten. Allgemeine Datenprüfungen und
Regressionstests werden dauerhaft gepflegt.

## Prüfen

Das nur lesende Auflagen-Prüfwerkzeug stellt verdächtige Textgrenzen und lange
Auflagen mit ihren Fakten, Regeln und lokalen PDF-Belegen für eine fachliche
Sichtung zusammen. `python -B -m tools.review_requirements` liefert standardmäßig
zehn JSON-Prüfpakete; `--limit 0` nur Verteilung und Anzahlen. Es ändert keine
Fachdaten und benötigt weder Git-Historie noch Netzwerk oder einen Katalogbuild.
[Bedienung, Heuristiken und Prüfgrenzen](docs/AUFLAGEN_TEXT_REVIEW.md).

Die [Klassifikationskandidatensuche](docs/CLASSIFICATION_CANDIDATES.md) liefert
Vorschlaege fuer die fachliche Pruefung. Die separate
[Pruefliste mit Nachtlauf und JSONL-Austausch](docs/CANDIDATE_REVIEW_QUEUE.md)
speichert Kandidaten und begruendete Entscheidungen in einer lokalen SQLite-Datei.
Pruefpakete und Entscheidungshistorie lassen sich fuer SCE exportieren;
kanonische Klassifikationszuordnungen werden nicht automatisch geaendert.

```sh
python -m unittest discover -s tests
npm test
```

Für JavaScript-Tests wird Node.js ab Version 22 benötigt. Vor dem Testlauf den
Browserkatalog bauen. `jsonschema` und `openssl` ermöglichen zusätzliche
optionale Schema- und HTTPS-Prüfungen.
Prüfungen, die einen regulären Build oder Original-PDF-Aufruf benötigen, setzen
die in `data/documents.json` bezeichneten Originaldateien voraus. Erfolgreiche Modelltests belegen keine vollständige
PDF-Prüfung.

Die Browserprüfungen für Tierfilter, Atlas und Begriffssuche haben diese Einstiege:

```sh
node tools/check_animals_browser.mjs --url http://127.0.0.1:8765
node tools/check_subject_concepts_browser.mjs --url http://127.0.0.1:8765
node tools/check_query_lab_browser.mjs --url http://127.0.0.1:8765
```

Dafür werden zusätzlich Playwright und Chromium benötigt. Optionen, Ausgaben
und Datenpflege stehen unter [Eurostat-Tierkategorien](docs/EUROSTAT_TIERKATEGORIEN.md).
Die zweite Prüfung verwendet die echten lokalen Original-PDFs und prüft
Begriffssuche, Abfrageabdeckung, URL-Zustände, Labelpräferenzen sowie die
gespeicherte JSON-Aussage und ihre PDF-Fundstelle.

Der Starter unterstützt auch direktes HTTPS mit `--tls-cert`, `--tls-key` und
`--public-url`. Für einen dauerhaften Betrieb liegen nginx- und
systemd-Beispiele unter `deploy/`. Details stehen in [HTTPS_LINUX.md](docs/HTTPS_LINUX.md).

[Datenmodell](docs/DATENMODELL.md) · [Changelog](docs/CHANGELOG.md) ·
[Git-Historie bearbeiten](docs/GIT_HISTORY.md)
