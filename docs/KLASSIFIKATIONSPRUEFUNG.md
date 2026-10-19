# Aktuelle Klassifikationsprüfung

Stand: 19. Oktober 2026. Gegenstand ist die Vereinheitlichung von CAPRI,
JRC-Praktiken, JRC-CSP und Eurostat-Tierkategorien im Deja-METT-Dashboard.
Maßnahmenfassungen und Originaltaxonomien bleiben fachlich eigenständige
Daten. Der Bericht beschreibt den aktuellen Prüfstand; frühere Zuordnungen
werden ausschließlich über Git nachvollzogen.

## Geprüfter Umfang

Alle **458 Maßnahmenfassungen** — 379 aus Bayern und 79 aus NRW — wurden
fassungsspezifisch geprüft. Die 18 katalogisierten Originaldateien wurden
vollständig wiedergefunden und anhand ihrer vorhandenen SHA-256-Werte
identifiziert. Alle **306 physischen PDF-Seiten** wurden vollständig im Text
gelesen; mehrdeutige Absätze, Tabellen, Überschriften und Fußnoten zusätzlich
gezielt visuell geprüft. Quellenlektüre und taxonomischer Abgleich erfolgten
durch KI. **Keine Aussage ist dadurch menschlich freigegeben.**

| Original-PDF | Dokumentfassung / Inhalt | Geprüfte Seiten | Verknüpfte Maßnahmenfassungen |
|---|---|---:|---:|
| doc-01 | Bayern AUKM/KULAP/VNP 2023–2027 | 98/98 | 135 |
| doc-02 | Bayern KULAP/VNP 2007–2013 | 14/14 | 66 |
| doc-03 | Bayern AUM-Richtlinie 2021, historische Anlagen | 44/44 | 83 |
| doc-04 | Bayern KULAP/VNP 2014–2020 | 48/48 | 95 |
| doc-05 | NRW AUM 2014–2022, Anlage 1 | 1/1 | 1 |
| doc-06 | NRW AUM 2014–2022, Anlage 2 | 1/1 | 1 |
| doc-07 | NRW AUM 2014–2022, Anlage 3 | 1/1 | 1 |
| doc-08 | NRW AUM 2014–2022, Anlage 4 | 4/4 | 5 |
| doc-09 | NRW AUM 2014–2022, Anlage 5 | 1/1 | 5 |
| doc-10 | NRW AUM-Richtlinie vom 12.11.2021 | 25/25 | 5 |
| doc-11 | NRW AUM 2023–2027, Anlage 1 | 1/1 | 1 |
| doc-12 | NRW AUM 2023–2027, Anlage 2 | 1/1 | 1 |
| doc-13 | NRW AUM 2023–2027, Anlage 3 | 4/4 | 8 |
| doc-14 | NRW AUM 2023–2027, Kombinationstabelle | 1/1 | 74 |
| doc-15 | NRW AUM-Richtlinie vom 24.04.2025 | 22/22 | 8 |
| doc-16 | NRW Vertragsnaturschutz 2023–2027, Maßnahmen | 13/13 | 66 |
| doc-17 | NRW Vertragsnaturschutz 2023–2027, Kombinationen | 1/1 | 74 |
| doc-18 | NRW Vertragsnaturschutz 2023–2027, Richtlinie | 26/26 | 74 |

Maßnahmenzahlen sind vorhandene Dokumentverknüpfungen und überschneiden sich;
sie dürfen nicht summiert werden. Der Build erzeugt die vollständige Liste
pro Maßnahmenfassung einschließlich aller tatsächlichen Quellenbindungen in
`classification_coverage.measures`. Die Quellenansicht zeigt die aktuelle
Seitenabdeckung je PDF. Ein gültiger Dateihash belegt die identische Datei;
er ersetzt keine fachliche Quellenlektüre.

Bei doc-03 wurden insbesondere die Richtlinie auf Seiten 1–42, die Übersicht
2012–2016 auf Seite 43 und die KULAP-Übersicht ab 2018 auf Seite 44 getrennt
ausgewertet. Detailauflagen der Richtlinie wurden nicht in die älteren
Übersichtsfassungen übertragen.

## Ergebniszahlen

| System | Ergänzt | Korrigiert | Entfernt | Offen |
|---|---:|---:|---:|---:|
| CAPRI | 106 | 1.449 | 1.459 | 47 |
| JRC-Praktiken | 909 | 1.500 | 348 | 126 |
| JRC-CSP | 82 | 1.361 | 1.446 | 231 |
| Eurostat-Tierkategorien | 37 | 822 | 6 | 475 |

