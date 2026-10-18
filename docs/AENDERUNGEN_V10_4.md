# Deja METT 10.4.0 – Taxonomien, Quellen und Suchbereiche

**Maßnahmenversion bleibt 0.10.** Dieser Wartungsstand ergänzt Darstellung, Recherchedefinitionen und Suche. Er ändert keine Maßnahme, Auflage, Faktzuordnung, Prämie, Kombination oder PDF-Markierung.

## Klassifikationslabels

Kurze und lange Labels in Ergebniskarten, Maßnahmenkopf, Hauptzuordnungen und Auflagenbezügen haben nun dieselben drei getrennten Schaltflächen: **Taxonomie**, **PDF**, **JSON**. Der Textteil behält den bisherigen PDF-Sprung. Die Dokumentschaltfläche verwendet denselben konkreten Beleg wie die zugehörige bestehende Quellenaktion. JSON öffnet die gespeicherte Codeposition der Hauptzuordnung oder den konkreten Klassifikationsbezug – keine stattdessen erzeugte Taxonomiekopie. Fehlende Belege erzeugen keine erfundenen Sprungziele; die jeweilige Schaltfläche ist deaktiviert.

## Taxonomiefenster

Das Diagramm öffnet sich als modales Fenster über dem Dashboard, nicht als angedocktes Pane. Der ausgewählte Knoten ist ockerfarben und pulsiert. Andere **tatsächlich dieser Maßnahmenfassung zugeordnete** Codes sind blau, ohne Puls. Die System-Einstellung zur Reduktion von Animationen wird respektiert; dort ersetzt ein fester Ring die Animation.

Mausrad zoomt zum Mauszeiger, Ziehen verschiebt in beide Richtungen. Zoom-Schaltflächen, Pfeiltasten, „Aktive Klasse“ und „Alles einpassen“ ergänzen die Bedienung. Eine Suchzeile zentriert Code, Label oder Alias innerhalb der vollständigen Taxonomie. Die drei Ansichten zeigen **Codes & Labels**, zusätzlich **Quellenbeschreibungen** beziehungsweise **alle eingebundenen Informationen**. Eltern und Geschwister bleiben in der Nähe des aktiven Knotens angeordnet. Die Knoten werden beim Zoomen und Verschieben nicht erneut aufgebaut.

Ein Klick auf eine weitere zugeordnete Klasse aktiviert diese Klasse und führt die Dashboardansicht darunter zur belegten Auflage beziehungsweise zum konkreten Fakt; entsprechende Auflagenreiter und Aufklappbereiche öffnen sich automatisch. Bei mehreren Belegen kann der Beleg unten im Fenster gewählt werden. Ist eine Klassifikation ausschließlich über Titel/Prämientext belegt, bleibt die Klassifikationszuordnung selbst das Rücksprungziel; es wird keine nicht vorhandene Auflage ergänzt. Schließen oder Esc zeigt das gewählte Dashboarddetail. PDF und JSON sind auch aus dem Taxonomiefenster direkt erreichbar.

## Offizielle Quellen und erhaltene Unterschiede

### JRC – Landwirtschaftliche Praktiken

Quelle: Angileri, V., Guerrero, I., Weiss, F. (2024), **A classification scheme based on farming practices**, JRC133862, DOI **10.2760/33560**, © Europäische Union, CC BY 4.0. Verwendet werden Tabellen der Abschnitte 3.1.1–3.1.18, mit konkreten physischen PDF-Seiten an den Knoten. Englische Texte sind gekürzte Quellenübernahmen/Auszüge, keine neu erfundenen Definitionen. Die bestehenden deutschen Projektlabels bleiben gesondert von den englischen Originalbezeichnungen erhalten; für neu ergänzte Klassen gilt die originale englische Bezeichnung. Es wird keine amtliche deutsche Übersetzung behauptet.

