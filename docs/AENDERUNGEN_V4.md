# Deja METT · Änderungen in Version 4

Die Überarbeitung verwendet das neu bereitgestellte Sidebarbild, ergänzt den Starttask für VS Code und gleicht den Katalog erneut mit den 18 gelieferten PDF-Dateien ab. Das vollständige Projekt bleibt lokal lauffähig; Python genügt für den normalen Betrieb.

## Sidebar

Das bereitgestellte Bild liegt unverändert unter `web/assets/deja-mett-sidebar.png`. Foto, Schriftzug, Unterzeile und Slogan stammen aus diesem Bild. Die Darstellung schneidet ausschließlich den leeren unteren Schieferbereich ab und blendet ihn in eine passende wiederholbare Schiefertextur über. Die Navigation steht auf dieser Textur, sodass der Hintergrund unabhängig von der Fensterhöhe weiterläuft. Das Motiv wird an die verfügbare Höhe angepasst; auf kurzen Bildschirmen ist die Sidebar unabhängig scrollbar.

Die zusätzliche Text-Fußzeile mit „Dreimal gewolft …“ entfällt. Bildherkunft, Prüfsummen und die separat erzeugte Textur sind in `ASSETS_V4.json` dokumentiert. Die vorhandene PDF-/JSON-Teilung, Rücksprünge zum Detail und die feststehende Brotkrumennavigation bleiben erhalten.

## Starttask für VS Code

Im vollständig entpackten Ordner `deja-mett` liegt `.vscode/tasks.json`. In VS Code diesen Ordner öffnen und **Terminal → Run Task… / Aufgabe ausführen… → Deja METT: Dashboard starten (Port wählen)** wählen.

Der Task fragt den Port ab. Vorgabe: **8765**. **0** lässt das Betriebssystem einen freien Port wählen. Ist ein ausdrücklich gewählter Port belegt, versucht der vorhandene Starter die nächsten 29 Ports. Die tatsächlich verwendete Adresse steht im Terminal; der Browser wird geöffnet. Mit **Strg+C** beenden, anschließend kann der Task mit einem anderen Port neu gestartet werden.

Der Task startet einen Prozess mit getrennten Argumenten, sodass Projektpfade mit Leerzeichen funktionieren. Unter Windows wird `py -3`, unter macOS/Linux `python3` verwendet. Eine VS-Code-Python-Erweiterung ist nicht erforderlich.

## Quellen- und Datenprüfung

Die Ergebnisse stehen in [DATENPRUEFUNG_V4.md](DATENPRUEFUNG_V4.md). Unter `audit_v4/` liegen ein Eintrag für jede physische PDF-Seite, die einzelnen Korrekturprotokolle, erhaltene Vorherstände und ein maschinenlesbarer Vergleich mit dem hochgeladenen V3-ZIP.

Die Überarbeitung korrigiert und ergänzt unter anderem:

- Vergleichsrichtungen wie „spätestens innerhalb von zwei Jahren“ und „mindestens fünf Jahre aufbewahren“;
- feste Termine einer bestimmten Ausgabe und jährlich wiederkehrende Vorgänge;
- maßnahmenspezifische Grenzwerte trotz gemeinsamer Quellenabsätze;
- Bezugsflächen, etwa Hauptfutterfläche gegenüber gesamter landwirtschaftlicher Fläche;
- Bedingungen, Alternativen und Ausnahmen als verknüpfte Fakten;
- Einschränkungen aus Fußnoten der Kombinationsmatrizen;
- die physische Seitengrenze zwischen dem Merkblatt Februar 2023 (Seiten 59–86) und den angehängten Übersichten (ab Seite 87);
- bislang fehlende Teich-, Antragsteller-, Verfahrens- und allgemeine Voraussetzungen aus den vorhandenen Quellen;
- unbelegte Einheiten, widersprüchliche Angaben und ausdrücklich fehlende Detailquellen.

Ein zusätzlicher Filter **Betragsart** unterscheidet Prämien/Varianten, Zusatzprämien, Förderhöchstbeträge und Kürzungen/Abzüge. So ist der belegte Höchstbetrag von T10 auffindbar, ohne daraus einen festen Auszahlungsbetrag zu machen. Höchstbeträge werden weiterhin nicht als Prämie addiert.

Neue Merkmale, Fachbegriffe und Einheiten haben lesbare deutsche Beschriftungen. Die Rekonstruktion aus strukturierten Daten zeigt weitere Bezugsgrößen, Zeitbezüge, Empfänger, Messhöhen, Flächenstaffeln und Entfernungszonen an.

## Herkunft und Prüfstatus

Die Einzelprüfung bleibt am jeweiligen Absatz dokumentiert. Die erneute Seitensichtung ersetzt diesen Status nicht: Unveränderte Altabsätze ohne vollständige dokumentierte Einzelprüfung behalten **Detailprüfung offen**. Mehrdeutige Zuordnungen bleiben als **Geprüft · Zuordnung unsicher** unterscheidbar. Quellenkontexte werden ohne Auflagennummer dargestellt.

Überholte Quellenrechtecke, die nur noch für die Änderungshistorie benötigt werden, bleiben als `historical_only: true` mit leerer Besitzerliste gespeichert. Der PDF-Viewer zeichnet sie nicht; die Zuordnungsübersicht zählt sie nicht als aktive Abdeckung. Ihre ursprünglichen Belege sind weiterhin im JSON nachvollziehbar.

Die Katalogprüfung kontrolliert zusätzlich Originaltexte und SHA-256-Werte der Quellenrevisionen, ihre ursprünglichen Textsegmente sowie die Trennung aktiver und historischer Fundstellen. Der Browser erhält nach dem Katalogbau wieder bytegleiche Kopien aller kanonischen JSON-Dateien.

## Prüfung der Anwendung

Die aktuelle technische Prüfzusammenfassung liegt in `qa/release-v4.json`. Die Regressionen decken Datenlogik, Quellenbezüge, PDF-/JSON-Rücknavigation und die getrennten Ansichten ab. Ein Laufzeittest führt die konfigurierten Prozessargumente mit einem tatsächlich gewählten Port aus einem Projektpfad mit Leerzeichen aus und ruft Anwendung, Bild, JSON und PDF über HTTP ab.

Die Eingabeoberfläche von VS Code und die Windows-Ausführung konnten in dieser Linux-Umgebung nicht interaktiv geprüft werden. Der getrennte Vorschau-Browser erreichte den lokalen Server nicht; eine visuelle Bildschirmabnahme oder ein vollständiger Browser-End-to-End-Test wird deshalb nicht behauptet. Die gelieferten Originalbilder und die kontrollierten PDF-Ausschnitte wurden separat angesehen.
