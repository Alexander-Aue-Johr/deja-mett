# Abfragelabor: fachliche Fragen und relationale SQL-Abfragen

Unter **Erkunden → Abfragelabor** (`#query`) lassen sich Fragen mit fachlichen
Bausteinen zusammenstellen und als SQLite-Abfragen ausführen. Die Datenbank ist
eine abgeleitete Lesekopie. Kanonische Daten werden weiterhin ausschließlich in
`data/` gepflegt. Es gibt keinen Rückimport und keinen schreibenden Datenbankdienst.

## Einstieg ohne Tabellenkenntnisse

1. Eine Beispielfrage auswählen oder mit **Neu beginnen** starten.
2. Unter **Wo und wann?** bei Bedarf Bundesland, Förderperiode und Programm wählen.
3. Mit **Baustein hinzufügen** die interessierende Aussage ergänzen. Ein
   Tätigkeitsbaustein verbindet beispielsweise **Düngen** und **Verboten**.
   Die Begriffssuche hilft mit kontrollierten Benennungen und Suchschreibweisen;
   erst die ausdrückliche Auswahl setzt eine Begriffs-ID.
4. **Ausnahme berücksichtigen** und **Genauer eingrenzen** öffnen nur die bei
   Bedarf nötigen Zusatzangaben. Material, Tätigkeit und Ausnahme sind eigene
   Rollen. Eine Ausnahme bleibt an ihren Fakt und dessen betroffenen Teilbezug
   gebunden.
5. **Frage beantworten** führt die sichtbare Frage aus. **Warum dieser Treffer?**
   zeigt die dazu passenden Aussagen und die vorhandenen PDF-/JSON-Aktionen.

Mehrere Bausteine beschreiben mehrere Aussagen derselben Maßnahmenfassung.
**UND** verlangt alle Bausteine, **ODER** mindestens einen. Innerhalb eines
Bausteins müssen die Merkmale zusammen belegt sein. Die Verknüpfung zweier
Bausteine bedeutet keine automatische Bewertung der Förderfähigkeit eines
Betriebs oder der gleichzeitigen Erfüllbarkeit sämtlicher Regelalternativen.

Die Auswahl von Klassifikationslabels und die Filter der Maßnahmenübersicht
bleiben eigenständig. Eine Abfrage verändert diese Einstellungen nicht. Entwurf,
SQL-Text und gewählter Modus werden separat im Browser gespeichert. Nach einer
Änderung bleiben die letzten Ergebnisse ausdrücklich als älterer Ausführungsstand
gekennzeichnet, bis die Frage erneut ausgeführt wird.

## Fragestellungen und ihre Grenzen

| Frage | Fachliche Bindung |
| --- | --- |
| Wo ist Düngen verboten? | Tätigkeit `fertilise` und Verbot am selben indexierbaren Fakt. |
| Wo ist dabei Kalkung ausgenommen? | Zusätzlich eine explizite Ausnahme `action:lime`, gebunden an denselben Fakt und Teilbezug. Keine beliebige Kalkungserwähnung. |
| Welche Regeln nennen Mahdtermine ab Juni? | Erfasste Datumsangaben mit ihren Operatoren und ausdrücklich gebundenen Tätigkeiten; kein allgemeiner Beginn der zulässigen Bewirtschaftung. |
| Welche Maßnahmen beziehen sich auf Nutzcode 451? | Exaktes belegtes NC-Token in der passenden Fassung. Ein bloßer Bezug und ausdrücklich förderfähige Nutzung sind getrennte Auswahlmöglichkeiten. |
| Wo gibt es Bewirtschaftungsalternativen? | Vorhandene Position in einem ODER-Regelzweig; nicht alle Alternativen werden zu Pflichten. |
| Welche Flächenprämien erreichen einen gewählten Betrag? | Dieselbe Prämienzeile, mit Art, Einheit, Basis und Zahlungszeitraum. Keine Addition von Grund- und Zusatzprämien. |
| Welche Zuordnungen stammen aus der Maßnahme selbst? | Klasse und Kontext gehören zu derselben Klassifikationsaussage; taxonomische Eltern sind keine Maßnahmen-Parents. |
| Welche Maßnahmenfamilien fehlen in einer späteren Periode? | Fehlender späterer Katalogeintrag in derselben gespeicherten Familie; **kein Beweis einer Abschaffung**. Umbenennungen und Erfassungslücken bleiben möglich. |
| Welche Nachfolge ist ausdrücklich gespeichert? | Typisierte gerichtete Beziehung mit ihrem vorhandenen Status und Quellenbeleg. Redaktionell abgeleitete Beziehungen bleiben als solche gekennzeichnet. |
| Welche Themen sind erst teilweise strukturiert? | Begrifflicher Zuordnungsstatus. Dieser ist weder Quellenprüfung noch menschliche Freigabe. |

