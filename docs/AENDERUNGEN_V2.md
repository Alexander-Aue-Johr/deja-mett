# Änderungen in Version 2

Diese Überarbeitung setzt auf dem bisherigen Deja METT auf. Sie verbessert die Quellengeometrie, hält zusammengehörige Auflagen zusammen und erweitert die strukturierte Bedeutung der Auflagen. Gleichzeitig werden Dashboard und PDF nebeneinander nutzbar und die Auswahlfelder für Kombinationen vom vorhandenen Datenbestand abhängig gemacht.

Der Start bleibt unverändert: ZIP vollständig entpacken, unter Windows `START.bat` öffnen oder im Projektordner `python3 start.py` ausführen. Weitere Hinweise stehen in der [README](../README.md).

## Quellenmarkierungen und zusammenhängende Auflagen

Die Bounding Boxes werden enger am zugeordneten Text ausgerichtet. Zusätzlicher vertikaler Abstand soll keine scheinbare Überschneidung benachbarter Textzeilen erzeugen. Auch der Viewer erzwingt für Markierungsrechtecke keine zusätzliche Mindesthöhe mehr. Die Original-PDFs bleiben unverändert; die Markierungen werden weiterhin aus den gespeicherten PDF-Koordinaten darübergelegt.

Ein zusammenhängender Quellabschnitt kann mehrere Bounding Boxes auf derselben oder auf verschiedenen Seiten besitzen. Ein Seiten-, Spalten- oder Zeilenwechsel allein bildet keine neue Auflage. Insbesondere sollen Trennungen innerhalb eines Wortes oder eines fortgesetzten Satzes den Text nicht in eigenständige Auflagen zerlegen. Die Zuordnung behält die beteiligten Originalbelege.

Lange Auflagentexte bleiben auf der Detailseite vollständig sichtbar. Auch beim Öffnen einer Quelle wird der Text nicht nach einer festen Zeichenzahl abgeschnitten. Der ausgewählte Text im PDF-Pane ist bei längeren Abschnitten scrollbar.

Engere Rechtecke beseitigen keine fachlich berechtigte Mehrfachzuordnung. Dieselbe Stelle kann mehrere Maßnahmen betreffen, oder ein ausgewählter Fakt kann Teil einer umfassenderen Auflage sein. Solche Überlagerungen bleiben möglich. Eine Markierung ist weiterhin eine nachvollziehbare Zuordnung und kein Nachweis einer vollständigen fachlichen Erfassung des Absatzes.

Exakt identische Rechtecke werden im Viewer nur einmal gezeichnet. Die sichtbare Farbe folgt der höchsten eingeschalteten Priorität. Bei ausgeschalteter Farbe fällt die gemeinsame Box auf die nächste aktive Zuordnung zurück. Ein Klick zeigt weiterhin alle dazugehörigen Quellenbelege und Maßnahmen; neue Faktenanker erzeugen dadurch keine zusätzlichen deckungsgleichen Farbflächen.

## Mehrere Fakten aus einem Quellabschnitt

Eine Auflage kann mehrere filterbare Fakten enthalten. Dazu gehören beispielsweise:

- Größen mit Anzahl und Einheit sowie Vergleiche wie mindestens, höchstens, größer als oder innerhalb einer Spanne.
- Termine, Fristen, Zeitdauern, Wiederholungen und Bezüge auf das Folgejahr oder einen Verpflichtungszeitraum.
- Tierarten, Flächenbezüge und weitere fachliche Gegenstände einer Bedingung.
- Pflichten, Verbote, Erlaubnisse, Voraussetzungen, Ausnahmen und Folgen.

Der vollständige Quelltext bleibt über den Faktchips stehen. Jeder strukturierte Fakt kann seinen eigenen Quellausschnitt und seine eigene Fundstelle referenzieren. Das erlaubt einen gezielten Sprung zum Zahlenwert oder zur Bedingung, während die zusammenhängende Auflage als Ganzes erhalten bleibt.