Gezählt werden **Aussage–Maßnahmenfassungs-Beziehungen**: Ein Beleg, der für
fünf Maßnahmenfassungen gilt, zählt fünfmal. „Korrigiert“ umfasst die fachliche
Zuordnung sowie präzisierte Herkunft, Rolle, Bedeutung, Anwendbarkeit und
Quellbindung; es bedeutet nicht ausschließlich einen geänderten Klassencode.
„Offen“ bezeichnet den aktuellen offenen oder noch nicht eindeutig anwendbaren
Bestand und überschneidet sich mit Ergänzungen und Korrekturen. Die Umstellung
alter Hauptlabels in das gemeinsame Aussagenformat ist keine fachliche
Ergänzung.

Der vollständige Durchgang erfasste alle **9.539 zur Einzelprüfung
inventarisierten Aussagebindungen**; zuvor anhand derselben Originalquellen
korrigierte Fälle sind in den Änderungszahlen ebenfalls enthalten. Der aktuelle
kanonische Bestand umfasst **4.345 Aussagen** und **7.528 ausdrücklich
zugeordnete Aussage–Fassungs-Beziehungen**. Tatsächlich belegte Vererbungen
werden zusätzlich beim Build berechnet. Es gibt 2.427 genaue und 1.568
qualifizierte Abbildungen; 193 Klassenkandidaten bleiben offen, 157 Aussagen
haben keine passende Klasse. Diese vier Zahlen zählen einzelne Aussagen,
nicht deren mehrfachen Maßnahmenbezug.


## Wesentliche fachliche Entscheidungen

- **U06 und Geflügelkot:** Die allgemeine Festmistregel mit ihrer
  Geflügelkot-Ausnahme bleibt als bedingter Betriebsmittelbezug erhalten.
  Ihre formale Zuordnung zu einer Maßnahme behauptet weder Geflügelhaltung
  noch das tatsächliche Vorliegen einer steilen Ackerfläche an einem Gewässer.
- **K10 und Nutzcodes:** Schafe als eine förderfähige Nutzungsoption bleiben
  von den gesonderten Besatzanforderungen getrennt. Konkrete NC-Listen sind
  aus ihren Quellenreferenzen auffindbar; ein Sammelbeleg ordnet nicht
  automatisch jede Tierart jedem darin genannten Code zu.
- **Bewirtschaftungsalternativen:** „Mahd oder Hüteschafhaltung“ wird als
  ausdrücklich geregelte Alternative gezeigt. Mehrere alternativ genannte
  Weidetiere bedeuten keine gleichzeitige Pflicht zur Haltung aller Arten.
- **Tieroberbegriffe:** Raufutterfresser werden nicht in vermutete Einzelarten
  aufgelöst. Allgemeine Rinder belegen weder Milchkühe noch die CSP-Restklasse
  „sonstige Rinder“. GVE-Tabellen bleiben Berechnungsbezüge; Milcherzeugung
  allein wird nicht als Nachweis einer konkreten Tierart verwendet.
- **Fassungsgrenzen:** B60-2022 belegt Rinder in doc-03 auf Seite 28. Die
  Übersicht B60-2018 auf Seite 44 nennt Sommerweide und Dauer, aber keine
  Tierart. Das Rinderlabel wird nicht zwischen diesen Fassungen übertragen.
- **Eigene Tabellenköpfe:** Wiesen-, Acker-, Weide- und Teichspalten der
  Übersichten sind bei den jeweiligen Zeilen als eigene Quellenkontexte
  gebunden. Neue enge Markierungen ergänzen die ursprünglichen Belege;
  falsche Verweise auf Nachbarüberschriften sind berichtigt.
- **Praktikendefinitionen:** Mahdtermine innerhalb einer verbindlichen
  Mahdauflage werden JRC G21 zugeordnet. Eine reine Terminbeschränkung ohne
  Mahdpflicht kann dagegen G221 belegen, etwa bei B41. Ein Verbot kann eine ausdrücklich
  als Verzicht definierte JRC-Praktik erfüllen. Ein Rinderbeweidungsverbot
  erzeugt dagegen kein unmarkiertes positives Tierhaltungslabel.
- **B56 und B63:** Der Weinbergsbezug von B56 ist an die tatsächliche
  Förderfähigkeit gebunden, nicht an den Namen der zuständigen Behörde.
  Trichogramma bei B63/K54 belegt biologische Schädlingsbekämpfung (JRC P11).
  Die Ausbringung allein belegt keine Insektenhaltung nach Eurostat A6720.
