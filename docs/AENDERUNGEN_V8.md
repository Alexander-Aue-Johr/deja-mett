# Deja METT V8 – Klassifikationsfacetten und CSV

V8 ergänzt das bestehende Dashboard um ein drittes Klassifikationssystem, beleggebundene Klassifikationsfacetten und einen CSV-Export. Maßnahmenübersicht und Kombinationsseite verwenden dieselbe Filterlogik. Die Startanleitung und die vorhandenen Starttasks bleiben unverändert.

## Drei getrennte Klassifikationssysteme

Die Bereiche heißen jetzt durchgängig:

| Bereich | Inhalt |
| --- | --- |
| **CAPRI – Modellkategorien** | Die bisherigen Zuordnungen zu CAPRI-Modellkategorien |
| **JRC – Landwirtschaftliche Praktiken** | Die bisherigen Hauptzuordnungen und zusätzliche Bezüge zu Praktiken in einzelnen Auflagen |
| **JRC-CSP – Flächen- und Tierkategorien** | Die beigefügten 14 Kategorien mit ihren ursprünglichen Codes und Quellenangaben |

Die importierte Datei liegt unverändert unter [`sources/jrc_csp.json`](sources/jrc_csp.json). Ihre Herkunft bleibt zusätzlich im Katalogvokabular gespeichert. Gleiche Kurzzeichen in CAPRI und JRC-CSP bleiben durch ihre Namensräume unterscheidbar. Die offiziellen JRC-Codes werden nicht umgedeutet; `G24` und `G2X` ergänzen die bisher verwendete Teilmenge der JRC-Codeliste.

## Ein Praxisbezug behält seine Bedeutung

Ein Nachsaatverbot ist über den Code für Nachsaat auffindbar. Der zusätzliche **Praxisbezug** speichert dabei keine behauptete Nachsaatpflicht. Seine Bedeutung stammt aus dem konkret zugehörigen Originalfakt und gegebenenfalls dessen Regelzusammenhang.

Ein nachvollziehbares Beispiel im aktuellen Bestand:

1. In **JRC – Landwirtschaftliche Praktiken** den Code **G24** wählen.
2. Im darunter erscheinenden Feld **Bedeutung der Aussage** den Wert **Verbot** wählen.
3. Ohne weitere Einschränkungen erscheinen **19 Maßnahmenfassungen** mit einem entsprechend belegten Nachsaatverbot.

Andere aktive Filter gelten weiterhin. Auf der Kombinationsseite begrenzen außerdem das ausgewählte Bundesland und die Förderperiode die Auswahl.

In der Detailansicht stehen **Hauptzuordnungen** und **facettierte Auflagenbezüge** getrennt. Die neuen Bezüge sind nach Code aufklappbar. Sie zeigen die konkrete Aussage, ihre Eigenschaften, den Geltungsbereich der zugehörigen Auflage sowie Knöpfe für PDF und gespeichertes JSON. Der Link zur Auflage öffnet deren passenden Detailbereich. Eine PDF-Rücknavigation kann den zugehörigen Klassifikationsbezug öffnen und hervorheben.

## Zusätzliche Filter aus dem tatsächlich belegten Bestand

Nach einer Codeauswahl erscheinen nur die Eigenschaften, die dafür erfasst sind: beispielsweise Bedeutung, Tätigkeit, Verfahren, Tierart, Fläche, Zeitraum, Menge, Häufigkeit, Ausnahme oder Regelzusammenhang. Die angebotenen Werte berücksichtigen die übrigen aktiven Filter. Beim Aufbau eines Auswahlfelds wird dessen eigene bisherige Auswahl ausgespart, damit man sie wechseln kann.

Alle zusätzlichen Eigenschaften **eines ausgewählten Codes** müssen in demselben Belegbündel zusammenpassen. Angaben aus verschiedenen Auflagen werden dafür nicht beliebig vermischt. Ein Bündel besteht aus einem Fakt und gegebenenfalls ausdrücklich damit verknüpften Fakten oder Regeln.

Für **OPOU** gibt es derzeit keine zugeordneten Maßnahmen und keine belegten Geflügelart-Facetten. Der CSP-Code bleibt in der vollständigen Codeliste auswählbar. Geflügelarten werden erst angeboten, wenn entsprechende Belege erfasst sind. Auch unter `G24` wird kein Nachsaatverfahren ergänzt, das die vorhandenen Fakten nicht nennen.

