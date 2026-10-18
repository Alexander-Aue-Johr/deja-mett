# Technische Filterprüfung (initial)

app.js und Katalog stammen vom gestarteten lokalen HTTP-Server. Original-boot, Change-, Add-, OR-, Reset- und Seitenwechsel-Handler wurden ausgeführt. Alle IDs nichtleerer Abfragen wurden zusätzlich aus sämtlichen vom App-Code erzeugten Ergebnisseiten gelesen. DOM und PDF-Workspace sind Test-Fixtures; keine Aussage zur nativen Browserdarstellung. Jede Auswahl verwendet eine tatsächlich angebotene Dropdownoption. Breite Inventuren sind Vereinigungen getrennter UI-Zustände mit jeweils höchstens 20 Bedingungen. Leere Kategorien erzeugen keine fiktiven UI-Auswahlen.

**Ergebnis:** Alle 28 Kategorien geprüft. Zurücksetzen entfernt Regeln, Codes und Facetten vollständig. Die Listenunterschiede entstehen in diesen Läufen durch Daten/Zuordnungssemantik; es blieb kein vorheriger Filterzustand aktiv.

| Vergleich | Detailfilter | Klasse | Gemeinsam | Nur Detailfilter | Nur Klasse | UI-Teilabfragen |
|---|---:|---:|---:|---:|---:|---:|
| JRC-CSP ARAB | 11 | 121 | 11 | 0 | 110 | 1 |
| JRC-CSP GRAS | 141 | 205 | 134 | 7 | 71 | 3 |
| JRC-CSP ORCH | 27 | 19 | 17 | 10 | 2 | 1 |
| JRC-CSP VINE | 241 | 8 | 7 | 234 | 1 | 1 |
| JRC-CSP OLIV | 0 | 0 | 0 | 0 | 0 | 0 |
| JRC-CSP OPRM | 101 | 2 | 2 | 99 | 0 | 1 |
| JRC-CSP HORT | 223 | 4 | 2 | 221 | 2 | 1 |
| JRC-CSP DCOW | 0 | 0 | 0 | 0 | 0 | 0 |
| JRC-CSP OCAT | 4 | 2 | 2 | 2 | 0 | 1 |
| JRC-CSP OANI | 17 | 20 | 9 | 8 | 11 | 1 |
| JRC-CSP SHGT | 18 | 13 | 12 | 6 | 1 | 1 |
| JRC-CSP PIGS | 0 | 0 | 0 | 0 | 0 | 0 |
| JRC-CSP HENS | 0 | 0 | 0 | 0 | 0 | 0 |
| JRC-CSP OPOU | 0 | 0 | 0 | 0 | 0 | 0 |
| CAPRI AGRI | 357 | 11 | 9 | 348 | 2 | 5 |
| CAPRI ARAB | 11 | 114 | 11 | 0 | 103 | 1 |
| CAPRI GRAS | 141 | 199 | 132 | 9 | 67 | 3 |
| CAPRI PERM | 100 | 17 | 6 | 94 | 11 | 1 |
| CAPRI VINE | 241 | 8 | 7 | 234 | 1 | 1 |
| CAPRI HOPS | 95 | 2 | 2 | 93 | 0 | 1 |
| CAPRI CERE | 38 | 6 | 6 | 32 | 0 | 2 |
| CAPRI ANIT | 36 | 2 | 0 | 36 | 2 | 1 |
| CAPRI CATT | 14 | 13 | 9 | 5 | 4 | 1 |
| CAPRI SHEP | 11 | 6 | 5 | 6 | 1 | 1 |
| CAPRI GOAT | 9 | 9 | 8 | 1 | 1 | 1 |
| CAPRI EUQI | 5 | 5 | 4 | 1 | 1 | 1 |
| CAPRI BUFF | 4 | 2 | 2 | 2 | 0 | 1 |
| CAPRI INLW | 16 | 30 | 16 | 0 | 14 | 1 |

Die JSON-Datei enthält sämtliche Zustände, URLs, IDs, tatsächlich ausgewählten Dropdownwerte und alle Teilabfragen. Eine Inventur mit mehreren Teilabfragen ist ausdrücklich keine einzelne UI-Abfrage. Nicht mehr vorhandene Originalalternativen werden im Nachherlauf als leere Teilmenge protokolliert und niemals durch eine unbeschränkte Suche ersetzt. Bei leeren Datenproben wurden nur der leere Codefilter und die Abwesenheit passender Detailoptionen geprüft.

## Grenzen der Vergleichbarkeit

Tierarten und Landbezüge können auch in Verboten, Ausnahmen, allgemeinen Regeln oder als begünstigte Arten vorkommen. Eine Flächen-/Tierklassifikation darf daraus keine unbelegte positive Hauptpraxis machen. Die fachliche Bewertung einzelner Unterschiede steht im Korrekturbericht.

## Reproduktion

Dieser Vorherlauf verwendete den unveränderten V8-Katalog. Sein vollständiger Zustand lässt sich aus dem überprüften Änderungsledger rückwärts rekonstruieren. Der folgende Befehl prüft den aktuell gelieferten V9-Stand:

~~~bash
python tools/run_filter_execution_v9.py --stage final
~~~