- **Teilfakten:** Bei H11 wurden erlaubte Leguminosen-/Brachejahre innerhalb
  der fünfjährigen Verpflichtung, der erlaubte Mulchtermin für NC 591 und
  der Prämienausschluss bestimmter Zusatzleistungen fachlich getrennt.
  B25/B26 unterscheidet die Pflicht zur emissionsarmen Ausbringung vom
  optionalen Schließen der Injektionsschlitze. R04 verlangt als eigene
  vereinbarte Nebenbestimmung genau zwei Abfischaussetzjahre in fünf Jahren;
  ihre wählbare Kombination macht die eigene Verpflichtung nicht zur Erlaubnis.
- **Begrenzte gemeinsame Regeln:** Die EA-Regel in doc-02 gilt für E22–E25
  und wurde von G21–G25 gelöst. Bei F26 in doc-04 bleibt die gemeinsame
  EA-Auflage erhalten, während die dort ausdrücklich ausgenommenen
  Melde- und Mahdaussetzungsfakten nicht anwendbar sind. Obstbaubezogene
  B37-Unterregeln werden nicht auf B38 übertragen.
- **Naturschutz und Teilabbildungen:** Zielarten sind keine gehaltenen
  Nutztiere. Streuobst kann einen qualifizierten Dauerkultur-/Obstbezug
  begründen; damit wird die gesamte darunterliegende Wiesenfläche nicht
  zur intensiv bewirtschafteten Obstplantage. Solche Belege tragen „Teilbezug“.

## Gemeinsame Facetten und Speicherung

| Dimension | Bedeutung |
|---|---|
| Herkunft | Eigene Aussage, tatsächlich anwendbarer direkter Maßnahmen-Parent, weitere Vorfahren, gemeinsame Vorschrift, verknüpfte Anlage/Definition oder ungeklärt |
| Fachliche Rolle | Fördergegenstand, Bewirtschaftung, Besatzvoraussetzung, Nutzcode, Variante, Berechnung, Betriebsmittelherkunft, Naturschutzziel, Definition/Beispiel, Erwähnung oder offener Bezug |
| Aussagebedeutung | Pflicht, ausdrückliche Erlaubnis, Verbot, Voraussetzung, Regelfolge, Ausnahme, Förderfähigkeit/-ausschluss, Beschreibung, Beispiel oder lediglich fehlender Ausschluss |
| Geltungsbereich | Maßnahme, Betriebszweig, Einzelfläche, Variante, Nutzungsart/NC, Zusatzoption, allgemeiner Regelungsbereich oder ungeklärt |
| Regelposition | Ganze Auflage, Teilfakt, Alternative, Bedingung oder Ausnahme |
| Evidenz | Ausdrücklicher Beleg, geprüftes Synonym, begründete Ableitung, verknüpfter Quellenkontext oder offene Abbildung |
| Prüfstand | Quellenprüfung, Prüfung der taxonomischen Passung und menschliche Freigabe als getrennte Angaben |

Die zusätzliche Bedeutung „Regelfolge“ ist für wiederkehrende Fälle wie
Zahlungsausfall und andere bedingte Rechtsfolgen erforderlich. Sie ist keine
Bewirtschaftungspflicht. „Lediglich nicht ausgeschlossen“ bleibt von einer
ausdrücklichen Erlaubnis getrennt.

`classification_assertions.json` ist der einzige kanonische Aussagenbestand.
Der gemeinsame `context` ersetzt das tierbezogene Sondermodell. Herkunft,
Maßnahmen-Vererbungskette, Anwendbarkeit, Regelpositionen, konkrete NC-Tokens
und Standarddarstellung werden beim Katalogbau aus bestehenden Referenzen
projiziert. Taxonomische Elternklassen werden dabei nicht als Maßnahmen-Parents
verwendet. Quellen, Mengen, Fristen, Einheiten und Regelbäume bleiben an ihren
bestehenden Stellen. Der Klassifikationsvertrag ist Version 2.0.0, das neue
Kontextmodell 1.0.0; Taxonomien und fachliche Maßnahmenfassungen wurden nicht
deshalb umversioniert.

Die erzeugte Kontextprojektion hat Version 1.1.0. Sie ergänzt fehlende
Tätigkeitsfacetten aus dem jeweiligen eigenen Hauptfakt mit dem bestehenden
Begriffshilfsmodell. Geprüfte kanonische Begriffe haben Vorrang; es entstehen
keine zusätzlichen Tierarten oder Klassenzuordnungen. Ausdrücklich nicht
anwendbare Teilbelege bleiben in Details und gezielter Suche prüfbar.
Die betroffenen aktuellen Statistikwerte entstehen beim Build; veraltete
Parallelzahlen werden nicht weiter im kanonischen Metadatenbestand gepflegt.

