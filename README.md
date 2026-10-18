# Deja METT

Ein lokales Dashboard zum Erkunden, Vergleichen und Nachvollziehen von Agrarumwelt-, Klima- und Vertragsnaturschutzmaßnahmen aus den bereitgestellten bayerischen und nordrhein-westfälischen PDF-Unterlagen.

Das Projekt enthält die Anwendung, die bearbeitbaren Daten, alle 18 Original-PDFs und den PDF-Viewer. Für den normalen Betrieb werden keine Pakete nachgeladen. Ein aktueller Desktop-Browser und Python 3.10 oder neuer genügen. Node.js ist ausschließlich für die mitgelieferten Entwicklertests erforderlich.

Die Änderungen dieser Überarbeitung stehen in [docs/AENDERUNGEN_V7.md](docs/AENDERUNGEN_V7.md). Die zusätzlichen Subject-Rollen und ihre Filterlogik erklärt [docs/BEZUEGE_UND_FILTER_V7.md](docs/BEZUEGE_UND_FILTER_V7.md). Die frühere quellenbasierte Bereinigung bleibt in docs/DATENBEREINIGUNG_V6.md (Git-Historie), der vollständige PDF-Seitenabgleich in docs/DATENPRUEFUNG_V5.md (Git-Historie) dokumentiert.

**Version 7:** Maßnahmen und Kombinationen verwenden dieselben erweiterten Filter. Neue Bedingungen beginnen mit **Alle Merkmale**. Anklickbare **UND/ODER**-Verknüpfungen und sichtbare Gruppen zeigen die Auswertung. Deutsche kontrollierte Begriffe fassen echte Synonyme zusammen; Bedeutung und vorangehende Auswahlfelder begrenzen die nachfolgenden Angebote auf tatsächlich passende Fakten. Gruppierte Bezüge führen bei Bedarf zu Tätigkeit, Gegenstand und dem genauen Originalwortlaut. Die ursprünglichen Auflagen bleiben vollständig erhalten.

**Weiterhin aus Version 6 enthalten:** Wiederholte Klicks auf dieselbe PDF-Quelle behalten die vorhandene Ansicht, die gerenderten Seiten, den Zoom und die Markierungen. Die Markierungen entstehen für die Zielseite und nahe Seiten; weitere Seiten werden beim Blättern ergänzt. Alle Rechtecke einer ausgewählten mehrteiligen Quelle pulsieren gemeinsam. Ein bereits angezeigter identischer JSON-Datensatz behält seinen geöffneten Baum; laufende identische Ladeanforderungen werden geteilt.

65 nachgewiesene doppelte oder vermischte Alteinträge sind durch ihre quellentreuen Nachfolger abgelöst. Sie erscheinen nicht mehr in aktiven Auflagenlisten, Suchtexten und Filterfacetten. 99 aktive Einträge wurden anhand der Originalquellen präzisiert. Die kanonischen Daten behalten alle **2.473 ursprünglichen Positionen**, davon **2.408 aktiv** und **65 als Datenhistorie**. Auf einer Nachfolgerauflage führt **Datenhistorie** zum archivierten Originaldatensatz im JSON. Eine redaktionelle Ablösung ist unabhängig davon, aus welcher Förderperiode eine Maßnahme stammt.

Die Funktionen aus V5 bleiben enthalten: **Diese Maßnahme**, **Direkter Parent** und **Gemeinsame Auflagen** stehen in getrennten Reitern. PDF-Markierungen führen zum konkreten Dashboarddetail zurück und öffnen dessen Reiter. PDF und gespeichertes JSON stehen in einem gemeinsam verstellbaren Quellenbereich zur Verfügung. Die Kopfzeile mit Bundesland, Periode und Maßnahme bleibt sichtbar. Sidebarbild, Schiefertextur und der Windows-Starttask mit Portabfrage bleiben erhalten.

Der aktive Bestand enthält **3.570 strukturierte Fakten und 408 Regeln** in **1.827 Auflagen-/Kontexteinträgen**. **734 Einträge** besitzen numerische oder zeitliche Filterfacetten; Tätigkeiten und Kategorien lassen sich zusätzlich ohne Zahlenwert filtern. **26.339 aktive Maßnahmen-Auflagen-Verbindungen** haben einen ausdrücklichen Geltungsbereich. Die gesunkene Zahl von Faktenobjekten beruht vor allem auf der Ablösung doppelter Zusammenfassungen und variantenübergreifender Sammeltexte. Die korrekten Einzelbedingungen stehen an ihren tatsächlich zugehörigen Varianten.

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