Ein Wechsel des Klassifikationscodes entfernt nur die zusätzlichen Eigenschaften dieses Systems. Die anderen Klassifikationen und bisherigen Filter bleiben bestehen. Passt eine gespeicherte Facettenauswahl nach einer weiteren Einschränkung nicht mehr, bleibt sie mit **„aktuell keine Treffer“** sichtbar und lässt sich zurücksetzen. Die Auswahl einschließlich ihrer Facetten wird in der URL gespeichert.

Die vorhandenen Filter bleiben vollständig verfügbar: Suche, Bundesland, Förderperiode, Programm, Fassung, Zuordnungsstatus, Prämien, Prüfstatus sowie Mengen-, Tier-, Zeit- und Tätigkeitsbedingungen. Auch die bisherigen **UND/ODER**-Bausteine mit sichtbarer Gruppierung und dem Vorrang von UND gelten weiter. Eigene Zahl- und Datumsvergleiche stehen weiterhin in diesen Bedingungsfiltern zur Verfügung.

## CSV der gesamten gefilterten Auswahl

**CSV exportieren** steht in der Ergebnisleiste der Maßnahmenübersicht und der Kombinationsseite. Exportiert werden sämtliche aktuell gefilterten Maßnahmen. Die aktuelle Ergebnisseite, eine fokussierte Matrixzeile oder ein ausgewähltes Paar begrenzen den Export nicht zusätzlich. Ohne aktive Filter enthält der reguläre Katalog **453** Maßnahmenfassungen und Referenzen; die insgesamt **458** gespeicherten Datensätze enthalten zusätzlich die gesonderten Platzhalter.

Die CSV enthält genau diese zehn Spalten:

**ID, Titel, Bundesland, Förderperiode, Maßnahmencode, Programm, Dokumentfassung, CAPRI – Modellkategorien, JRC – Landwirtschaftliche Praktiken, JRC-CSP – Flächen- und Tierkategorien.**

Eine Maßnahme erhält eine Zeile. Mehrere Codes desselben Systems stehen kommagetrennt in einer Zelle. Die Codes entsprechen der Vereinigung aus Hauptzuordnungen und gültigen Auflagenbezügen, wie bei der Codesuche. **Ein exportierter Praxiscode allein sagt daher nichts darüber aus, ob die betreffende Tätigkeit verpflichtend, erlaubt oder verboten ist.**

Lange Auflagentexte, verschachtelte Daten und Klassifikationsfacetten werden nicht exportiert. Die Datei verwendet Semikolon als Spaltentrenner und UTF-8 mit BOM für übliche deutsche Tabellenkalkulationen. Anführungszeichen werden korrekt maskiert, Zeilenumbrüche in kurzen Textfeldern zu Leerzeichen zusammengeführt und mögliche Tabellenformeln als Text behandelt. Eine leere Auswahl ergibt eine Datei mit Kopfzeile.

## Datenstand und Prüfung

Die ursprünglichen Auflagentexte, Fakten, Werte, Regeln, PDF-Fundstellen und historischen Datensätze bleiben unverändert. Die neue Zuordnung referenziert diese Daten. Kurze zusätzliche Suchbegriffe beschreiben feste Rollen; Zahlenwerte und Zeitgrenzen werden nicht in einem zweiten bearbeitbaren Klassifikationsobjekt wiederholt.

Die bestehenden CAPRI-/JRC-Hauptzuordnungen bleiben erhalten. Neue Zuordnungen sind als Vorschläge gekennzeichnet. Allgemeine Antragsteller- oder Sanktionstexte begründen keine maßnahmenspezifische Praxis; ein bloßes Vorkommen von GV/RGV oder Geflügelmist begründet keine Tierklassifikation. Verfahrensfacetten verwenden belegte Verfahrensbegriffe, keine bloßen Anlagenverweise.

Die Prüfungen betreffen die neuen Zuordnungen, Filter, Verweise, CSV-Dateien und den erhaltenen Anwendungsbetrieb. V8 behauptet keine erneute vollständige PDF-Seitenprüfung. Der vollständige Quellenabgleich bleibt in V5 (Git-Historie), die gezielte Datenbereinigung in V6 (Git-Historie) dokumentiert.

Weiterführende Dateien:

- [Klassifikationen und Facetten: Bedienung, Modell und Pflege](KLASSIFIKATIONEN_UND_FACETTEN_V8.md)
- [Anreicherungsbericht mit den aktuellen Zählständen](audit_v8/classification_enrichment.json)
- Abschließender Prüfbericht V8 (Git-Historie)
- [README mit unveränderter Startanleitung und Prüfkommandos](../README.md)