## Darstellung und fachliche Suche

Die Voreinstellung **„Prägende Zuordnungen“** zeigt belegte Fördergegenstände,
verbindliche Bewirtschaftung, konkrete Besatzanforderungen und ausdrücklich
geregelte Alternativen aus der Maßnahme selbst oder ihrem tatsächlichen
direkten Parent. Einzelflächenbezug verhindert ein prägendes Label nicht.
Alternativen, Verbote, Vererbung und eingeschränkte Abbildungen bleiben
gekennzeichnet.

Gemeinsame Regeln, entfernte Vorfahren, einzelne NC-Optionen, optionale
Zusatzvarianten, Berechnungen, Betriebsmittelherkunft, Beispiele, beiläufige
Erwähnungen und unsichere Zuordnungen sind standardmäßig ausgeblendet.
Eine als eigene Maßnahme dargestellte Zusatzvariante wird anhand ihrer
eigenen verbindlichen Aussage beurteilt.

**„Klassifikationslabels“** öffnet eine kompakte Mehrfachauswahl für Systeme,
Herkünfte und fachliche Kontexte. Auswahl und Zurücksetzen folgen dem
vorhandenen lokalen Präferenzmuster. Ein Klassencode erscheint je System einmal, sobald
mindestens ein Beleg die Auswahl erfüllt. Unter passenden Belegen hat die
eigene Quelle Vorrang vor dem direkten Parent. PDF, JSON und Taxonomie
verwenden genau diesen Beleg. Alle aktuellen Belege bleiben in den Details
zugänglich.

Labeleinstellungen verändern weder die Maßnahmenmenge noch URL-Filter,
CSV-Auswahl oder Matrixachsen. Der CSV-Export erhält seine elf bisherigen
Spalten und ergänzt vier Kontext-/Belegspalten. Getrennte Aussagen derselben
Klasse, etwa ein Verbot und eine Erlaubnis, behalten ihre jeweiligen Belege.
Sehr lange Zellen werden ohne Kürzung auf benannte Fortsetzungsspalten verteilt. Die fachliche Suche bietet die gleichen
Kontextdimensionen; kombinierte Facetten müssen an **derselben Aussage**
erfüllt sein. Fachlich unbelegte offene Klassenkandidaten benötigen eine
ausdrückliche Auswahl des offenen Prüfstands.

## Verbleibende Grenzen

Alle 18 katalogisierten Original-PDFs sind lesbar und geprüft. Nicht enthaltene,
darin nur referenzierte Einzelmerkblätter, Pflegekonzepte oder spätere Bescheide
bleiben fehlende Eingaben. Beispielsweise werden nicht ausgefüllte
M12/M14/M16/M18-Platzhalter nicht aus späteren Tabellen ergänzt. Die spätere
Kamelartigen-Nennung zu H31/F31 wird nicht in die eigene Fassung 2015 übernommen.
Bei NRW 5200 bleiben im Einzelfall festzusetzende Weidetierarten und Besatz offen.

Die genaue Reichweite bestimmter JRC-CSP-Restgruppen für Fische, Equiden und
Büffel ist nicht in jedem Fall durch eine verifizierbare Originaldefinition
geklärt. Diese Fälle bleiben ausdrücklich offen; Bedeutungen anderer
Taxonomien werden nicht übertragen. Die vollständige Quellenlektüre ist
keine vollständige Digitalisierung jeder Rechtsfolge und keine Feststellung
der tatsächlichen Betroffenheit einzelner Betriebe.

## Technische Prüfungen und Übergabe

| Prüfung | Tatsächliches Ergebnis |
|---|---|
| Katalogbau mit `--verify-pdfs` | Erfolgreich: 458 Fassungen, 2.408 Auflagen, 11.881 Annotationen; alle 18 Original-PDF-Hashes stimmen |
| Vollständiger erzeugter Katalog gegen JSON Schema Draft 2020-12 | 0 Schemafehler, einschließlich Kontextprojektion 1.1.0 |
| Python-Gesamtsuite | **245 Tests bestanden**, keine Fehler und keine übersprungenen Tests; einschließlich lokaler HTTP-/HTTPS- und Cache-Prüfungen |
| `npm test` | **40 von 41 Testdateien bestanden**; eine bestehende Binär-Asset-Prüfung scheitert an fehlenden Exportdateien, siehe unten |
| Gezielte UI-/Quellenbereichsprüfung nach dem mobilen Escape-Fix | **3 von 3 Testdateien bestanden** |
| Gemeinsame Browserprüfung | **14 von 14 Prüfungen bestanden** |
| Bestehende Tierfilter-Browsersuite | **15 von 15 Prüfungen bestanden** |
| Änderungskontrolle | `git diff --check` ohne Befund; Originaltaxonomien, Vokabulare, Dokumentregister, VS-Code-Tasks und Serverkonfigurationen erhalten |

