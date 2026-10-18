# Version 9 – Filterabgleich und Quellenkorrekturen

Ausgangspunkt ist das bereitgestellte V8-Projekt. Der vollständige, durchsuchbare Bericht (Git-Historie) enthält jede ursprüngliche oder verbleibende Abweichung mit Maßnahmenfassung, Begründung und Quellenstelle. Der Bericht vergleicht **453 sichtbare Datensätze**; die fünf Platzhalter bzw. externen Hilfsdatensätze gehören wie bisher nicht zur regulären Ergebnisliste.

## Die Hauptprobe

In der Maßnahmenübersicht alle Filter zurücksetzen. Eine Bedingung mit **Tierart: Ziege** und eine zweite mit **Tierart: Schaf** anlegen; den Verbinder dazwischen auf **ODER** stellen. Das ergibt **19 Maßnahmenfassungen**. Danach zurücksetzen und ausschließlich **JRC-CSP – Flächen- und Tierkategorien → SHGT – Schafe und Ziegen** auswählen. Es erscheinen genau dieselben 19 IDs.

Vor der Korrektur ergab die Tierprobe 18 und SHGT 13 Treffer. Zwölf Einträge waren gemeinsam; sechs fehlten auf der Klassifikationsseite und einer auf der Tierfilterseite. Ergänzt sind die tatsächlich belegten Hüteschaf-/Wanderschaf-Bezüge bei A24, A32, B30, K10 und K18 sowie die eigene historische G31-Übersichtsfassung. Die separate G31-Fassung von 2012 erhält ihre ausdrücklich im Original genannten Tierarten auch als Suchattribute.

| Vergleich | Tierfilter nachher | Kategorie nachher | Bewertung |
| --- | ---: | ---: | --- |
| Ziege ODER Schaf / SHGT | 19 | 19 | Identische IDs |
| Schaf / CAPRI SHEP | 12 | 12 | Identische IDs |
| Ziege / CAPRI GOAT | 10 | 10 | Identische IDs |
| Pferd ODER Esel / CAPRI EUQI | 6 | 6 | Identische IDs |
| Wasserbüffel / CAPRI BUFF | 4 | 4 | Identische IDs |
| Belegte sonstige Rinder / JRC-CSP OCAT | 4 | 4 | Im Bestand konkret Wasserbüffel; keine erfundene Aufteilung generischer Rinder |
| Rind / CAPRI CATT | 18 | 15 | Drei ausdrückliche Rinderbeweidungsverbote nur im Tierfilter |
| Vorhandene OANI-Tierarten / JRC-CSP OANI | 28 | 23 | Fünf begründete Ausnahmen, einzeln im Bericht |

## Korrekturen

**Klassifikationen.** 76 Maßnahmenfassungen erhalten 145 zusätzliche belegte Zuordnungen: 82 CAPRI- und 63 JRC-CSP-Codes. Die meisten Ergänzungen schließen fehlende Kategorien eigener historischer Übersichtsfassungen. Deren Originaltitel, Flächentypen und Prämienzeilen genügen für den nachgewiesenen Fördergegenstand; vollständige Auflagen aus anderen Ausgaben werden nicht übernommen. Weitere Korrekturen betreffen ausdrücklich förderfähige Gemüse-, Obst-, Hopfen- und Weinvarianten sowie belegte Getreidenutzungen.

**Vorhandene Fakten und Suchattribute.** Vierzehn Auflagensätze wurden gezielt korrigiert. Fischarten sind an bereits vorhandenen Besatz-/Abfischfakten nachgetragen. Auch das Angelfischerei-Verbot bei R05 und das Fischfütterungsverbot bei H45 sind jetzt mit **Tierart Fisch UND Bedeutung Verbot** am jeweils passenden Fakt auffindbar. Bei H45 ergibt sich der Fischbezug ausdrücklich aus dem unmittelbar zugeordneten Teichabschnitt; dessen Quellenverweis ist zusätzlich gespeichert. Die zulässigen Tierarten der G31-/D31-Beweidung einschließlich Esel und Kamelartiger stehen am passenden Faktenpaar. K10 verweist beim Schaf-Suchattribut auf den tatsächlichen Absatz über Sommerweiden für Wanderschafe. H31/F31 besitzen die vollständigen Quellenbelege für Wasserbüffel und Esel.

