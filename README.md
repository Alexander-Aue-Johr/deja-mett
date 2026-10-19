# Deja METT

Lokales Dashboard für Agrarumwelt-, Klima- und Vertragsnaturschutzmaßnahmen aus
Bayern und Nordrhein-Westfalen. Der Katalog enthält bearbeitbare JSON-Daten,
18 Original-PDFs und einen offline nutzbaren PDF-Viewer.

## Starten

Python 3.10 oder neuer genügt für den Betrieb. Im Projektordner:

```sh
python start.py
python start.py --port 9000 --no-browser
python start.py --check
```

Unter Windows funktioniert auch `START.bat`. In VS Code bieten die Tasks
Windows-/Linux-Starts mit Portabfrage sowie Start, Stop, Neustart, Status und
Logs eines bereits eingerichteten systemd-Benutzerdienstes. Strg+Shift+B startet
diesen Dienst neu. Der Entwicklungsport ist mit 8766 vorbelegt.

## Katalog und Quellen

Maßnahmen lassen sich nach Bundesland, Förderperiode, Programm, Prämien,
Tierarten, Mengen, Zeiten und Tätigkeiten filtern. Bedingungen können mit UND
und ODER verbunden werden. Die Kombinationsansicht verwendet dieselben Filter.
Die gefilterte Maßnahmenauswahl kann als CSV exportiert werden.

CAPRI, JRC und JRC-CSP bleiben getrennte Klassifikationssysteme. Das
Taxonomiefenster zeigt Klassen und ihre dokumentierten Beziehungen; zusätzliche
Filter unterscheiden belegte Bedeutungen und Eigenschaften einer Aussage.

Die Flaggen **DE | EN** schalten die Klassenbezeichnungen in Filtern und
Taxonomiefenstern um. Die Wahl wird je Klassifikationssystem gespeichert;
die Suche findet Bezeichnungen in beiden Sprachen. Für JRC und CAPRI gibt es
zusätzlich **2D | 3D**. JRC verteilt die 18 Abschnitte (Sections) auf
zyklisch durchblätterbare Tiefenebenen; Tier 1–3 stehen jeweils in X/Y. CAPRI zeigt je Tabelle bzw. Namensraum
eine eigene Ebene mit kompakt angeordneten Gruppen und Kategorien. Gleich
lautende CAPRI-Kürzel sind über ihre jeweiligen Definitionen miteinander
verlinkt. JRC-CSP bleibt in 2D.

Im 3D-Diagramm verschiebt Ziehen mit der linken Maustaste die Ansicht; das
Mausrad zoomt. Alt + Ziehen oder die rechte/mittlere Maustaste drehen die
Ansicht. Pfeiltasten wählen benachbarte Klassen; Strg + Pfeil hoch/runter
wechselt zyklisch die Ebene. **Bedienung & Orientierung** im Fenster erklärt
alle Tasten. [Aufbau, Labels und Bedienung](docs/TAXONOMIE_ANSICHT.md).

PDF und JSON stehen neben der Maßnahmenseite. Angaben öffnen ihre markierte
PDF-Stelle; Faktsegmente verweisen auf das genaue JSON-Feld. Eigene, direkt
geerbte und gemeinsame Auflagen werden getrennt dargestellt.

## Daten pflegen

`data/measures/` enthält die Maßnahmenfassungen. Gemeinsame Auflagen, Fakten,
Regeln, Beziehungen, Quellenanker und Klassifikationsbezüge liegen unter
`data/`. Förderperiode und Dokumentfassung bleiben eigenständige fachliche
Merkmale; `version` bezeichnet den Katalogstand.

```sh
python -m tools.build_catalog --verify-pdfs
python -m tools.build_taxonomies
```

Der Katalog-Build liest die kanonischen JSON-Dateien und erzeugt Browserkatalog
und JSON-Lesekopien unter `web/data/`. Diese Ausgaben werden nicht versioniert.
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

```sh
python -m unittest discover -s tests
npm test
```

Für JavaScript-Tests wird Node.js ab Version 22 benötigt. Vor dem Testlauf den
Browserkatalog bauen. `jsonschema` und `openssl` ermöglichen zusätzliche
optionale Schema- und HTTPS-Prüfungen.

Der Starter unterstützt auch direktes HTTPS mit `--tls-cert`, `--tls-key` und
`--public-url`. Für einen dauerhaften Betrieb liegen nginx- und
systemd-Beispiele unter `deploy/`. Details stehen in [HTTPS_LINUX.md](docs/HTTPS_LINUX.md).

[Datenmodell](docs/DATENMODELL.md) · [Changelog](docs/CHANGELOG.md) ·
[Git-Historie bearbeiten](docs/GIT_HISTORY.md)