Die tatsächlichen Browserläufe verwenden **Chrome 155.0.8059.84**. Geprüft
wurden Karten und Details, Mehrfachauswahl und Rücksetzen, lokale Persistenz,
Filterbindung und URL-Wiederherstellung, unveränderte CSV-Mengen und identische
Matrixachsen. Für alle vier Systeme wurden die Aktionen eines sichtbaren Labels
bis zur richtigen kanonischen Aussage, zur passenden Taxonomieauswahl und zur
tatsächlich gerenderten Original-PDF-Seite geprüft. Auch Tabellenkopfmarkierungen
und die eigene K10-Nutzcodezeile auf doc-01 Seite 64 wurden visuell kontrolliert.

Die mobile Prüfung hält einen echten Quellenbereich geöffnet und bedient die
letzte Kontextoption mit einem normalen Klick. Die Auswahl scrollt innerhalb
des verfügbaren Dashboardbereichs. Das erste Escape schließt das Labelmenü und
gibt den Fokus zurück; das zweite schließt den Quellenbereich. In den
abschließenden Browserläufen traten keine unbehandelten JavaScript-Fehler auf.
Eine Prüfung sämtlicher Browser- und Grafikgeräte ist damit nicht behauptet.

**Verbleibende technische Grenze:** Der Test
`tests/taxonomy-animals.test.mjs` besteht in acht von neun Einzelprüfungen.
Seine bestehende Binärprüfung scheitert zuerst an der nicht exportierten Datei
`tools/asset_sources/gobkit-free.json.gz`. Auch lokale Tier-Vorschaubilder und
Teile des 3D-Assetbestands fehlen im bereitgestellten Export. Der gemeinsame
Browserlauf protokolliert vier 404-Antworten für `sheep.png`, `goat.png` und
`Sheep.glb`; die separate Tierfiltersuite hat keine fehlgeschlagenen Antworten.
Die vollständige 3D-Tierdarstellung und ihre Binärintegrität sind daher nicht
bestätigt. Die betroffene Prüfung wurde weder deaktiviert noch abgeschwächt;
2D-Taxonomieauswahl, Klassifikationssuche und Quellenaktionen wurden geprüft.

Die Änderungen sind nach gemeinsamen Helfern, Darstellung, Statistikprojektion,
CSV, Quellenbestand, Browserregressionen und Dokumentation in lokalen Commits
gegliedert. Der bereitgestellte SCE-Export enthielt die Quellbytes und den
Git-Kontext des Ausgangsstands `60324c3a529a0e6b9fefad2ca1c100af5b46249f`,
aber kein `.git`-Verzeichnis. Die Commits liegen deshalb in einem lokalen
Review-Checkout mit unveränderter Export-Importbasis; die ursprüngliche
Repository-Historie wurde nicht ersetzt. Der beiliegende `sce-patch.zip`
überträgt die tatsächlich geänderten Dateien mit mechanisch berechneten
Prüfsummen und drei ausdrücklichen Löschoperationen für das ersetzte
Tierprüfungsmodell. Es gab keine Veröffentlichung und keinen Push.

Einmalige Durchgangsskripte, Prüftranskripte, Vorher-/Nachher-Listen und
Browserbilder sind keine Projektdateien der Übergabe. Der aktuelle Bericht
und die aktuellen Quellen-/Kontextdaten bilden den prüfbaren Endstand ab.


Primärgrundlagen für die Taxonomieprüfung: [CAPRI-Codelisten](https://www.capri-model.org/dokuwiki_help/doku.php?id=annex_code_lists),
[JRC-Praktikendefinitionen, JRC133862](https://publications.jrc.ec.europa.eu/repository/bitstream/JRC133862/JRC133862_01.pdf)
sowie die katalogisierten JRC-CSP- und Eurostat-Originalreferenzen in
`data/taxonomies.json` und `docs/sources/`. Konkrete Maßnahmenbelege sind
an den aktuellen Aussagen über `source_refs`, `requirement_id`, `fact_id`
und vorhandene Regelreferenzen erreichbar.
