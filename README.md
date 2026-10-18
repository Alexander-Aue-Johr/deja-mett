# Deja METT

Ein lokales Dashboard zum Erkunden, Vergleichen und Nachvollziehen von Agrarumwelt-, Klima- und Vertragsnaturschutzmaßnahmen aus den bereitgestellten bayerischen und nordrhein-westfälischen PDF-Unterlagen.

Das Projekt enthält die Anwendung, die bearbeitbaren Daten, alle 18 Original-PDFs und den PDF-Viewer. Für den normalen Betrieb werden keine Pakete nachgeladen. Ein aktueller Desktop-Browser und Python 3.10 oder neuer genügen. Node.js ist ausschließlich für die mitgelieferten Entwicklertests erforderlich.

## Aktueller Wartungsstand 10.4.0 (Maßnahmenversion 0.10)

Die kurzen und langen Klassifikationslabels besitzen jetzt **Taxonomie-, PDF- und JSON-Schaltflächen**. Ein frei verschieb-/zoombares modales Taxonomiediagramm zeigt die aktive Klasse pulsierend und weitere Zuordnungen derselben Maßnahme blau. Ein Klick auf einen weiteren zugeordneten Knoten führt zur belegten Auflage. Beschreibungs- und Informationsmodus zeigen Originalquellenangaben, explizite CAPRI-Querverweise und eure CSP-Aliase.

Die Klassifikationsauswahl enthält **alle bestätigten eingebundenen Definitionen** mit kontextabhängigen Trefferzahlen; Nulltreffer sind grau. **Suchen nach Alles / Code / Titel / Auflagentext** trennt die Textbereiche in Maßnahmen und Kombinationen. Zuordnungen, Auflagen, PDFs und die Maßnahmenversion 0.10 bleiben unverändert.

**Wichtige Quellenabgrenzung:** JRC verwendet die Original-Tabellenhierarchie; ein nicht sicher abrufbarer Wasser-Zwischenknoten ist ausdrücklich ungeprüft und nicht auswählbar. CAPRI bleibt nach Tabellen/Namensräumen organisiert, keine erfundene gemeinsame Klassenontologie. JRC-CSP-Beschreibungen werden nicht erfunden. [Änderungen, Quellen und Prüfumfang](docs/AENDERUNGEN_V10_4.html), [Textfassung](docs/AENDERUNGEN_V10_4.md), [Lizenzen](docs/sources/TAXONOMY_LICENSES.md).

### Erhaltener Wartungsstand 10.3.0

46 freigegebene JRC-CSP-Entscheidungen aus 61 CSV-Zeilen sind editionsgenau übernommen. Fünf Quellenabschnitte zeigen jetzt die konkrete Hüteschafhaltung samt Tierart bereits im Fakt; drei falsche A32-Ableitungen sind korrigiert. CAPRI/JRC-Zuordnungen bleiben unverändert. Der Start erfolgt weiterhin direkt ins Dashboard ohne Splash.

**Linux-Portabfrage:** In VS Code den Ordner `deja-mett` öffnen und **Terminal → Aufgabe ausführen → Deja METT: Linux / SSH starten (Port wählen)** wählen. Der Port wird vor dem Prozessstart abgefragt. Python 3.10+ wird als `python3` auf dem lokalen oder Remote-SSH-Linuxrechner verwendet.

**HTTPS:** Direktes TLS im Starter und zwei nginx-Vorlagen sind vorbereitet. Zertifikate/Schlüssel, DNS und Zugriffsrechte müssen auf dem Server eingerichtet werden. Für dauerhaften Mehrbenutzerbetrieb wird die statische nginx-Site empfohlen; die Anwendung selbst benötigt keine Python-API. Details: [HTTPS_LINUX.md](docs/HTTPS_LINUX.md).

**Bericht:** Alle freigegebenen Änderungen und Quellen (Git-Historie). Die aktuelle Softwareversion lautet `10.4.0`; alle Maßnahmendaten behalten bewusst `"version": "0.10"`.

Die frühere Überarbeitung **V10** ist im durchsuchbaren Änderungs- und Prüfbericht (Git-Historie) dokumentiert. Er enthält alle 68 Auflagenkorrekturen, die Relevanzprüfung aller 85 Klassifikationskategorien, konkrete Filterergebnisse und Begründungen für unveränderte Zuordnungen. Der Filterabgleich V9 (Git-Historie), das [Klassifikationsmodell V8](docs/KLASSIFIKATIONEN_UND_FACETTEN_V8.md) und die früheren Quellenprüfungen bleiben als Historie erhalten.

**Nachtrag zur Katalogversion 0.10:** Alle Maßnahmen erhalten `"version": "0.10"`. Die neue **Changelog**-Seite zeigt die Entwicklung von **0.1 bis 0.10**; der schaltbare **Entwicklermodus** ergänzt Filter für Maßnahmenversion, Subject-Kennung und `coverage_note`. Die Änderungsübersicht des Nachtrags (Git-Historie) erklärt Bedienung und Datenentscheidungen. Mehrfach-Faktlisten werden im Dublettenbericht (Git-Historie) mit ihren begründeten Zusammenführungen dokumentiert. Die [lesbare Versionshistorie](docs/CHANGELOG.md) bleibt auch außerhalb der Anwendung zugänglich.

**Version 10:** Fakten erscheinen als zusammengehörige, dezent unterteilte Chips. Ein Klick auf ein Teilsegment öffnet den kanonischen Gesamtfakt im JSON und hebt genau dessen Teilfeld hervor. Hover und Tastaturfokus wechseln die Markierung im bereits geöffneten Fakt. Die zusätzlichen Klassifikationsfilter verwenden Checkboxen und fachlich passende Eigenschaften; die JRC-Suche schließt standardmäßig Unterkategorien ein und lässt sich auf direkte Zuordnungen begrenzen. Kleine Code-Tags zeigen die drei Klassifikationssysteme auch in der Ergebnisliste.

**Datenprüfung V10:** 68 Auflagen wurden gezielt an ihren Originalbelegen überarbeitet; 29 fehlende Fakten ergänzt. 17 Fakten gruppieren gemeinsam geregelte Gegenstände, ohne deren Operator oder Modalität zu vervielfachen. Dokumentierte Ausnahmen, geprüfte Abschnitte ohne dokumentierte Ausnahme und ungeprüfte Angaben bleiben unterscheidbar. Seltene Sonderbedingungen stehen weiterhin im Quelltext und sind mit `conditional: true` auffindbar. 25 der 27 Kategorien mit mehr als zehn Treffern besitzen mindestens eine belegte Verfeinerung auf höchstens zehn Treffer; G24 und G27 erhalten keine künstliche Unterteilung.

**Historischer Stand Version 9:** Damals fanden **Tierart Ziege ODER Schaf** und **JRC-CSP SHGT** exakt dieselben **19 Maßnahmenfassungen**. Nach der freigegebenen CSP-Ergänzung in 10.3 findet SHGT auch W19/Q19 über ihren dokumentierten Parent-Bezug (21 gegenüber 19). Dieser begründete Unterschied wird nicht durch erfundene Tierfakten beseitigt. Quellengeprüfte Ergänzungen schließen fehlende Tierattribute und Kategorien; 76 Fassungen erhalten insgesamt 145 zusätzliche CAPRI-/JRC-CSP-Zuordnungen. Vierzehn vorhandene Auflagensätze sind gezielt korrigiert, darunter die echte Alternative **Mahd ODER Hüteschafhaltung** bei A24/B30 und die auf B57/H28/W07 begrenzte Streuobst-Sanktionsdefinition. Die Auflagentexte, Original-PDFs, Quellengeometrie, IDs und Kombinationen bleiben erhalten. Begründete Unterschiede zwischen Tier-/Auflagenbezug und positivem Fördergegenstand werden nicht durch pauschale Umklassifizierung verdeckt.