Die Beispielsammlung ist ein Einstieg, keine Liste aller möglichen Fragen. Im
SQL-Modus sind auch Gruppierungen, Häufigkeitsvergleiche, Unterabfragen und eigene
Verknüpfungen möglich. Mehrfachbelege dürfen dabei nicht mit zusätzlichen
Maßnahmen verwechselt werden: beispielsweise `COUNT(DISTINCT measure_id)` statt
einer bloßen Anzahl von Join-Zeilen.

Die kanonische Beziehung `successor` verläuft von der neueren zur älteren
Fassung. „Mit gespeichertem Vorgänger“ findet deshalb die neuere,
„Mit gespeichertem Nachfolger“ die ältere Fassung. Eine gespeicherte Begründung
für eine abgeleitete Beziehung wird als redaktionelle Begründung dargestellt;
sie ist kein wörtliches Zitat und keine amtliche Bestätigung einer Rechtsnachfolge.

## SQL verstehen und selbst schreiben

Neben den Bausteinen steht die äquivalente SQL-Abfrage. Die Ausführung der
Bausteine verwendet gebundene Parameter; die Anzeige und das Kopieren erzeugen
korrekt maskierte SQL-Literale. Im Modus **SQL selbst schreiben** hilft eine
kontextbezogene Vervollständigung mit Tabellen, Spalten, Aliasen und passenden
kontrollierten Werten. Pfeiltasten wählen einen Vorschlag, Eingabe übernimmt ihn,
Escape schließt die Vorschläge. Das Datenverzeichnis erläutert Tabellen und
Spalten auf Deutsch.

Eine selbst bearbeitete SQL-Abfrage bleibt ein eigener Entwurf. Sie wird nicht
als vermeintlich gleichwertige Bausteinstruktur zurückübersetzt. Ein erneutes
Übernehmen der Bausteinabfrage ist eine sichtbare Aktion.

Die Oberfläche führt eine lesende Anweisung aus: `SELECT`, `WITH` oder
`EXPLAIN QUERY PLAN`. SQLite ist zusätzlich auf `query_only` gesetzt.
Die Laufzeit befindet sich in einem Worker. Abbrechen beendet diesen Worker;
die nächste Abfrage lädt die unveränderte Lesekopie erneut. Nach acht Sekunden
wird eine laufende Abfrage gestoppt. Die Ergebnisausgabe ist auf 1.000 Zeilen und
eine begrenzte Textmenge beschränkt. Begrenzungen werden angezeigt. Der
CSV-Download enthält genau die ausgegebene Ergebnismenge; eine Gruppierungsabfrage
kann trotzdem über den gesamten Datenbestand zählen.

Bei selbst geschriebenem SQL gelten die ausdrücklich formulierten Bedingungen.
Eine direkte Abfrage der Tabelle `facts` schließt beispielsweise nicht von selbst
Fakten mit `indexable = 0` aus. Die visuellen Bausteine setzen die gemeinsamen
Suchqualitäts- und Anwendbarkeitsbedingungen automatisch.

## Aufbau und Aktualisierung

`tools/relational_projection.py` erzeugt beim regulären Katalogbau zwei
wegwerfbare Dateien unter `web/data/`:

- `query-projection.json`: festes Schema, normalisierte Tabellenzeilen,
  Datenverzeichnis, Auswahlwerte und Abdeckungsangaben;
- `query-manifest.json`: Formatversion und Fingerabdruck der aktuellen Abbildung.

Die Abbildung verwendet denselben geladenen kanonischen Bestand wie der
Browserkatalog, einschließlich des gemeinsamen Faktenindex, der geltenden
Auflagenzuordnungen und der projizierten Klassifikationskontexte. Die Tabellen
werden mit Primär-/Fremdschlüsseln validiert. Kanonische Maßnahmen-, Fakt-,
Regel-, Klassifikations- und Quellen-IDs bleiben erhalten. Ein Fakt wird durch
Auflagen-ID **und** lokale Fakt-ID identifiziert. Mengen und Regelbäume werden
aus ihren bestehenden Feldern abgebildet, nicht neu interpretiert.

Nutzcodes bleiben Zeichenfolgen einschließlich führender Nullen. Bei Tabellen
mit getrennter NC-Spalte verweist die Kategorie `land_use_code` auf den
überprüften Zellwert; Spaltenüberschrift und vollständiger Code müssen im
exakten Faktbeleg stehen. Nachbarzeilen und Prämienbeträge werden nicht als
Nutzcodes übernommen. Ein belegter Bereich wie `441–443` bleibt ein Bereich;
die Abbildung erfindet daraus keine einzeln belegten Codes.