Der Server ist standardmäßig nur auf dem eigenen Rechner erreichbar. Die Anwendung benötigt weder Benutzerkonto noch API-Schlüssel oder Datenbankserver. Original-PDFs, Schriftressourcen und PDF.js liegen im Projekt. Externe Taxonomie-Links werden erst geöffnet, wenn sie angeklickt werden.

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

Die Detailseite enthält Titel, ursprünglichen Code, Förderprämien und Varianten, Auflagen mit typisierten Bedingungen, CAPRI-/JRC-Zuordnungen, Kombinationsregeln, gerichtete Erweiterungen bzw. Anpassungen und weitere Fassungen derselben Maßnahmenfamilie. Der Auflagenbereich beginnt mit dem Reiter **Diese Maßnahme**. **Direkter Parent** enthält Auflagen einer ausdrücklich vorausgesetzten Basismaßnahme oder des unmittelbar übergeordneten Quellenabschnitts; die Herkunft steht über der jeweiligen Gruppe. **Gemeinsame Auflagen** enthält programmweite und andere breit geltende Vorschriften in einer eigenen Liste. Falls eine Zuordnung ungeklärt bleibt, erscheint zusätzlich **Zuordnung prüfen**. Jede Verknüpfung steht genau einmal in einem dieser Bereiche.

Die kleine Aktion **Zuordnung** zeigt Begründung, Quellenbeleg und den gespeicherten JSON-Eintrag zum Geltungsbereich. Ein bloßes „kombinierbar mit“ erzeugt keine Vererbung. Auch die Anzahl der Maßnahmen, die einen Text teilen, begründet für sich allein keine Parent-Zuordnung. Quellkontexte bleiben unnummeriert; jeder Reiter zählt seine materiellen Auflagen getrennt.

### Rücknavigation, JSON und geteilte Quellenansicht

Ein Klick auf eine PDF-Markierung zeigt die zugehörigen Maßnahmen und **einzelnen Felder**. Ein Feld öffnet die richtige Maßnahme, wechselt bei Bedarf zum passenden Auflagenreiter, klappt nötige Bereiche auf und scrollt zum konkreten Titel, Betrag, Auflagentext, Fakt, Klassifikationscode oder Beziehungsbeleg. Die Stelle wird kurz blau hervorgehoben. Innerhalb derselben Maßnahme bleibt die aktuelle PDF-Auswahl erhalten.

Der zusätzliche **JSON**-Knopf zeigt die tatsächlich gespeicherte Angabe mit Dateipfad und JSON Pointer, etwa `data/requirements.json#/42/structured/facts/0`. Das ist die kanonische JSON-Datei und keine nachgebildete Dashboardansicht. Im JSON-Baum sind übergeordnete Objekte und benachbarte Einträge zugänglich; große Listen laden ihre Äste abschnittsweise. Die Ansicht ist lesend. Datenänderungen erfolgen weiterhin in den Dateien unter `data/`.

Oben im Quellenbereich lassen sich **PDF** und **JSON** unabhängig ein- oder ausblenden. Sind beide sichtbar, liegt die PDF oben und JSON unten. Den waagerechten Anfasser ziehen, um die Höhe zu verteilen; Pfeiltasten funktionieren bei fokussiertem Anfasser ebenfalls. Der äußere senkrechte Anfasser steuert weiterhin die Breite zwischen Dashboard und Quellenbereich. Einblenden, Ausblenden und Größenänderungen erhalten den jeweiligen Lesestand.

Die Brotkrumennavigation bleibt beim Scrollen am oberen Rand des Dashboards. Sie zeigt Bundesland, Förderperiode, Maßnahmencode und Titel.

### Auflagen und Prüfstatus

Jeder geprüfte Absatz zeigt einen Status und seine konkrete Begründung. **Geprüft · Fakten zugeordnet**, **Geprüft · keine eigenständigen Fakten**, **Geprüft · Zuordnung unsicher** und **Geprüft · Quellenkontext** bleiben unterscheidbar. **Detailprüfung offen** kennzeichnet Einträge ohne dokumentierte Einzelprüfung. Die 507 aktiven Einträge ohne dokumentierte vollständige Einzelprüfung behalten diesen offenen Status. Die erneute PDF-Seitensichtung allein stuft sie nicht automatisch um.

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

Unter **Kombinationen** stehen eine Matrix und eine Regelliste zur Verfügung. Der zusätzliche gemeinsame Filterbereich bietet Dokumentfassung, CAPRI/JRC, Prämien- und Prüfstatusfilter sowie dieselben semantischen UND/ODER-Bedingungen wie die Maßnahmenübersicht. Die Treffer begrenzen **beide Matrixachsen** und die Regelliste. Ausgefilterte Fokusmaßnahmen und Paare werden zurückgesetzt. Suche, Ansichtsart und sämtliche Filter bleiben in der URL erhalten. Die Auswahlfelder folgen der Reihenfolge **Bundesland → Förderperiode → Programm**: Das Bundeslandfeld enthält die Länder mit Maßnahmen im Datenbestand; die Perioden stammen aus dem gewählten Bundesland und die Programme aus der Kombination von Bundesland und Periode. Für Nordrhein-Westfalen wird daher kein bayerisches KULAP-Programm angeboten. Ein Wechsel setzt ungültige untergeordnete Werte zurück und erhält weiterhin passende Werte.