**Weiterhin aus Version 8 enthalten:** Drei getrennte Klassifikationssysteme – **CAPRI – Modellkategorien**, **JRC – Landwirtschaftliche Praktiken** und **JRC-CSP – Flächen- und Tierkategorien** – bieten zusätzliche beleggebundene Filter. Ein Praxisbezug behält seine Bedeutung als Verpflichtung, Verbot, Erlaubnis oder Bedingung. Die beigefügte CSP-Liste mit ihren 14 Codes und Quellen ist integriert. **CSV exportieren** gibt die gesamte gefilterte Maßnahmenauswahl mit kurzen Spalten und den drei Code-Spalten aus.

**Weiterhin aus Version 7 enthalten:** Maßnahmen und Kombinationen verwenden dieselben erweiterten Filter. Neue Bedingungen beginnen mit **Alle Merkmale**. Anklickbare **UND/ODER**-Verknüpfungen und sichtbare Gruppen zeigen die Auswertung. Deutsche kontrollierte Begriffe fassen echte Synonyme zusammen; Bedeutung und vorangehende Auswahlfelder begrenzen die nachfolgenden Angebote auf tatsächlich passende Fakten. Gruppierte Bezüge führen bei Bedarf zu Tätigkeit, Gegenstand und dem genauen Originalwortlaut. Die ursprünglichen Auflagen bleiben vollständig erhalten.

**Weiterhin aus Version 6 enthalten:** Wiederholte Klicks auf dieselbe PDF-Quelle behalten die vorhandene Ansicht, die gerenderten Seiten, den Zoom und die Markierungen. Die Markierungen entstehen für die Zielseite und nahe Seiten; weitere Seiten werden beim Blättern ergänzt. Alle Rechtecke einer ausgewählten mehrteiligen Quelle pulsieren gemeinsam. Ein bereits angezeigter identischer JSON-Datensatz behält seinen geöffneten Baum; laufende identische Ladeanforderungen werden geteilt.

65 nachgewiesene doppelte oder vermischte Alteinträge sind durch ihre quellentreuen Nachfolger abgelöst. Sie erscheinen nicht mehr in aktiven Auflagenlisten, Suchtexten und Filterfacetten. 99 aktive Einträge wurden anhand der Originalquellen präzisiert. Die kanonischen Daten behalten alle **2.473 ursprünglichen Positionen**, davon **2.408 aktiv** und **65 als Datenhistorie**. Auf einer Nachfolgerauflage führt **Datenhistorie** zum archivierten Originaldatensatz im JSON. Eine redaktionelle Ablösung ist unabhängig davon, aus welcher Förderperiode eine Maßnahme stammt.

Die Funktionen aus V5 bleiben enthalten: **Diese Maßnahme**, **Direkter Parent** und **Gemeinsame Auflagen** stehen in getrennten Reitern. PDF-Markierungen führen zum konkreten Dashboarddetail zurück und öffnen dessen Reiter. PDF und gespeichertes JSON stehen in einem gemeinsam verstellbaren Quellenbereich zur Verfügung. Die Kopfzeile mit Bundesland, Periode und Maßnahme bleibt sichtbar. Sidebarbild, Schiefertextur und der Windows-Starttask mit Portabfrage bleiben erhalten.

Der aktive Bestand enthält **3.432 strukturierte Fakten und 410 Regeln** in **1.827 Auflagen-/Kontexteinträgen**. **734 Einträge** besitzen numerische oder zeitliche Filterfacetten; Tätigkeiten und Kategorien lassen sich zusätzlich ohne Zahlenwert filtern. **26.339 aktive Maßnahmen-Auflagen-Verbindungen** haben einen ausdrücklichen Geltungsbereich. Im Nachtrag zu 0.10 wurden **167 redundante Fakten in 159 Gruppen** zusammengeführt. Die Originaleinträge sind mit ihrer jeweiligen Nachfolger-ID in `structured.fact_history` erhalten; eigenständige Bedingungen mit unterschiedlichen Gegenständen oder Geltungsbereichen bleiben getrennt.

Einleitungen und Fortsetzungen sind gemeinsam belegt; reine Quellenüberschriften werden nicht als nummerierte Auflagen ausgegeben. Ein konkretes Beispiel zeigt weiterhin die [EA-Rekonstruktion ohne Quelltext](docs/examples/EA_rekonstruktion.txt) und ihre [strukturierten Ausgangsdaten](docs/examples/EA_ohne_quelltext.json). Historische Prüfberichte behalten die Zählstände ihrer jeweiligen Version.

## Starten

1. Das ZIP **vollständig entpacken**. Nicht direkt im ZIP auf Dateien doppelklicken.
2. Unter Windows im entpackten Ordner `deja-mett` auf **START.bat** doppelklicken. Der Starter verwendet die vorhandene Python-Installation.
3. Das Browserfenster öffnet sich automatisch. Das Terminalfenster während der Nutzung geöffnet lassen; mit **Strg+C** beenden.

Falls Python noch fehlt, zuerst Python 3.10 oder neuer installieren. Danach den Starter erneut öffnen.

Alternativ im Projektordner:

```bash
# Windows (cmd.exe)
START.bat
# Windows (PowerShell)
.\START.bat

# macOS / Linux
python3 start.py
```

Die Standardadresse ist `http://127.0.0.1:8765/`. Wenn der Port belegt ist, wird ein freier Folgeport verwendet; die tatsächliche Adresse steht im Terminal. Falls kein Browserfenster erscheint, diese Adresse dort kopieren und im Browser öffnen. `web/index.html` benötigt einen lokalen HTTP-Server und wird deshalb über den Starter geöffnet.

```bash
# Eigenen Port verwenden und den Browser selbst öffnen
python3 start.py --port 9000 --no-browser

# Daten einschließlich Original-PDF-Prüfsummen prüfen und beenden
python3 start.py --check
```

Der Server ist standardmäßig nur auf dem eigenen Rechner erreichbar. Die Anwendung benötigt weder Benutzerkonto noch API-Schlüssel oder Datenbankserver. Original-PDFs und PDF.js liegen im Projekt. Eingebettete PDF-Schriften bleiben unverändert; für nicht eingebettete Standardschriften wird die Systemschrift-Unterstützung von PDF.js verwendet. Externe Taxonomie-Links werden erst geöffnet, wenn sie angeklickt werden.

### VS Code: Starten mit Portabfrage

1. Den entpackten Ordner **`deja-mett`** in VS Code öffnen, also den Ordner mit `start.py` und `.vscode`.
2. **Terminal → Run Task… / Aufgabe ausführen…** wählen.
3. **Deja METT: Dashboard starten (Port wählen)** auswählen.
4. Den gewünschten Port eingeben, beispielsweise **9000**. Der Vorschlag ist **8765**; **0** lässt das Betriebssystem einen freien Port wählen.