**Logische Bedeutung.** A24/B30 verlangen eine jährliche Nutzung durch **Mahd ODER Hüteschafhaltung**. Die beiden Tätigkeiten sind keine gleichzeitig unbedingten Pflichten. Die neue ODER-Regel enthält beide Alternativen, und die jährliche Mindesthäufigkeit sowie der Hauptnutzungstermin bleiben mit beiden verknüpft. Alle Regelbelege besitzen einen exakten Textausschnitt und die zugehörigen Quellenmarkierungen.

**Geltungsbereich.** Das Flächenäquivalent eines Streuobstbaums für die Sanktionsberechnung ist eine Definition für **B57/H28/W07**. Der vorherige freie Kontexthinweis begrenzte den Filter nicht. Der nun ausdrückliche `applies_to`-Bezug verhindert zehn sachfremde Treffer in anderen 2022er Maßnahmen.

**Generator.** Die Klassifikationsableitung liest nun auch direkt am selben Fakt gespeicherte Tierattribute. `buffalo` und `water_buffalo` sowie `camel` und `camelid` werden kontrolliert zugeordnet. Geschwisterfakten, allgemeine Antragstellertexte oder bloße GV/RGV-Angaben erzeugen keine Tierart. Die bestehende V8-Generierung bleibt mit ihren Standardparametern exakt reproduzierbar; V9 verwendet ausdrücklich geprüfte Eingaben und Quellenkorrekturen.

## Warum manche Listen verschieden bleiben

Der Tier-/Auflagenfilter sucht nach einem **Bezug innerhalb einer Aussage**. Dazu kann auch ein Verbot, eine Vorfrucht, eine Ausnahme oder eine allgemein geltende Voraussetzung gehören. Eine Hauptklassifikation beschreibt einen **positiv belegten Fördergegenstand oder eine ausdrücklich förderfähige Variante**.

Bei A24/B30/K18 ist Rinderbeweidung ausdrücklich verboten. Diese Nennung bleibt über den Tierfilter auffindbar, begründet aber kein CATT. Vollständiger Fisch-Nutzungsverzicht, ein Angelverbot und Bienen als Nutznießer von Blühkulturen begründen ebenfalls nicht automatisch eine positive OANI-Haltungszuordnung. Die fünf konkreten OANI-Restfälle sind G44 (2012), H45 (2015), G45 (2023), K56 und R05.

Heumilchmaßnahmen können den allgemeinen CAPRI-Code ANIT tragen, ohne eine konkrete Tierart festzulegen. Eine Suche über alle belegten Tierarten ist deshalb nicht gleichbedeutend mit der Suche nach exakt ANIT. Spezifische Hauptcodes werden im bestehenden Modell außerdem nicht automatisch um jeden übergeordneten Sammelcode ergänzt.

Bei Flächen ist die verfügbare Gegenstands-/Bezugsauswahl unterschiedlich fein. Ein Titel oder eine Prämienvariante kann Acker, Grünland oder Erwerbsobst klar belegen, obwohl kein numerischer Einzelfakt denselben normalisierten Gegenstand trägt. Umgekehrt findet eine breite Kontextinventur viele allgemeine Ausnahmen, die keine eigene Förderkategorie begründen. Diese Grenzen sind pro tatsächlich betroffener Maßnahmenfassung dokumentiert; sie sind keine pauschalen Datenfehler und kein Nachweis vollständiger Formalisierung.

DCOW, PIGS, HENS, OPOU und OLIV bleiben im aktuellen Bestand ohne belegte Zuordnung. Fehlende Dropdownwerte werden für die Prüfprobe nicht erfunden.

## Umfang und Nachweis der Ausführung

