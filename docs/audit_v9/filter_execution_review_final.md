# Technische Filterprüfung (final)

app.js und Katalog stammen vom gestarteten lokalen HTTP-Server. Original-boot, Change-, Add-, OR-, Reset- und Seitenwechsel-Handler wurden ausgeführt. Alle IDs nichtleerer Abfragen wurden zusätzlich aus sämtlichen vom App-Code erzeugten Ergebnisseiten gelesen. DOM und PDF-Workspace sind Test-Fixtures; keine Aussage zur nativen Browserdarstellung. Jede Auswahl verwendet eine tatsächlich angebotene Dropdownoption. Breite Inventuren sind Vereinigungen getrennter UI-Zustände mit jeweils höchstens 20 Bedingungen. Leere Kategorien erzeugen keine fiktiven UI-Auswahlen.

**Ergebnis:** Alle 28 Kategorien geprüft. Zurücksetzen entfernt Regeln, Codes und Facetten vollständig. Die Listenunterschiede entstehen in diesen Läufen durch Daten/Zuordnungssemantik; es blieb kein vorheriger Filterzustand aktiv.

| Vergleich | Detailfilter | Klasse | Gemeinsam | Nur Detailfilter | Nur Klasse | UI-Teilabfragen |
|---|---:|---:|---:|---:|---:|---:|
| JRC-CSP ARAB | 11 | 136 | 11 | 0 | 125 | 1 |
| JRC-CSP GRAS | 141 | 233 | 134 | 7 | 99 | 3 |
| JRC-CSP ORCH | 17 | 21 | 17 | 0 | 4 | 1 |
| JRC-CSP VINE | 241 | 10 | 8 | 233 | 2 | 1 |
| JRC-CSP OLIV | 0 | 0 | 0 | 0 | 0 | 0 |
| JRC-CSP OPRM | 101 | 3 | 3 | 98 | 0 | 1 |
| JRC-CSP HORT | 223 | 8 | 5 | 218 | 3 | 1 |
| JRC-CSP DCOW | 0 | 0 | 0 | 0 | 0 | 0 |
| JRC-CSP OCAT | 4 | 4 | 4 | 0 | 0 | 1 |
| JRC-CSP OANI | 28 | 23 | 23 | 5 | 0 | 1 |
| JRC-CSP SHGT | 19 | 19 | 19 | 0 | 0 | 1 |
| JRC-CSP PIGS | 0 | 0 | 0 | 0 | 0 | 0 |
| JRC-CSP HENS | 0 | 0 | 0 | 0 | 0 | 0 |
| JRC-CSP OPOU | 0 | 0 | 0 | 0 | 0 | 0 |
| CAPRI AGRI | 357 | 13 | 9 | 348 | 4 | 5 |
| CAPRI ARAB | 11 | 132 | 11 | 0 | 121 | 1 |
| CAPRI GRAS | 141 | 229 | 132 | 9 | 97 | 3 |
| CAPRI PERM | 100 | 25 | 9 | 91 | 16 | 1 |
| CAPRI VINE | 241 | 10 | 8 | 233 | 2 | 1 |
| CAPRI HOPS | 95 | 3 | 3 | 92 | 0 | 1 |
| CAPRI CERE | 38 | 9 | 9 | 29 | 0 | 2 |
| CAPRI ANIT | 50 | 2 | 0 | 50 | 2 | 1 |
| CAPRI CATT | 18 | 15 | 15 | 3 | 0 | 1 |
| CAPRI SHEP | 12 | 12 | 12 | 0 | 0 | 1 |
| CAPRI GOAT | 10 | 10 | 10 | 0 | 0 | 1 |
| CAPRI EUQI | 6 | 6 | 6 | 0 | 0 | 1 |
| CAPRI BUFF | 4 | 4 | 4 | 0 | 0 | 1 |
| CAPRI INLW | 16 | 36 | 16 | 0 | 20 | 1 |

Die JSON-Datei enthält sämtliche Zustände, URLs, IDs, tatsächlich ausgewählten Dropdownwerte und alle Teilabfragen. Eine Inventur mit mehreren Teilabfragen ist ausdrücklich keine einzelne UI-Abfrage. Nicht mehr vorhandene Originalalternativen werden im Nachherlauf als leere Teilmenge protokolliert und niemals durch eine unbeschränkte Suche ersetzt. Bei leeren Datenproben wurden nur der leere Codefilter und die Abwesenheit passender Detailoptionen geprüft.

## Grenzen der Vergleichbarkeit

Tierarten und Landbezüge können auch in Verboten, Ausnahmen, allgemeinen Regeln oder als begünstigte Arten vorkommen. Eine Flächen-/Tierklassifikation darf daraus keine unbelegte positive Hauptpraxis machen. Die fachliche Bewertung einzelner Unterschiede steht im Korrekturbericht.

## Reproduktion

~~~bash
python tools/run_filter_execution_v9.py --stage final
~~~