Der Task baut und prüft den Katalog, startet das Dashboard und öffnet den Browser. Die tatsächliche Adresse steht im integrierten Terminal. Ist der gewünschte Port bereits belegt, versucht der Starter die nächsten 29 Ports. Zum Beenden im Task-Terminal **Strg+C** drücken; für einen anderen Port den Task danach erneut starten.

Die Konfiguration liegt in [`.vscode/tasks.json`](.vscode/tasks.json). Unter Windows startet der Task die systemeigene `cmd.exe` über ihren absoluten Pfad und führt `START.bat` im Projektordner aus. Der Starter sucht einen funktionsfähigen Interpreter ab Python 3.10: zuerst in `.venv` und `venv`, dann über `py.exe`, `python.exe` und `python3.exe` im PATH und zuletzt in üblichen benutzerspezifischen Python-Verzeichnissen. Ein fehlender `py`-Launcher verhindert damit nicht mehr den Start. Unter macOS/Linux verwendet der Task weiterhin `python3`. Eine VS-Code-Python-Erweiterung ist nicht erforderlich.

Der Port wird unter Windows als `DEJA_METT_PORT` übergeben und in Python validiert; er wird nicht als Shellbefehl ausgewertet. Ein ausdrückliches `--port` hat Vorrang. Ein bestimmter Python-Interpreter kann optional mit der Umgebungsvariable `DEJA_METT_PYTHON` ausgewählt werden; ein ungültiger expliziter Pfad führt zu einer verständlichen Fehlermeldung. Der verwendete Interpreter wird im Terminal angezeigt. Globale Terminalprofile werden nicht geändert.

Für eine Installation an einem anderen Ort gibt es zusätzlich **Deja METT: Python-Pfad selbst angeben (Port wählen)**. Dieser zweite Task fragt nach dem vollständigen Pfad zu `python.exe` (ohne Anführungszeichen) und dem Port. Der normale Starttask benötigt diese zusätzliche Eingabe nicht.