Ein direkter Link zu einem noch leeren Bundesland zeigt einen entsprechenden Hinweis und deaktivierte untergeordnete Auswahlfelder. Die allgemeine Länderübersicht enthält weiterhin alle Bundesländer. Ein Suchtext kann innerhalb einer gültigen Auswahl auch zu einer leeren Trefferliste führen.

Zeilen- und Spaltentitel öffnen die Maßnahme. Eine Zelle zeigt die dazu erfassten Quellenregeln und, soweit belegbar, die resultierende Prämie der gewählten Varianten.

Die Matrix unterscheidet **kombinierbar**, **bedingt / Kürzung / Quellenkonflikt**, **ausgeschlossen** und **nicht belegt**. Ein unbekanntes Paar wird nicht automatisch zugelassen. Abweichende Fassungen bleiben getrennt sichtbar.

Berechnet werden nur dokumentierte Rechenregeln: expliziter Gesamtbetrag, Summe, Summe mit beziffertem Abzug oder ausschließlich der höhere Prämiensatz. Einheit, Währung, Zeitraum und gegebenenfalls zugelassene Varianten müssen zusammenpassen. Ein realer Regressionstest prüft die historische Kombination **B10 + B35 (2015): 273 + 70 − 30 = 313 Euro/ha/Jahr** und verhindert eine doppelte Berücksichtigung des Abzugs.

## CAPRI und JRC

Die Klassifikationen sind **begründete Vorschläge**, keine in den Maßnahmen-PDFs behaupteten amtlichen Klassifikationsangaben. CAPRI ordnet den landwirtschaftlichen Aktivitäts- bzw. Landnutzungsbereich zu; JRC beschreibt die Bewirtschaftungspraxis. Die offiziellen Codelisten sind verlinkt:

- [JRC: A classification scheme based on farming practices, 2024](https://publications.jrc.ec.europa.eu/repository/handle/JRC133862)
- [CAPRI: Annex Code lists](https://www.capri-model.org/dokuwiki_help/doku.php?id=annex_code_lists)

Jede Zuordnung speichert Namensraum und Code, Status, Begründung, Taxonomiefassung und Originalbelege. Einzelne Codes haben eigene Belege. In diesem Stand sind 14 verwendete CAPRI- und 55 verwendete JRC-Klassen im Vokabular enthalten. Das ist die für diese Erfassung verwendete Teilmenge, kein vollständiger Nachbau sämtlicher Taxonomien.

Der Status **Offen** bleibt erhalten, wo keine belastbare Zuordnung vorliegt. Vorschläge betreffen die belegte Hauptpraxis bzw. eine benannte Variante; sämtliche Nebenauflagen sind damit nicht automatisch vollständig klassifiziert. Aus einer bloßen Ausschlusserwähnung wird keine positive Aktivität abgeleitet. Eine spätere fachliche Freigabe kann den Status ändern, ohne den Originalbeleg zu verlieren.

## Daten bearbeiten und später erweitern

Die bearbeitbare Grundlage ist ein **normalisiertes JSON-Modell**. Jede Maßnahmenfassung hat eine eigene Datei; gemeinsam geltende Auflagen, Fundstellen und Beziehungen werden über stabile IDs verknüpft. `web/data/catalog.json` wird daraus erzeugt und ist nur ein Browser-Cache. Den Cache bitte nicht als eigene Datenquelle pflegen.

| Pfad | Inhalt |
| --- | --- |
| `data/measures/` | Eine JSON-Datei pro Maßnahmenfassung |
| `data/requirement_applicability.json` | Explizite direkte, Parent-, gemeinsame oder ungeklärte Zuordnung je Maßnahme-Auflage-Verknüpfung; Quellen- und Parentgruppen |
| `data/requirements.json` | Aktive und nachvollziehbar abgelöste Auflagen, Quellenabschriften, typisierte Bedingungen, strukturierte Fakten, Regeln und verbleibende Textbereiche |
| `data/annotations.json` | PDF-Fundstellen, Bounding Boxes und zugeordnete Felder/Maßnahmen |
| `data/relations.json` | Kombinationen, Erweiterungen, Anpassungen und historische Beziehungen |
| `data/documents.json` | Originaldateien, Seitengrößen, Prüfsummen und Fassungsinformationen |
| `data/regions.json`, `data/periods.json` | Erweiterbare Länder- und Periodenlisten |
| `data/vocabularies.json` | CAPRI-/JRC-Klassen mit Herkunft, deutsche Filterbegriffe und Aliase sowie getrennte Subject-Rollenvokabulare |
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

Katalogreferenzen, gültige Seiten und Rechtecke, Prämienreferenzen sowie die SHA-256-Prüfsummen aller Original-PDFs werden geprüft. Die mitgelieferten automatisierten Tests decken insbesondere den 12-Tiere-Fall, Tierarten ohne Zahlenwert, Einheiten, wiederkehrende Termine, Prämienobergrenzen und quellengebundene Kombinationsberechnungen ab. Weitere Regressionstests prüfen die abhängigen Auswahlfelder, vollständige Auflagentexte und faktgenaue Quellenverweise. Die Tests für die UI-Auswahlzustände ersetzen keine visuelle Browserprüfung.

```bash
# Python-Validierung ohne Fremdpakete
python3 start.py --check

# Python-Regressionstests
python3 -m unittest discover -s tests -p "test_*.py"

# Optional: Entwicklertests mit Node.js 22 oder neuer
node --test tests/*.test.mjs
```

Die zusätzliche interaktive Browserprüfung konnte in der Erstellungssitzung wegen eines Verbindungsfehlers der Vorschau nicht abgeschlossen werden. Ein vollständig durchgeklickter End-to-End-Test oder eine bestätigte Bildschirmabnahme wird deshalb nicht behauptet. Datenvalidierung und Logiktests sind getrennt davon ausführbar. Der zugehörige Erfassungs- und Prüfbericht beschreibt den Prüfstand der mitgelieferten Fassung.

Die Strukturierung und Klassifikation bleiben ein prüfbarer Arbeitsstand. Einzelne in den PDFs ausdrücklich referenzierte Spezialmerkblätter sind im Upload nicht enthalten; betroffene Maßnahmen tragen entsprechende Hinweise. Unterschiedliche Quellfassungen und ungeklärte Übertragungen von Gruppenregeln sind nicht stillschweigend vereinheitlicht. Die gezielte Bereinigung steht im Datenbereinigungsbericht V6 (Git-Historie); der letzte vollständige Seitenabgleich bleibt im Datenprüfbericht V5 (Git-Historie) erhalten.

### Zusätzliche Prüfungen für V7

```bash
# Additive Subject-Anreicherung und unveränderten ursprünglichen V6-Inhalt prüfen
python3 tools/enrich_subjects_v7.py --check

# Die weiterhin aktiven V6-Ablösungen und Quellenkorrekturen prüfen
python3 tools/reconcile_requirements_v6.py --check

# Gemeinsame Filterengine und tatsächliche Darstellungsfunktionen prüfen
node --test tests/v7-filter-contract.test.mjs tests/v7-filter-ui.test.mjs

# Lokalen Starter, HTTP, neues Filtermodul und Originaldateien prüfen
python3 tools/verify_runtime_v7.py
```

Der V7-Prüfstand steht in `docs/qa/release-v7.json` und `docs/audit_v7/`. Vorherige Berichte behalten die Ergebnisse ihrer jeweiligen Version. Die V6-PDF-Optimierung und ihre Regressionstests bleiben enthalten; der alte Vergleich lässt sich mit `node tools/benchmark_pdf_viewer_v6.mjs --baseline /Pfad/zur/V5/deja-mett` reproduzieren. Er zählt Arbeitsschritte und misst keine Browser-Framerate.

Die Anreicherung verändert keine vorhandenen Auflagentexte, fachlichen Werte, Regeln, Geltungsbereiche oder Prüfstatus. 507 aktive Einträge behalten ihre offene Einzelprüfung, 25 ihre Unsicherheitskennzeichnung. Für normale Datenpflege genügt der Katalogaufbau. Alte Extraktions- und Migrationswerkzeuge sind versionierte Entwicklungswerkzeuge; insbesondere schützt die V6-Migration ihren eingefrorenen Ausgangsbestand und wird nicht nochmals auf V7 angewendet.

## Drittkomponenten und Originalunterlagen

Der mitgelieferte PDF-Renderer ist **PDF.js 5.6.205**. Die Lizenz und die mitgelieferten Hinweise zu Fonts und weiteren Ressourcen liegen in `web/vendor/pdfjs/`. Die Originalunterlagen bleiben unverändert; Rechte an diesen Quellen verbleiben bei ihren jeweiligen Rechteinhabern. Eigene Projektdaten und Programmcode sind im ZIP vollständig enthalten und bearbeitbar.