Alle 14 JRC-CSP- und 14 CAPRI-Kategorien wurden verglichen. Die Anwendung wurde über ihren tatsächlichen Starter mit HTTP-Auslieferung gestartet. Der unabhängige Prüflauf lädt den ausgelieferten Katalog und den ursprünglichen Anwendungscode, führt `boot()` sowie die originalen Eingabe-/Klickhandler aus und liest die gerenderten Maßnahmen-IDs über sämtliche Ergebnisseiten zurück. Zurücksetzen, URL-Zustand und auswählbare Dropdownwerte werden mitgeprüft.

Die Testumgebung verwendet dafür DOM- und Viewer-Testobjekte. Der Cloud-Browser konnte den lokalen Server nicht erreichen; die Fehlerseite war zusätzlich durch die Browserrichtlinie blockiert. Der Nachweis ist deshalb **keine native visuelle Browser- oder PDF-Renderprüfung**. Er prüft die tatsächliche Anwendungsausführung und Filterlogik; die unveränderte PDF-Geometrie ist gesondert über die Datenprüfsummen abgesichert.

Die Oberfläche unterstützt höchstens 20 Bedingungen pro Abfrage. Breitere Flächeninventuren sind deshalb ausdrücklich die Vereinigung mehrerer gültiger Teilabfragen: GRAS drei, CERE zwei und AGRI fünf. Sämtliche Themen, Gegenstände und Einzelbezüge stammen aus wirklich angebotenen Dropdownwerten. Zusammen sind es 32 ausgeführte Teilabfragen neben den 28 Codeabfragen. Die gespeicherten Definitionen nennen jede Auswahl und erlauben die Reproduktion.

Dies ist eine gezielte Quellenprüfung zu den Filterunterschieden. Der historische vollständige PDF-Seitenabgleich bleibt als V5-Bericht erhalten; V9 behauptet keinen erneuten Voll-Audit aller 306 Seiten.

## Änderungsnachweis und Entwicklertests

`audit_v9/corrections.json` speichert jede geänderte kanonische JSON-Datei mit Vorher-/Nachher-Prüfsumme und exakten Werten. Auflagen-IDs und Arraypositionen bleiben stabil; für die vierzehn geänderten Auflagen stehen die vollständigen alten und neuen Objekte im Ledger. Ein Rückspielen im Speicher muss exakt die ursprünglichen V8-Bytes ergeben. Unbekannte weitere Änderungen führen zu einem Prüfungsfehler. Historische Tests rekonstruieren auf diese Weise ihren tatsächlichen Referenzstand; aktuelle semantische Tests prüfen weiterhin die aktuellen Daten.

Wichtige Dateien:

- `audit_v9/comparison_definitions.json`: eingefrorene Vergleichsauswahlen und UI-Teilabfragen.
- `audit_v9/comparison_before.json`, `audit_v9/comparison_after.json`: vollständige ID-Mengen und passende Quellenauflagen.
- `audit_v9/correction_summary.json`: geprüfte Entscheidungen, Maßnahmen und hinzugefügte Codes.
- `audit_v9/animal_review.json`, `audit_v9/land_review.json`: fachliche Einzelfallbegründungen und Quellen.
- `audit_v9/filter_execution_review_initial.json`, `audit_v9/filter_execution_review_final.json`: unabhängige HTTP-/Ereignisprüfung der tatsächlich gerenderten Ergebnisse.
- `audit_v9/corrections.json`, `audit_v9/review_plan.json`: exakte Datenänderungen und reproduzierbare Generierung.

Prüfbefehle aus dem Projektordner:

```bash
python3 tools/build_catalog.py --check --verify-pdfs
python3 tools/reconcile_classifications_v9.py --check
python3 -m unittest discover -s tests -p 'test_*.py'
node --test tests/*.test.mjs
node tools/compare_filter_catalogue_v9.mjs --after
python3 tools/run_filter_execution_v9.py --stage final
python3 tools/verify_runtime_v9.py
node tools/verify_ui_v9.mjs
```

Zum normalen Start genügt weiterhin `START.bat` unter Windows oder `python3 start.py` unter macOS/Linux. Der VS-Code-Task mit Portabfrage bleibt enthalten. Die vollständige Quellenansicht, PDF-/JSON-Navigation, getrennten Auflagenreiter, Filter in der Kombinationsmatrix und CSV-Ausgabe bleiben erhalten.