Die Portabfrage verwendet die offizielle [VS-Code-Eingabevariable `promptString`](https://code.visualstudio.com/docs/reference/variables-reference#_input-variables); der Start erfolgt als [Prozesstask mit Windows-Override](https://code.visualstudio.com/docs/debugtest/tasks#_operating-system-specific-properties).

## Enthaltener Datenstand

Der aktuelle Bestand umfasst **18 PDF-Dateien mit 306 physischen Seiten** und **458 Maßnahmen-/Referenzdatensätze**. Davon erscheinen **453 Fassungen und Referenzen** im regulären Katalog; fünf in der Quelle unbesetzte oder unvollständig bezeichnete Einträge bleiben gesondert als Platzhalter gespeichert.

Diese Zahl zählt Dokumentfassungen und eigenständige Maßnahmenbausteine. V4 ergänzte zwei partielle Teich-Datensätze zur Richtlinie ab 2022 und zehn bundesweite Ökoregelungsreferenzen aus den BY-Kombinationstabellen. V5 ergänzt 59 ausdrücklich partielle Übersichtsfassungen zu VNP/EA 2012–2016 und KULAP ab 2018; weitere 14 bereits vorhandene Übersichtseinträge sind nun ebenfalls als solche gekennzeichnet. Ein allgemeiner Programmteil oder eine Referenz ist im Dashboard kenntlich und entspricht keinem zusätzlich erfundenen vollständigen Förderprogramm. Doppelt beigefügte NRW-Anlagen liefern zusätzliche Fundstellen zu denselben Datensätzen.

Alle 16 Bundesländer sind angelegt. Daten sind derzeit für **Bayern (BY)** und **Nordrhein-Westfalen (NW)** vorhanden. Die Förderperioden **2007–2013**, **2014–2020 mit Übergang 2021/22** und **2023–2027** enthalten Datensätze. **2000–2006** ist als leere Periode vorbereitet. Weitere Perioden können als Datensätze ergänzt werden.

Ein Dokumentname bestimmt die Förderperiode nicht allein. Innerhalb der bayerischen PDFs enthaltene historische Anlagen und unterschiedliche Verpflichtungszeiträume sind getrennt zugeordnet. Die Dokumentfassung ist sichtbar und filterbar.

## Bedienung

### Maßnahmen, Länder und Perioden

Die Startseite bietet Suche, Filter, Sortierung und eine paginierte Ergebnisliste. Ein Klick auf ein Bundesland oder eine Förderperiode öffnet dieselbe Maßnahmenübersicht mit dem entsprechenden Filter. Die übrigen Filter bleiben dort verfügbar. Auch leere Bundesländer und Perioden sind sichtbar. Die Auswahlwerte für Förderperiode, Programm und Dokumentfassung werden aus dem jeweils passenden Datenbestand gebildet; ein Wechsel des Bundeslandes setzt unpassende untergeordnete Werte zurück.

Die Detailseite enthält Titel, ursprünglichen Code, Förderprämien und Varianten, Auflagen mit typisierten Bedingungen, Zuordnungen zu CAPRI, JRC und JRC-CSP samt beleggebundenen Klassifikationsfacetten, Kombinationsregeln, gerichtete Erweiterungen bzw. Anpassungen und weitere Fassungen derselben Maßnahmenfamilie. Der Auflagenbereich beginnt mit dem Reiter **Diese Maßnahme**. **Direkter Parent** enthält Auflagen einer ausdrücklich vorausgesetzten Basismaßnahme oder des unmittelbar übergeordneten Quellenabschnitts; die Herkunft steht über der jeweiligen Gruppe. **Gemeinsame Auflagen** enthält programmweite und andere breit geltende Vorschriften in einer eigenen Liste. Falls eine Zuordnung ungeklärt bleibt, erscheint zusätzlich **Zuordnung prüfen**. Jede Verknüpfung steht genau einmal in einem dieser Bereiche.

Die kleine Aktion **Zuordnung** zeigt Begründung, Quellenbeleg und den gespeicherten JSON-Eintrag zum Geltungsbereich. Ein bloßes „kombinierbar mit“ erzeugt keine Vererbung. Auch die Anzahl der Maßnahmen, die einen Text teilen, begründet für sich allein keine Parent-Zuordnung. Quellkontexte bleiben unnummeriert; jeder Reiter zählt seine materiellen Auflagen getrennt.

### Changelog und Entwicklermodus

**Changelog** öffnet die zehn Katalogversionen **0.1 bis 0.10** mit einer kurzen Zusammenfassung und den jeweiligen Änderungen. Die Einträge entsprechen den früher als V1 bis V10 bezeichneten Projektständen. Der aktuelle Nachtrag steht gesondert in Version 0.10. Die erhaltenen Detailberichte erläutern die historischen Prüfungen; ihre damaligen Zählstände gelten für die jeweilige Fassung.

Der Schalter **Entwicklermodus** ergänzt die Filter um technische Angaben zur Datenpflege:

- **Maßnahmenversion** sucht nach dem gespeicherten Feld `version`. Alle bestehenden Maßnahmen tragen zunächst den Textwert `0.10`.
- **Subject-Kennung** erschließt die gespeicherten Subject-IDs, beispielsweise `plot_area`, zusätzlich zu den fachlich gruppierten Bezügen der normalen Filter.
- **Abdeckungshinweis** erschließt den gespeicherten Text in `structured.coverage_note` einer Auflage. So lassen sich etwa Maßnahmen mit einer bestimmten dokumentierten Teilrekonstruktion finden.

Die Katalogversion bezeichnet den Bearbeitungsstand der Daten. Förderperiode und Dokumentfassung beschreiben weiterhin den fachlichen und zeitlichen Quellenbezug der Maßnahme. Die Versionswerte werden als Zeichenketten gespeichert, damit `0.10` von `0.1` unterscheidbar bleibt.

### Rücknavigation, JSON und geteilte Quellenansicht

Ein Klick auf eine PDF-Markierung zeigt die zugehörigen Maßnahmen und **einzelnen Felder**. Ein Feld öffnet die richtige Maßnahme, wechselt bei Bedarf zum passenden Auflagenreiter, klappt nötige Bereiche auf und scrollt zum konkreten Titel, Betrag, Auflagentext, Fakt, Klassifikationscode oder Beziehungsbeleg. Die Stelle wird kurz blau hervorgehoben. Innerhalb derselben Maßnahme bleibt die aktuelle PDF-Auswahl erhalten.

Der zusätzliche **JSON**-Knopf zeigt die tatsächlich gespeicherte Angabe mit Dateipfad und JSON Pointer, etwa `data/requirements.json#/42/structured/facts/0`. Das ist die kanonische JSON-Datei und keine nachgebildete Dashboardansicht. Im JSON-Baum sind übergeordnete Objekte und benachbarte Einträge zugänglich; große Listen laden ihre Äste abschnittsweise. Die Ansicht ist lesend. Datenänderungen erfolgen weiterhin in den Dateien unter `data/`.

Die Chips unterhalb eines Auflagentextes sind in adressierbare Teilfelder unterteilt, etwa **Getreideanteil: · höchstens · 66 · %**. Klick auf `%` öffnet den gesamten gespeicherten Fakt und markiert `unit: "percent"`; `66` markiert `value`, „höchstens“ den `operator`, „Getreideanteil“ das aufgeklappte `subject.label`. Bei geöffnetem JSON genügt Hover oder Tastaturfokus auf ein anderes Segment desselben Fakts. Das kleine PDF-Symbol neben dem Chip führt weiterhin zu dessen Originalfundstelle. Ockerfarbene Segmente kennzeichnen zusätzliche Bedingungen, die im Auflagentext nachzulesen sind.

Oben im Quellenbereich lassen sich **PDF** und **JSON** unabhängig ein- oder ausblenden. Sind beide sichtbar, liegt die PDF oben und JSON unten. Den waagerechten Anfasser ziehen, um die Höhe zu verteilen; Pfeiltasten funktionieren bei fokussiertem Anfasser ebenfalls. Der äußere senkrechte Anfasser steuert weiterhin die Breite zwischen Dashboard und Quellenbereich. Einblenden, Ausblenden und Größenänderungen erhalten den jeweiligen Lesestand.

Die Brotkrumennavigation bleibt beim Scrollen am oberen Rand des Dashboards. Sie zeigt Bundesland, Förderperiode, Maßnahmencode und Titel.

### Klassifikationen und passende Unterfilter

Die Hauptauswahl umfasst **CAPRI – Modellkategorien**, **JRC – Landwirtschaftliche Praktiken** und **JRC-CSP – Flächen- und Tierkategorien**. Die vorhandenen JRC-Einträge stehen in Baumreihenfolge. Bei Elternkategorien ist die erste Unterauswahl **Mit Unterkategorien** (Standard) oder **Nur direkte Zuordnung**. Dies verändert die Suche, nicht die gespeicherten fachlichen Zuordnungen. Beispielsweise liefert P21X sieben statt einer Maßnahmenfassung, wenn seine konkreten Unterkategorien einbezogen sind.

Weitere Unterfilter erscheinen ab elf Treffern, wenn die Daten eine passende Unterscheidung tragen. OANI bietet ausschließlich Tierart und konkrete Tätigkeit. F112 bietet belegte Ausnahmen und gemeinsam geregelte Düngemittel. Zeitpunkte stehen nur bei zeitbezogenen Kategorien zur Verfügung. Ein Filter bleibt sichtbar, wenn seine eigene Auswahl das Ergebnis unter elf Treffer senkt. Gespeicherte ältere Einschränkungen bleiben auch dann entfernbar, wenn sie inzwischen nicht mehr regulär angeboten werden.

Mehrere Häkchen **innerhalb eines Felds** gelten als **ODER**: Bei OANI können etwa Pferde und Kamelartige gemeinsam gewählt werden. **Zwischen Feldern** gilt **UND** innerhalb desselben belegten Zusammenhangs. Die ursprünglichen Bedingungs-, Prämien-, Tier-, Mengen- und Terminfilter bleiben vollständig erhalten und können damit kombiniert werden. „Keine dokumentierten Ausnahmen“ verlangt eine ausdrückliche Quellenprüfung; eine leere oder unvollständige Datenstruktur erfüllt diesen Filter nicht.

Die Code-Tags zeigen Kurzformen ohne ausgeschriebenen Systemnamen. Der Tooltip nennt das System und die Bedeutung. Hauptzuordnungen und belegte Auflagenbezüge können beide erscheinen; ein Praxisbezug kann ausdrücklich ein Verbot darstellen.

### Auflagen und Prüfstatus

Jeder geprüfte Absatz zeigt einen Status und seine konkrete Begründung. **Geprüft · Fakten zugeordnet**, **Geprüft · keine eigenständigen Fakten**, **Geprüft · Zuordnung unsicher** und **Geprüft · Quellenkontext** bleiben unterscheidbar. **Detailprüfung offen** kennzeichnet Einträge ohne dokumentierte Einzelprüfung. Die 448 aktiven Einträge ohne dokumentierte vollständige Einzelprüfung behalten diesen offenen Status. Die erneute PDF-Seitensichtung allein stuft sie nicht automatisch um.

Der Filter **Prüfstatus der Auflagen** findet Maßnahmen, die mindestens einen passenden Absatz enthalten. Die Kennzeichnung gilt für den einzelnen Absatz, nicht pauschal für die ganze Maßnahme. **Teilweise strukturiert** beschreibt unabhängig davon, ob die Fakten/Regeln den gesamten Inhalt wiedergeben. Auch ein einzeln geprüfter Absatz kann noch nicht vollständig formalisiert sein.

Die wiederholte Einleitung „Antragsberechtigt sind: …“ beziehungsweise „Förderkriterium ist, dass …“ macht Einzelpunkte verständlich. Quellenknöpfe markieren Einleitung und Einzelpunkt gleichzeitig; Fakten behalten außerdem ihre genaueren eigenen Fundstellen. Reine Maßnahmentitel erscheinen als unnummerierter Quellenkontext.

### Quellentreue und Datenhistorie

Die aktive Auflage folgt dem Originalwortlaut. Wiederholte Einleitungen und Tabellenköpfe dürfen zur Verständlichkeit dazugehören, wenn sie ebenfalls belegt sind. Redaktionelle Hinweise gehören nicht als scheinbares Zitat in den Auflagentext. Geprüfte Abschriften sind mit `source_fidelity` gekennzeichnet; der fachliche Prüfstatus in `review` bleibt davon unabhängig.

Frühere, ersetzte Zusammenfassungen bleiben unter `lifecycle.status: "superseded"` im JSON. `replaced_by` nennt die Nachfolger, `affected_measure_ids` die früheren Maßnahmenbesitzer und `evidence_source_refs` die Prüfbelege. **Datenhistorie** unter der aktuellen Auflage zeigt den Ablösungsgrund und öffnet auf Wunsch den archivierten Datensatz. Die alte Fassung wird nicht als weitere Auflage gezählt. Ein bestehender Dashboardlink auf eine abgelöste Auflagen-ID führt zu einem passenden aktiven Nachfolger und zeigt den Wechsel ausdrücklich an.

Überlappende Bounding Boxes sind nur ein Prüfsignal. Verschiedene Maßnahmencodes, Förderfassungen, Varianten, Alternativen und Ausnahmen können eine gemeinsame Quelle haben und bleiben getrennt. Bei abgelösten Sammeltabellen erhält eine Maßnahme nur ihre tatsächlich passenden Nachfolger; die Schnitttermine anderer Varianten gelangen dadurch nicht mehr in ihre Filter.

### Von einer Angabe zur Originalquelle

Titel, Codes, Auflagentexte, Mengen-/Zeitangaben, Prämien und Klassifikationsbelege lassen sich anklicken. Die Original-PDF öffnet sich **rechts neben dem Dashboard** in einem eigenen Pane, springt zur physischen PDF-Seite und positioniert die belegende Bounding Box im sichtbaren Bereich. Die Detailseite bleibt gleichzeitig sichtbar und lässt sich unabhängig vom PDF scrollen.

Der Trenner zwischen den Bereichen ist ziehbar. Mit fokussiertem Trenner ändern die Pfeiltasten die Breite; **Home** oder ein Doppelklick stellt gleiche Breite her. Das Dashboard passt seine Darstellung an den verbleibenden Platz an. Auf schmalen Geräten liegen die Bereiche untereinander. **Quellenbereich maximieren** schaltet ausdrücklich in die Vollansicht; derselbe Knopf führt zurück zur geteilten Ansicht. Beim Schließen erhält das Dashboard wieder den gesamten Platz.

Bei einer tatsächlichen Breitenänderung werden die Seiten neu eingepasst und die benötigten Seiten in passender Auflösung gerendert. Ein erneuter Quellenklick mit unveränderter Breite löst diesen Neuaufbau nicht aus. Die Markierungen bleiben an ihre PDF-Koordinaten gebunden. Die überarbeiteten Bounding Boxes liegen enger am Text und vermeiden zusätzlichen vertikalen Abstand. Tatsächlich gemeinsam belegte oder sich inhaltlich überschneidende Zuordnungen können sich weiterhin überlagern.

| Farbe | Bedeutung relativ zur aktuell betrachteten Maßnahme |
| --- | --- |
| Gelb | Die ausgewählte Angabe |
| Blau | Weitere Angaben der aktuellen Maßnahme |
| Türkis | Angaben einer dokumentiert kombinierbaren Maßnahme |
| Violett | Angaben einer Maßnahme, welche die aktuelle Maßnahme ergänzt oder ändert |
| Rosa | Angaben einer Basismaßnahme, die durch die aktuelle Maßnahme ergänzt oder geändert wird |
| Grau | Angaben anderer zugeordneter Maßnahmen |
| Keine Markierung | Im Datenbestand noch nicht zugeordneter Bereich |

Die Farben können einzeln ausgeblendet werden. Enthält eine Angabe mehrere Fundstellen, wechselt **Weitere Fundstelle** zwischen ihnen. **Zur Fundstelle** springt zum ersten Beleg im aktuell geöffneten Dokument. Zoom, Seitenwahl, Vollansicht und ein Link zur unveränderten PDF sind vorhanden. Lange ausgewählte Quelltexte bleiben vollständig verfügbar und können innerhalb des Textbereichs gescrollt werden. Bei mehreren Zuordnungen zeigt ein Klick auf die Box die verknüpften Maßnahmen und einzelnen Felder; ein weiterer Klick bringt das konkrete Dashboarddetail in den sichtbaren Bereich und hebt es kurz hervor.

Eine Markierung bedeutet, dass eine Stelle zugeordnet wurde. Sie bescheinigt keine vollständige fachliche Prüfung des gesamten Absatzes. Gemeinsame Auflagen können mehrere Maßnahmen als Besitzer haben. Bei Überlagerungen hat die ausgewählte bzw. aktuelle Angabe Vorrang.

### Zusammenhängende Auflagen und strukturierte Bedeutung

Ein zusammenhängender Quellabschnitt bleibt als eine Auflage erhalten, auch wenn der Text im PDF über mehrere Zeilen, Spalten oder Seiten verteilt ist. Mehrere Fundstellen können zu derselben Auflage gehören. Ein Wort, ein Satz oder eine zusammengehörende Bedingung soll nicht allein wegen eines Layoutwechsels in getrennte Auflagen zerfallen. Die Originalbelege bleiben dabei erhalten.

Unter dem vollständigen Auflagentext stehen die **filterbaren Fakten**. Ein Abschnitt kann mehrere Fakten liefern, etwa eine Frist, eine Mindestfläche und eine Höchstzahl von Ausnahmejahren. Ein Faktchip führt nach Möglichkeit zu seinem eigenen Beleg. Die Bedeutung einer Angabe wird kenntlich gemacht: Eine Voraussetzung, Ausnahme oder Folge wird nicht als unbedingte Verpflichtung bezeichnet.

**Strukturierte Bedeutung** lässt sich unter den Chips aufklappen. Diese Ansicht wird aus den gespeicherten Fakten und Regeln erzeugt, ohne den Auflagenquelltext oder die Belegzitate als Darstellungstext zu verwenden. Sie kann quantitative Vergleiche, Zeitbezüge, Pflichten, Verbote, Erlaubnisse sowie WENN/DANN-, UND-, ODER- und Ausnahmeregeln wiedergeben. Die Regeln verknüpfen Fakten über IDs in einem logischen Ausdrucksbaum (AST).

Die Strukturierung ist nicht für jeden Abschnitt vollständig. **Teilweise strukturiert** (`partial`) weist auf einen solchen Arbeitsstand hin; nicht modellierte Textanteile bleiben als Restbereiche (`residual_spans`) nachvollziehbar. **Strukturiert** (`curated`) bezeichnet einen gezielt modellierten Abschnitt. Dieser Status ist keine Freigabe der gesamten Maßnahme oder ihrer Förderfähigkeit. Die Originalauflage bleibt in beiden Fällen vollständig sichtbar. Datenfelder und Erweiterungsregeln sind in [docs/DATENMODELL.md](docs/DATENMODELL.md) erläutert.

### Semantisch nach Mengen, Tierarten und Zeiten suchen

Unter **Mengen, Tiere, Zeiten & Tätigkeiten** beginnt jede neue Bedingung ohne Einschränkung. Wähle zuerst die Bedeutung, dann Merkmal, Tierart, Einheit und den gruppierten Bezug. Bei Bedarf folgen Tätigkeit, Gegenstand und genauer Originalbezug. Nachfolgende Auswahlfelder bieten nur Werte aus passenden anwendbaren Fakten an. Innerhalb einer Bedingung müssen alle Angaben denselben Fakt betreffen. Mehrere Bedingungen werden über anklickbare **UND/ODER**-Schaltflächen verbunden; UND bindet stärker als ODER. Die sichtbaren Gruppen und eine Formel wie `1 ODER (2 UND 3)` zeigen die Auswertung. Leere Zeilen haben keine Filterwirkung. Übergeordnete Filter gelten außerhalb dieser Formel.

Das ausdrücklich gewünschte Beispiel ist als Testfall umgesetzt:

1. **Beispiel: 12 Tiere** anklicken, oder **Merkmal: Tierzahl**, **Einheit: Tiere / Stück**, **Wert: 12** wählen.
2. Optional **Mutterschaf**, **Schaf** oder **Ziege** als Tierart wählen.
3. Ohne weitere einschränkende Filter, insbesondere bei Auswahl aller Förderperioden, wird der bayerische Datensatz **A27, Fassung 2012**, aufgrund der belegten Jahresdurchschnittsbedingung „mindestens 10 Mutterschafe/-ziegen“ gefunden. Bei Wert 9 passt diese Einzelbedingung nicht. Der Beispielknopf erhält die übrigen Filter; eine Auswahl von NW oder einer anderen Förderperiode kann diese Fassung deshalb ausschließen.

Eine Tierart lässt sich auch ohne Zahlenwert suchen. Damit werden beispielsweise belegte Ziegenbezüge ohne erfundene Mindesttierzahl gefunden. Artenbezeichnungen und präzisere Labels, etwa Mutterschaf, bleiben unterscheidbar.

Standardmäßig wird geprüft, ob der eingegebene Wert die einzelne Quellenbedingung erfüllt: **12 ≥ 10**. Wer stattdessen nach dem in einer Auflage genannten Grenzwert suchen möchte, wählt einen der Modi **Grenzwert der Auflage = / ≥ / ≤ Eingabe**.

Der optionale Filter **Bedeutung** unterscheidet **Pflicht**, **Verbot**, **Voraussetzung**, **Ausnahme**, **Folge** und **Erlaubnis**. Ohne Auswahl werden alle Bedeutungen berücksichtigt. So lässt sich zum Beispiel gezielt nach einer Bedingung für eine Ausnahme suchen, ohne deren Grenzwert als allgemeine Verpflichtung zu behandeln.

Flächenwerte können zwischen ha, ar und m² umgerechnet werden. Tiere, Bäume, GV, RGV und Besatzdichten werden nicht ohne sachliche Grundlage ineinander umgerechnet. Bei regelmäßig wiederkehrenden Datumsbedingungen wird der Monat und Tag verglichen; ein Bezug wie **Schnittzeitpunkt** grenzt den Vorgang ein. Zeitfenster über den Jahreswechsel werden berücksichtigt. Ein ausdrücklich belegter 28./29.-Februar-Termin wird anhand des eingegebenen Jahres verglichen. **Kalenderjahr eines Vorgangs** trennt Jahreszahlen wie 2005 von einer Dauer. Bei Dauerangaben entsprechen zwei Jahre 24 Monaten; feste Monats-/Tagesumrechnungen werden nicht erfunden. Der Oberbegriff Fisch findet die belegten Karpfen-/Schleienangaben. Stück und Tiere sind nur bei tatsächlichen Tierzahlbedingungen gleichwertig.

**Ein Filtertreffer betrifft eine erfasste Einzelbedingung.** Er ist keine vollständige Förderfähigkeitsprüfung eines Betriebs. Alternativen, Ausnahmen, Bezugsebenen und zusätzliche Bedingungen bleiben am Originalbeleg prüfbar. Noch nicht typisierte Angaben sind weiterhin über den Auflagentext suchbar.

### Prämien filtern und Kombinationen prüfen

Der Prämienfilter trennt Betrag, Bezugsgröße, Einheit und Zahlungszeitraum. Unter **Betragsart** sind Prämien/Varianten, Zusatzprämien, Förderhöchstbeträge sowie Kürzungen/Abzüge separat auswählbar. Grundprämien und Varianten werden von Zuschlägen, Kürzungen und Höchstbeträgen unterschieden. Ein Förderhöchstbetrag wird nicht als regulärer Prämiensatz behandelt. Zuschläge zu einer vorhandenen Grundprämie bilden keine irreführende Untergrenze der Gesamtprämie.

Unter **Kombinationen** stehen eine Matrix und eine Regelliste zur Verfügung. Der zusätzliche gemeinsame Filterbereich bietet Dokumentfassung, CAPRI/JRC/JRC-CSP samt zusätzlichen Klassifikationsfacetten, Prämien- und Prüfstatusfilter sowie dieselben semantischen UND/ODER-Bedingungen wie die Maßnahmenübersicht. Die Treffer begrenzen **beide Matrixachsen** und die Regelliste. Ausgefilterte Fokusmaßnahmen und Paare werden zurückgesetzt. Suche, Ansichtsart und sämtliche Filter bleiben in der URL erhalten. Die Auswahlfelder folgen der Reihenfolge **Bundesland → Förderperiode → Programm**: Das Bundeslandfeld enthält die Länder mit Maßnahmen im Datenbestand; die Perioden stammen aus dem gewählten Bundesland und die Programme aus der Kombination von Bundesland und Periode. Für Nordrhein-Westfalen wird daher kein bayerisches KULAP-Programm angeboten. Ein Wechsel setzt ungültige untergeordnete Werte zurück und erhält weiterhin passende Werte.

Ein direkter Link zu einem noch leeren Bundesland zeigt einen entsprechenden Hinweis und deaktivierte untergeordnete Auswahlfelder. Die allgemeine Länderübersicht enthält weiterhin alle Bundesländer. Ein Suchtext kann innerhalb einer gültigen Auswahl auch zu einer leeren Trefferliste führen.

Zeilen- und Spaltentitel öffnen die Maßnahme. Eine Zelle zeigt die dazu erfassten Quellenregeln und, soweit belegbar, die resultierende Prämie der gewählten Varianten.

Die Matrix unterscheidet **kombinierbar**, **bedingt / Kürzung / Quellenkonflikt**, **ausgeschlossen** und **nicht belegt**. Ein unbekanntes Paar wird nicht automatisch zugelassen. Abweichende Fassungen bleiben getrennt sichtbar.

Berechnet werden nur dokumentierte Rechenregeln: expliziter Gesamtbetrag, Summe, Summe mit beziffertem Abzug oder ausschließlich der höhere Prämiensatz. Einheit, Währung, Zeitraum und gegebenenfalls zugelassene Varianten müssen zusammenpassen. Ein realer Regressionstest prüft die historische Kombination **B10 + B35 (2015): 273 + 70 − 30 = 313 Euro/ha/Jahr** und verhindert eine doppelte Berücksichtigung des Abzugs.

## Klassifikationen und zusätzliche Facetten

Die Oberfläche führt drei getrennte Systeme:

- **CAPRI – Modellkategorien**: die bisherigen CAPRI-Hauptzuordnungen und fachlich passende Bezüge zu konkreten Aussagen.
- **JRC – Landwirtschaftliche Praktiken**: die bisherigen Hauptzuordnungen und zusätzliche Praxisbezüge aus Auflagen.
- **JRC-CSP – Flächen- und Tierkategorien**: die beigefügten 14 Kategorien mit Originalcodes und Quellenangaben.

Die bestehenden CAPRI-/JRC-Hauptzuordnungen bleiben erhalten. Die neuen Zuordnungen sind **begründete Vorschläge**. Der Status **Offen** bleibt bestehen, wo kein hinreichend konkreter Beleg vorliegt. Die bisherigen JRC-Codes werden nicht verändert; `G24` und `G2X` ergänzen die verwendete Teilmenge der offiziellen Codeliste. Gleiche Kurzzeichen in CAPRI und JRC-CSP bleiben durch ihre gespeicherten Namensräume getrennt.

Nach Auswahl eines Codes erscheinen weitere Filter, soweit dafür Werte belegt sind: Bedeutung der Aussage, Tätigkeit, Verfahren, Tierart, Gegenstand oder Fläche, Zeitraum, Menge, Häufigkeit, Ausnahme und Regelzusammenhang. Die verfügbaren Werte berücksichtigen die übrigen Filter. Alle gewählten Eigenschaften desselben Codes müssen gemeinsam in einem Belegbündel passen. Bloß in derselben Maßnahme erwähnte Zahlen und Tätigkeiten werden nicht miteinander kombiniert. Die bisherigen freien Zahlen- und Datumsfilter bleiben zusätzlich verfügbar.

**Beispiel:** Unter **JRC – Landwirtschaftliche Praktiken → G24 → Bedeutung der Aussage: Verbot** werden ohne weitere Einschränkungen **19 Maßnahmenfassungen** mit einem belegten Nachsaatverbot gefunden. Der Code bezeichnet dabei die angesprochene Praxis; die konkrete Aussage bleibt ein Verbot. Die Detailansicht trennt die **Hauptzuordnung** von den **facettierten Auflagenbezügen** und bietet für jeden Bezug PDF-, JSON- und Auflagenverweise.

Ein Codewechsel entfernt nur die Facetten dieses Systems. Eine nach weiteren Einschränkungen unpassende gespeicherte Auswahl bleibt mit **„aktuell keine Treffer“** sichtbar und lässt sich zurücksetzen. Sämtliche Filter werden in der URL gespeichert. Die bestehenden UND/ODER-Bedingungen und alle übrigen Filter gelten weiter.

Die komplette CSP-Codeliste bleibt auswählbar, auch bei noch fehlenden Zuordnungen. Für **OPOU** sind derzeit keine Maßnahmen oder konkreten Geflügelarten zugeordnet; entsprechende Unterfilter werden nicht erfunden. Auch Verfahrensfacetten enthalten nur belegte Verfahrensbegriffe. Ein bloßer Anlagenverweis ist kein Verfahren. Breite Aliase wie GV/RGV begründen keine pauschale Tierklassifikation.

Codelisten und Herkunft:

- [JRC: A classification scheme based on farming practices, 2024](https://publications.jrc.ec.europa.eu/repository/handle/JRC133862)
- [CAPRI: Annex Code lists](https://www.capri-model.org/dokuwiki_help/doku.php?id=annex_code_lists)
- [JRC-CSP: CSPs Farm practices file, GAMS format](https://datam.jrc.ec.europa.eu/datam/mashup/CSP_DATA/index.html)
- [Unveränderte beigefügte CSP-Codeliste](docs/sources/jrc_csp.json)

Die zusätzlichen Zuordnungen referenzieren kanonische Fakten und vorhandene logische Regeln. Modalitäten, Zahlen und Zeitgrenzen werden nicht in einem zweiten bearbeitbaren Klassifikationsobjekt wiederholt. Die feste Rollenstruktur und Beispiele zur Pflege stehen in [Klassifikationen und Facetten in V8](docs/KLASSIFIKATIONEN_UND_FACETTEN_V8.md).

## CSV-Export

**CSV exportieren** steht in den Ergebnisleisten der Maßnahmenübersicht und der Kombinationsseite. Exportiert werden sämtliche aktuell gefilterten Maßnahmen vor der Seiteneinteilung. Eine fokussierte Matrixzeile oder ein ausgewähltes Paar schränkt den Export nicht zusätzlich ein. Ohne aktive Filter enthält die reguläre Maßnahmenübersicht alle **453** Fassungen und Referenzen.

Die CSV enthält eine Zeile je Maßnahme und genau zehn kurze Spalten: **ID, Titel, Bundesland, Förderperiode, Maßnahmencode, Programm, Dokumentfassung, CAPRI – Modellkategorien, JRC – Landwirtschaftliche Praktiken, JRC-CSP – Flächen- und Tierkategorien**. Mehrere Codes eines Systems stehen kommagetrennt in einer Zelle. Auflagentexte, verschachtelte Daten und zusätzliche Klassifikationsfacetten werden nicht exportiert.

Die Codes entsprechen der Vereinigung aus Hauptzuordnungen und gültigen Auflagenbezügen. **Ein Praxiscode in der CSV allein bedeutet deshalb keine Pflicht zu dieser Tätigkeit.** Die jeweilige Bedeutung bleibt im Dashboard mit Quellenbeleg nachvollziehbar.

Die Datei verwendet Semikolon als Spaltentrenner und UTF-8 mit BOM. Anführungszeichen werden maskiert, Zeilenumbrüche in kurzen Feldern zu Leerzeichen zusammengeführt und mögliche Tabellenformeln als Text geschützt. Eine leere Auswahl erzeugt eine gültige Datei mit Kopfzeile.

## Daten bearbeiten und später erweitern

Die bearbeitbare Grundlage ist ein **normalisiertes JSON-Modell**. Jede Maßnahmenfassung hat eine eigene Datei; gemeinsam geltende Auflagen, Fundstellen und Beziehungen werden über stabile IDs verknüpft. `web/data/catalog.json` wird daraus erzeugt und ist nur ein Browser-Cache. Den Cache bitte nicht als eigene Datenquelle pflegen.

| Pfad | Inhalt |
| --- | --- |
| `data/measures/` | Eine JSON-Datei pro Maßnahmenfassung, einschließlich ihrer Katalogversion `version` |
| `data/changelog.json` | Katalogversionen 0.1 bis 0.10 mit Zusammenfassungen, Änderungen und Belegen |
| `data/requirement_applicability.json` | Explizite direkte, Parent-, gemeinsame oder ungeklärte Zuordnung je Maßnahme-Auflage-Verknüpfung; Quellen- und Parentgruppen |
| `data/requirements.json` | Aktive und nachvollziehbar abgelöste Auflagen, Quellenabschriften, typisierte Bedingungen, strukturierte Fakten, Regeln und verbleibende Textbereiche |
| `data/classification_assertions.json` | Zusätzliche Klassifikationsbezüge mit Referenzen auf kanonische Fakten und Regeln; kurze Suchbegriffe in festen Rollen |
| `data/annotations.json` | PDF-Fundstellen, Bounding Boxes und zugeordnete Felder/Maßnahmen |
| `data/relations.json` | Kombinationen, Erweiterungen, Anpassungen und historische Beziehungen |
| `data/documents.json` | Originaldateien, Seitengrößen, Prüfsummen und Fassungsinformationen |
| `data/regions.json`, `data/periods.json` | Erweiterbare Länder- und Periodenlisten |
| `data/vocabularies.json` | CAPRI-, JRC- und JRC-CSP-Klassen mit Herkunft, deutsche Filterbegriffe und Aliase sowie getrennte Subject-Rollenvokabulare |
| `docs/sources/jrc_csp.json` | Unveränderte beigefügte Codeliste mit ihren ursprünglichen Quellenangaben |
| `schema/catalog.schema.json` | JSON-Schema des integrierten Katalogs |
| `web/` | Dashboard, generierter Katalog, bytegleiche kanonische JSON-Kopien und unveränderte Original-PDFs |
| `tools/` | Katalogaufbau, Validierung, statischer Export und optionale PDF-Indexierung |
| `tests/` | Automatisierte Tests für Daten, Filter, Prämien, strukturierte Regeln und UI-Auswahlzustände |
| `docs/` | Änderungen, Datenmodell, Erfassungsgrenzen, Einzelprüfungen und Quellenreparaturprotokoll |
| `analysis/review_v3_a/inventory.json`, `analysis/review_v3_b/inventory.json` | Eingefrorene ursprüngliche Textinventare für die reproduzierbaren Einzelprüfungen |

Für eine Ergänzung: PDF hinzufügen und registrieren, Maßnahmenfassung anlegen, Anforderungen und Prämien erfassen, genaue Quellenrechtecke hinterlegen, Beziehungen sowie Klassifikationsstatus setzen und den Validator ausführen. Eine Anleitung mit Datenbeispielen steht in [docs/DATENMODELL.md](docs/DATENMODELL.md).

Der Starter erzeugt nach Änderungen den Browser-Katalog und die identischen JSON-Lesekopien neu. `web/data/canonical/` wird automatisch aus `data/` erzeugt und nicht separat gepflegt. Ohne Serverstart geht dies mit:

```bash
python3 tools/build_catalog.py --verify-pdfs
```

Die optionale Autorenhilfe `tools/index_pdf.py` erzeugt Seitengeometrie sowie Wort- und Zeilenrechtecke für neue PDFs. Sie benötigt PyMuPDF. Sie erzeugt keine fachlich geprüften Maßnahmenzuordnungen und keine automatisch vollständige Extraktion neuer Förderunterlagen.

```bash
python3 -m pip install pymupdf
python3 tools/index_pdf.py neue_quelle.pdf neue_quelle.pages.json
```

Für einen statischen Server kann eine Kopie der lauffähigen Webdateien exportiert werden. Zielordner müssen leer sein:

```bash
python3 tools/export_static.py dist
python3 -m http.server 8765 --directory dist
```

Der enthaltene lokale Python-Server ist für die lokale Arbeit gedacht. Eine spätere Mehrbenutzeranwendung kann dieselben IDs und Entitäten in eine relationale Datenbank übernehmen; Authentifizierung, Freigabeworkflows und gleichzeitige Bearbeitung sind in dieser Version nicht implementiert. Es gibt keinen grafischen Datenerfassungseditor.

## Prüfung und Grenzen dieses Standes

Katalogreferenzen, gültige Seiten und Rechtecke, Prämienreferenzen sowie die SHA-256-Prüfsummen aller Original-PDFs werden geprüft. Die mitgelieferten automatisierten Tests decken insbesondere den 12-Tiere-Fall, Tierarten ohne Zahlenwert, Einheiten, wiederkehrende Termine, Prämienobergrenzen und quellengebundene Kombinationsberechnungen ab. Weitere Regressionstests prüfen die abhängigen Auswahlfelder, vollständige Auflagentexte, faktgenaue Quellenverweise, die neuen Belegbündel und den vollständigen CSV-Export einschließlich Zeichenkodierung und Zellmaskierung. Die Tests für die UI-Auswahlzustände ersetzen keine visuelle Browserprüfung.

```bash
# Python-Validierung ohne Fremdpakete
python3 start.py --check

# Python-Regressionstests
python3 -m unittest discover -s tests -p "test_*.py"

# Optional: Entwicklertests mit Node.js 22 oder neuer
node --test tests/*.test.mjs
```

Die UI-Prüfungen verwenden die tatsächlichen Darstellungsfunktionen und Ereignishandler mit DOM-Fixtures; der Runtime-Prüfer startet den lokalen Python-Server tatsächlich. Die Ergebnisse und Ausführungsgrenzen der mitgelieferten Fassung stehen in docs/qa/release-v10_1.json (Git-Historie). Die Funktionsprüfungen ersetzen keine visuelle Browserabnahme oder einen tatsächlichen Windows-Lauf.

Die Strukturierung und Klassifikation bleiben ein prüfbarer Arbeitsstand. Einzelne in den PDFs ausdrücklich referenzierte Spezialmerkblätter sind im Upload nicht enthalten; betroffene Maßnahmen tragen entsprechende Hinweise. Unterschiedliche Quellfassungen und ungeklärte Übertragungen von Gruppenregeln sind nicht stillschweigend vereinheitlicht. Die gezielte Bereinigung steht im Datenbereinigungsbericht V6 (Git-Historie); der letzte vollständige Seitenabgleich bleibt im Datenprüfbericht V5 (Git-Historie) erhalten.

### Zusätzliche Prüfungen für den Nachtrag zu 0.10

```bash
# Versionsfelder, bereinigte Klassifikationsbelege und Statistik prüfen
python3 tools/version_measures_v10_1.py --check
python3 tools/enrich_classifications_v10_1.py --check
python3 tools/finalize_v10_1.py --check

# Den Wartungsstand exakt auf seinen V10-Ausgangsstand zurückführen
python3 tools/review_ledger_v10_1.py --check

# Katalog, neue Modellfelder und Original-PDF-Prüfsummen validieren
python3 tools/build_catalog.py --check --verify-pdfs

# Anwendung wirklich starten; HTTP, Originalhandler und alle neuen Bedienelemente prüfen
python3 tools/verify_runtime_v10_1.py
python3 tools/run_v10_1_interactions.py

# Tatsächliche Detail-Darstellung und kanonische JSON-/Quellenanker prüfen
node tools/verify_ui_v8.mjs --release 10.1.0 --review-date 2026-10-09 --report docs/audit_v10_1/all_detail_render_review.json
```

Die Runtime-Prüfer nacheinander ausführen, da jeder den Katalog aufbaut und einen Server startet. Der aktuelle Prüfstand (Git-Historie) nennt Testumfang und Ausführungsgrenzen. Der ursprüngliche V10-Prüfstand (Git-Historie) und die früheren Auditdateien bleiben als historische Belege erhalten.

Der Wartungs-Änderungsnachweis (Git-Historie) rekonstruiert die exakten V10-Quelldateien. Der V10-Änderungsnachweis (Git-Historie) führt weiter zu V9; die bestehende V9→V8-Kette und ihre ursprünglichen Hash-Prüfungen bleiben wirksam. Die Test-Suite prüft die historischen Generatoren auf den exakt rekonstruierten Ausgangsständen. Historische `--apply`-Migrationsskripte werden nicht direkt auf spätere Versionen angewendet.

Für normale Datenpflege genügt der Katalogaufbau. Die endlichen V10-Quellenkorrekturen und ihre Generatoren sind bewusst an den dokumentierten Eingabehash gebunden; spätere bewusste Überarbeitungen benötigen einen eigenen Änderungsnachweis. Die Original-PDFs, Auflagentexte, IDs, Quellenrechtecke, Förderprämien, Relationen und historischen Ausgaben bleiben erhalten. Die Quellenprüfung dieser Version ist gezielt, keine erneute Vollprüfung aller 306 Seiten. Der letzte vollständige Seitenabgleich bleibt im Datenprüfbericht V5 (Git-Historie) dokumentiert.

## Drittkomponenten und Originalunterlagen

Der mitgelieferte PDF-Renderer ist **PDF.js 5.6.205**. Die Lizenz und die mitgelieferten Hinweise zu Fonts und weiteren Ressourcen liegen in `web/vendor/pdfjs/`. Die Originalunterlagen bleiben unverändert; Rechte an diesen Quellen verbleiben bei ihren jeweiligen Rechteinhabern. Eigene Projektdaten und Programmcode sind im ZIP vollständig enthalten und bearbeitbar.