Die strukturierte Rolle eines Fakts ist entscheidend: Ein Grenzwert kann eine allgemeine Pflicht beschreiben, aber auch Voraussetzung einer Ausnahme oder Auslöser einer Folge sein. Die Anzeige macht diese Rollen kenntlich. Der neue optionale Filter **Bedeutung** bietet Pflicht, Verbot, Voraussetzung, Ausnahme, Folge und Erlaubnis an; ohne Auswahl werden alle Rollen berücksichtigt.

Ein Treffer prüft weiterhin eine erfasste Einzelbedingung. Die Tatsache, dass ein Wert zu einem gespeicherten Vergleich passt, beantwortet nicht, ob sämtliche Voraussetzungen einer Maßnahme oder eines Betriebs erfüllt sind.

## Strukturierte Bedeutung unabhängig vom Quelltext

Unter einer Auflage lässt sich **Strukturierte Bedeutung** aufklappen. Diese Ansicht wird aus den strukturierten Fakten und Regeln erzeugt. Der Auflagenquelltext und die Belegzitate werden dafür nicht als Ersatztext herangezogen. Wenn beide Texte fehlen würden, lassen sich die bereits modellierten Inhalte weiterhin aus diesen Feldern darstellen.

Ein Fakt hält unter anderem Gegenstand, Operator, Wert, Einheit und Bedeutung fest. Ergänzende Felder beschreiben etwa zeitliche Bezüge, räumlichen Geltungsbereich oder einen Empfänger einer vorgeschriebenen Meldung. Regeln verknüpfen die Fakten über ihre IDs. Hierzu dienen logische Ausdrucksbäume, sogenannte ASTs, mit UND, ODER und Negation; darüber werden unter anderem WENN/DANN-Regeln und Ausnahmen ausgedrückt.

Beispiele für verschiedene logische Aufgaben sind:

| Struktur | Bedeutung |
| --- | --- |
| UND | Mehrere Aussagen gehören gemeinsam zur Regel. |
| ODER | Eine der erfassten Alternativen kann genügen. |
| WENN / DANN | Eine Bedingung löst eine weitere Anforderung oder Folge aus. |
| AUSSER WENN | Eine benannte Ausnahme begrenzt eine Regel. |
| Faktverweis | Eine Regel nutzt einen bereits separat beschriebenen und belegten Fakt. |

Die Darstellung kann damit modellierte Sachverhalte wiedergeben, ohne sie aus einem langen Absatz erneut erraten zu müssen. Die Reihenfolge einzelner Faktchips allein behauptet jedoch keine logische Verknüpfung. Ein solcher Zusammenhang muss als Regel gespeichert sein.

### Vollständigkeit und Status

**Teilweise strukturiert** entspricht dem Status `partial`. Die Fakten und Regeln bilden dann nur einen Teil der ursprünglichen Auflage ab. Noch nicht modellierte Abschnitte bleiben als `residual_spans` mit Bezug auf den Quelltext erkennbar.

**Strukturiert** entspricht dem Status `curated` für einen gezielt modellierten Abschnitt. Dieser Status ist keine fachliche Freigabe der gesamten Maßnahmenfassung und keine Zusicherung, dass alle in anderen Quellen stehenden Anforderungen erfasst sind.

Auch eine umfangreiche Rekonstruktion kann Einschränkungen haben: externe Verweise, unaufgelöste Ausnahmen, Zuständigkeiten oder Begriffe, die im Dokument nur indirekt erläutert werden. Deshalb bleiben der vollständige Quelltext, die Original-PDF und der Erfassungsstatus verfügbar. Eine vollständige semantische Rekonstruktion sämtlicher Auflagen wird nicht behauptet.

Der genaue Datenvertrag und Hinweise zum Ergänzen neuer Fakten oder Regeln stehen in [DATENMODELL.md](DATENMODELL.md).

## Dashboard und PDF gleichzeitig nutzen

Der PDF-Viewer liegt als eigenes Pane rechts neben dem Dashboard. Er verdeckt die Detailseite nicht. Beide Bereiche lassen sich unabhängig scrollen.

- **Breite verändern:** Den Trenner ziehen; alternativ fokussieren und die Pfeiltasten verwenden.
- **Gleiche Breite:** Doppelklick auf den Trenner oder die Taste `Home`.
- **PDF allein anzeigen:** Die Vollansicht ausdrücklich über den Knopf im PDF-Kopf öffnen. Derselbe Knopf stellt die geteilte Ansicht wieder her.
- **Quelle schließen:** Schließen oder `Escape`; das Dashboard erhält wieder den gesamten Platz.