[Originalpublikation](https://publications.jrc.ec.europa.eu/repository/bitstream/JRC133862/JRC133862_01.pdf)

**Eingebunden: 365 belegte Klassen und 18 Abschnitte; 385 Diagrammknoten einschließlich Wurzel und einer ausdrücklich ungeprüften Ordnungsgruppe.** Die Publikation nennt 366 Klassen. Eine Zwischenzelle der Wassertabelle (physische PDF-Seite 55) war im abrufbaren Text nicht enthalten; der Seitenbildabruf scheiterte. Die technische Zwischengruppe für W141–W144 ist deshalb als **W14X? / ungeprüft** markiert, hat keine erfundene Definition und erscheint **nicht als auswählbare Klasse**. Die vier Kindtexte stammen aus der Publikation. Die Hierarchie dieses einen Zwischenknotens ist eine vorläufige Organisation, keine zusätzliche gesicherte Klassenbehauptung.

Weitere Quellenauffälligkeiten werden sichtbar belassen: Die Publikation druckt **A65X** für „Group housing“ innerhalb A5X mit A561/A562 (am Seitenbild 51 kontrolliert). Der abrufbare Text druckt **012** mit führender Ziffer Null für „Conversion to organic farming“; die Originalkennung bleibt erhalten, mit einem Hinweis zur Prüfung vor einer produktiven Neuzuordnung. **LX** ist in zwei Abschnittsüberschriften vorhanden; die technischen Abschnitts-IDs bleiben dennoch eindeutig. Keiner dieser Befunde ändert existierende Maßnahmenzuordnungen.

### CAPRI – Modellkategorien

Quelle: **CAPRI Online Manual, Annex: Code lists, Tabellen 1–9**, Seitenstand 07.11.2022, CC0 1.0 Universal; abgerufen am 15.10.2026.

[Offizieller CAPRI-Anhang](https://www.capri-model.org/dokuwiki_help/doku.php?id=annex_code_lists)

**435 namensraumqualifizierte Einträge; 472 Diagrammknoten.** Eingebunden sind REGIO-Zeilen/-Spalten, die SPEL-/REGIO-Verknüpfung, Angebotsaktivitäten, Datenbankeinträge, dokumentierte Input- und Aktivitätsgruppen sowie Landnutzungsklassen und -aggregate. Gleiche Kurzcodes in unterschiedlichen Listen sind nicht automatisch identisch. Ein deutsches Bestandslabel überschreibt nicht die gesondert gespeicherte Originalbezeichnung.

CAPRI wird **nicht fälschlich als ein einzelner semantischer Unterklassenbaum** dargestellt: Tabellen und explizite Gruppen bilden die Organisation, gestrichelte Kanten zeigen diese Lesart. Tabelle 3 liefert zusätzliche REGIO-Querverweise; Tabelle 6 nennt Mengenmitglieder. Beides steht in „Alle Informationen“ und wird nicht in erfundene Eltern-Kind-Beziehungen umgedeutet. Die Angaben der eingebundenen Anhangsversion bleiben maßgeblich; andere CAPRI-Seiten können abweichende historische Listen enthalten.

### JRC-CSP – Flächen- und Tierkategorien

Die **14 Codes** und ihre Aliase stammen unverändert aus der in diesem Auftrag beigefügten Institutsdatei. Die zwei Gruppen „Flächenkategorien“ und „Tierkategorien“ entsprechen deren Struktur und sind keine neuen Klassen. Zusammen mit der Wurzel sind es **17 Diagrammknoten**. Separate Beschreibungstexte sind nicht vorhanden und wurden nicht ergänzt. Alle Aliase und Tätigkeitswörter erscheinen als **Institut**-Angaben; auch breite Suchaliase wie RGV/GVE werden dadurch nicht zu einer automatischen Klassifikationsregel.

Die Originaldatei ist unter `docs/sources/jrc_csp_institut_v10_4.json` erhalten, mit SHA-256 im Quellenregister. Ihre Metadaten verweisen auf den CSP-Datensatz Version 3 vom 23.09.2025, Blatt „GAMS format“, und JRC133862, Abschnitt 3.2. Die Original-XLSX wurde in dieser Runde nicht erneut heruntergeladen; ihr Inhalt wird nicht über die bereitgestellte Datei hinaus behauptet.

[CSP-Publikationsseite](https://datam.jrc.ec.europa.eu/datam/mashup/CSP_DATA/index.html)

## Auswahlfelder und Trefferzahlen

Die drei durchsuchbaren Klassifikationsfelder enthalten alle eingebundenen bestätigten Definitionen, auch ohne Maßnahmen. Jeder Eintrag zeigt rechts die Anzahl der passenden **Maßnahmenfassungen**, nicht die Anzahl der Klassifikationsbelege. Mehrfache Auflagenbezüge derselben Maßnahme erhöhen die Zahl nicht.

Nulltreffer sind grau und deaktiviert. Die Zahlen berücksichtigen die übrigen aktiven Filter, während die gerade aufgelistete Klassifikation und ihre eigenen Unterfilter für die Alternativenzählung ausgeblendet werden. JRC zählt standardmäßig Nachfahren mit; „Nur direkte Zuordnung“ verändert die Zahlen entsprechend. CAPRI-Organisationsgruppen werden nicht als semantische Oberklassen behandelt. Alle neuen Definitionen bleiben ohne erfundene Facetten oder Neuzuordnungen.

## Getrennte Suchbereiche

**Suchen nach [Alles | Code | Titel | Auflagentext]** steht in Maßnahmen- und Kombinationsübersicht. Alles behält den bisherigen Suchumfang. Code durchsucht ausschließlich `measure.code`, Titel ausschließlich `measure.title`. Auflagentext durchsucht den tatsächlichen Text aktiver, anwendbarer eigener, Parent- und gemeinsamer Auflagen. Klassifikationscodes, Titel oder Erläuterungen werden im Code-Modus nicht als Maßnahmencode ausgegeben. Teiltextsuche und bisherige Normalisierung bleiben erhalten.

Der Suchbereich wird in der URL gespeichert; alte URLs ohne diese Angabe verwenden Alles. CSV, Matrix und übrige Filter verwenden denselben gefilterten Maßnahmenbestand. Bestehende Bedingungsfilter, UND/ODER, hierarchische JRC-Suche und Entwicklermodus bleiben erhalten.

## Umsetzung und Datenintegrität

Neue Dateien: `data/taxonomies.json`, `web/js/taxonomy-model.js`, `web/js/taxonomy-dialog.js`, `web/taxonomy.css` und versionierte Quellenübernahmen unter `tools/taxonomy_sources/`. `tools/build_taxonomies.py` erzeugt das Quellenregister offline und wiederholbar. Der normale Katalogaufbau validiert IDs, Eltern, Zyklen und die vollständige Verknüpfung zum Vokabular; die Originaldateien werden weiterhin bytegleich für den JSON-Viewer veröffentlicht.

Nur **vier vorhandene kanonische Dateien** sind geändert: Vokabulare, Filter-/Hierarchieinventar, Wartungsmetadaten und Changelog. **468 vorherige kanonische Dateien bleiben bytegleich**, darunter alle 458 Maßnahmen, Auflagen, Klassifikationszuordnungen, Quellenboxen und Beziehungen. Eine neue kanonische Datei ist das Taxonomieregister. Alle 18 Maßnahmen-PDFs und die gelieferte CSP-Datei bleiben unverändert. Der endliche, prüfsummengeschützte Nachweis liegt unter `docs/audit_v10_4/corrections.json`. Die bisherigen Prüfberichte werden nicht nachträglich umgeschrieben.

## Prüfgrenzen

Die native Browserdarstellung wurde mit den ursprünglichen Anwendungsmodulen in einer **lokalen Chromium-Renderer-Testumgebung** geprüft: echte Dialoge, Layout, Maus, Tastatur, Suche, DOM, JSON-Ansicht und unveränderte Katalogdaten. Browsernetzwerkzugriffe fanden dabei nicht statt. Die direkte Browsernavigation zur laufenden lokalen Seite war hier durch `ERR_BLOCKED_BY_ADMINISTRATOR` gesperrt. Das wurde nicht umgangen. Der PDF-Transport ist in dieser Rendererprüfung ein ausdrücklich benanntes Testdouble; der vorhandene PDF-Viewer besitzt eigene Regressionstests, und die tatsächliche HTTP-/PDF-Auslieferung wird unabhängig am gestarteten Python-Server geprüft.

Die genauen Testergebnisse und Screenshots liegen unter `docs/qa/`, insbesondere `release-v10_4.json` und `native-v10_4/results.json`. Windows und die VS-Code-Eingabemaske wurden in dieser Linuxumgebung nicht nativ bedient. Linux-/SSH-Tasks und HTTPS-Argumente bleiben unverändert. Die nginx-Vorlagen setzen Webroot-, Zertifikats- und Schlüsselpfade jetzt in Anführungszeichen. Der reale Test aus einem Pfad mit Leerzeichen hat diese zusätzliche Korrektur aufgedeckt; dadurch bleiben solche Pfade jeweils ein gültiges nginx-Argument.

## Start und Pflege

Vollständiges ZIP in einen neuen Ordner entpacken und wie bisher `START.bat`, `python3 start.py` oder die vorhandene VS-Code-Aufgabe mit Portabfrage starten. Kein zusätzlicher Serverdienst, API-Schlüssel oder Paketdownload ist für den Normalbetrieb nötig. Nach Austausch eines laufenden alten Projekts den Server neu starten und den Browser einmal neu laden, bei Bedarf mit Strg+F5.

Für eine spätere Quellenkorrektur zuerst die versionierte Übernahme und den Quellenstatus berichtigen, dann `python3 -m tools.build_taxonomies` und `python3 -m tools.build_catalog --verify-pdfs` ausführen. Klassifikationszuordnungen werden dadurch nicht automatisch neu vergeben. Die Wartungsnachweise dienen als unveränderliche Release-Prüfung; beabsichtigte spätere Datenänderungen benötigen einen neuen Nachweis statt einer Überschreibung der alten Berichte.