Beim ersten Besuch baut `query-worker.js` mit der lokal ausgelieferten
sql.js-Laufzeit eine tatsächliche SQLite-Datenbank daraus auf. Der Browser hält
höchstens die aktuelle Abbildung in IndexedDB vor. Ein geänderter Fingerabdruck
oder ein unbrauchbarer Cache führt zum Neuaufbau. Falls der Browser keine
dauerhafte Speicherung zulässt, funktioniert die Abfrage für die aktuelle
Sitzung. Die Laufzeit wird auf anderen Dashboardseiten nicht geladen.

Das funktioniert mit dem bestehenden Python-Starter und mit einem statischen
HTTP-/HTTPS-Export. Ein weiterer Server, externer Abfragedienst oder laufender
CDN-Zugriff ist nicht erforderlich. `python start.py` baut auch diese Abbildung
neu. Die laufende Seite erhält den neuen Stand beim nächsten Laden.

Mehrere ausdrücklich belegte Länder einer Maßnahmenfassung stehen in
`measure_regions(measure_id, region)`. Länderfilter verwenden `EXISTS`, damit
eine gemeinsame BB/BE-Maßnahme nur einmal als Treffer erscheint. `measures.region`
bleibt die primäre Datensatzregion und reicht allein für solche Länderabfragen
nicht aus.

### Hauptbeziehungen

- `measures` → `measure_requirements` → `requirements`: anwendbarer
  Auflagenbezug mit eigener, direkter, weiter geerbter oder gemeinsamer Herkunft;
- `measure_facts` → `facts` → `fact_subjects` / `fact_concepts`: konkrete
  Faktgeltung und zusammengehörige Begriffe;
- `exceptions` → `exception_subjects`, `exception_conditions`,
  `exception_rules`: lokale Bindung, Voraussetzungen und vorhandene Regelreferenzen;
- `rules` / `rule_nodes` / `fact_positions`: Regelbaum und Position des Fakts;
- `fact_links` / `fact_terms`: ausdrücklich modellierte Verknüpfungen,
  Ereignisse und Bezugsgrößen;
- `assertions` → `measure_classes`: Originalaussage und maßnahmenspezifischer
  Kontext, einschließlich getrennter Prüfstände;
- `*_sources` → `sources` → `documents`: Fundstellen in den Originalfassungen;
- `payments`, `relations` und `land_use_codes`: Prämienzeilen, explizite
  Maßnahmenbeziehungen und fassungsspezifische Nutzcodebezüge.

Ein fehlender Fakt wird nicht durch die Datenbank ergänzt. Die bisherige
Erfassungsabdeckung, nicht indexierbare Fakten und offene Zuordnungen bleiben
sichtbar. Der Aufbau einer relationalen Abbildung ist keine neue Quellenprüfung.

## Laufzeit und Lizenz

Verwendet wird [sql.js 1.14.2](https://www.npmjs.com/package/sql.js/v/1.14.2)
mit SQLite 3.49.1. JavaScript, WebAssembly und der Lizenztext werden als
versionierte öffentliche SCE-Downloads mit SHA-256 und Größe bereitgestellt.
Sie liegen nach dem Anwenden unter `web/vendor/sql.js/1.14.2/`.
sql.js steht unter der MIT-Lizenz; SQLite selbst ist gemeinfrei. Der vollständige
Lizenztext liegt neben der Laufzeit. [Projekt und Dokumentation](https://sql.js.org/)
· [SQLite: query_only](https://www.sqlite.org/pragma.html#pragma_query_only).

## Dauerhafte Prüfungen

```sh
python -m tools.build_catalog --verify-pdfs
python -m unittest tests.test_relational_projection
node --test tests/query-model.test.mjs tests/query-engine.test.mjs tests/query-lab-ui.test.mjs
node tools/check_query_lab_browser.mjs --url http://127.0.0.1:8765
```

Die Browserprüfung benötigt Playwright, Chromium, die gebauten Daten und die
vorhandenen Original-PDFs. Sie prüft tatsächliche SQLite-Abfragen, die Trennung
der Maßnahmenfilter, Cache, Entwürfe, Quellenaktionen, Tastatur und schmales
Layout. Die SQLite-Integrationstests benötigen die oben bezeichneten lokalen
Laufzeitdateien. Vorhandene Katalog- und Modellprüfungen bleiben bestehen.