Die Darstellung des Dashboards reagiert auf seine verfügbare Breite. Bei wenig Platz werden zum Beispiel die Detailspalten untereinander angeordnet und die Navigation kompakter dargestellt. Auf schmalen Geräten werden Dashboard und PDF vertikal gestapelt. Die Vollansicht bleibt als zusätzlicher Modus verfügbar.

Beim Ändern der Pane- oder Fensterbreite wird jede PDF-Seite passend zu ihrer eigenen Seitengröße neu eingepasst. Das ist auch für Dokumente mit gemischten Hoch- und Querformatseiten relevant. Die Leseposition bleibt beim Reflow so weit wie möglich erhalten. Beim Schließen wird die Größenbeobachtung beendet. Die Farbkategorien und das Wechseln zwischen mehreren Fundstellen bleiben erhalten.

## Abhängige Auswahlfelder für Kombinationen

Die Kombinationsseite richtet die Auswahl nach dieser Reihenfolge aus:

| Auswahlfeld | Verfügbare Werte |
| --- | --- |
| Bundesland | Länder, für die Maßnahmen im Datenbestand vorhanden sind. |
| Förderperiode | Perioden des gewählten Bundeslandes. |
| Programm | Programme des gewählten Bundeslandes in der gewählten Periode. |

Dadurch wird für Nordrhein-Westfalen kein nur in Bayern vorhandenes KULAP-Programm angeboten. Wenn sich ein übergeordnetes Feld ändert, werden ungültige untergeordnete Auswahlen zurückgesetzt. Weiterhin gültige Auswahlen bleiben erhalten. Ein Maßnahmenfokus oder ausgewähltes Paar wird ebenfalls gegen den geänderten Bereich geprüft.

Direkte Links zu noch leeren Bundesländern führen zu einem benannten Leerstand mit deaktivierten untergeordneten Feldern. Die allgemeine Länderübersicht zeigt weiterhin alle Bundesländer, auch die für spätere Ergänzungen vorbereiteten. Eine freie Textsuche kann innerhalb einer gültigen Auswahl weiterhin ohne Treffer bleiben.

Die Maßnahmenübersicht beschränkt ihre Perioden-, Programm- und Fassungsfelder ebenfalls auf passende Werte. Bewusst über die Übersicht aufgerufene leere Perioden bleiben als solche erkennbar.

Diese Änderung betrifft die Auswahl der Daten. Sie macht aus einer unbekannten Beziehung keine erlaubte Kombination. Matrixstatus, Quellenregeln und Prämienberechnung behalten ihre bisherigen Unterscheidungen bei.

## Prüfung und verbleibende Grenzen

Die mitgelieferten Tests umfassen sowohl die bisherige Mengen-, Einheiten- und Prämienlogik als auch neue Regressionen für abhängige Auswahlfelder, lange Auflagentexte und faktgenaue Belege. Weitere Validierungen prüfen Datenreferenzen, Geometrie und strukturierte Regeln. Der konkrete Prüfstand der Auslieferung steht in [ERFASSUNG_UND_PRUEFUNG.md](ERFASSUNG_UND_PRUEFUNG.md).

```bash
# Katalog und Original-PDFs prüfen
python3 start.py --check

# Alle mitgelieferten Entwicklertests ausführen
node --test tests/*.test.mjs
python3 -m unittest discover -s tests -p 'test_*.py'
```

Die UI-Zustandstests führen die tatsächlichen Auswahl- und HTML-Funktionen aus, ersetzen aber keine Browserdarstellung. Eine vollständig durchgeklickte visuelle Endabnahme wird für diesen Stand nicht behauptet; die Vorschauverbindung war in der Erstellungssitzung nicht erreichbar.

Es bleibt ein prüfbarer und erweiterbarer Datenstand. Engere Markierungen, längere zusammenhängende Quellen und zusätzliche Fakten verbessern die Nachvollziehbarkeit. Offene Textanteile, fehlende ergänzende Unterlagen und unaufgelöste Zusammenhänge bleiben ausdrücklich sichtbar.
